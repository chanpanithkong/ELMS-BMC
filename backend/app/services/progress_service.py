import uuid
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import forbidden, not_found
from app.core.security import today_local, utcnow
from app.models.adm import AcademySetting, ArqJob
from app.models.catalog import Course, Lesson, Module
from app.models.learning import Certificate, Enrollment, EnrollmentEvent, LessonProgress, StudyStreakLog
from app.models.media_quiz import Quiz, QuizAttempt
from app.models.iam import User
from app.services.arq_enqueue import enqueue_arq_job
from app.services.audit_service import next_document_number


async def _get_video_threshold(db: AsyncSession) -> Decimal:
    res = await db.execute(select(AcademySetting.video_complete_threshold_pct).limit(1))
    return Decimal(res.scalar_one_or_none() or settings.VIDEO_COMPLETE_THRESHOLD_PCT)


def update_user_streak_values(user: User, local_date: date) -> int:
    if user.last_study_date == local_date:
        return user.streak_days
    if user.last_study_date == local_date - timedelta(days=1):
        user.streak_days = (user.streak_days or 0) + 1
    else:
        user.streak_days = 1
    user.last_study_date = local_date
    return user.streak_days


async def _update_streak(db: AsyncSession, user_id: uuid.UUID, local_date: date | None = None) -> int:
    today = local_date or today_local()
    u_res = await db.execute(select(User).where(User.id == user_id))
    user = u_res.scalar_one()
    streak = update_user_streak_values(user, today)

    log_res = await db.execute(
        select(StudyStreakLog).where(StudyStreakLog.user_id == user_id, StudyStreakLog.study_date == today)
    )
    log = log_res.scalar_one_or_none()
    if log:
        log.lessons_touched = (log.lessons_touched or 0) + 1
        log.streak_value = streak
    else:
        db.add(
            StudyStreakLog(
                user_id=user_id,
                study_date=today,
                lessons_touched=1,
                minutes_studied=5,
                streak_value=streak,
            )
        )
    return streak


async def _all_required_quizzes_passed(db: AsyncSession, user_id: uuid.UUID, course_id: uuid.UUID) -> bool:
    q_res = await db.execute(
        select(Quiz.id)
        .join(Lesson, Lesson.id == Quiz.lesson_id)
        .join(Module, Module.id == Lesson.module_id)
        .where(Module.course_id == course_id, Quiz.is_required_for_cert.is_(True))
    )
    quiz_ids = [r[0] for r in q_res.all()]
    if not quiz_ids:
        return True
    for qid in quiz_ids:
        p_res = await db.execute(
            select(QuizAttempt.id).where(
                QuizAttempt.user_id == user_id,
                QuizAttempt.quiz_id == qid,
                QuizAttempt.passed.is_(True),
            ).limit(1)
        )
        if not p_res.scalar_one_or_none():
            return False
    return True


async def recalculate_enrollment_and_maybe_queue_cert(
    db: AsyncSession,
    user_id: uuid.UUID,
    course: Course,
    enrollment: Enrollment,
) -> tuple[Decimal, bool, str | None]:
    req_lessons_res = await db.execute(
        select(Lesson.id)
        .join(Module, Module.id == Lesson.module_id)
        .where(Module.course_id == course.id, Lesson.is_required.is_(True))
    )
    req_ids = [r[0] for r in req_lessons_res.all()]
    total_req = len(req_ids)
    if total_req == 0:
        pct = Decimal("100.00")
    else:
        comp_res = await db.execute(
            select(func.count(LessonProgress.id)).where(
                LessonProgress.user_id == user_id,
                LessonProgress.lesson_id.in_(req_ids),
                LessonProgress.is_completed.is_(True),
            )
        )
        completed = int(comp_res.scalar_one() or 0)
        pct = (Decimal(completed) / Decimal(total_req) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    enrollment.progress_pct = pct
    cert_queued = False
    cert_code: str | None = None

    cert_id_to_enqueue: str | None = None
    if pct >= Decimal("100.00") and await _all_required_quizzes_passed(db, user_id, course.id):
        if enrollment.status != "completed":
            enrollment.status = "completed"
            enrollment.completed_at = utcnow()
            db.add(EnrollmentEvent(enrollment_id=enrollment.id, event_type="completed", actor_user_id=user_id, note="100% progress + required quizzes passed"))

        if course.certificate_enabled:
            existing_cert = await db.execute(
                select(Certificate).where(Certificate.user_id == user_id, Certificate.course_id == course.id)
            )
            cert = existing_cert.scalar_one_or_none()
            if not cert:
                u_res = await db.execute(select(User).where(User.id == user_id))
                user = u_res.scalar_one()
                cert_code = await next_document_number(db, "CRT")
                verify_url = f"{settings.PUBLIC_WEB_URL.rstrip('/')}/{user.preferred_locale}/verify/{cert_code}"
                cert = Certificate(
                    doc_no=cert_code,
                    status="queued",
                    user_id=user_id,
                    course_id=course.id,
                    certificate_code=cert_code,
                    qr_verify_url=verify_url,
                    student_name_snapshot=user.full_name,
                    course_title_en_snapshot=course.title_en,
                    course_title_kh_snapshot=course.title_kh,
                )
                db.add(cert)
                await db.flush()
                db.add(
                    ArqJob(
                        job_key=f"cert_pdf:{cert.id}",
                        job_type="certificate_pdf",
                        status="queued",
                        payload_json={"certificate_id": str(cert.id), "certificate_code": cert_code},
                    )
                )
                cert_queued = True
                cert_id_to_enqueue = str(cert.id)
            else:
                cert_code = cert.certificate_code

    if cert_id_to_enqueue:
        await enqueue_arq_job("generate_certificate_job", cert_id_to_enqueue)

    return pct, cert_queued, cert_code


async def mark_lesson_complete_and_recalculate(
    db: AsyncSession,
    user_id: uuid.UUID,
    lesson_id: uuid.UUID,
    watched_secs: int | None = None,
    force_complete: bool = False,
    local_date: date | None = None,
) -> dict:
    l_res = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = l_res.scalar_one_or_none()
    if not lesson:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")

    m_res = await db.execute(select(Module).where(Module.id == lesson.module_id))
    mod = m_res.scalar_one()
    c_res = await db.execute(select(Course).where(Course.id == mod.course_id))
    course = c_res.scalar_one()

    e_res = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course.id,
            Enrollment.status.in_(["active", "completed"]),
        )
    )
    enrollment = e_res.scalar_one_or_none()
    if not enrollment:
        raise forbidden("NOT_ENROLLED", "You must enroll in this course to record progress")

    p_res = await db.execute(
        select(LessonProgress).where(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson.id)
    )
    prog = p_res.scalar_one_or_none()
    if not prog:
        prog = LessonProgress(user_id=user_id, lesson_id=lesson.id, watched_secs=0, is_completed=False)
        db.add(prog)

    if watched_secs is not None:
        prog.watched_secs = max(prog.watched_secs, max(0, watched_secs))

    threshold = await _get_video_threshold(db)
    should_complete = force_complete
    if lesson.type == "video" and lesson.duration_secs > 0:
        pct_watched = Decimal(prog.watched_secs) / Decimal(lesson.duration_secs) * Decimal("100")
        if pct_watched >= threshold:
            should_complete = True
    elif lesson.type in ("article", "download") and force_complete:
        should_complete = True

    if should_complete and not prog.is_completed:
        prog.is_completed = True
        prog.completed_at = utcnow()

    streak = await _update_streak(db, user_id, local_date=local_date)
    progress_pct, cert_queued, cert_code = await recalculate_enrollment_and_maybe_queue_cert(db, user_id, course, enrollment)
    await db.flush()

    return {
        "lesson_id": str(lesson.id),
        "watched_secs": prog.watched_secs,
        "is_completed": prog.is_completed,
        "progress_pct": f"{progress_pct:.2f}",
        "enrollment_status": enrollment.status,
        "streak_days": streak,
        "certificate_queued": cert_queued,
        "certificate_code": cert_code,
    }

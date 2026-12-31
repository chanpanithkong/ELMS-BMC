import uuid
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, Header, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_user, require_permission
from app.core.exceptions import conflict, not_found
from app.core.security import today_local, utcnow
from app.models.catalog import Course, Lesson, Module
from app.models.comms_rpt import TelegramBotCommand, TelegramLink, TelegramWebhookEvent
from app.models.iam import User
from app.models.learning import (
    Certificate, Enrollment, EnrollmentEvent, LessonBookmark, LessonDiscussion,
    LessonNote, LessonProgress, StudyStreakLog,
)
from app.models.media_quiz import Quiz, QuizAttempt, QuizQuestion
from app.services.audit_service import write_audit_log
from app.services.certificate_service import (
    generate_and_store_certificate, read_certificate_pdf_bytes, revoke_certificate,
)
from app.services.progress_service import mark_lesson_complete_and_recalculate
from app.services.quiz_service import start_quiz_attempt, submit_quiz_attempt
from app.services.telegram_service import (
    dispatch_daily_streak_nudges, generate_link_token, handle_telegram_update, verify_webhook_secret,
)

router = APIRouter(tags=["Learning, Quizzes, Certificates & Telegram"])


class QuizIn(BaseModel):
    lesson_id: uuid.UUID
    passing_score_pct: Decimal = Decimal("80.00")
    time_limit_mins: int | None = 15
    max_attempts: int = 3
    shuffle_questions: bool = False
    is_required_for_cert: bool = True


class QuizPatchIn(BaseModel):
    passing_score_pct: Decimal | None = None
    time_limit_mins: int | None = None
    max_attempts: int | None = None
    shuffle_questions: bool | None = None
    is_required_for_cert: bool | None = None


class BookmarkIn(BaseModel):
    lesson_id: uuid.UUID


class QuizQuestionIn(BaseModel):
    quiz_id: uuid.UUID
    question_en: str
    question_kh: str
    options_json: list[dict]
    correct_option_index: int
    explanation_en: str | None = None
    explanation_kh: str | None = None
    sort_order: int = 0


class QuizSubmitIn(BaseModel):
    attempt_id: uuid.UUID
    answers: dict[str, int]


class ProgressIn(BaseModel):
    lesson_id: uuid.UUID
    watched_secs: int | None = None
    mark_completed: bool = False


class NoteIn(BaseModel):
    lesson_id: uuid.UUID
    video_timestamp_secs: int | None = None
    body: str


class DiscussionIn(BaseModel):
    lesson_id: uuid.UUID
    parent_id: uuid.UUID | None = None
    body: str


class ManualEnrollIn(BaseModel):
    user_id: uuid.UUID
    course_id: uuid.UUID
    note: str = "Admin manual grant"


class ReasonIn(BaseModel):
    reason: str


# ---------------- Quizzes ----------------
@router.get("/quizzes")
async def list_quizzes(principal: Principal = Depends(require_permission("QIZ", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Quiz))).scalars().all()
    lessons = {l.id: l for l in (await db.execute(select(Lesson))).scalars().all()}
    out = []
    for q in rows:
        l = lessons.get(q.lesson_id)
        qs_cnt = len((await db.execute(select(QuizQuestion.id).where(QuizQuestion.quiz_id == q.id))).all())
        out.append({
            "id": str(q.id), "lesson_id": str(q.lesson_id),
            "lesson_title_en": l.title_en if l else "—", "lesson_title_kh": l.title_kh if l else "—",
            "passing_score_pct": f"{q.passing_score_pct:.2f}", "time_limit_mins": q.time_limit_mins,
            "max_attempts": q.max_attempts, "is_required_for_cert": q.is_required_for_cert,
            "question_count": qs_cnt,
        })
    return out


@router.get("/quizzes/attempts")
async def list_quiz_attempts(principal: Principal = Depends(require_permission("QIZ", "V")), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(QuizAttempt, User.full_name, Lesson.title_en)
            .join(User, User.id == QuizAttempt.user_id)
            .join(Quiz, Quiz.id == QuizAttempt.quiz_id)
            .join(Lesson, Lesson.id == Quiz.lesson_id)
            .order_by(QuizAttempt.attempted_at.desc())
            .limit(200)
        )
    ).all()
    return [
        {
            "id": str(a.id), "quiz_id": str(a.quiz_id), "student_name": uname,
            "lesson_title": ltitle, "attempt_no": a.attempt_no,
            "correct_count": a.correct_count, "total_questions": a.total_questions,
            "score_pct": f"{a.score_pct:.2f}", "passed": a.passed,
            "attempted_at": a.attempted_at.isoformat() if a.attempted_at else None,
        }
        for a, uname, ltitle in rows
    ]


@router.get("/quizzes/{quiz_id}")
async def get_quiz_admin(quiz_id: uuid.UUID, principal: Principal = Depends(require_permission("QIZ", "V")), db: AsyncSession = Depends(get_db)):
    q = (await db.execute(select(Quiz).where(Quiz.id == quiz_id))).scalar_one_or_none()
    if not q:
        raise not_found("QUIZ_NOT_FOUND", "Quiz not found")
    qs = (await db.execute(select(QuizQuestion).where(QuizQuestion.quiz_id == q.id).order_by(QuizQuestion.sort_order.asc()))).scalars().all()
    is_editor = principal.portal_role in ("admin", "instructor") or principal.is_super_admin
    return {
        "id": str(q.id), "lesson_id": str(q.lesson_id), "passing_score_pct": f"{q.passing_score_pct:.2f}",
        "time_limit_mins": q.time_limit_mins, "max_attempts": q.max_attempts,
        "shuffle_questions": q.shuffle_questions, "is_required_for_cert": q.is_required_for_cert,
        "questions": [
            {
                "id": str(qq.id), "question_en": qq.question_en, "question_kh": qq.question_kh,
                "options_json": qq.options_json, "sort_order": qq.sort_order,
                **({"correct_option_index": qq.correct_option_index, "explanation_en": qq.explanation_en, "explanation_kh": qq.explanation_kh} if is_editor else {}),
            }
            for qq in qs
        ],
    }


@router.patch("/quizzes/{quiz_id}")
async def update_quiz_settings(quiz_id: uuid.UUID, body: QuizPatchIn, principal: Principal = Depends(require_permission("QIZ", "U")), db: AsyncSession = Depends(get_db)):
    q = (await db.execute(select(Quiz).where(Quiz.id == quiz_id))).scalar_one_or_none()
    if not q:
        raise not_found("QUIZ_NOT_FOUND", "Quiz not found")
    if body.passing_score_pct is not None:
        q.passing_score_pct = max(Decimal("0.00"), min(Decimal("100.00"), body.passing_score_pct))
    if body.time_limit_mins is not None:
        q.time_limit_mins = body.time_limit_mins
    if body.max_attempts is not None:
        q.max_attempts = max(1, body.max_attempts)
    if body.shuffle_questions is not None:
        q.shuffle_questions = body.shuffle_questions
    if body.is_required_for_cert is not None:
        q.is_required_for_cert = body.is_required_for_cert
    await db.commit()
    return {
        "id": str(q.id), "passing_score_pct": f"{q.passing_score_pct:.2f}",
        "time_limit_mins": q.time_limit_mins, "max_attempts": q.max_attempts,
        "shuffle_questions": q.shuffle_questions, "is_required_for_cert": q.is_required_for_cert,
    }


@router.post("/quizzes/questions", status_code=201)
async def add_quiz_question(body: QuizQuestionIn, principal: Principal = Depends(require_permission("QIZ", "C")), db: AsyncSession = Depends(get_db)):
    if not (2 <= len(body.options_json) <= 6) or not (0 <= body.correct_option_index < len(body.options_json)):
        raise conflict("INVALID_QUESTION", "Question must have 2-6 options and valid correct_option_index")
    qq = QuizQuestion(
        quiz_id=body.quiz_id, question_en=body.question_en.strip(), question_kh=body.question_kh.strip(),
        options_json=body.options_json, correct_option_index=body.correct_option_index,
        explanation_en=body.explanation_en, explanation_kh=body.explanation_kh, sort_order=body.sort_order,
        created_by=principal.user_id,
    )
    db.add(qq)
    await db.commit()
    await db.refresh(qq)
    return {"id": str(qq.id)}


@router.delete("/quizzes/questions/{question_id}", status_code=204)
async def delete_quiz_question(question_id: uuid.UUID, principal: Principal = Depends(require_permission("QIZ", "D")), db: AsyncSession = Depends(get_db)):
    qq = (await db.execute(select(QuizQuestion).where(QuizQuestion.id == question_id))).scalar_one_or_none()
    if qq:
        await db.delete(qq)
        await db.commit()


@router.post("/quizzes/{quiz_id}/start")
async def start_quiz(quiz_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await start_quiz_attempt(db, principal.user_id, quiz_id, is_staff=(principal.portal_role in ("admin", "instructor")))


@router.post("/quizzes/{quiz_id}/submit")
async def submit_quiz(quiz_id: uuid.UUID, body: QuizSubmitIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await submit_quiz_attempt(db, principal.user_id, quiz_id, body.attempt_id, body.answers)


# ---------------- Enrollments & Students ----------------
@router.get("/enrollments")
async def list_enrollments(principal: Principal = Depends(require_permission("ENR", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Enrollment).order_by(Enrollment.enrolled_at.desc()).limit(300))).scalars().all()
    users = {u.id: u for u in (await db.execute(select(User))).scalars().all()}
    courses = {c.id: c for c in (await db.execute(select(Course))).scalars().all()}
    return [
        {
            "id": str(e.id), "user_id": str(e.user_id), "student_name": users[e.user_id].full_name if e.user_id in users else "—",
            "student_email": users[e.user_id].email if e.user_id in users else "—",
            "streak_days": users[e.user_id].streak_days if e.user_id in users else 0,
            "course_id": str(e.course_id), "course_title": courses[e.course_id].title_en if e.course_id in courses else "—",
            "source": e.source, "status": e.status, "progress_pct": f"{e.progress_pct:.2f}",
            "enrolled_at": e.enrolled_at.isoformat(), "completed_at": e.completed_at.isoformat() if e.completed_at else None,
        }
        for e in rows
    ]


@router.post("/enrollments/enroll", status_code=201)
async def manual_enroll(body: ManualEnrollIn, principal: Principal = Depends(require_permission("ENR", "C")), db: AsyncSession = Depends(get_db)):
    dup = (await db.execute(select(Enrollment).where(Enrollment.user_id == body.user_id, Enrollment.course_id == body.course_id))).scalar_one_or_none()
    if dup and dup.status in ("active", "completed"):
        raise conflict("ALREADY_ENROLLED", "Student is already enrolled in this course")
    if dup:
        dup.status = "active"
        dup.source = "admin_grant"
        enr = dup
    else:
        enr = Enrollment(user_id=body.user_id, course_id=body.course_id, source="admin_grant", status="active", enrolled_at=utcnow(), progress_pct=Decimal("0.00"))
        db.add(enr)
        await db.flush()
    db.add(EnrollmentEvent(enrollment_id=enr.id, event_type="manual_grant", actor_user_id=principal.user_id, note=body.note))
    await write_audit_log(db, "enrollment.manual_grant", user_id=principal.user_id, entity_type="enrollments", entity_id=enr.id, after_json={"note": body.note})
    await db.commit()
    return {"id": str(enr.id), "status": enr.status}


@router.post("/enrollments/{enrollment_id}/revoke")
async def revoke_enrollment(enrollment_id: uuid.UUID, body: ReasonIn, principal: Principal = Depends(require_permission("ENR", "R")), db: AsyncSession = Depends(get_db)):
    enr = (await db.execute(select(Enrollment).where(Enrollment.id == enrollment_id))).scalar_one_or_none()
    if not enr:
        raise not_found("NOT_FOUND", "Enrollment not found")
    enr.status = "revoked"
    db.add(EnrollmentEvent(enrollment_id=enr.id, event_type="revoked", actor_user_id=principal.user_id, note=body.reason))
    await write_audit_log(db, "enrollment.revoked", user_id=principal.user_id, entity_type="enrollments", entity_id=enr.id, after_json={"reason": body.reason})
    await db.commit()
    return {"id": str(enr.id), "status": "revoked"}


# ---------------- My Learning & Progress ----------------
@router.get("/learning")
async def my_learning(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    enrs = (await db.execute(select(Enrollment).where(Enrollment.user_id == user.id, Enrollment.status.in_(["active", "completed"])).order_by(Enrollment.enrolled_at.desc()))).scalars().all()
    items = []
    for e in enrs:
        c = (await db.execute(select(Course).where(Course.id == e.course_id))).scalar_one_or_none()
        if not c:
            continue
        cert = (await db.execute(select(Certificate).where(Certificate.user_id == user.id, Certificate.course_id == c.id))).scalar_one_or_none()
        items.append({
            "enrollment_id": str(e.id),
            "course_id": str(c.id),
            "slug": c.slug,
            "title_en": c.title_en,
            "title_kh": c.title_kh,
            "thumbnail_url": c.thumbnail_url,
            "status": e.status,
            "progress_pct": f"{e.progress_pct:.2f}",
            "completed_at": e.completed_at.isoformat() if e.completed_at else None,
            "certificate_id": str(cert.id) if cert else None,
            "certificate_code": cert.certificate_code if cert else None,
            "certificate_status": cert.status if cert else None,
        })
    return {"streak_days": user.streak_days, "last_study_date": str(user.last_study_date) if user.last_study_date else None, "courses": items}


@router.get("/learning/course/{slug}")
async def learning_player_data(slug: str, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    course = (await db.execute(select(Course).where(Course.slug == slug))).scalar_one_or_none()
    if not course:
        raise not_found("COURSE_NOT_FOUND", "Course not found")
    enr = (await db.execute(select(Enrollment).where(Enrollment.user_id == principal.user_id, Enrollment.course_id == course.id, Enrollment.status.in_(["active", "completed"])))).scalar_one_or_none()
    if not enr and principal.portal_role not in ("admin", "instructor"):
        raise not_found("NOT_ENROLLED", "You are not enrolled in this course")

    mods = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.sort_order.asc()))).scalars().all()
    prog_rows = {p.lesson_id: p for p in (await db.execute(select(LessonProgress).where(LessonProgress.user_id == principal.user_id))).scalars().all()}

    modules_out = []
    for m in mods:
        ls = (await db.execute(select(Lesson).where(Lesson.module_id == m.id).order_by(Lesson.sort_order.asc()))).scalars().all()
        lessons_out = []
        for l in ls:
            p = prog_rows.get(l.id)
            qz = (await db.execute(select(Quiz).where(Quiz.lesson_id == l.id))).scalar_one_or_none()
            lessons_out.append({
                "id": str(l.id), "title_en": l.title_en, "title_kh": l.title_kh, "type": l.type,
                "duration_secs": l.duration_secs, "content_en": l.content_en, "content_kh": l.content_kh,
                "attachment_url": l.attachment_url, "is_free_preview": l.is_free_preview,
                "watched_secs": p.watched_secs if p else 0,
                "is_completed": p.is_completed if p else False,
                "quiz_id": str(qz.id) if qz else None,
            })
        modules_out.append({"id": str(m.id), "title_en": m.title_en, "title_kh": m.title_kh, "lessons": lessons_out})

    cert = (await db.execute(select(Certificate).where(Certificate.user_id == principal.user_id, Certificate.course_id == course.id))).scalar_one_or_none()
    return {
        "course_id": str(course.id), "slug": course.slug, "title_en": course.title_en, "title_kh": course.title_kh,
        "progress_pct": f"{enr.progress_pct:.2f}" if enr else "0.00",
        "enrollment_status": enr.status if enr else "preview",
        "certificate_id": str(cert.id) if cert else None,
        "certificate_code": cert.certificate_code if cert else None,
        "certificate_status": cert.status if cert else None,
        "modules": modules_out,
    }


@router.post("/learning/progress")
async def update_progress(body: ProgressIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    res = await mark_lesson_complete_and_recalculate(db, user_id=principal.user_id, lesson_id=body.lesson_id, watched_secs=body.watched_secs, force_complete=body.mark_completed)
    await db.commit()
    return res


@router.get("/learning/streak")
async def my_streak(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    logs = (await db.execute(select(StudyStreakLog).where(StudyStreakLog.user_id == user.id).order_by(StudyStreakLog.study_date.desc()).limit(30))).scalars().all()
    return {
        "streak_days": user.streak_days,
        "last_study_date": str(user.last_study_date) if user.last_study_date else None,
        "logs": [{"date": str(l.study_date), "lessons_touched": l.lessons_touched, "streak_value": l.streak_value} for l in logs],
    }


@router.get("/learning/notes")
async def list_notes(lesson_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(LessonNote).where(LessonNote.user_id == principal.user_id, LessonNote.lesson_id == lesson_id).order_by(LessonNote.created_at.desc()))).scalars().all()
    return [{"id": str(n.id), "video_timestamp_secs": n.video_timestamp_secs, "body": n.body, "created_at": n.created_at.isoformat()} for n in rows]


@router.post("/learning/notes", status_code=201)
async def create_note(body: NoteIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    n = LessonNote(user_id=principal.user_id, lesson_id=body.lesson_id, video_timestamp_secs=body.video_timestamp_secs, body=body.body)
    db.add(n)
    await db.commit()
    await db.refresh(n)
    return {"id": str(n.id), "body": n.body}


@router.get("/learning/discussions")
async def list_discussions(lesson_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(LessonDiscussion, User.full_name, User.role).join(User, User.id == LessonDiscussion.user_id).where(LessonDiscussion.lesson_id == lesson_id).order_by(LessonDiscussion.created_at.asc()))).all()
    return [{"id": str(d.id), "user_name": uname, "user_role": urole, "body": d.body, "is_instructor_answer": d.is_instructor_answer, "created_at": d.created_at.isoformat()} for d, uname, urole in rows]


@router.post("/learning/discussions", status_code=201)
async def create_discussion(body: DiscussionIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    d = LessonDiscussion(
        lesson_id=body.lesson_id, user_id=principal.user_id, parent_id=body.parent_id,
        body=body.body, is_instructor_answer=(principal.portal_role in ("instructor", "admin")),
    )
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return {"id": str(d.id)}


@router.get("/learning/bookmarks")
async def list_bookmarks(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(LessonBookmark, Lesson.title_en, Lesson.title_kh, Lesson.type, Course.slug, Course.title_en, Course.title_kh)
            .join(Lesson, Lesson.id == LessonBookmark.lesson_id)
            .join(Module, Module.id == Lesson.module_id)
            .join(Course, Course.id == Module.course_id)
            .where(LessonBookmark.user_id == principal.user_id)
            .order_by(LessonBookmark.created_at.desc())
        )
    ).all()
    return [
        {
            "id": str(b.id), "lesson_id": str(b.lesson_id),
            "lesson_title_en": l_en, "lesson_title_kh": l_kh, "lesson_type": l_type,
            "course_slug": c_slug, "course_title_en": c_en, "course_title_kh": c_kh,
            "created_at": b.created_at.isoformat(),
        }
        for b, l_en, l_kh, l_type, c_slug, c_en, c_kh in rows
    ]


@router.post("/learning/bookmarks")
async def toggle_bookmark(body: BookmarkIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    existing = (
        await db.execute(
            select(LessonBookmark).where(LessonBookmark.user_id == principal.user_id, LessonBookmark.lesson_id == body.lesson_id)
        )
    ).scalar_one_or_none()
    if existing:
        await db.delete(existing)
        await db.commit()
        return {"bookmarked": False, "lesson_id": str(body.lesson_id)}
    db.add(LessonBookmark(user_id=principal.user_id, lesson_id=body.lesson_id))
    await db.commit()
    return {"bookmarked": True, "lesson_id": str(body.lesson_id)}


@router.delete("/learning/bookmarks/{lesson_id}", status_code=204)
async def remove_bookmark(lesson_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    existing = (
        await db.execute(
            select(LessonBookmark).where(LessonBookmark.user_id == principal.user_id, LessonBookmark.lesson_id == lesson_id)
        )
    ).scalar_one_or_none()
    if existing:
        await db.delete(existing)
        await db.commit()


# ---------------- Certificates ----------------
@router.get("/certificates")
async def list_certificates(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(Certificate).order_by(Certificate.created_at.desc()).limit(200)
    if principal.portal_role == "student" and not principal.is_super_admin:
        stmt = stmt.where(Certificate.user_id == principal.user_id)
    rows = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": str(c.id), "certificate_code": c.certificate_code, "status": c.status,
            "student_name": c.student_name_snapshot, "course_title_en": c.course_title_en_snapshot,
            "course_title_kh": c.course_title_kh_snapshot, "qr_verify_url": c.qr_verify_url,
            "issued_at": c.issued_at.isoformat() if c.issued_at else None,
        }
        for c in rows
    ]


@router.post("/certificates/{certificate_id}/issue")
async def issue_certificate_now(certificate_id: uuid.UUID, principal: Principal = Depends(require_permission("CRT", "P")), db: AsyncSession = Depends(get_db)):
    cert = await generate_and_store_certificate(db, certificate_id)
    return {"id": str(cert.id), "certificate_code": cert.certificate_code, "status": cert.status}


@router.get("/certificates/{certificate_id}/pdf")
async def download_certificate_pdf(certificate_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cert = (await db.execute(select(Certificate).where(Certificate.id == certificate_id))).scalar_one_or_none()
    if not cert:
        raise not_found("CERTIFICATE_NOT_FOUND", "Certificate not found")
    if cert.user_id != principal.user_id and principal.portal_role not in ("admin", "instructor"):
        raise not_found("CERTIFICATE_NOT_FOUND", "Certificate not found")
    pdf_bytes = read_certificate_pdf_bytes(cert)
    return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{cert.certificate_code}.pdf"'})


@router.post("/certificates/{certificate_id}/revoke")
async def revoke_cert_endpoint(certificate_id: uuid.UUID, body: ReasonIn, principal: Principal = Depends(require_permission("CRT", "R")), db: AsyncSession = Depends(get_db)):
    cert = await revoke_certificate(db, certificate_id, principal.user_id, body.reason)
    return {"id": str(cert.id), "certificate_code": cert.certificate_code, "status": cert.status}


# ---------------- Telegram Bot ----------------
@router.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(None),
    db: AsyncSession = Depends(get_db),
):
    verify_webhook_secret(x_telegram_bot_api_secret_token)
    payload = await request.json()
    return await handle_telegram_update(db, payload)


@router.post("/telegram/links")
async def create_telegram_link(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    tok = await generate_link_token(db, user)
    return {"link_token": tok, "deep_link": f"https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start={tok}"}


@router.get("/telegram/commands")
async def list_bot_commands(principal: Principal = Depends(require_permission("TGB", "V")), db: AsyncSession = Depends(get_db)):
    cmds = (await db.execute(select(TelegramBotCommand))).scalars().all()
    evts = (await db.execute(select(TelegramWebhookEvent).order_by(TelegramWebhookEvent.created_at.desc()).limit(20))).scalars().all()
    links = (await db.execute(select(TelegramLink).where(TelegramLink.is_active.is_(True)))).scalars().all()
    return {
        "commands": [{"command": c.command, "description_en": c.description_en, "description_kh": c.description_kh, "is_enabled": c.is_enabled} for c in cmds],
        "linked_count": len(links),
        "recent_events": [{"update_id": e.update_id, "type": e.update_type, "status": e.processed_status, "created_at": e.created_at.isoformat()} for e in evts],
    }


@router.post("/telegram/reminders/send-nudges")
async def trigger_streak_nudges(principal: Principal = Depends(require_permission("TGB", "P")), db: AsyncSession = Depends(get_db)):
    return await dispatch_daily_streak_nudges(db)

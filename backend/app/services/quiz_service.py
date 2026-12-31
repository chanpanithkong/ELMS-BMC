import uuid
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import conflict, forbidden, not_found
from app.core.security import utcnow
from app.models.catalog import Course, Lesson, Module
from app.models.comms_rpt import Notification, NotificationDelivery
from app.models.iam import User
from app.models.learning import Enrollment
from app.models.media_quiz import Quiz, QuizAttempt, QuizAttemptAnswer, QuizQuestion
from app.services.progress_service import mark_lesson_complete_and_recalculate


async def _ensure_enrolled(db: AsyncSession, user_id: uuid.UUID, quiz: Quiz, is_staff: bool = False) -> Lesson:
    l_res = await db.execute(select(Lesson).where(Lesson.id == quiz.lesson_id))
    lesson = l_res.scalar_one()
    if is_staff:
        return lesson
    m_res = await db.execute(select(Module).where(Module.id == lesson.module_id))
    mod = m_res.scalar_one()
    e_res = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == user_id,
            Enrollment.course_id == mod.course_id,
            Enrollment.status.in_(["active", "completed"]),
        )
    )
    if not e_res.scalar_one_or_none():
        raise forbidden("NOT_ENROLLED", "You must enroll in the course to take this quiz")
    return lesson


async def start_quiz_attempt(db: AsyncSession, user_id: uuid.UUID, quiz_id: uuid.UUID, is_staff: bool = False) -> dict:
    q_res = await db.execute(select(Quiz).where(Quiz.id == quiz_id))
    quiz = q_res.scalar_one_or_none()
    if not quiz:
        raise not_found("QUIZ_NOT_FOUND", "Quiz not found")

    await _ensure_enrolled(db, user_id, quiz, is_staff=is_staff)

    cnt_res = await db.execute(
        select(func.count(QuizAttempt.id)).where(QuizAttempt.user_id == user_id, QuizAttempt.quiz_id == quiz.id)
    )
    attempts_used = int(cnt_res.scalar_one() or 0)
    if quiz.max_attempts > 0 and attempts_used >= quiz.max_attempts:
        raise conflict("MAX_ATTEMPTS_EXCEEDED", f"Maximum of {quiz.max_attempts} quiz attempts exceeded")

    qs_res = await db.execute(
        select(QuizQuestion).where(QuizQuestion.quiz_id == quiz.id).order_by(QuizQuestion.sort_order.asc())
    )
    questions = list(qs_res.scalars().all())
    if quiz.shuffle_questions:
        import random
        random.shuffle(questions)

    attempt = QuizAttempt(
        user_id=user_id,
        quiz_id=quiz.id,
        attempt_no=attempts_used + 1,
        answers_json={},
        correct_count=0,
        total_questions=len(questions),
        score_pct=Decimal("0.00"),
        passed=False,
        started_at=utcnow(),
    )
    db.add(attempt)
    await db.commit()
    await db.refresh(attempt)

    # Strictly strip correct_option_index and explanations
    safe_questions = [
        {
            "id": str(q.id),
            "question_en": q.question_en,
            "question_kh": q.question_kh,
            "options": q.options_json,
            "sort_order": q.sort_order,
        }
        for q in questions
    ]
    return {
        "attempt_id": str(attempt.id),
        "attempt_no": attempt.attempt_no,
        "max_attempts": quiz.max_attempts,
        "passing_score_pct": f"{quiz.passing_score_pct:.2f}",
        "time_limit_mins": quiz.time_limit_mins,
        "started_at": attempt.started_at.isoformat(),
        "questions": safe_questions,
    }


async def submit_quiz_attempt(
    db: AsyncSession,
    user_id: uuid.UUID,
    quiz_id: uuid.UUID,
    attempt_id: uuid.UUID,
    answers: dict[str, int],
) -> dict:
    q_res = await db.execute(select(Quiz).where(Quiz.id == quiz_id))
    quiz = q_res.scalar_one_or_none()
    if not quiz:
        raise not_found("QUIZ_NOT_FOUND", "Quiz not found")

    a_res = await db.execute(
        select(QuizAttempt).where(
            QuizAttempt.id == attempt_id,
            QuizAttempt.user_id == user_id,
            QuizAttempt.quiz_id == quiz.id,
        )
    )
    attempt = a_res.scalar_one_or_none()
    if not attempt:
        raise not_found("ATTEMPT_NOT_FOUND", "Quiz attempt not found")
    if attempt.attempted_at is not None:
        raise conflict("ALREADY_SUBMITTED", "Quiz attempt has already been submitted")

    now = utcnow()
    started = attempt.started_at if attempt.started_at.tzinfo else attempt.started_at.replace(tzinfo=now.tzinfo)
    if quiz.time_limit_mins:
        deadline = started + timedelta(minutes=quiz.time_limit_mins, seconds=30)
        if now > deadline:
            raise conflict("QUIZ_TIME_EXPIRED", "Quiz time limit exceeded (including 30 s grace period)")

    qs_res = await db.execute(
        select(QuizQuestion).where(QuizQuestion.quiz_id == quiz.id).order_by(QuizQuestion.sort_order.asc())
    )
    questions = qs_res.scalars().all()
    correct_count = 0
    feedback = []

    for q in questions:
        raw_sel = answers.get(str(q.id))
        sel_idx = int(raw_sel) if raw_sel is not None else None
        is_corr = sel_idx is not None and sel_idx == q.correct_option_index
        if is_corr:
            correct_count += 1
        db.add(
            QuizAttemptAnswer(
                attempt_id=attempt.id,
                question_id=q.id,
                selected_index=sel_idx,
                is_correct=is_corr,
            )
        )
        feedback.append(
            {
                "question_id": str(q.id),
                "selected_index": sel_idx,
                "correct_option_index": q.correct_option_index,
                "is_correct": is_corr,
                "explanation_en": q.explanation_en,
                "explanation_kh": q.explanation_kh,
            }
        )

    total = len(questions)
    score_pct = (
        (Decimal(correct_count) / Decimal(total) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if total > 0
        else Decimal("0.00")
    )
    passed = score_pct >= Decimal(quiz.passing_score_pct)

    attempt.answers_json = answers
    attempt.correct_count = correct_count
    attempt.total_questions = total
    attempt.score_pct = score_pct
    attempt.passed = passed
    attempt.attempted_at = now

    progress_result = None
    if passed:
        progress_result = await mark_lesson_complete_and_recalculate(db, user_id=user_id, lesson_id=quiz.lesson_id, force_complete=True)

    # Notify student
    status_word_en = "PASSED" if passed else "NOT PASSED"
    status_word_kh = "ជាប់" if passed else "មិនទាន់ជាប់"
    db.add(
        Notification(
            user_id=user_id,
            type="quiz_result",
            title_en=f"Quiz {status_word_en}: {score_pct:.2f}%",
            title_kh=f"លទ្ធផលតេស្ត {status_word_kh}: {score_pct:.2f}%",
            body_en=f"You answered {correct_count}/{total} questions correctly.",
            body_kh=f"អ្នកបានឆ្លើយត្រូវ {correct_count}/{total} សំណួរ។",
        )
    )
    u_res = await db.execute(select(User).where(User.id == user_id))
    user = u_res.scalar_one_or_none()
    if user and user.telegram_user_id:
        db.add(
            NotificationDelivery(
                template_code="quiz_score_alert",
                user_id=user.id,
                channel="telegram",
                recipient_addr=str(user.telegram_user_id),
                status="queued",
            )
        )

    await db.commit()
    return {
        "attempt_id": str(attempt.id),
        "attempt_no": attempt.attempt_no,
        "correct_count": correct_count,
        "total_questions": total,
        "score_pct": f"{score_pct:.2f}",
        "passing_score_pct": f"{quiz.passing_score_pct:.2f}",
        "passed": passed,
        "lesson_completed": bool(passed),
        "course_progress_pct": progress_result["progress_pct"] if progress_result else None,
        "certificate_queued": progress_result["certificate_queued"] if progress_result else False,
        "certificate_code": progress_result["certificate_code"] if progress_result else None,
        "feedback": feedback,
    }

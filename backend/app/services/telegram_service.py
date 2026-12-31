import hmac
import secrets
import uuid
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import unauthorized
from app.core.security import sha256_hex, today_local, utcnow
from app.models.catalog import Course
from app.models.comms_rpt import (
    NotificationDelivery, StudyReminderSchedule, TelegramLink, TelegramWebhookEvent
)
from app.models.iam import User
from app.models.learning import Enrollment, StudentProfile, StudyStreakLog


def verify_webhook_secret(header_value: str | None) -> None:
    if not header_value or not hmac.compare_digest(header_value.strip(), settings.TELEGRAM_WEBHOOK_SECRET):
        raise unauthorized("INVALID_WEBHOOK_SECRET", "Invalid Telegram webhook secret token")


async def send_telegram_message(chat_id: int, text: str) -> dict:
    if not settings.TELEGRAM_BOT_TOKEN:
        return {"ok": True, "dry_run": True, "message_id": f"dry-{uuid.uuid4().hex[:8]}"}
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"})
        return resp.json()


async def build_mycourses_reply(db: AsyncSession, user: User) -> str:
    rows = await db.execute(
        select(Course.title_en, Course.title_kh, Course.slug, Enrollment.progress_pct, Enrollment.status)
        .join(Enrollment, Enrollment.course_id == Course.id)
        .where(Enrollment.user_id == user.id, Enrollment.status.in_(["active", "completed"]))
    )
    items = rows.all()
    if not items:
        return (
            "អ្នកមិនទាន់មានវគ្គសិក្សាណាមួយទេ។"
            if user.preferred_locale == "km"
            else "You are not enrolled in any courses yet. Visit the academy catalog to get started!"
        )
    lines = ["📚 <b>My Courses / វគ្គសិក្សារបស់ខ្ញុំ</b>"]
    for t_en, t_kh, slug, pct, status in items:
        label = t_kh if user.preferred_locale == "km" else t_en
        lines.append(f"• {label} — <b>{float(pct):.0f}%</b> ({status})")
    lines.append(f"\n🔥 Streak: <b>{user.streak_days} days</b>")
    lines.append(f"Open Mini App: {settings.TELEGRAM_MINI_APP_URL}")
    return "\n".join(lines)


async def handle_telegram_update(db: AsyncSession, payload: dict) -> dict:
    update_id = payload.get("update_id")
    if update_id is None:
        return {"status": "ignored", "reason": "missing_update_id"}

    dup = await db.execute(select(TelegramWebhookEvent).where(TelegramWebhookEvent.update_id == int(update_id)))
    if dup.scalar_one_or_none():
        return {"status": "ok", "idempotent_replay": True}

    msg = payload.get("message") or {}
    text = (msg.get("text") or "").strip()
    from_user = msg.get("from") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    tg_user_id = from_user.get("id")

    evt = TelegramWebhookEvent(
        update_id=int(update_id),
        update_type="command" if text.startswith("/") else "message",
        payload_json=payload,
        processed_status="processed",
    )
    db.add(evt)
    reply_text = None

    if text.startswith("/start ") and tg_user_id and chat_id:
        token = text.split(" ", 1)[1].strip()
        tok_hash = sha256_hex(token)
        l_res = await db.execute(select(TelegramLink).where(TelegramLink.link_token_hash == tok_hash))
        pending_link = l_res.scalar_one_or_none()
        if pending_link:
            pending_link.telegram_user_id = int(tg_user_id)
            pending_link.chat_id = int(chat_id)
            pending_link.username = from_user.get("username")
            pending_link.link_token_hash = None
            pending_link.is_active = True
            u_res = await db.execute(select(User).where(User.id == pending_link.user_id))
            u = u_res.scalar_one_or_none()
            if u:
                u.telegram_user_id = int(tg_user_id)
            reply_text = "✅ Your Telegram account is now linked to ICT BMC Digital Academy! Send /mycourses anytime."
    elif text.startswith("/mycourses") and tg_user_id:
        u_res = await db.execute(select(User).where(User.telegram_user_id == int(tg_user_id)))
        u = u_res.scalar_one_or_none()
        if u:
            reply_text = await build_mycourses_reply(db, u)
        else:
            reply_text = "Please link your Telegram account from your ELMS Profile page first."
    elif text.startswith("/streak") and tg_user_id:
        u_res = await db.execute(select(User).where(User.telegram_user_id == int(tg_user_id)))
        u = u_res.scalar_one_or_none()
        reply_text = f"🔥 Current study streak: <b>{u.streak_days if u else 0} days</b>!"
    elif text.startswith("/help") or text == "/start":
        reply_text = (
            "Welcome to <b>ICT BMC Digital Academy Bot</b>!\n"
            "/mycourses — View your active courses & progress\n"
            "/streak — Check your daily study streak\n"
            "/help — Show available commands"
        )

    await db.commit()
    if reply_text and chat_id:
        await send_telegram_message(int(chat_id), reply_text)

    return {"status": "ok", "reply_preview": reply_text}


async def generate_link_token(db: AsyncSession, user: User) -> str:
    raw = secrets.token_urlsafe(18)
    tok_hash = sha256_hex(raw)
    res = await db.execute(select(TelegramLink).where(TelegramLink.user_id == user.id))
    link = res.scalar_one_or_none()
    if link:
        link.link_token_hash = tok_hash
    else:
        db.add(
            TelegramLink(
                user_id=user.id,
                telegram_user_id=-int(uuid.uuid4().int % 1_000_000_000),
                chat_id=-int(uuid.uuid4().int % 1_000_000_000),
                link_token_hash=tok_hash,
                is_active=False,
            )
        )
    await db.commit()
    return raw


async def dispatch_daily_streak_nudges(db: AsyncSession) -> dict:
    today = today_local()
    # Users who already studied today
    studied_res = await db.execute(select(StudyStreakLog.user_id).where(StudyStreakLog.study_date == today))
    studied_ids = {r[0] for r in studied_res.all()}

    # Already reminded today
    reminded_res = await db.execute(
        select(StudyReminderSchedule.user_id).where(StudyReminderSchedule.scheduled_date == today)
    )
    reminded_ids = {r[0] for r in reminded_res.all()}

    # Active students with unfinished enrollments and linked Telegram
    rows = await db.execute(
        select(User, TelegramLink)
        .join(TelegramLink, TelegramLink.user_id == User.id)
        .where(User.is_active.is_(True), TelegramLink.is_active.is_(True), User.telegram_user_id.isnot(None))
    )
    sent = 0
    skipped = 0
    for user, link in rows.all():
        if user.id in studied_ids or user.id in reminded_ids:
            skipped += 1
            continue
        prof_res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        prof = prof_res.scalar_one_or_none()
        if prof and not prof.reminders_opt_in:
            skipped += 1
            continue
        enr_res = await db.execute(
            select(Enrollment).where(
                Enrollment.user_id == user.id,
                Enrollment.status == "active",
                Enrollment.progress_pct < 100,
            )
        )
        unfinished = enr_res.scalars().all()
        if not unfinished:
            skipped += 1
            continue

        msg = (
            f"🔥 កុំឲ្យបាត់បង់ Streak {user.streak_days} ថ្ងៃរបស់អ្នក! បញ្ចប់មេរៀនបន្ទាប់ថ្ងៃនេះ។"
            if user.preferred_locale == "km"
            else f"🔥 Keep your {user.streak_days}-day study streak alive! Finish your next lesson today."
        )
        result = await send_telegram_message(link.chat_id, msg)
        db.add(
            StudyReminderSchedule(
                user_id=user.id,
                scheduled_date=today,
                unfinished_courses=len(unfinished),
                sent_at=utcnow(),
            )
        )
        db.add(
            NotificationDelivery(
                template_code="daily_streak_nudge",
                user_id=user.id,
                channel="telegram",
                recipient_addr=str(link.chat_id),
                status="sent" if result.get("ok") else "failed",
                provider_msg_id=str(result.get("message_id") or ""),
            )
        )
        sent += 1

    await db.commit()
    return {"date": today.isoformat(), "sent": sent, "skipped": skipped}

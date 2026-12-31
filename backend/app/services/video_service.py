import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.hls_adapter import get_hls_adapter
from app.core.config import settings
from app.core.deps import Principal
from app.core.exceptions import forbidden, not_found
from app.core.security import sha256_hex, utcnow
from app.models.adm import AcademySetting, IntegrationConfig
from app.models.catalog import Course, Lesson, Module
from app.models.learning import Enrollment, LessonProgress
from app.models.media_quiz import MediaAsset, VideoPlaybackToken, VideoTranscodeJob, VideoWatchEvent
from app.services.arq_enqueue import enqueue_arq_job


async def _active_video_provider(db: AsyncSession) -> str:
    res = await db.execute(
        select(IntegrationConfig.adapter_name).where(
            IntegrationConfig.provider_type == "video_hls",
            IntegrationConfig.is_active.is_(True),
        )
    )
    row = res.scalar_one_or_none()
    return row or settings.VIDEO_ADAPTER


async def _signed_ttl_secs(db: AsyncSession) -> int:
    res = await db.execute(select(AcademySetting.signed_url_ttl_secs).limit(1))
    val = res.scalar_one_or_none()
    return int(val or settings.SIGNED_URL_TTL_SECS)


async def is_user_enrolled_or_staff(db: AsyncSession, principal: Principal | None, course: Course) -> bool:
    if not principal:
        return False
    if principal.is_super_admin or principal.portal_role == "admin":
        return True
    if principal.portal_role == "instructor" and course.instructor_id == principal.user_id:
        return True
    res = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == principal.user_id,
            Enrollment.course_id == course.id,
            Enrollment.status.in_(["active", "completed"]),
        )
    )
    return res.scalar_one_or_none() is not None


async def issue_signed_playback_url(
    db: AsyncSession,
    lesson_id: uuid.UUID,
    principal: Principal | None,
    ip_address: str | None = None,
) -> dict:
    lesson_res = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = lesson_res.scalar_one_or_none()
    if not lesson:
        raise not_found("LESSON_NOT_FOUND", "Lesson not found")

    mod_res = await db.execute(select(Module).where(Module.id == lesson.module_id))
    module = mod_res.scalar_one()
    course_res = await db.execute(select(Course).where(Course.id == module.course_id))
    course = course_res.scalar_one()

    is_preview = False
    allowed = await is_user_enrolled_or_staff(db, principal, course)
    if not allowed:
        if lesson.is_free_preview and course.status == "published":
            is_preview = True
        else:
            raise forbidden("NOT_ENROLLED", "You must enroll in this course to stream this lesson")

    provider = await _active_video_provider(db)
    ttl = await _signed_ttl_secs(db)
    adapter = get_hls_adapter(provider)
    key_or_id = lesson.video_url_or_key or str(lesson.id)

    signed_url, exp_ts = adapter.build_signed_playback_url(
        lesson_id=str(lesson.id),
        key_or_id=key_or_id,
        user_id=str(principal.user_id) if principal else None,
        ttl_secs=ttl,
        is_preview=is_preview,
    )

    tok_part = signed_url.split("token=")[-1].split("&")[0] if "token=" in signed_url else signed_url
    db.add(
        VideoPlaybackToken(
            user_id=principal.user_id if principal else None,
            lesson_id=lesson.id,
            token_hash=sha256_hex(f"{tok_part}:{uuid.uuid4().hex}"),
            is_preview=is_preview,
            ip_address=ip_address,
            expires_at=datetime.fromtimestamp(exp_ts, tz=timezone.utc),
        )
    )

    resume_secs = 0
    if principal:
        p_res = await db.execute(
            select(LessonProgress.watched_secs).where(
                LessonProgress.user_id == principal.user_id,
                LessonProgress.lesson_id == lesson.id,
            )
        )
        resume_secs = int(p_res.scalar_one_or_none() or 0)

    await db.commit()
    return {
        "lesson_id": str(lesson.id),
        "title_en": lesson.title_en,
        "title_kh": lesson.title_kh,
        "provider": provider,
        "hls_url": signed_url,
        "expires_in_secs": ttl,
        "expires_at": datetime.fromtimestamp(exp_ts, tz=timezone.utc).isoformat(),
        "is_preview": is_preview,
        "duration_secs": lesson.duration_secs,
        "resume_secs": resume_secs,
    }


async def record_watch_event(
    db: AsyncSession,
    user_id: uuid.UUID,
    lesson_id: uuid.UUID,
    session_id: uuid.UUID,
    position_secs: int,
    event_type: str = "heartbeat",
    playback_rate: str = "1.00",
    rendition: str | None = None,
) -> VideoWatchEvent:
    from decimal import Decimal

    evt = VideoWatchEvent(
        user_id=user_id,
        lesson_id=lesson_id,
        session_id=session_id,
        position_secs=max(0, position_secs),
        playback_rate=Decimal(playback_rate),
        rendition=rendition,
        event_type=event_type,
    )
    db.add(evt)
    await db.commit()
    await db.refresh(evt)
    return evt


async def queue_transcode_job(db: AsyncSession, asset_id: uuid.UUID, actor_id: uuid.UUID | None = None) -> VideoTranscodeJob:
    res = await db.execute(select(MediaAsset).where(MediaAsset.id == asset_id))
    asset = res.scalar_one_or_none()
    if not asset:
        raise not_found("ASSET_NOT_FOUND", "Media asset not found")

    provider = await _active_video_provider(db)
    job = VideoTranscodeJob(
        doc_no=f"TRN-{uuid.uuid4().hex[:8].upper()}",
        media_asset_id=asset.id,
        provider=provider,
        status="queued",
        created_by=actor_id,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)
    await enqueue_arq_job("transcode_video_job", str(job.id))
    return job

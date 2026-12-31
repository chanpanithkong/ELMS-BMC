"""ARQ Background Worker & Cron Scheduler for ELMS.
Handles async bilingual certificate PDFs, FFmpeg HLS transcoding, and daily 19:00 Asia/Phnom_Penh streak nudges."""
import uuid
from arq import cron
from arq.connections import RedisSettings
from sqlalchemy import select

from app.adapters.hls_adapter import get_hls_adapter
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.security import utcnow
from app.models.adm import ArqJob
from app.models.media_quiz import MediaAsset, VideoTranscodeJob
from app.services.certificate_service import generate_and_store_certificate
from app.services.telegram_service import dispatch_daily_streak_nudges


async def generate_certificate_job(ctx: dict, certificate_id: str) -> dict:
    async with AsyncSessionLocal() as db:
        cert = await generate_and_store_certificate(db, uuid.UUID(certificate_id))
        job = (await db.execute(select(ArqJob).where(ArqJob.job_key == f"cert_pdf:{certificate_id}"))).scalar_one_or_none()
        if job:
            job.status = "succeeded"
            job.attempts = (job.attempts or 0) + 1
            job.finished_at = utcnow()
            job.result_json = {"pdf_url": cert.pdf_url}
            await db.commit()
        return {"certificate_code": cert.certificate_code, "status": cert.status}


async def transcode_video_job(ctx: dict, transcode_job_id: str) -> dict:
    async with AsyncSessionLocal() as db:
        tj = (await db.execute(select(VideoTranscodeJob).where(VideoTranscodeJob.id == uuid.UUID(transcode_job_id)))).scalar_one_or_none()
        if not tj:
            return {"error": "job_not_found"}
        tj.status = "processing"
        await db.commit()

        asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == tj.media_asset_id))).scalar_one()
        adapter = get_hls_adapter(tj.provider)
        out_dir = f"{settings.LOCAL_STORAGE_DIR}/hls/{asset.id}"
        raw_path = f"{settings.LOCAL_STORAGE_DIR}/{asset.raw_object_key}"
        result = await adapter.transcode(raw_path, out_dir)
        if result.get("ready"):
            asset.hls_manifest_key = f"hls/{asset.id}/master.m3u8"
            asset.resolution_max = result.get("resolution_max", "720p")
            asset.ready_for_playback = True
            tj.status = "ready"
            tj.completed_at = utcnow()
        else:
            tj.status = "failed"
            tj.error_message = result.get("error", "Transcode failed")
        await db.commit()
        return result


async def send_daily_streak_nudges_task(ctx: dict) -> dict:
    async with AsyncSessionLocal() as db:
        return await dispatch_daily_streak_nudges(db)


async def process_pending_cert_jobs(ctx: dict) -> dict:
    """Periodic sweep picking up any queued certificate jobs created in DB transactions."""
    processed = 0
    async with AsyncSessionLocal() as db:
        jobs = (await db.execute(select(ArqJob).where(ArqJob.job_type == "certificate_pdf", ArqJob.status == "queued").limit(20))).scalars().all()
        for j in jobs:
            cid = (j.payload_json or {}).get("certificate_id")
            if cid:
                try:
                    await generate_and_store_certificate(db, uuid.UUID(cid))
                    j.status = "succeeded"
                    j.finished_at = utcnow()
                    processed += 1
                except Exception as exc:
                    j.status = "failed"
                    j.error_message = str(exc)[:400]
                await db.commit()
    return {"processed": processed}


class WorkerSettings:
    functions = [generate_certificate_job, transcode_video_job, send_daily_streak_nudges_task, process_pending_cert_jobs]
    cron_jobs = [
        # Daily 19:00 Asia/Phnom_Penh == 12:00 UTC
        cron(send_daily_streak_nudges_task, hour=12, minute=0),
        cron(process_pending_cert_jobs, minute={0, 1, 2, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55}),
    ]
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)

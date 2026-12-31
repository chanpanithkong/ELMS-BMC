"""Best-effort Redis ARQ job enqueue helper with graceful fallback when Redis is absent."""
import asyncio
import logging

from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import settings

logger = logging.getLogger(__name__)


async def enqueue_arq_job(func_name: str, *args) -> bool:
    try:
        pool = await asyncio.wait_for(
            create_pool(RedisSettings.from_dsn(settings.REDIS_URL)),
            timeout=2.0,
        )
        try:
            await pool.enqueue_job(func_name, *args)
            return True
        finally:
            await pool.close()
    except Exception as exc:
        logger.debug("ARQ enqueue skipped for %s (%s); DB sweep fallback remains active.", func_name, exc)
        return False

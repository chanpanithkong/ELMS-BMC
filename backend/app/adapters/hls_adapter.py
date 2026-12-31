from abc import ABC, abstractmethod
import asyncio
import os
import shutil
import time
from pathlib import Path
from app.core.config import settings
from app.core.security import sign_hls_token


class BaseHlsAdapter(ABC):
    provider_name: str = "base"

    @abstractmethod
    def build_signed_playback_url(
        self,
        lesson_id: str,
        key_or_id: str,
        user_id: str | None,
        ttl_secs: int,
        is_preview: bool = False,
    ) -> tuple[str, int]:
        """Returns (signed_url, expires_at_unix_ts)."""

    @abstractmethod
    async def transcode(self, raw_path: str, output_dir: str) -> dict:
        """Transcodes raw MP4 into HLS ABR renditions or registers with external provider."""


class LocalMinioFFmpegAdapter(BaseHlsAdapter):
    provider_name = "local_minio"

    def build_signed_playback_url(
        self,
        lesson_id: str,
        key_or_id: str,
        user_id: str | None,
        ttl_secs: int,
        is_preview: bool = False,
    ) -> tuple[str, int]:
        exp_ts = int(time.time()) + ttl_secs
        token = sign_hls_token(lesson_id, user_id, exp_ts, is_preview=is_preview)
        # External URLs (demo/sample .m3u8) are still wrapped with signed proxy query params for uniformity
        return f"/api/v1/videos/hls/{lesson_id}/master.m3u8?token={token}&exp={exp_ts}", exp_ts

    async def transcode(self, raw_path: str, output_dir: str) -> dict:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        ffmpeg = shutil.which("ffmpeg")
        master_path = Path(output_dir) / "master.m3u8"

        if ffmpeg and os.path.exists(raw_path):
            cmd = [
                ffmpeg, "-y", "-i", raw_path,
                "-profile:v", "baseline", "-level", "3.0",
                "-start_number", "0", "-hls_time", "6",
                "-hls_list_size", "0", "-f", "hls",
                str(master_path),
            ]
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            _, err = await proc.communicate()
            if proc.returncode == 0 and master_path.exists():
                return {"ready": True, "manifest_path": str(master_path), "resolution_max": "720p"}
            return {"ready": False, "error": err.decode("utf-8", errors="ignore")[-400:]}

        # Mock fallback when ffmpeg or sample file is absent
        master_path.write_text(
            "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:6\n#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-ENDLIST\n",
            encoding="utf-8",
        )
        return {"ready": True, "manifest_path": str(master_path), "resolution_max": "720p", "mock": True}


class CloudflareStreamAdapter(BaseHlsAdapter):
    provider_name = "cloudflare_stream"

    def build_signed_playback_url(
        self,
        lesson_id: str,
        key_or_id: str,
        user_id: str | None,
        ttl_secs: int,
        is_preview: bool = False,
    ) -> tuple[str, int]:
        exp_ts = int(time.time()) + ttl_secs
        token = sign_hls_token(lesson_id, user_id, exp_ts, is_preview=is_preview)
        domain = f"customer-{settings.CLOUDFLARE_ACCOUNT_ID or 'demo'}.cloudflarestream.com"
        return f"https://{domain}/{key_or_id}/manifest/video.m3u8?token={token}&exp={exp_ts}", exp_ts

    async def transcode(self, raw_path: str, output_dir: str) -> dict:
        return {"ready": True, "external_video_id": f"cf-{os.path.basename(raw_path)}", "resolution_max": "1080p"}


class BunnyNetAdapter(BaseHlsAdapter):
    provider_name = "bunny_net"

    def build_signed_playback_url(
        self,
        lesson_id: str,
        key_or_id: str,
        user_id: str | None,
        ttl_secs: int,
        is_preview: bool = False,
    ) -> tuple[str, int]:
        exp_ts = int(time.time()) + ttl_secs
        token = sign_hls_token(lesson_id, user_id, exp_ts, is_preview=is_preview)
        host = settings.BUNNY_CDN_HOSTNAME or "vz-demo.b-cdn.net"
        return f"https://{host}/{key_or_id}/playlist.m3u8?token={token}&expires={exp_ts}", exp_ts

    async def transcode(self, raw_path: str, output_dir: str) -> dict:
        return {"ready": True, "external_video_id": f"bunny-{os.path.basename(raw_path)}", "resolution_max": "1080p"}


def get_hls_adapter(provider: str | None = None) -> BaseHlsAdapter:
    chosen = (provider or settings.VIDEO_ADAPTER or "local_minio").lower()
    if chosen == "cloudflare_stream":
        return CloudflareStreamAdapter()
    if chosen == "bunny_net":
        return BunnyNetAdapter()
    return LocalMinioFFmpegAdapter()

# Deployment & Operations Guide — ICT BMC ELMS

## 1. Local Quick Start (Docker Compose)

```bash
cp .env.example .env
docker compose up -d --build
```

Services started:
- **Public Student Portal & Telegram Mini App:** `http://localhost:8080` (direct Next.js `:3000`)
- **Admin & Instructor Console:** `http://localhost:8081/login` (direct Next.js `:3001`)
- **FastAPI Backend & Swagger:** `http://localhost:8000/docs`
- **MinIO Console:** `http://localhost:9011`
- **PostgreSQL:** `localhost:5435` | **Redis:** `localhost:6380`

## 2. Default Seeded Accounts

| Role | Email | Password |
|---|---|---|
| Super Administrator | `admin@elms.ictbmc.kh` | `Admin@12345` |
| Finance Officer | `finance@elms.ictbmc.kh` | `Finance@12345` |
| Instructor | `instructor@elms.ictbmc.kh` | `Instructor@12345` |
| Student | `student@elms.ictbmc.kh` | `Student@12345` |

## 3. HLS Video Adapter Configuration

Set `VIDEO_ADAPTER` in `.env` (or switch at runtime in Admin › Settings › Integrations):
- `local_minio` *(default)*: Stores videos in MinIO/local volume, transcodes via FFmpeg inside `arq-worker` to 360p/720p/1080p `.m3u8` playlists, and serves them through `/api/v1/videos/hls/{lesson_id}/{filename}?token=...` (HMAC signed, default TTL `900` s).
- `cloudflare_stream`: Requires `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_STREAM_TOKEN`.
- `bunny_net`: Requires `BUNNY_LIBRARY_ID`, `BUNNY_API_KEY`, and `BUNNY_CDN_HOSTNAME`.

## 4. Bakong KHQR Sandbox Mode

- Set `KHQR_MODE=sandbox` for local development/demos. The checkout modal exposes **Simulate Paid (Sandbox)** calling `POST /api/v1/payments/khqr/{order_id}/sandbox-confirm`, which executes the identical atomic transaction (order paid + enrollment unlocked + audit log + Telegram welcome alert).
- In production, set `KHQR_MODE=production`, configure `BAKONG_MERCHANT_ID` and `BAKONG_WEBHOOK_SECRET`, and point your PSP callback to `POST https://academy.example.com/api/v1/payments/khqr/webhook`. The sandbox endpoint returns `403` when `KHQR_MODE=production`.

## 5. Telegram Bot & Mini App Setup

1. Create a bot via `@BotFather` and set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_BOT_USERNAME`.
2. Generate a random `TELEGRAM_WEBHOOK_SECRET` and register webhook:
   ```bash
   curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" \
     -d "url=https://<YOUR_DOMAIN>/api/v1/telegram/webhook" \
     -d "secret_token=<TELEGRAM_WEBHOOK_SECRET>"
   ```
3. Configure the bot's Menu Button / WebApp URL pointing to `https://<YOUR_DOMAIN>/km/my-learning`.
4. `arq-worker` runs the daily study-streak reminder cron at `19:00 Asia/Phnom_Penh` (`STREAK_REMINDER_HOUR_LOCAL=19`).

## 6. Automated Backups & Production TLS

- `pg_backup` writes compressed `pg_dump -Fc | gzip` archives into the `pg_backups` volume every 24 hours with 14-day retention.
- For production HTTPS (TLS 1.3/1.2 + HSTS), adapt `nginx/nginx.tls.conf` with Let's Encrypt or CA certificates.

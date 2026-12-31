# ICT BMC Digital Academy — Single-Brand E-Learning Platform (ELMS)

Production-ready, bilingual **English / Khmer** single-brand e-learning platform tailored for Cambodia, built from [docs/SRS.md](docs/SRS.md).

## Architecture (4-Folder Monorepo)

| Folder | Stack | Purpose |
|---|---|---|
| `docs/` | Markdown, DOCX, PDF | `SRS.md`, `ERD.md`, `API_CONTRACT.md`, `DEPLOYMENT.md` |
| `backend/` | FastAPI, Python 3.12, SQLAlchemy 2.0 async, Alembic, PostgreSQL 16, Redis 7, ARQ, MinIO | REST API (`/api/v1`), atomic KHQR unlock, signed HLS URLs, quiz grading, streaks, QR PDF certs, Telegram Bot, 24 reports |
| `frontend-web/` | Next.js 15 App Router, TypeScript, Tailwind, `hls.js` | Mobile-first student portal & Telegram Mini App (`:3000` / Nginx `:8080`) |
| `frontend-admin/` | Next.js 15 App Router, TypeScript, Tailwind, Recharts | Admin & Instructor Console with Course Builder, Quiz Editor, Orders/KHQR, 3-view RBAC Matrix (`:3001` / Nginx `:8081`) |

## Quick Start (Docker Compose)

```bash
docker compose up -d --build
```

### Live Endpoints
- **Public Student Portal & Telegram Mini App:** http://localhost:8080
- **Public Certificate Verification Demo:** http://localhost:8080/en/verify/ELMS-2026-000142
- **Admin & Instructor Console:** http://localhost:8081/login
- **FastAPI Swagger Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health/ready
- **MinIO Console:** http://localhost:9011

## Seeded Demo Accounts

| Role | Email | Password | Portal |
|---|---|---|---|
| Super Administrator (`SA`) | `admin@elms.ictbmc.kh` | `Admin@12345` | Admin (`:8081`) |
| Finance Officer (`FN`) | `finance@elms.ictbmc.kh` | `Finance@12345` | Admin (`:8081`) |
| Instructor (`IN`) | `instructor@elms.ictbmc.kh` | `Instructor@12345` | Admin (`:8081`) |
| Student (`ST`) | `student@elms.ictbmc.kh` | `Student@12345` | Web (`:8080`) |

## Key SRS Controls Implemented
- **Exact Monetary Precision:** `NUMERIC(18,4)` / `NUMERIC(18,8)` / Python `Decimal` (`ROUND_HALF_UP`), dual-currency **USD & KHR** with 100 KHR rounding (`KHMER15` coupon supported).
- **Bakong KHQR Atomic Unlock:** Row-locked (`SELECT ... FOR UPDATE`) single-transaction payment confirm + enrollment unlock + audit log + Telegram alert (with sandbox mock mode and idempotent webhook replay protection).
- **Protected HLS Adaptive Streaming:** Adapter pattern (`local_minio`, `cloudflare_stream`, `bunny_net`) + short-lived HMAC signed URLs (900 s TTL).
- **Quizzes & Study Streaks:** Server-side grading stripping `correct_option_index` until submission; `Asia/Phnom_Penh` daily streak tracking + ARQ 19:00 reminder cron.
- **Verifiable QR Certificates:** ReportLab bilingual A4 PDF with embedded Khmer font + QR code pointing to `/verify/[code]`.
- **Security & Ops:** Argon2id password hashing, 5-attempt lockout, rotating refresh tokens, TOTP 2FA, magic-byte file upload validation, SHA-256 hash-chained immutable `audit_logs`, 3-view RBAC Matrix, and daily compressed `pg_backup` sidecar.

## Local Verification Commands

```bash
# Backend migrations & acceptance tests
docker compose exec backend alembic history
docker compose exec backend pytest -v

# Frontend TypeScript checks
pnpm --dir frontend-web exec tsc --noEmit
pnpm --dir frontend-admin exec tsc --noEmit
```

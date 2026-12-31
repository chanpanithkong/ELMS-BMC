<<APP_A>>
Root `docker-compose.yml` orchestrates the complete 4-folder monorepo stack (PostgreSQL 16+, Redis 7, MinIO, FastAPI backend, ARQ background worker, `frontend-admin`, `frontend-web`, and Nginx). Secret values are supplied via `.env` or Docker secrets — never committed to Git.

```yaml
name: elms-bmc
services:
  nginx:
    image: nginx:1.27-alpine
    ports: ["80:80", "443:443"]
    volumes:
      - ./nginx/conf.d:/etc/nginx/conf.d:ro
    depends_on: [backend, frontend-admin, frontend-web]
    restart: unless-stopped

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-elms}
      POSTGRES_USER: ${POSTGRES_USER:-elms_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-elms_user} -d ${POSTGRES_DB:-elms}"]
      interval: 10s
      retries: 5
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes", "--requirepass", "${REDIS_PASSWORD}"]
    volumes:
      - redisdata:/data
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      retries: 5
    restart: unless-stopped

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_ACCESS_KEY}
      MINIO_ROOT_PASSWORD: ${MINIO_SECRET_KEY}
    volumes:
      - miniodata:/data
    ports: ["9000:9000", "9001:9001"]
    restart: unless-stopped

  backend:
    build: ./backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
    env_file: ./backend/.env
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_healthy }
      minio: { condition: service_started }
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health/ready"]
      interval: 30s
      retries: 3
    restart: unless-stopped

  arq-worker:
    build: ./backend
    command: arq app.workers.settings.WorkerSettings
    env_file: ./backend/.env
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_healthy }
    restart: unless-stopped

  frontend-admin:
    build: ./frontend-admin
    env_file: ./frontend-admin/.env
    environment:
      PORT: 3001
    depends_on: [backend]
    restart: unless-stopped

  frontend-web:
    build: ./frontend-web
    env_file: ./frontend-web/.env
    environment:
      PORT: 3000
    depends_on: [backend]
    restart: unless-stopped

volumes:
  pgdata: {}
  redisdata: {}
  miniodata: {}
```

<<APP_G>>
Document and certificate numbers are allocated atomically from `numbering_sequences` via `SELECT ... FOR UPDATE` inside the business transaction. Pattern tokens: `{DT}` type code, `{YYYY}` calendar year, `{SEQ:n}` zero-padded sequence.

| Document / Entity | Type Code | Default Pattern | Example | Allocated At |
|---|---|---|---|---|
| Course Order | ORD | `{DT}-{YYYY}-{SEQ:6}` | `ORD-2026-000105` | Checkout creation |
| Certificate | CRT | `ELMS-{YYYY}-{SEQ:6}` | `ELMS-2026-000142` | Completion gate (queued) |
| Refund | RFD | `{DT}-{YYYY}-{SEQ:5}` | `RFD-2026-00012` | Refund creation |
| Instructor Payout Batch | PAY | `{DT}-{YYYY}-{SEQ:5}` | `PAY-2026-00004` | Batch calculation |
| Support Ticket | TKT | `{DT}-{YYYY}-{SEQ:6}` | `TKT-2026-000310` | Ticket creation |
| Course Code (internal) | CRS | `{DT}-{SEQ:3}` | `CRS-001` | Optional manual/auto code |

<<APP_I>>
Fictional realistic sample dataset used for `backend/app/seed.py`, automated `pytest` suites, and stakeholder demos. Exchange rate: **1 USD = 4,100 KHR**.

| Entity | Seed / Sample Records |
|---|---|
| Academy | **ICT BMC Digital Academy** (`ICTBMC-ACAD`), base USD, secondary KHR, TZ `Asia/Phnom_Penh` |
| Admin User | **Vannak Keo / កែវ វណ្ណៈ** (`admin@elms.ictbmc.kh`, `role = admin`, `preferred_locale = en`) |
| Instructor User | **Meas Channtha / មាស ចន្ទថា** (`instructor@elms.ictbmc.kh`, `role = instructor`, share 30.00%) |
| Students | **Sreypov Pich / ពេជ្រ ស្រីពៅ** (`+85512889900`, `km`, streak 5 days); **Rithy Nhem / ញ៉ែម រិទ្ធី** (`+85516778899`, `en`, streak 12 days); **Bopha Chea / ជា បុប្ផា** (`+85577445566`, `km`, streak 1 day) |
| Category 1 | `software-dev` — Software Development / ការអភិវឌ្ឍន៍កម្មវិធី |
| Category 2 | `digital-literacy` — Business & Digital Literacy / អក្ខរកម្មឌីជីថល និងអាជីវកម្ម |
| Course 1 (`CRS-001`) | *Full-Stack Web Development with Python & Next.js* (`USD 49.00` = `KHR 200,900`, `intermediate`, 3 modules, 12 lessons, 2 free previews, 10-question final quiz passing 80%) |
| Course 2 (`CRS-002`) | *Khmer Business Digital Literacy & Productivity* (Free `USD 0.00`, `beginner`, 2 modules, 6 lessons, quiz passing 70%) |
| Course 3 (`CRS-003`) | *Data Analytics with SQL & Power BI* (`USD 35.00` = `KHR 143,500`, `intermediate`, paid) |
| Coupon | `KHMER15` — 15% discount on paid courses |

**Verified calculation scenarios:**

| Scenario | Inputs | Expected Output |
|---|---|---|
| SC-01 Paid KHQR + Coupon | CRS-001 USD 49.00, coupon `KHMER15` (15%), rate 4,100 | Discount **7.35**, net **USD 41.65**, raw KHR 170,765 → rounded **KHR 170,800** (`+35` diff) |
| SC-02 B2B Taxable Order | Corporate net USD 120.00, `VAT10` (10% exclusive), rate 4,100 | Tax **USD 12.00**, total **USD 132.00** (**KHR 541,200**) |
| SC-03 Video Watch Threshold | 600 s video, `video_complete_threshold_pct = 90.00%` | `540 s` marks completed; `539 s` remains incomplete |
| SC-04 Course Progress % | 9 of 12 required lessons completed | `progress_pct = 75.00%` |
| SC-05 Quiz Auto-Grading | 10 questions, passing 80.00% | 8/10 = **80.00% PASS**; 7/10 = **70.00% FAIL** |
| SC-06 Instructor Payout (M11) | 10×49.00 + 2×41.65 − 1×49.00, share 30.00% | Net **USD 524.30** → instructor **USD 157.29**, academy **USD 367.01** |

<<APP_J>>
Key environment variables documented in `.env.example` across `backend/`, `frontend-admin/`, and `frontend-web/`:

| Variable | App | Example / Default | Description |
|---|---|---|---|
| `DATABASE_URL` | backend / arq | `postgresql+asyncpg://elms_user:***@postgres:5432/elms` | Async SQLAlchemy 2.0 connection URI |
| `REDIS_URL` | backend / arq | `redis://:***@redis:6379/0` | Redis URL for cache, rate limits and ARQ queue |
| `JWT_SECRET_KEY` / `JWT_ALGORITHM` | backend | `<random 64-byte>` / `HS256` or `RS256` | Access JWT signing configuration (15 min TTL) |
| `FIELD_ENCRYPTION_KEY` | backend | `<32-byte base64>` | AES-256-GCM key for MFA, bank & integration secrets |
| `S3_ENDPOINT_URL` / `S3_BUCKET` | backend / arq | `http://minio:9000` / `elms-media` | MinIO/S3 object storage configuration |
| `VIDEO_ADAPTER` | backend / arq | `local_minio` (`cloudflare_stream`, `bunny_net`) | Active HLS streaming adapter |
| `SIGNED_URL_TTL_SECS` | backend | `900` | Signed HLS playback URL lifetime (15 min) |
| `KHQR_MODE` | backend | `sandbox` (`production`) | Enables/disables Bakong KHQR sandbox confirm route |
| `BAKONG_MERCHANT_ID` / `BAKONG_WEBHOOK_SECRET` | backend | — | Production Bakong KHQR credentials & HMAC secret |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_WEBHOOK_SECRET` | backend / arq | — | Telegram Bot API token & webhook verification secret |
| `APP_TIMEZONE` | backend / arq | `Asia/Phnom_Penh` | Timezone for daily streaks and 19:00 reminder cron |
| `DEFAULT_EXCHANGE_RATE_KHR` | backend | `4100` | Fallback KHR per 1 USD exchange rate |
| `NEXT_PUBLIC_API_URL` | admin / web | `http://localhost:8000/api/v1` | FastAPI base endpoint |
| `NEXT_PUBLIC_DEFAULT_LOCALE` | admin / web | `km` | Default `[locale]` routing prefix |

<<APP_K>>
Standard bilingual templates rendered by the backend (all embed `Noto Sans Khmer`):

1. **Bilingual Course Completion Certificate (A4 Landscape PDF):** Academy seal & logo, "Certificate of Completion / វិញ្ញាបនបត្របញ្ជាក់ការបញ្ចប់ការសិក្សា", frozen student name, EN & KH course titles, completion date, signatory title/signature, unique `certificate_code` (e.g. `ELMS-2026-000142`), and crisp **QR code** encoding `/en/verify/ELMS-2026-000142`.
2. **Dual-Currency Payment Receipt (A4 / Mobile PDF):** Order no., payment method (`khqr` / `manual_bank` / `free`), `khqr_ref`, course title EN/KH, subtotal USD, coupon discount, tax code/amount, total USD & rounded KHR equivalent, locked exchange rate, and payment timestamp (`Asia/Phnom_Penh`).
3. **Telegram Bilingual Message Templates:** Welcome Enrollment alert (course title + Mini App Learn Now button), Quiz Score Alert (score %, pass/fail, next step), Certificate Ready Alert (code + PDF download & verify links), and Daily Study-Streak Nudge (current streak days + direct link to next unfinished lesson).
4. **Instructor Payout Statement (Optional M11, A4 PDF):** Period dates, itemized paid/refunded orders, net sales USD, revenue share %, payout amount USD/KHR, bank transfer reference.

<<APP_L>>
Because ELMS is a greenfield single-brand platform, Phase 1 focuses on reproducible seed data and optional CSV/XLSX onboarding of legacy learners:

1. **Initial Database Bootstrap:** `alembic upgrade head` creates all tables, indexes, and constraints; `python -m app.seed` seeds the 7 RBAC roles, permission catalogue, USD/KHR currencies, exchange rate (`4100`), `NT`/`VAT10` tax codes, numbering sequences, 1 admin, 1 instructor, 1 student, 2 bilingual sample courses, modules/lessons, and 1 quiz.
2. **Optional Legacy Student Import:** Existing Telegram/spreadsheet learners import via `Admin › Settings › Ops & Jobs` (`import_jobs`) with Cambodian phone normalization (`+855...`), email deduplication, validation preview, and atomic commit.
3. **Reconciliation Check:** After import or initial load, verify `courses.enrolled_count == COUNT(active/completed enrollments)`, `orders` header sums match `order_items`, and `audit_logs` SHA-256 hash chain passes.

<<APP_M>>
The following decisions and defaults are proposed by ICT BMC and require stakeholder confirmation before production go-live:

| ID | Topic | Proposed Default | Owner to Confirm |
|---|---|---|---|
| OD-01 | Production Bakong KHQR PSP | Start with `sandbox_khqr` in dev/staging; select participating Cambodian bank/Bakong merchant account for production webhook | Executive Sponsor / Finance |
| OD-02 | VAT Treatment for Online Courses | Default `NT` (0% educational exempt) for individual learners; `VAT10` (10% exclusive) configured as example for B2B corporate training | Licensed Cambodian Tax Adviser |
| OD-03 | Exchange Rate Source | Manual daily entry in Admin Settings defaulting to `4,100 KHR/USD` | Finance Officer |
| OD-04 | Production HLS Video Provider | `local_minio` + FFmpeg for dev/small scale; switch to Cloudflare Stream or Bunny.net CDN for high concurrency | Solution Architect / DevOps |
| OD-05 | Optional Modules M11 & M12 | Marked Optional (`O`): confirm whether Instructor Payouts (M11) and Support Tickets (M12) launch in Phase 3/4 or defer to v1.1 | Product Owner |
| OD-06 | Personal Data & Retention Policy | Orders/certificates/audit logs retained 7–10 years; raw watch heartbeats pruned after 180 days | Legal Adviser / Compliance |
| OD-07 | Khmer Editorial Review | All Khmer titles, UI labels, certificate wording and Telegram templates drafted as proposals pending native review | Academic / Content Lead |
| OD-08 | Daily Streak Reminder Hour | Default `19:00 Asia/Phnom_Penh` (7 PM local time) | Product Owner |

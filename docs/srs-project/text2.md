<<LOCALIZATION>>
### 9.2 Cambodia Localization Requirements

Localization requirements (LOC) are mandatory for the ELMS core release. Tax rates, exchange rates, and payment modes are stored as configuration — never hard-coded.

| LOC ID | Requirement | Implementation | Review needed |
|---|---|---|---|
| LOC-01 | Bilingual EN / KH UI routing | `next-intl` `[locale]` routing (`/en`, `/km`) in both `frontend-admin/` and `frontend-web/`; user choice saved in `users.preferred_locale` | Native Khmer editorial review |
| LOC-02 | Khmer Unicode typography | `Noto Sans Khmer` loaded via `next/font/google` in web apps and embedded directly inside WeasyPrint/ReportLab PDF certificates and receipts | — |
| LOC-03 | Bilingual content fields | Mandatory `title_en`/`title_kh`, `summary_en`/`summary_kh`, `question_en`/`question_kh` and `options_json` `{en, kh}` across published catalog | Content Moderator check |
| LOC-04 | Dual-currency USD & KHR pricing | Base prices stored in USD (`price_usd NUMERIC(18,4)`); converted KHR displayed with `៛` symbol and no decimals | Rate source (NBC/bank) — Appendix M |
| LOC-05 | Configurable exchange rates | Effective-dated `exchange_rates` table (illustrative **1 USD = 4,100 KHR**); locked onto `orders.exchange_rate` at checkout | Finance Officer approval |
| LOC-06 | KHR 100 cash rounding | Payable KHR amounts rounded to nearest 100 KHR (`ROUND_HALF_UP`); difference stored in `orders.rounding_diff_khr` | — |
| LOC-07 | Cambodian phone normalization | Accepts `0XX XXX XXX(X)`, `855`, `+855` formats; normalizes to E.164 (`+855...`) in `users.phone` | — |
| LOC-08 | Bakong KHQR integration | EMVCo KHQR payload generation in USD or KHR with sandbox/mock mode and production webhook adapter | Bank/PSP onboarding — Appendix M |
| LOC-09 | Local manual bank transfers | Supports ABA, ACLEDA, Wing transfer slip uploads (`bank_transfer_proofs`) with unique reference check | — |
| LOC-10 | Telegram-first engagement | Telegram Bot notifications (EN/KH per `users.preferred_locale`), `/mycourses` command, daily nudges and Telegram Mini App | — |
| LOC-11 | Asia/Phnom_Penh timezone | All business dates, daily revenue cut-offs, `study_streak_logs.study_date` and 19:00 reminder crons evaluated in `Asia/Phnom_Penh` (UTC+7) | — |
| LOC-12 | Configurable VAT / tax codes | `tax_codes` supporting `NT` (0% educational example) and `VAT10` (10% B2B corporate training example) | Tax adviser confirmation — Appendix M |
| LOC-13 | Cambodian student addresses | Optional `student_profiles.province` supporting all 25 Cambodian provinces/capital | — |
| LOC-14 | Mobile-bandwidth adaptive HLS | 360p/720p/1080p `.m3u8` adaptive streaming tuned for Cambodian 4G mobile connections | — |

**Regulatory note.** Educational tax exemptions and VAT invoicing rules for digital courses in Cambodia must be confirmed by a licensed Cambodian tax adviser before production go-live (Appendix M, OD-02).

<<DB_101>>
### 10.1 Core Database Architecture Requirements

| ID | Requirement |
|---|---|
| DB-01 | PostgreSQL 16+ is the single relational system of record using schema `public` (or `elms`) and restricted append-only `audit_logs`. |
| DB-02 | All primary keys are `UUID` (generated via UUIDv4/v7 in application with `gen_random_uuid()` fallback). Human-readable codes (`doc_no`, `certificate_code`, `slug`) carry separate `UNIQUE` indexes. |
| DB-03 | Single-brand academy design — no `tenant_id` column is required. Access isolation uses RBAC permissions plus object-level scoping (`assigned` for instructors, `own` for students). |
| DB-04 | Exact numeric types only: `NUMERIC(18,4)` for money, `NUMERIC(18,8)` for exchange rates, `NUMERIC(5,2)` for percentages; `FLOAT`, `DOUBLE`, and `REAL` are prohibited (verified by QC). |
| DB-05 | All timestamps stored as `TIMESTAMPTZ` in UTC; calendar business/streak dates stored as `DATE` evaluated in `Asia/Phnom_Penh`. |
| DB-06 | Core 12 brief tables (`users`, `categories`, `courses`, `modules`, `lessons`, `quizzes`, `quiz_questions`, `quiz_attempts`, `orders`, `enrollments`, `lesson_progress`, `certificates`) preserve every brief column verbatim. |
| DB-07 | Append-only ledger tables (`audit_logs`, `login_attempts`, `video_playback_tokens`, `video_watch_events`, `khqr_transactions`, `enrollment_events`, `study_streak_logs`, `certificate_verifications`, `certificate_revocations`, `telegram_webhook_events`) prohibit `UPDATE`/`DELETE` from the app DB role. |
| DB-08 | Schema migrations managed exclusively via **Alembic**; initial seed script loads 1 admin, 1 instructor, 1 student, 2 bilingual sample courses with modules/lessons, and 1 quiz. |
| DB-09 | Uniqueness guards enforce integrity: `users.email`, `courses.slug`, `khqr_transactions.khqr_md5`, `bank_transfer_proofs.transfer_ref`, `enrollments(user_id, course_id)`, `certificates.certificate_code`, `certificates(user_id, course_id)`, `telegram_webhook_events.update_id`. |
| DB-10 | Document status transitions enforced by `CHECK` constraints matching Appendix H. |

**Standard columns by table kind**

| Kind | Standard columns added to every table of this kind |
|---|---|
| global | `id UUID PK`, `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`, `updated_at TIMESTAMPTZ` |
| tenant / master / config | global columns + `created_by UUID FK→users`, `updated_by UUID FK→users`, `row_version INTEGER NOT NULL DEFAULT 1` |
| doc (document header) | master columns + `doc_no VARCHAR(40)` (UNIQUE when assigned), `doc_date DATE NOT NULL`, `status VARCHAR(20) NOT NULL` (CHECK per Appendix H), `currency_code CHAR(3)`, `exchange_rate NUMERIC(18,8) NOT NULL DEFAULT 1`, `notes TEXT` |
| line (document line) | master columns + `parent_id UUID NOT NULL FK→(header table) ON DELETE CASCADE`, `line_no SMALLINT NOT NULL`, `UNIQUE(parent_id, line_no)` |
| ledger (append-only) | `id UUID PK`, `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`, `created_by UUID FK→users` |
| link (junction) | `id UUID PK`, `created_at TIMESTAMPTZ NOT NULL DEFAULT now()`, `created_by UUID FK→users` |

<<DB_103>>
### 10.3 Database Constraints and Indexing

| ID | Constraint or index rule |
|---|---|
| IX-01 | Every foreign key column carries a B-tree index (single or leading column of a composite index). |
| IX-02 | Catalog query indexes: `courses(status, category_id, level, published_at DESC)` and trigram GIN indexes on `courses.title_en` and `courses.title_kh` for bilingual partial search. |
| IX-03 | Ordering indexes: `modules(course_id, sort_order)`, `lessons(module_id, sort_order)`, `quiz_questions(quiz_id, sort_order)`. |
| IX-04 | Payment uniqueness: unique indexes on `orders.khqr_ref`, `khqr_transactions.khqr_md5`, `khqr_transactions.bakong_hash`, `bank_transfer_proofs.transfer_ref`. |
| IX-05 | Learning hot path: `UNIQUE(user_id, lesson_id)` on `lesson_progress`, `UNIQUE(user_id, course_id)` on `enrollments` and `certificates`, `UNIQUE(user_id, study_date)` on `study_streak_logs`. |
| IX-06 | Check constraints: `price_usd >= 0`, `amount_usd >= 0`, `passing_score_pct BETWEEN 1 AND 100`, `rating BETWEEN 1 AND 5`, `duration_secs >= 0`, `progress_pct BETWEEN 0 AND 100`. |
| IX-07 | Idempotency: `UNIQUE(update_id)` on `telegram_webhook_events`, `UNIQUE(user_id, scheduled_date)` on `study_reminder_schedules`. |

<<DB_104>>
### 10.4 Transaction Management and Data Integrity

**Transaction boundaries.** Every write endpoint runs inside one SQLAlchemy 2.0 `AsyncSession.begin()` transaction at `READ COMMITTED` with explicit `SELECT ... FOR UPDATE` locks on contested rows.

| Critical Business Action | Rows locked | Atomic writes in same transaction |
|---|---|---|
| Bakong KHQR webhook / sandbox confirm | `orders`, `coupons` (if used) | `orders.status='paid'`, `khqr_transactions.webhook_status='confirmed'`, `enrollments`, `enrollment_events`, `coupons.used_count`, `coupon_redemptions`, `courses.enrolled_count`, `audit_logs`, notification outbox |
| Manual bank proof approval | `bank_transfer_proofs`, `orders` | proof `approved`, order `paid`, `enrollments`, `audit_logs`, Telegram welcome outbox |
| Refund processing | `refunds`, `orders`, `enrollments` | refund `processed`, order `refunded` (if full), enrollment `revoked` (optional), `audit_logs` |
| Quiz submit | `quiz_attempts` (count lock) | `quiz_attempts`, `quiz_attempt_answers`, `lesson_progress` (if passed), `enrollments.progress_pct`, `study_streak_logs`, `certificates` (queued if 100%), `arq_jobs` |
| Lesson progress update | `enrollments`, `lesson_progress`, `users` | `lesson_progress`, `study_streak_logs`, `users.streak_days`, `enrollments.progress_pct`, `certificates` (queued if 100%), `arq_jobs` |
| Numbering sequence allocation | `numbering_sequences` | increments `next_value` returning unique `ORD-...` / `ELMS-...` |

**Optimistic locking.** Editable entities carry `row_version`; mismatched updates return `409 STALE_VERSION`.
**Idempotency.** Checkout, webhook, proof approval, enrollment, certificate generation and Telegram webhook endpoints prevent replay side-effects via `Idempotency-Key` or natural unique keys.

<<ARCH>>
The ELMS platform uses a **4-folder monorepo** (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`) deployed via root `docker-compose.yml`. The backend is a FastAPI modular service layer with an ARQ background worker sharing Redis and PostgreSQL.

### 12.1 Architectural Layer Responsibilities

| Layer | Responsibilities | Technology |
|---|---|---|
| Student Web & Mini App | Mobile-first catalog, course detail, KHQR checkout modal, HLS player, interactive quiz runner, My Learning, Telegram Mini App, public QR verification | `frontend-web/`: Next.js App Router, TypeScript, Tailwind, shadcn/ui, `next-intl`, `Noto Sans Khmer`, `hls.js` |
| Admin & Instructor Console | Executive dashboard, drag-and-drop course builder, MinIO uploader, bilingual quiz editor, KHQR orders, bank proof approval, students, certs, RBAC | `frontend-admin/`: Next.js App Router, TypeScript, Tailwind, shadcn/ui, TanStack Table, Recharts, `next-intl` |
| Edge Proxy | TLS termination, routing (`/api` → backend, `/admin` → frontend-admin, `/` → frontend-web), security headers, rate limits | Nginx |
| REST API Layer | JWT auth, Telegram HMAC login, RBAC enforcement, Pydantic v2 validation, OpenAPI 3.1 docs | `backend/`: FastAPI (Python 3.12+) |
| Core Services Layer | `payment_service.py`, `video_service.py`, `progress_service.py`, `certificate_service.py`, `telegram_service.py` | Pure Python + `Decimal` + SQLAlchemy 2.0 async |
| Integration Adapters | Video HLS (`local_minio`, `cloudflare_stream`, `bunny_net`), Bakong KHQR (`sandbox`, `production`), Telegram Bot API, SMTP | Strategy pattern adapters selected by `integration_configs` |
| Async Worker & Cron | FFmpeg HLS transcoding, WeasyPrint/ReportLab bilingual PDF + QR certificates, daily 19:00 ICT streak nudges, large XLSX exports | ARQ Worker + Redis 7 |
| Persistence & Storage | Relational data, sessions/cache/queue, private videos/HLS/PDFs/slips | PostgreSQL 16+, Redis 7, MinIO / S3 |

### 12.2 Frontend Architecture (`frontend-admin/` & `frontend-web/`)

- Both apps use Next.js App Router with `[locale]` dynamic segments (`/en`, `/km`), `next-intl` message dictionaries (`messages/en.json`, `messages/km.json`), and `Noto Sans Khmer` loaded via `next/font/google`.
- Typed API clients generated directly from FastAPI OpenAPI 3.1 schema prevent contract drift.
- `frontend-web/` initializes `@twa-dev/sdk` gracefully when opened inside Telegram Mini App WebView and falls back to standard mobile web auth in ordinary browsers.
- HLS playback uses `hls.js` on non-Safari browsers with automatic native HLS fallback on iOS Safari.

### 12.3 4-Folder Monorepo Structure

```
ELMS-BMC/
  docker-compose.yml              # postgres, redis, minio, backend, arq-worker, frontend-admin, frontend-web, nginx
  .env.example
  docs/
    SRS.md                        # Generated requirements specification (plus DOCX/PDF)
    ERD.md                        # Entity relationship documentation
    API_CONTRACT.md               # REST API contract overview
    DEPLOYMENT.md                 # Local setup, HLS adapters, Telegram Bot & KHQR sandbox guide
  backend/
    Dockerfile  pyproject.toml  alembic.ini  .env.example
    alembic/versions/             # Initial schema & subsequent migrations
    app/
      main.py  config.py  database.py  security.py
      models/                     # SQLAlchemy 2.0 async models (users, categories, courses, ... certificates)
      schemas/                    # Pydantic v2 Create/Update/Read schemas
      api/v1/                     # REST route modules
      services/
        payment_service.py        # Bakong KHQR generation, webhook & sandbox atomic unlock
        video_service.py          # HLS adapters + short-lived signed URLs
        progress_service.py       # Watch threshold, progress_pct, streaks, ARQ cert gate
        certificate_service.py    # Bilingual PDF (WeasyPrint/ReportLab) + QR code
        telegram_service.py       # Bot webhook, /mycourses, alerts, daily nudges
      adapters/                   # hls_local.py, hls_cloudflare.py, hls_bunny.py, khqr_adapter.py
      workers/                    # ARQ WorkerSettings, certificate task, transcode task, daily cron
      seed.py                     # 1 admin, 1 instructor, 1 student, 2 bilingual courses + quiz
    tests/                        # pytest smoke tests (KHQR unlock, quiz grading, progress, verify)
  frontend-admin/
    Dockerfile  package.json  .env.example
    src/app/[locale]/             # dashboard, courses, quizzes, orders, payments, students, certificates, settings
    src/components/ui/            # shadcn/ui components
    src/lib/api/                  # typed API client
    messages/en.json  messages/km.json
  frontend-web/
    Dockerfile  package.json  .env.example
    src/app/[locale]/             # page.tsx (catalog), courses/[slug], learn/[slug], my-learning, verify/[code]
    src/components/ui/            # shadcn/ui components
    src/components/player/        # mobile-first HLS player & quiz runner
    src/lib/api/                  # typed API client
    messages/en.json  messages/km.json
```

### 12.5 Deployment Architecture

Single-server Docker Compose brings up all 8 containers on an isolated internal Docker bridge network; Nginx is the sole entry point exposing ports 80/443. In production cloud deployments, `video_hls` switches to Cloudflare Stream or Bunny.net, PostgreSQL uses managed WAL backups, and `backend` / `arq-worker` scale horizontally.

<<UI_141>>
### 14.1 Design System, Navigation and Wireframes

Both Next.js frontends share a cohesive slate/navy/sky design token palette, crisp typography pairing Inter/Calibri with **Noto Sans Khmer**, clear status badges, accessible touch targets (`>= 44 px` on mobile), and instant EN/ខ្មែរ language switching.

**Navigation groups:**

<<UI_SIDEBAR>>

<<API_INTRO>>
### 15.1 API Conventions and Standards

- **Base URL:** `/api/v1` (OpenAPI 3.1 served at `/api/v1/openapi.json` and Swagger UI in non-production environments).
- **Authentication:** `Authorization: Bearer <access_jwt>` for protected routes; Telegram Mini App exchanges `initData` at `POST /api/v1/auth/telegram-login`; public routes marked explicitly in tables below.
- **Response envelope:** Paginated lists return `{ "items": [...], "total": int, "page": int, "page_size": int }`. Monetary amounts serialize as **strings** (e.g. `"41.65"`, `"170800"`) to avoid IEEE-754 rounding drift.
- **Idempotency:** Endpoints marked `Idempotency-Key` cache responses in Redis/DB for 24 hours.
- **Errors:** Consistent JSON `{ "code": "ERROR_CODE", "message": "...", "details": {...}, "request_id": "..." }`.

<<API_EXAMPLES>>
### 15.26 Representative Request and Response Examples

**Bakong KHQR Checkout (`POST /api/v1/orders/checkout`)**
```json
// Request
{ "course_id": "a7f2c900-1111-4000-8000-000000000001", "coupon_code": "KHMER15", "payment_method": "khqr", "currency": "KHR" }
// Response 201 Created
{
  "order_id": "b1c2d3e4-2222-4000-8000-000000000105",
  "doc_no": "ORD-2026-000105",
  "status": "pending",
  "subtotal_usd": "49.0000",
  "discount_usd": "7.3500",
  "tax_usd": "0.0000",
  "amount_usd": "41.6500",
  "exchange_rate": "4100.00000000",
  "amount_khr": "170800",
  "rounding_diff_khr": "35",
  "khqr_ref": "MD5-8F29AC10E4B2",
  "qr_payload": "00020101021229...6304ABCD",
  "expires_at": "2026-12-31T08:15:00Z"
}
```

**Short-Lived Signed HLS Playback URL (`GET /api/v1/videos/{lesson_id}/playback-url`)**
```json
// Response 200 OK
{
  "lesson_id": "c4d5e6f7-3333-4000-8000-000000000012",
  "provider": "local_minio",
  "hls_url": "https://cdn.academy.local/hls/crs-001/l1-2/master.m3u8?token=eyJ...&exp=1798705800",
  "expires_in_secs": 900,
  "is_preview": false,
  "resume_secs": 312
}
```

**Quiz Submission (`POST /api/v1/quizzes/{quiz_id}/submit`)**
```json
// Request
{ "attempt_id": "d8e9f0a1-4444-4000-8000-000000000020", "answers": { "q1": 1, "q2": 0, "q3": 2, "q4": 1, "q5": 3, "q6": 0, "q7": 2, "q8": 1, "q9": 0, "q10": 1 } }
// Response 200 OK
{
  "attempt_id": "d8e9f0a1-4444-4000-8000-000000000020",
  "correct_count": 8,
  "total_questions": 10,
  "score_pct": "80.00",
  "passed": true,
  "lesson_completed": true,
  "course_progress_pct": "100.00",
  "certificate_queued": true,
  "certificate_code": "ELMS-2026-000142"
}
```

**Public Certificate Verification (`GET /api/v1/public/verify/ELMS-2026-000142`)**
```json
// Response 200 OK
{
  "verified": true,
  "status": "issued",
  "certificate_code": "ELMS-2026-000142",
  "student_name": "Rithy Nhem",
  "course_title_en": "Full-Stack Web Development with Python & Next.js",
  "course_title_kh": "ការអភិវឌ្ឍន៍គេហទំព័រ Full-Stack ជាមួយ Python និង Next.js",
  "issued_at": "2026-12-29T10:15:30Z",
  "issuer": "ICT BMC Digital Academy"
}
```

<<RBAC_EXTRA>>
### 16.3 Record Scope Enforcement

| Role | `record_scope` | Access boundary |
|---|---|---|
| Super Admin / Academy Admin / Finance / Content Moderator / Support | `all` | Full module visibility subject to permission letters |
| Instructor (`users.role = 'instructor'`) | `assigned` | Only courses where `courses.instructor_id = me` OR present in `course_instructors`, plus related lessons, quizzes, Q&A, attempts and payouts. Unassigned IDs return `404`. |
| Student (`users.role = 'student'`) | `own` | Only own orders, enrollments, progress, notes, quiz attempts, certificates, tickets and Telegram link. Other users' IDs return `404`. |

### 16.4 Field-Level Security

- `users.hashed_password`, `users.mfa_secret_encrypted`, `integration_configs.secrets_encrypted`, and `instructor_profiles.bank_details_encrypted` are **never** serialized in API responses.
- `quiz_questions.correct_option_index`, `explanation_en`, and `explanation_kh` are omitted from student responses until an attempt is submitted.
- `lessons.video_url_or_key` and raw MinIO bucket keys are omitted from public catalog and student APIs; students receive only expiring signed playback URLs.

### 16.5 Segregation of Duties (SoD)

- A user submitting a manual bank transfer proof cannot approve their own proof.
- Instructors cannot approve their own payouts or modify academy exchange rates/tax codes.
- Sandbox payment confirmation endpoint is restricted strictly to `mode = 'sandbox'` and never available in production.

<<VALIDATION>>
Input validation runs twice: **Zod** on Next.js clients for immediate UX feedback, and **Pydantic v2** (`extra="forbid"`) + domain rules on FastAPI as the authoritative gate.

| Rule ID | Field / Entity | Validation Rule | Error Code |
|---|---|---|---|
| VR-01 | `users.email` | Valid RFC 5322 email, lowercase normalized, unique | `409 DUPLICATE_EMAIL` / `422` |
| VR-02 | `users.phone` | Cambodian formats normalized to E.164 (`+855...`), 8–9 digits after prefix | `422 INVALID_PHONE` |
| VR-03 | `courses.slug` | Lowercase ASCII `[a-z0-9-]+`, 3–140 chars, unique | `409 DUPLICATE_SLUG` |
| VR-04 | `courses` publish | Non-empty `_en` and `_kh` titles/summaries, `>= 1` module, `>= 1` lesson, ready video assets | `422 BILINGUAL_TEXT_REQUIRED` / `COURSE_INCOMPLETE` |
| VR-05 | `courses.price_usd` | `>= 0.0000`; must equal `0` when `is_free = TRUE`, `> 0` when FALSE | `422 INVALID_PRICE` |
| VR-06 | `lessons.is_free_preview` | Must be `FALSE` when `type = 'quiz'` | `422 INVALID_PREVIEW_TYPE` |
| VR-07 | `quiz_questions` | 2–6 bilingual `{en, kh}` options; `0 <= correct_option_index < len(options)` | `422 INVALID_QUESTION` |
| VR-08 | `orders.amount_usd` | Computed strictly by backend; client values ignored | — |
| VR-09 | `coupons` | Uppercase code, `valid_from <= now <= valid_until`, `used_count < max_uses` | `422 COUPON_INVALID` |
| VR-10 | `bank_transfer_proofs.transfer_ref` | Non-empty, unique across submissions | `409 DUPLICATE_REFERENCE` |
| VR-11 | `refunds.amount_usd` | `> 0` and `<= paid_remaining` | `422 REFUND_EXCEEDS_PAID` |
| VR-12 | Media uploads | Magic-byte MIME allow-list (MP4/MOV <= 2 GB, PDF <= 50 MB, IMG <= 10 MB) | `422 INVALID_FILE_TYPE` / `413` |
| VR-13 | `telegram_login.initData` | Valid HMAC-SHA256 signature and `auth_date` within 300 s | `401 INVALID_TELEGRAM_SIGNATURE` |

<<ERRORS>>
All API errors use a consistent structured JSON body: `{ "code": "...", "message": "...", "details": {}, "request_id": "..." }`.

| HTTP Status | Error Code | Trigger Condition |
|---|---|---|
| 400 | `INVALID_RESET_TOKEN` | Expired or malformed password reset token |
| 401 | `AUTH_INVALID_CREDENTIALS` | Wrong email or password (generic message) |
| 401 | `TOKEN_REUSED` | Rotated refresh token presented again; family revoked |
| 401 | `INVALID_TELEGRAM_SIGNATURE` | Bad HMAC or stale `auth_date` on Telegram Mini App login |
| 403 | `PERMISSION_DENIED` | Authenticated user lacks required RBAC permission |
| 403 | `NOT_ENROLLED` | Unenrolled request for protected HLS URL, worksheet, or review |
| 404 | `CERTIFICATE_NOT_FOUND` | Unknown `certificate_code` on public verification page |
| 409 | `ALREADY_ENROLLED` | Duplicate enrollment attempt for same `(user_id, course_id)` |
| 409 | `MAX_ATTEMPTS_EXCEEDED` | Quiz attempt limit reached |
| 409 | `QUIZ_TIME_EXPIRED` | Quiz submission past `time_limit_mins + 30 s grace` |
| 409 | `STALE_VERSION` | Optimistic locking `row_version` mismatch |
| 409 | `INVALID_STATE` | Disallowed document transition (Appendix H) |
| 422 | `BILINGUAL_TEXT_REQUIRED` | Missing English or Khmer text on publish |
| 422 | `COUPON_INVALID` | Expired, inactive or exhausted coupon |
| 423 | `ACCOUNT_LOCKED` | 5 failed logins within 15 minutes |
| 429 | `RATE_LIMITED` | Exceeded Redis per-user or per-IP rate limit |

<<SEC_INTRO>>
Security controls align to **OWASP ASVS 5.0 Level 2** and **OWASP Top 10:2025**. Key attack surfaces specific to ELMS — short-lived HLS video URL sharing, Bakong KHQR webhook spoofing/replay, Telegram Mini App `initData` forgery, quiz answer leakage, and public certificate enumeration — have dedicated defenses below.

<<RPT_INTRO>>
ELMS provides **24 operational, financial, learning, quiz, streak, video, certificate, payout, and technical reports** accessible in `frontend-admin/`. Standard reports render in `<= 4 s`; exports exceeding **5,000 rows** run asynchronously via the ARQ worker returning a signed download URL.

<<INTEGRATION>>
### 21.1 External Integrations & Adapter Architecture

| INT ID | System / Service | Purpose | Protocol / Auth | Mode / Fallback |
|---|---|---|---|---|
| INT-01 | MinIO / AWS S3 | Private object storage for raw MP4s, HLS `.m3u8` segments, PDF worksheets, bank slips and generated certificate PDFs | S3 API (HMAC V4 presigned URLs) | Local MinIO container in Docker Compose |
| INT-02 | Local FFmpeg HLS Adapter | Transcodes raw MP4 uploads into adaptive 360p/720p/1080p `.m3u8` playlists inside ARQ worker | Subprocess CLI inside `arq-worker` | Default local dev mock mode |
| INT-03 | Cloudflare Stream / Bunny.net | Optional production managed HLS transcoding, edge CDN and signed token playback | REST API + Signed URL Tokens | Activated via `integration_configs` without schema change |
| INT-04 | Bakong KHQR / Participating Bank | EMVCo QR generation, payment verification polling and instant unlock webhook | REST + HTTPS webhook signature | `sandbox_khqr` mock mode with instant Simulate Paid endpoint |
| INT-05 | Telegram Bot API | Outbound EN/KH enrollment, quiz, certificate, and daily 19:00 ICT streak nudges; inbound `/mycourses` commands | HTTPS Bot API + `X-Telegram-Bot-Api-Secret-Token` | Optional local dry-run logging when token absent |
| INT-06 | Telegram Mini Apps (WebApp) | Embedded mobile learning portal inside Telegram Messenger | `initData` HMAC-SHA256 validation | Graceful web fallback in regular browsers |
| INT-07 | SMTP / Transactional Email | Welcome emails, password reset tokens, PDF receipts and certificate links | SMTP TLS (e.g. SES, Mailgun, Postmark) | Mailpit/console log in local dev |
| INT-08 | Accounting System Export | Daily balanced journal summary export (CSV/XLSX/API) per Appendix F | REST / Scheduled file export | Manual XLSX download |
| INT-09 | SMS Gateway (Optional) | Optional fallback OTP or critical payment confirmation for non-Telegram learners | HTTPS REST API | Disabled by default |

<<AC_INTRO>>
Every functional requirement (`FR-NNN`) maps 1:1 to a measurable functional acceptance criterion (`AC-NNN`) below, and every NFR/SEC requirement maps to a verification criterion in Section 22.2. Verification executes through automated `pytest` smoke/integration suites, Playwright E2E flows, and manual UAT sign-off.

<<TS_INTRO>>
The Given-When-Then scenarios below exercise positive flows, negative/security boundaries, exact decimal calculations, timezone edge cases, and concurrency races (duplicate KHQR webhooks, simultaneous certificate numbering). Each acceptance criterion in Section 22 also executes as acceptance test case `AT-NNN`.

<<PHASES>>
### 24.1 Phased Implementation Roadmap

| Phase | Duration (est.) | Modules & Scope | Exit Criteria |
|---|---|---|---|
| **Phase 1 — Foundation & Authoring** | Weeks 1–3 | Monorepo + `docker-compose.yml`, Alembic initial schema, seed script, IAM/RBAC, Academy Settings, Catalog, Course Builder, MinIO upload & local FFmpeg HLS adapter | `pytest` migration & RBAC checks pass; admin creates bilingual course with HLS video |
| **Phase 2 — Payments & Learning Loop** | Weeks 4–6 | Bakong KHQR adapter (sandbox + webhook), free enroll, manual bank proofs, Enrollments, HLS Player, Progress & `Asia/Phnom_Penh` Streaks, Quizzes, Admin Dashboard | Smoke tests pass for atomic KHQR unlock, signed HLS expiry, quiz grading & streak rollover |
| **Phase 3 — Certificates, Telegram & Reporting** | Weeks 7–9 | ARQ bilingual PDF+QR certificates, public `/[locale]/verify/[code]`, Telegram Bot `/mycourses` + Mini App auth + daily nudges, 24 Reports, optional M11 Instructor Payouts | Employer verifies QR certificate with crisp Khmer font; daily cron verified with zero duplicates |
| **Phase 4 — Engagement & Hardening** | Weeks 10–11 | Optional M12 announcements/FAQs/support tickets, load testing, OWASP ASVS L2 & ZAP baseline scan, Khmer native editorial review | Performance targets & security gates met; critical CVEs = 0 |
| **Phase 5 — Production Go-Live** | Week 12 | Switch Bakong KHQR to production, optional Cloudflare Stream/Bunny.net cutover, backups & restore drill, staff training, `DEPLOYMENT.md` sign-off | Pilot launch live with monitoring & rollback plan |

<<RISKS>>
### 25.1 Risks and Mitigation Register

| Risk ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| RK-01 | Unauthorized video downloading or link sharing | Medium | High | Short-lived 900 s signed HLS URLs, private MinIO buckets, token audit logging, optional IP binding |
| RK-02 | Duplicate or spoofed Bakong KHQR webhooks | Low | Critical | Cryptographic signature check, `SELECT FOR UPDATE`, exact amount/currency verification, unique `khqr_ref`, amount-mismatch alert |
| RK-03 | Broken Khmer glyphs in PDF certificates | Medium | High | Embed `Noto Sans Khmer` TTF directly in WeasyPrint/ReportLab container image; automated visual regression test on Khmer sample text |
| RK-04 | Slow mobile buffering on provincial 3G/4G networks | High | Medium | Adaptive HLS 360p/720p/1080p ladder; easy cutover to Cloudflare Stream / Bunny.net SEA edge CDN |
| RK-05 | Heavy FFmpeg CPU load starving API container | Medium | Medium | Isolate transcoding inside separate `arq-worker` container with concurrency limit and resource quotas |
| RK-06 | Tax misclassification of digital courses in Cambodia | Medium | Medium | Configurable `tax_codes` (`NT` vs `VAT10`); obtain written sign-off from Cambodian tax adviser before go-live (OD-02) |
| RK-07 | Telegram Bot blocked by students or rate-limited | Medium | Low | Detect HTTP 403 blocks to deactivate `telegram_links`; throttle ARQ cron <= 30 msg/sec; keep email fallback active |
| RK-08 | Timezone drift breaking midnight study streaks | Low | Medium | Store all timestamps in UTC, convert explicitly to `Asia/Phnom_Penh` inside `progress_service.py` with boundary unit tests |

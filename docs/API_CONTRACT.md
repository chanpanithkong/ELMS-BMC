# API Contract — ICT BMC ELMS (`/api/v1`)

Base URL: `http://localhost:8000/api/v1` (interactive OpenAPI 3.1 docs at `/docs`).

## Conventions
- **Authentication:** `Authorization: Bearer <access_jwt>` (15-min TTL) + rotating refresh token. Telegram Mini App exchanges signed `initData` via `POST /api/v1/auth/telegram-login`.
- **Money Serialization:** Decimal strings (`"49.0000"`, `"170800"`) — never floating point.
- **Error Envelope:** `{ "code": "ERROR_CODE", "message": "...", "details": {}, "request_id": "..." }`.

## Key Endpoint Groups

| Group | Method & Path | Access | Notes |
|---|---|---|---|
| Health | `GET /health/live`, `GET /health/ready` | Public | Probes PostgreSQL & Redis |
| System | `GET /api/v1/system/health` | Admin | Row counts, sequences, MinIO, Redis, `PG_BACKUP` status |
| Storefront | `GET /api/v1/public/storefront` | Public | Zero-PII live categories, featured courses, active coupons, stats |
| Auth | `POST /api/v1/auth/login`, `/register`, `/telegram-login`, `/refresh`, `/logout`, `GET /me`, `/mfa/*` | Public/Auth | Argon2id, lockout (5 fails/15m), TOTP 2FA |
| Catalog | `GET /api/v1/catalog`, `GET /api/v1/catalog/{slug}`, `GET /api/v1/categories` | Public | Bilingual EN/KH + dual USD/KHR pricing |
| Curriculum | `CRUD /api/v1/courses`, `/modules`, `/lessons`, `POST /courses/{id}/publish`, `/reorder` | Admin/IN | Enforces EN/KH titles + completeness gate |
| Media/HLS | `POST /api/v1/media/assets/upload`, `POST /media/assets/{id}/transcode`, `GET /videos/{lesson_id}/playback-url` | Auth/Preview | Magic-byte check, 900 s signed HLS URL, local `.m3u8` stream route |
| Quizzes | `CRUD /api/v1/quizzes`, `/quizzes/questions`, `POST /quizzes/{id}/start`, `/submit` | Auth/IN | Strips `correct_option_index` until submit; server auto-grading |
| Checkout | `POST /api/v1/orders/checkout`, `GET /payments/khqr/{order_id}/payload`, `POST /payments/khqr/webhook`, `POST /payments/khqr/{order_id}/sandbox-confirm` | Auth/HMAC | Atomic unlock inside one DB transaction |
| Bank Proofs | `POST /api/v1/payments/bank-proofs`, `POST /{id}/approve`, `POST /{id}/reject` | ST/FN | Duplicate ref check + approval unlocks course |
| Refunds | `POST /api/v1/payments/refunds`, `/{id}/approve`, `/{id}/process` | FN/SA | Optional enrollment revocation |
| Enrollments | `GET /api/v1/enrollments`, `POST /enroll`, `POST /{id}/revoke`, `GET /students` | Admin/IN | Unique `(user_id, course_id)` |
| Learning | `GET /api/v1/learning`, `POST /learning/progress`, `GET /learning/streak`, `CRUD /notes`, `/discussions` | ST | 90% auto-complete, `Asia/Phnom_Penh` streaks, ARQ cert gate |
| Certificates | `GET /api/v1/certificates`, `POST /generate`, `GET /{id}/pdf`, `POST /{id}/revoke` | Auth/Admin | Bilingual ReportLab PDF + QR code |
| Verify | `GET /api/v1/public/verify/{certificate_code}` | Public | Employer-friendly authenticity check + salted IP hash log |
| Telegram | `POST /api/v1/telegram/webhook`, `POST /links`, `POST /reminders/send-nudges` | Secret/Auth | `/mycourses`, `/streak`, daily 19:00 ICT cron |
| Dashboard | `GET /api/v1/dashboard/summary?period=TODAY\|7D\|MTD\|YTD` | Admin/IN | KPIs, revenue trend, status donut, top courses |
| Reports | `GET /api/v1/reports/catalogue`, `POST /reports/run`, `GET /reports/journal` | Admin/FN | 24 reports, PDF & `.xlsx`, balanced journal |
| IAM & Settings | `CRUD /users`, `/roles`, `/settings`, `/exchange-rates`, `/tax-codes`, `/integrations`, `GET /audit-logs`, `POST /audit-logs/verify` | SA/AD/FN | 3-view RBAC matrix & hash-chain verification |

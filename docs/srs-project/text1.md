<<DOC_CONTROL>>
This section defines document ownership, review authorities, distribution, and change control for the **ICT BMC E-Learning Management System (ELMS)** SRS. No approvals have been granted; every approval field is **Pending Approval**.

### 2.1 Document Ownership

| Item | Specification |
|---|---|
| Document identifier | ICTBMC-ELMS-SRS-2026-001 |
| Document owner | ICT BMC — Enterprise Software Engineering Division (named owner TBD) |
| Prepared by | ICT BMC Enterprise Software Engineering Division (draft prepared with AI assistance; requires human review) |
| Document status | Draft for Stakeholder Review |
| Classification | CONFIDENTIAL — For Authorized Engineering, Executive and Client Stakeholders Only |
| Standard followed | ISO/IEC/IEEE 29148:2018 (requirements engineering — software requirements specification content) |
| Storage location | `docs/` inside the ELMS-BMC 4-folder monorepo (source of truth for requirement IDs) |
| Scope model | Single-brand academy platform (not multi-tenant SaaS or open marketplace) |

### 2.2 Review Authority and Approval Matrix

| Role | Responsibility in this document | Name | Decision | Date |
|---|---|---|---|---|
| Executive Sponsor (ICT BMC) | Approves scope, phases and commercial assumptions | TBD | Pending Approval | — |
| Product Owner | Owns requirement priorities (M/O) and acceptance | TBD | Pending Approval | — |
| Solution Architect | Approves 4-folder monorepo, DB schema, HLS/KHQR adapters and API contracts | TBD | Pending Approval | — |
| Academic / Curriculum Lead | Reviews course builder, quizzes, streaks and bilingual certificate rules | TBD | Pending Approval | — |
| Cambodian Tax & Legal Adviser (external) | Confirms VAT treatment (NT vs VAT10) and privacy obligations (Section 9.2, Appendix M) | TBD | Pending Review | — |
| Security Lead | Approves JWT, MFA, Telegram HMAC, KHQR webhook and signed HLS token controls | TBD | Pending Approval | — |
| QA Lead | Approves acceptance criteria and Given-When-Then scenarios | TBD | Pending Approval | — |

### 2.3 Distribution

| Audience | Purpose | Copy type |
|---|---|---|
| ICT BMC executives and academy directors | Scope, localization and phased delivery decisions | Controlled PDF |
| Engineering (backend, frontend-admin, frontend-web, DevOps, QA) | Implementation of `backend/`, `frontend-admin/`, `frontend-web/`, `docs/` | Controlled DOCX/PDF + registry zip |
| External tax/legal adviser | Review of VAT, invoice and data privacy items | Relevant extracts only |

### 2.4 Engineering Change Control

1. Any change to a baselined requirement is raised as a Change Request (`CR-ELMS-NNN`) describing affected IDs, rationale, schema/API/UI/test impact, and schedule impact.
2. The Product Owner and Solution Architect assess the CR within 5 working days; tax or payment changes require Finance and tax adviser sign-off.
3. Approved CRs increment the minor version (1.1, 1.2 …); major scope expansions (e.g. multi-tenancy or open marketplace) increment the major version.
4. Requirement IDs are never reused or renumbered after baseline; withdrawn requirements remain listed as "Withdrawn".
5. Appendix B (RTM) and Appendix N (QC summary) are regenerated for every release.

<<REVISION>>
| Version | Date | Author | Description | Status |
|---|---|---|---|---|
| 1.0 | 31 December 2026 | ICT BMC Enterprise Software Engineering Division | Initial complete draft SRS for the single-brand Cambodia E-Learning Management System (ELMS), covering all 4 monorepo folders, 12 core brief tables + supporting tables, Bakong KHQR, HLS streaming adapters, ARQ QR certificates, Telegram Mini App and bilingual EN/KH UX. | Draft — Pending Approval |

<<INTRO>>
### 5.1 Purpose

This Software Requirements Specification (SRS) defines the complete functional, non-functional, data, API, UI, security, integration, and localization requirements for the **ICT BMC E-Learning Management System (ELMS)** — a focused, production-ready, single-brand e-learning platform (similar to Coursera/edX) tailored for the Kingdom of Cambodia. It provides an authoritative blueprint for architects, developers, QA engineers, and AI coding agents implementing the 4-folder monorepo (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`).

### 5.2 Scope

ELMS delivers 16 modules (Section 6.2) serving a **single-brand digital academy** where instructors are assigned to academy courses. It explicitly excludes multi-tenant SaaS tenancy and open self-service third-party marketplaces in v1.0.

**In scope:**
- Bilingual **English (en) and Khmer (km)** interfaces via `next-intl` `[locale]` routing and `Noto Sans Khmer` font across web, admin, Telegram messages, and PDF certificates.
- Dual-currency **USD & KHR** pricing stored in base USD with configurable `exchange_rate` and KHR 100 cash rounding.
- Adaptive **HLS (`.m3u8`) video streaming** with short-lived signed playback URLs behind an adapter supporting Cloudflare Stream, Bunny.net, and local MinIO + FFmpeg mock mode.
- **Bakong KHQR** payment adapter (with sandbox/mock mode) for atomic instant course unlock, plus free enrollment and manual bank transfer slip verification.
- **Interactive bilingual MCQ quizzes**, daily **Asia/Phnom_Penh study streaks**, and **ARQ background worker** jobs for async bilingual PDF certificates with QR codes and daily study-streak reminders.
- **Telegram Bot & Mini App** integration (`initData` HMAC login, `/mycourses` command, welcome/quiz/certificate alerts, daily nudges).
- **Public Certificate Verification** (`/[locale]/verify/[code]`) for employers.
- Optional modules: **M11 Instructor Management & Payouts** and **M12 Student Engagement & Announcements**.

**Out of scope for v1.0:** multi-tenant SaaS white-labeling; open public instructor self-registration marketplace; native iOS/Android app-store binaries (covered by mobile-first web + Telegram Mini App); live video conferencing classrooms (Zoom/Meet integration); DRM hardware-backed Widevine/FairPlay encryption; statutory general ledger accounting (balanced daily journal export provided in Appendix F).

### 5.3 Definitions, Acronyms and Abbreviations

| Term | Definition |
|---|---|
| ABR | Adaptive Bitrate Streaming (e.g. HLS 360p/720p/1080p) |
| ARQ | Asyncio Redis Queue — Python background job worker and cron scheduler |
| ELMS | E-Learning Management System (single-brand digital academy) |
| EMVCo / KHQR | Cambodia's national QR payment standard operated via NBC Bakong |
| HLS | HTTP Live Streaming (`.m3u8` master/media playlists and `.ts`/`.m4s` segments) |
| ICT | Indochina Time (`Asia/Phnom_Penh`, UTC+7) |
| initData | Signed query payload provided by Telegram WebApp to authenticate Mini App users |
| JWT | JSON Web Token used for stateless short-lived API authentication |
| KHR / USD | Cambodian Riel (`៛`) / United States Dollar (`$`) |
| M / O | Priority: Mandatory for core release / Optional enhancement module |
| MFA / TOTP | Multi-factor authentication / Time-based one-time password |
| MinIO | S3-compatible self-hosted object storage used for videos, HLS playlists, slips and PDFs |
| next-intl | Internationalization library providing `[locale]` routing for Next.js App Router |
| QR Code | Two-dimensional barcode linking to `/[locale]/verify/[certificate_code]` |
| RBAC | Role-based access control enforced on backend API routes |
| ខ្មែរ | "Khmer" — native label displayed in the language switcher |

### 5.4 References

| Ref | Document | Use in this SRS |
|---|---|---|
| R1 | ISO/IEC/IEEE 29148:2018 Systems and software engineering — Life cycle processes — Requirements engineering | SRS structure, quality criteria and traceability |
| R2 | ELMS Architectural Project Brief (provided in user request, Sections 1–5) | Monorepo layout, 12 core tables, 5 backend services, frontend portals and integrations |
| R3 | National Bank of Cambodia — Bakong KHQR Specification | EMVCo QR payload and payment confirmation semantics |
| R4 | Telegram Bot API & Telegram Mini Apps (WebApps) Documentation | Webhook secret header, `/mycourses` commands and `initData` HMAC-SHA256 validation |
| R5 | Apple HLS Authoring Specification (RFC 8216) | Adaptive `.m3u8` streaming playlists and segments |
| R6 | General Department of Taxation (Cambodia) — tax.gov.kh | VAT context (rates configurable; adviser to confirm) |
| R7 | OWASP ASVS 5.0 Level 2 & OWASP Top 10:2025 | Security verification baseline |
| R8 | WCAG 2.2 (W3C Recommendation) | Accessibility standard for both Next.js apps |
| R9 | Unicode Standard Khmer block (U+1780–U+17FF) & Noto Sans Khmer | Khmer typography in UI and PDF certificates |

<<OVERALL_INTRO>>
### 6.1 Product Perspective

ELMS is a greenfield, self-contained **single-brand e-learning platform** designed by ICT BMC for the Cambodian digital education market. It replaces fragmented Telegram file groups, manual spreadsheets, and unverified PDF certificates with a cohesive Coursera/edX-style learning experience tailored to local payment rails (Bakong KHQR, ABA/ACLEDA/Wing slips), local messaging (Telegram Bot & Mini App), bilingual content (English/Khmer), and local bandwidth constraints (adaptive HLS 360p/720p/1080p).

The platform uses a **4-folder monorepo** (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`) orchestrated via root `docker-compose.yml` containing PostgreSQL 16+, Redis 7, MinIO/S3, FastAPI backend, ARQ worker, Next.js admin console, Next.js student portal, and Nginx reverse proxy.

<<OVERALL_REST>>
### 6.3 User Classes and Characteristics

<<USER_CLASSES>>

### 6.4 Operating Environment

- **Backend & Worker:** Linux Docker containers running Python 3.12+, FastAPI, SQLAlchemy 2.0 (asyncpg), Alembic, Pydantic v2, ARQ, FFmpeg (local mock mode), WeasyPrint/ReportLab (with `Noto Sans Khmer`), and MinIO/S3 client SDK.
- **Data Stores:** PostgreSQL 16+ (primary relational store), Redis 7 (cache, rate limiter, ARQ queue), MinIO or AWS S3-compatible object storage.
- **Frontends:** Node.js 20+ running two Next.js (App Router, TypeScript) applications — `frontend-admin/` (desktop/tablet) and `frontend-web/` (mobile-first web & Telegram Mini App WebView) — styled with Tailwind CSS, shadcn/ui, `next-intl`, and `Noto Sans Khmer`.
- **Client Devices:** Android/iOS smartphones (360 px+) inside mobile browsers or Telegram Mini App, tablets, and desktop browsers (Chrome, Safari, Edge, Firefox latest 2 versions).

### 6.5 Design and Implementation Constraints

1. Single-brand academy architecture — no `tenant_id` multi-tenancy or open marketplace seller onboarding in v1.0.
2. Exact monetary arithmetic using PostgreSQL `NUMERIC(18,4)` and Python `Decimal`; `FLOAT`/`REAL`/`DOUBLE` strictly prohibited.
3. Base prices stored in USD; KHR derived dynamically from `exchange_rates` and rounded to 100 KHR (`ROUND_HALF_UP`).
4. Raw MinIO video keys must never be exposed directly to student browsers; playback requires short-lived signed HLS URLs.
5. Sandbox Bakong KHQR confirmation endpoint must be hard-disabled when running in `production` mode.
6. All Khmer PDF certificates must embed `Noto Sans Khmer` so complex Khmer subscripts render identically across OS viewers.

### 6.6 Assumptions and Dependencies

- ICT BMC Digital Academy obtains a participating Bakong/PSP merchant account before switching `khqr` adapter from `sandbox` to `production`.
- Telegram Bot token and webhook secret are provisioned via `@BotFather` before enabling live notifications and Mini App login.
- Local development uses MinIO + FFmpeg mock mode; production deployments may switch to Cloudflare Stream or Bunny.net CDN for global/SEA edge caching.
- Tax classification for online courses (`NT` 0% vs `VAT10` 10% B2B) will be confirmed by a licensed Cambodian tax adviser prior to go-live (Appendix M).

<<FR_INTRO>>
Functional requirements are grouped by the 16 ELMS modules (`M01`–`M16`). Every mandatory requirement (`M`) uses **"The system shall …"** and maps to verifiable acceptance criteria (`AC-NNN`, Section 22), API endpoints (Section 15), database tables (Section 10.2), business rules (Section 8), and UI screens (Section 14). Optional requirements (`O`) are scoped to Modules M11/M12 or Phase 4/5 enhancements.

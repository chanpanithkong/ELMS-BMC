# 2. Document Control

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

# 3. Revision History

| Version | Date | Author | Description | Status |
|---|---|---|---|---|
| 1.0 | 31 December 2026 | ICT BMC Enterprise Software Engineering Division | Initial complete draft SRS for the single-brand Cambodia E-Learning Management System (ELMS), covering all 4 monorepo folders, 12 core brief tables + supporting tables, Bakong KHQR, HLS streaming adapters, ARQ QR certificates, Telegram Mini App and bilingual EN/KH UX. | Draft — Pending Approval |

[[TOC]]
# 5. Introduction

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

# 6. Overall Description

### 6.1 Product Perspective

ELMS is a greenfield, self-contained **single-brand e-learning platform** designed by ICT BMC for the Cambodian digital education market. It replaces fragmented Telegram file groups, manual spreadsheets, and unverified PDF certificates with a cohesive Coursera/edX-style learning experience tailored to local payment rails (Bakong KHQR, ABA/ACLEDA/Wing slips), local messaging (Telegram Bot & Mini App), bilingual content (English/Khmer), and local bandwidth constraints (adaptive HLS 360p/720p/1080p).

The platform uses a **4-folder monorepo** (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`) orchestrated via root `docker-compose.yml` containing PostgreSQL 16+, Redis 7, MinIO/S3, FastAPI backend, ARQ worker, Next.js admin console, Next.js student portal, and Nginx reverse proxy.

[[FIG:context|System context of the E-Learning Management System]]
### 6.2 Product Functions Summary

The ELMS consists of 16 modules. The dependency column lists modules whose services or data the module requires; the phase column refers to Section 24.

| Module ID | Module Name | Required Capabilities | Depends on | Phase | Type | FRs |
|---|---|---|---|---|---|---|
| M01 | Dashboard & Analytics Overview | Executive KPIs (students, enrollments, USD/KHR revenue, completion rates), charts, top courses, recent orders and alerts | CAT, ORD, ENR, LRN, CRT | 2 | Core | 7 |
| M02 | Course Catalog & Categories | Categories, tags, bilingual course master, prerequisites, ratings/reviews, public catalog filtering and search | ADM, INS | 1 | Core | 9 |
| M03 | Curriculum & Course Builder | Modules, lessons (video, article, quiz, download), drag-and-drop ordering, free previews, bilingual notes, versioning | CAT, VID | 1 | Core | 9 |
| M04 | Video Streaming & Media Management | MinIO/S3 uploads, HLS (.m3u8) adapter (Cloudflare Stream, Bunny.net, local FFmpeg), signed expiring playback URLs, watch telemetry | CUR, ADM | 1 | Core | 7 |
| M05 | Quizzes & Assessments | Quiz definitions, bilingual MCQ editor, answer explanations, timer, max attempts, server-side auto-grading | CUR, ENR | 2 | Core | 7 |
| M06 | Orders, Pricing & Bakong KHQR Payments | USD/KHR orders, coupons, Bakong KHQR generation & webhook/sandbox confirmation, manual bank transfer proofs, refunds | CAT, ADM, NTF | 2 | Core | 9 |
| M07 | Enrollments & Student Management | Atomic enrollment unlock, manual enrollment, student profiles, cohorts, revocation, enrollment event history | ORD, IAM | 2 | Core | 5 |
| M08 | Learning Player, Progress & Study Streaks | Mobile-first lesson player, resume position, completion tracking, progress_pct calculation, daily Asia/Phnom_Penh streaks, notes/bookmarks/Q&A | CUR, VID, QIZ, ENR | 2 | Core | 8 |
| M09 | Certificates & Public QR Verification | ARQ async bilingual PDF certificate generation with QR code, unique code verification page, template management, revocation | LRN, QIZ, NTF | 3 | Core | 5 |
| M10 | Telegram Bot & Mini App Integration | Account linking, Mini App initData HMAC auth, webhook handler, /mycourses command, enrollment/quiz/certificate alerts, daily streak nudges | IAM, ENR, LRN, CRT | 3 | Core | 5 |
| M11 | Instructor Management & Payouts | Instructor profiles, multi-instructor course assignments, revenue share calculation, payout batches and statements | CAT, ORD, IAM | 3 | Optional | 4 |
| M12 | Student Engagement & Announcements | Course announcements, read tracking, FAQs, student support tickets and threaded replies | ENR, NTF | 4 | Optional | 3 |
| M13 | Reports & Learning Analytics | Operational, revenue, KHQR settlement, completion, quiz, streak, video, certificate and payout reports with XLSX/PDF export | All transactional modules | 3 | Core | 3 |
| M14 | Identity, Users & RBAC | Email/password and Telegram Mini App auth, JWT + rotating refresh tokens, MFA, users, configurable roles, permissions, sessions, audit log | ADM | 1 | Core | 8 |
| M15 | Academy Settings & Platform Administration | Academy profile, currencies, exchange rates, tax codes, numbering sequences, payment methods, integration adapters, ARQ jobs, imports, backups | IAM | 1 | Core | 7 |
| M16 | Notifications, Templates & Files | In-app, email, Telegram and SMS notifications, bilingual templates, delivery logs and private/signed file attachments | IAM, ADM | 1 | Core | 4 |

[[FIG:modules|Module dependency map]]
### 6.3 User Classes and Characteristics

# 7. Functional Requirements

Functional requirements are grouped by the 16 ELMS modules (`M01`–`M16`). Every mandatory requirement (`M`) uses **"The system shall …"** and maps to verifiable acceptance criteria (`AC-NNN`, Section 22), API endpoints (Section 15), database tables (Section 10.2), business rules (Section 8), and UI screens (Section 14). Optional requirements (`O`) are scoped to Modules M11/M12 or Phase 4/5 enhancements.

### 7.0 Requirement Summary by Module

| Module | Mandatory (M) | Optional (O) | Total | FR range |
|---|---|---|---|---|
| M01 Dashboard & Analytics Overview | 6 | 1 | 7 | FR-001 – FR-007 |
| M02 Course Catalog & Categories | 8 | 1 | 9 | FR-008 – FR-016 |
| M03 Curriculum & Course Builder | 9 | 0 | 9 | FR-017 – FR-025 |
| M04 Video Streaming & Media Management | 6 | 1 | 7 | FR-026 – FR-032 |
| M05 Quizzes & Assessments | 7 | 0 | 7 | FR-033 – FR-039 |
| M06 Orders, Pricing & Bakong KHQR Payments | 9 | 0 | 9 | FR-040 – FR-048 |
| M07 Enrollments & Student Management | 4 | 1 | 5 | FR-049 – FR-053 |
| M08 Learning Player, Progress & Study Streaks | 8 | 0 | 8 | FR-054 – FR-061 |
| M09 Certificates & Public QR Verification | 5 | 0 | 5 | FR-062 – FR-066 |
| M10 Telegram Bot & Mini App Integration | 5 | 0 | 5 | FR-067 – FR-071 |
| M11 Instructor Management & Payouts | 0 | 4 | 4 | FR-072 – FR-075 |
| M12 Student Engagement & Announcements | 0 | 3 | 3 | FR-076 – FR-078 |
| M13 Reports & Learning Analytics | 3 | 0 | 3 | FR-079 – FR-081 |
| M14 Identity, Users & RBAC | 8 | 0 | 8 | FR-082 – FR-089 |
| M15 Academy Settings & Platform Administration | 7 | 0 | 7 | FR-090 – FR-096 |
| M16 Notifications, Templates & Files | 4 | 0 | 4 | FR-097 – FR-100 |
| Total | 89 | 11 | 100 |  |

### 7.1 M01 Dashboard & Analytics Overview

*Capabilities:* Executive KPIs (students, enrollments, USD/KHR revenue, completion rates), charts, top courses, recent orders and alerts. *Depends on:* CAT, ORD, ENR, LRN, CRT.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-001 | M | Executive KPI cards | The system shall display role-scoped KPI cards on the admin dashboard computed live from PostgreSQL: total students, active enrollments, total revenue in USD and equivalent KHR, completed enrollments, average completion rate %, issued certificates, pending manual bank proofs, and active study-streak learners. **Acceptance:** AC-001 (Section 22). **Trace:** Tables: users, enrollments, orders, certificates, bank_transfer_proofs; API: API-DSH-001; UI: UI-DSH-01 |
| FR-002 | M | Dashboard date range filter | The system shall provide Today, Last 7 days, This month, This year, and Custom date filters evaluated in the Asia/Phnom_Penh timezone across every KPI card and chart widget. **Acceptance:** AC-002 (Section 22). **Trace:** Tables: orders, enrollments; API: API-DSH-001, API-DSH-002; UI: UI-DSH-01 |
| FR-003 | M | Revenue and enrollment trend charts | The system shall render dual-series USD/KHR revenue trend charts (daily for <= 31 days, monthly otherwise), enrollment funnel charts, and course completion rate bars using Recharts. **Acceptance:** AC-003 (Section 22). **Trace:** Rules: BR-ORD-02; Tables: orders, enrollments; API: API-DSH-002; UI: UI-DSH-01 |
| FR-004 | M | Top performing courses widget | The system shall list the top 10 published courses ranked by net USD revenue, active enrollments, average rating, and completion rate %. **Acceptance:** AC-004 (Section 22). **Trace:** Tables: courses, orders, enrollments; API: API-DSH-003; UI: UI-DSH-01 |
| FR-005 | M | Recent orders and certificates feed | The system shall display the 10 most recent paid/pending orders (order no., student, course, method, USD/KHR amount, status) and the 10 most recently issued certificates. **Acceptance:** AC-005 (Section 22). **Trace:** Tables: orders, certificates; API: API-DSH-004; UI: UI-DSH-01 |
| FR-006 | M | Operational alerts panel | The system shall alert admins to pending manual bank transfer proofs awaiting review, failed video transcode jobs, failed ARQ certificate jobs, failed Telegram deliveries, and open urgent support tickets. **Acceptance:** AC-006 (Section 22). **Trace:** Tables: bank_transfer_proofs, video_transcode_jobs, arq_jobs, notification_deliveries, support_tickets; API: API-DSH-005; UI: UI-DSH-01 |
| FR-007 | O | Instructor dashboard view | The system shall scope dashboard KPIs and charts for users with role=instructor exclusively to their assigned courses. **Acceptance:** AC-007 (Section 22). **Trace:** Rules: BR-SEC-01; Tables: courses, course_instructors; API: API-DSH-001, API-DSH-003; UI: UI-DSH-01 |

### 7.2 M02 Course Catalog & Categories

*Capabilities:* Categories, tags, bilingual course master, prerequisites, ratings/reviews, public catalog filtering and search. *Depends on:* ADM, INS.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-008 | M | Manage bilingual categories | The system shall allow admins to create, edit, deactivate, delete (unused), and reorder course categories containing slug, name_en, name_kh, icon, and sort_order. **Acceptance:** AC-008 (Section 22). **Trace:** Rules: BR-CAT-02; Tables: categories; API: API-CAT-002, API-CAT-004, API-CAT-005, API-CAT-006; UI: UI-CAT-03 |
| FR-009 | M | Public category listing | The system shall serve active categories ordered by sort_order ASC with published course counts to unauthenticated visitors in /en and /km locales. **Acceptance:** AC-009 (Section 22). **Trace:** Tables: categories, courses; API: API-CAT-001; UI: UI-CAT-03, UI-CAT-01 |
| FR-010 | M | Public bilingual course catalog | The system shall return paginated published courses supporting search (title_en, title_kh, summary), category slug filter, level filter (beginner, intermediate, advanced), free/paid filter, and sorting (popular, newest, price, rating). **Acceptance:** AC-010 (Section 22). **Trace:** Rules: BR-CAT-01, BR-CAT-03; Tables: courses, categories; API: API-CAT-007; UI: UI-CAT-01 |
| FR-011 | M | Dual-currency catalog pricing | The system shall compute and return both price_usd and converted price_khr (rounded to nearest 100 KHR using the active exchange rate) on catalog and detail endpoints. **Acceptance:** AC-011 (Section 22). **Trace:** Rules: BR-ORD-02; Tables: courses, exchange_rates; API: API-CAT-007, API-CAT-008; UI: UI-CAT-01, UI-CAT-02 |
| FR-012 | M | Public course detail by slug | The system shall return full bilingual course overview, syllabus modules/lessons (marking free previews without exposing private video keys), instructor profile card, rating summary, and prerequisite list for published courses. **Acceptance:** AC-012 (Section 22). **Trace:** Rules: BR-CAT-03, BR-VID-01; Tables: courses, modules, lessons, instructor_profiles; API: API-CAT-008; UI: UI-CAT-02 |
| FR-013 | M | Course tags management | The system shall maintain bilingual course tags and allow assigning tags to courses for catalog filtering. **Acceptance:** AC-013 (Section 22). **Trace:** Tables: course_tags, course_tag_links; API: API-CAT-009, API-CAT-010, API-CAT-012, API-CAT-013; UI: UI-CAT-04 |
| FR-014 | M | Verified student course reviews | The system shall allow enrolled students to submit one rating (1–5) and optional comment per course, recomputing courses.avg_rating transactionally. **Acceptance:** AC-014 (Section 22). **Trace:** Rules: BR-CAT-04; Tables: course_reviews, courses; API: API-CAT-015, API-CAT-017, API-CAT-018; UI: UI-CAT-04 |
| FR-015 | M | Review moderation | The system shall allow Content Moderators to list and hide/restore abusive student reviews with audit logging, recomputing courses.avg_rating. **Acceptance:** AC-015 (Section 22). **Trace:** Rules: BR-CAT-04, BR-AUD-01; Tables: course_reviews, audit_logs; API: API-CAT-014, API-CAT-019; UI: UI-CAT-04, UI-CAT-02 |
| FR-016 | O | Course prerequisites display | The system shall display recommended or required prerequisite courses on the course detail page and indicate whether the logged-in student has completed them. **Acceptance:** AC-016 (Section 22). **Trace:** Tables: course_prerequisites, enrollments; API: API-CAT-008; UI: UI-CAT-02 |

### 7.3 M03 Curriculum & Course Builder

*Capabilities:* Modules, lessons (video, article, quiz, download), drag-and-drop ordering, free previews, bilingual notes, versioning. *Depends on:* CAT, VID.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-017 | M | Create and update bilingual course | The system shall allow admins and assigned instructors to create and edit draft courses with category, instructor, slug, EN/KH titles and summaries, level, price_usd, is_free, thumbnail_url, and certificate_enabled. **Acceptance:** AC-017 (Section 22). **Trace:** Rules: BR-CAT-01, BR-CAT-02, BR-CAT-03; Tables: courses; API: API-CUR-002, API-CUR-004, API-CUR-003, API-CUR-001; UI: UI-CUR-01, UI-CUR-02 |
| FR-018 | M | Course publication completeness validation | The system shall publish a course only after verifying at least 1 module, 1 lesson, bilingual titles/summaries, assigned category/instructor, valid pricing, and ready video assets, creating an immutable course_versions snapshot. **Acceptance:** AC-018 (Section 22). **Trace:** Rules: BR-CUR-01, BR-CAT-02; Tables: courses, course_versions, modules, lessons; API: API-CUR-006; UI: UI-CUR-01 |
| FR-019 | M | Unpublish, archive and duplicate course | The system shall support unpublishing a course back to draft, archiving a course (hidden from catalog while keeping enrolled access), and duplicating a course structure as a new draft. **Acceptance:** AC-019 (Section 22). **Trace:** Rules: BR-CAT-03; Tables: courses, modules, lessons; API: API-CUR-007, API-CUR-008, API-CUR-009; UI: UI-CUR-01 |
| FR-020 | M | Admin course preview | The system shall allow authorized admins and assigned instructors to preview a draft course syllabus and lessons before publication. **Acceptance:** AC-020 (Section 22). **Trace:** Rules: BR-SEC-01; Tables: courses, modules, lessons; API: API-CUR-011; UI: UI-CUR-02 |
| FR-021 | M | Manage course modules | The system shall create, edit, delete (when empty or confirmed), and atomically reorder curriculum modules with bilingual title_en and title_kh. **Acceptance:** AC-021 (Section 22). **Trace:** Rules: BR-CUR-02; Tables: modules; API: API-CUR-013, API-CUR-014, API-CUR-015, API-CUR-016; UI: UI-CUR-02 |
| FR-022 | M | Manage bilingual lessons | The system shall create, edit, delete, and list lessons of types video, article, quiz, and download with duration_secs, content_en, content_kh, attachment_url, is_free_preview, is_required, and sort_order. **Acceptance:** AC-022 (Section 22). **Trace:** Rules: BR-CUR-03; Tables: lessons; API: API-CUR-018, API-CUR-020, API-CUR-021, API-CUR-019, API-CUR-017; UI: UI-CUR-02 |
| FR-023 | M | Atomic lesson reordering | The system shall atomically reorder lessons within a module or move a lesson between modules of the same course. **Acceptance:** AC-023 (Section 22). **Trace:** Rules: BR-CUR-02; Tables: lessons; API: API-CUR-022; UI: UI-CUR-02 |
| FR-024 | M | Lesson downloadable resources | The system shall attach multiple supplementary files (PDF, slides, source ZIP) or external reference URLs with EN/KH labels to a lesson. **Acceptance:** AC-024 (Section 22). **Trace:** Tables: lesson_resources; API: API-CUR-024, API-CUR-025, API-CUR-026, API-CUR-023; UI: UI-CUR-02 |
| FR-025 | M | Course version history and export | The system shall list immutable course_versions snapshots and export the course catalogue to XLSX/CSV. **Acceptance:** AC-025 (Section 22). **Trace:** Rules: BR-CUR-01; Tables: course_versions, courses; API: API-CUR-027, API-CUR-028, API-CUR-010; UI: UI-CUR-02, UI-CUR-01 |

### 7.4 M04 Video Streaming & Media Management

*Capabilities:* MinIO/S3 uploads, HLS (.m3u8) adapter (Cloudflare Stream, Bunny.net, local FFmpeg), signed expiring playback URLs, watch telemetry. *Depends on:* CUR, ADM.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-026 | M | Upload media assets to MinIO | The system shall accept video (MP4/MOV up to 2 GB via multipart/presigned upload), PDF (up to 50 MB), and image (JPEG/PNG/WebP up to 10 MB) uploads into MinIO/S3 after MIME magic-byte verification. **Acceptance:** AC-026 (Section 22). **Trace:** Rules: BR-VID-02; Tables: media_assets; API: API-VID-006, API-VID-002, API-VID-001, API-VID-003, API-VID-004; UI: UI-CUR-02, UI-VID-01 |
| FR-027 | M | Pluggable HLS adaptive streaming adapter | The system shall abstract video transcoding and playback URL signing behind an adapter interface supporting local_minio (MinIO + FFmpeg), cloudflare_stream, and bunny_net selected via integration_configs. **Acceptance:** AC-027 (Section 22). **Trace:** Rules: BR-VID-02; Tables: media_assets, video_transcode_jobs, integration_configs; API: API-VID-005, API-VID-007, API-VID-008; UI: UI-VID-01 |
| FR-028 | M | Async FFmpeg HLS transcode job | The system shall queue an ARQ background job to transcode uploaded raw videos into adaptive HLS (.m3u8) playlists with 360p, 720p, and 1080p renditions and update media_assets.ready_for_playback=TRUE on completion. **Acceptance:** AC-028 (Section 22). **Trace:** Rules: BR-VID-02; Tables: video_transcode_jobs, media_assets, arq_jobs; API: API-VID-005, API-VID-009; UI: UI-VID-01 |
| FR-029 | M | Short-lived signed playback URLs | The system shall issue short-lived signed HLS playback URLs (default TTL 900 s) only to enrolled students, authorized staff, or for lessons flagged is_free_preview=TRUE, logging each token hash in video_playback_tokens. **Acceptance:** AC-029 (Section 22). **Trace:** Rules: BR-VID-01; Tables: video_playback_tokens, enrollments, lessons; API: API-VID-011; UI: UI-CAT-02, UI-LRN-01 |
| FR-030 | M | Signed attachment download URLs | The system shall return short-lived signed download URLs for lesson attachments and downloadable resources only after verifying active enrollment or free preview. **Acceptance:** AC-030 (Section 22). **Trace:** Rules: BR-VID-01; Tables: lessons, lesson_resources, enrollments; API: API-VID-012; UI: UI-LRN-01 |
| FR-031 | M | Video watch telemetry ingestion | The system shall ingest periodic player telemetry events (play, pause, seek, heartbeat, complete) with playhead position, speed, and active HLS rendition for drop-off and bandwidth analytics. **Acceptance:** AC-031 (Section 22). **Trace:** Tables: video_watch_events; API: API-VID-010; UI: UI-LRN-01 |
| FR-032 | O | Thumbnail and poster extraction | The system shall extract a default JPEG video poster frame automatically during HLS transcoding and store it alongside the media asset. **Acceptance:** AC-032 (Section 22). **Trace:** Tables: media_assets; API: API-VID-003; UI: UI-VID-01 |

### 7.5 M05 Quizzes & Assessments

*Capabilities:* Quiz definitions, bilingual MCQ editor, answer explanations, timer, max attempts, server-side auto-grading. *Depends on:* CUR, ENR.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-033 | M | Create and configure quizzes | The system shall allow admins and assigned instructors to create, edit, and delete quiz configurations attached to quiz lessons with passing_score_pct, time_limit_mins, max_attempts, shuffle_questions, and is_required_for_cert. **Acceptance:** AC-033 (Section 22). **Trace:** Rules: BR-QIZ-03; Tables: quizzes, lessons; API: API-QIZ-002, API-QIZ-004, API-QIZ-005, API-QIZ-003, API-QIZ-001; UI: UI-QIZ-01 |
| FR-034 | M | Bilingual MCQ question editor | The system shall manage multiple-choice quiz questions with question_en, question_kh, options_json (2–6 bilingual {en, kh} options), correct_option_index, explanation_en, explanation_kh, and sort_order. **Acceptance:** AC-034 (Section 22). **Trace:** Rules: BR-CAT-02; Tables: quiz_questions; API: API-QIZ-010, API-QIZ-012, API-QIZ-013, API-QIZ-009, API-QIZ-011, API-QIZ-014; UI: UI-QIZ-01 |
| FR-035 | M | Bulk import quiz questions | The system shall import bilingual MCQ questions from a validated XLSX/CSV template into a quiz. **Acceptance:** AC-035 (Section 22). **Trace:** Tables: quiz_questions, import_jobs; API: API-QIZ-015; UI: UI-QIZ-01 |
| FR-036 | M | Start timed quiz attempt | The system shall enforce active enrollment and max_attempts before creating a quiz_attempts row with started_at, stripping correct_option_index and explanations from the returned payload. **Acceptance:** AC-036 (Section 22). **Trace:** Rules: BR-QIZ-01, BR-QIZ-02; Tables: quiz_attempts, quizzes, quiz_questions; API: API-QIZ-006; UI: UI-QIZ-02 |
| FR-037 | M | Server-side quiz auto-grading | The system shall grade submitted quiz answers strictly on the backend, enforcing time_limit_mins + 30 s grace, storing score_pct, passed, and normalized quiz_attempt_answers rows, and returning explanations after submission. **Acceptance:** AC-037 (Section 22). **Trace:** Rules: BR-QIZ-01, BR-QIZ-02; Tables: quiz_attempts, quiz_attempt_answers, quizzes; API: API-QIZ-007; UI: UI-QIZ-02 |
| FR-038 | M | Quiz pass triggers progress and certificate check | The system shall mark the owning quiz lesson completed when passed=TRUE, recalculate enrollments.progress_pct, send a Telegram quiz score alert, and check automatic certificate eligibility. **Acceptance:** AC-038 (Section 22). **Trace:** Rules: BR-QIZ-03, BR-LRN-01, BR-LRN-03; Tables: lesson_progress, enrollments, certificates, arq_jobs; API: API-QIZ-007; UI: UI-QIZ-02 |
| FR-039 | M | Quiz attempts history and review | The system shall allow students to view their own past attempts with score, pass status, and explanations, while admins/instructors can review attempts and item-level analytics for their courses. **Acceptance:** AC-039 (Section 22). **Trace:** Rules: BR-SEC-01; Tables: quiz_attempts, quiz_attempt_answers; API: API-QIZ-016, API-QIZ-017, API-QIZ-018, API-QIZ-008; UI: UI-QIZ-03, UI-QIZ-02, UI-QIZ-01 |

### 7.6 M06 Orders, Pricing & Bakong KHQR Payments

*Capabilities:* USD/KHR orders, coupons, Bakong KHQR generation & webhook/sandbox confirmation, manual bank transfer proofs, refunds. *Depends on:* CAT, ADM, NTF.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-040 | M | Dual-currency checkout and order creation | The system shall create pending course orders computing subtotal_usd, coupon discount_usd, tax_usd, amount_usd, converted amount_khr (rounded to nearest 100 KHR), and rounding_diff_khr exclusively on the backend. **Acceptance:** AC-040 (Section 22). **Trace:** Rules: BR-ORD-01, BR-ORD-02, BR-ORD-03; Tables: orders, order_items, courses, exchange_rates, tax_codes; API: API-ORD-005, API-ORD-001, API-ORD-002; UI: UI-ORD-01, UI-CAT-02, UI-LRN-02 |
| FR-041 | M | Free course instant enrollment checkout | The system shall immediately mark orders paid with payment_method='free' and amount_usd=0.00 and create an active enrollment when courses.is_free=TRUE. **Acceptance:** AC-041 (Section 22). **Trace:** Rules: BR-ORD-05; Tables: orders, enrollments; API: API-ORD-005; UI: UI-ORD-01, UI-CAT-02 |
| FR-042 | M | Bakong KHQR payload generation | The system shall generate an EMVCo-compliant Bakong KHQR payload string, unique khqr_md5, and expiry timestamp (default 15 minutes) for pending orders in USD or KHR. **Acceptance:** AC-042 (Section 22). **Trace:** Rules: BR-ORD-04; Tables: khqr_transactions, orders; API: API-ORD-010, API-ORD-008; UI: UI-CAT-02, UI-ORD-01 |
| FR-043 | M | Bakong KHQR webhook atomic unlock | The system shall verify the Bakong webhook signature and amount/currency, atomically mark orders.status='paid', create enrollments, increment courses.enrolled_count and coupons.used_count, write audit_logs, and queue a Telegram welcome alert. **Acceptance:** AC-043 (Section 22). **Trace:** Rules: BR-ORD-04, BR-AUD-01; Tables: orders, khqr_transactions, enrollments, coupons, audit_logs, notification_deliveries; API: API-ORD-009 |
| FR-044 | M | KHQR sandbox confirm endpoint | The system shall expose a sandbox-only confirmation endpoint enabled strictly when integration_configs.mode='sandbox' to simulate instant Bakong KHQR unlock during local development and demos. **Acceptance:** AC-044 (Section 22). **Trace:** Rules: BR-ORD-04; Tables: orders, khqr_transactions, enrollments; API: API-ORD-011, API-ORD-004; UI: UI-ORD-01, UI-CAT-02 |
| FR-045 | M | Coupon management and validation | The system shall manage promotional coupons (percent or fixed_usd, optional course restriction, max_uses, validity window) and validate coupon codes before checkout. **Acceptance:** AC-045 (Section 22). **Trace:** Rules: BR-ORD-01; Tables: coupons, coupon_redemptions; API: API-ORD-025, API-ORD-027, API-ORD-028, API-ORD-024, API-ORD-026, API-ORD-030, API-ORD-029; UI: UI-ORD-04, UI-CAT-02 |
| FR-046 | M | Manual bank transfer proof submission | The system shall allow students to upload ABA/ACLEDA/Wing transfer slip attachments with unique transfer_ref against a pending order. **Acceptance:** AC-046 (Section 22). **Trace:** Rules: BR-ORD-06; Tables: bank_transfer_proofs, attachments, orders; API: API-ORD-013, API-ORD-012, API-ORD-014; UI: UI-ORD-02, UI-CAT-02 |
| FR-047 | M | Finance approval/rejection of bank proofs | The system shall allow Finance Officers to approve manual bank proofs (atomically unlocking enrollment) or reject them with a mandatory reason and student notification. **Acceptance:** AC-047 (Section 22). **Trace:** Rules: BR-ORD-06, BR-AUD-01; Tables: bank_transfer_proofs, orders, enrollments, audit_logs; API: API-ORD-015, API-ORD-016; UI: UI-ORD-02 |
| FR-048 | M | Order cancellation, refunds and receipt PDF | The system shall support cancelling pending orders, creating/approving/processing refunds within paid limits (optionally revoking enrollment), generating bilingual PDF receipts, and exporting orders to XLSX/CSV. **Acceptance:** AC-048 (Section 22). **Trace:** Rules: BR-ORD-07; Tables: orders, refunds, enrollments; API: API-ORD-003, API-ORD-007, API-ORD-006, API-ORD-018, API-ORD-017, API-ORD-019, API-ORD-020, API-ORD-021, API-ORD-022, API-ORD-023; UI: UI-ORD-01, UI-LRN-02, UI-ORD-03 |

### 7.7 M07 Enrollments & Student Management

*Capabilities:* Atomic enrollment unlock, manual enrollment, student profiles, cohorts, revocation, enrollment event history. *Depends on:* ORD, IAM.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-049 | M | List and view enrollments | The system shall list enrollments filterable by course, student, source (khqr, free, manual_bank, admin_grant), status (active, completed, revoked), and date range with completion percentages. **Acceptance:** AC-049 (Section 22). **Trace:** Tables: enrollments, courses, users; API: API-ENR-001, API-ENR-002; UI: UI-ENR-01 |
| FR-050 | M | Manual admin enrollment grant | The system shall allow admins and support staff with permission to manually enroll a student into a course (order_id=NULL) with mandatory note and audit logging, preventing duplicate (user_id, course_id) rows. **Acceptance:** AC-050 (Section 22). **Trace:** Rules: BR-ENR-01, BR-AUD-01; Tables: enrollments, enrollment_events, audit_logs; API: API-ENR-005; UI: UI-ENR-01 |
| FR-051 | M | Revoke or manually complete enrollment | The system shall allow authorized admins to revoke an active enrollment with reason or force-complete an enrollment when verified offline, recording an append-only enrollment_events entry. **Acceptance:** AC-051 (Section 22). **Trace:** Rules: BR-VID-01, BR-AUD-01; Tables: enrollments, enrollment_events, audit_logs; API: API-ENR-003, API-ENR-004; UI: UI-ENR-01 |
| FR-052 | M | Student directory and profile management | The system shall maintain student_profiles (province, occupation, education level, bio, reminders_opt_in), list students with enrolled counts and streaks, and export rosters to XLSX/CSV. **Acceptance:** AC-052 (Section 22). **Trace:** Rules: BR-TGB-03; Tables: student_profiles, users, enrollments; API: API-ENR-007, API-ENR-008, API-ENR-009, API-ENR-011, API-ENR-010, API-ENR-006; UI: UI-ENR-01, UI-IAM-04 |
| FR-053 | O | Cohort group management | The system shall allow admins to group enrolled students into cohorts per course with start/end dates for corporate or bootcamp tracking. **Acceptance:** AC-053 (Section 22). **Trace:** Tables: cohort_groups, cohort_members; API: API-ENR-013, API-ENR-015, API-ENR-016, API-ENR-012, API-ENR-014, API-ENR-017; UI: UI-ENR-01 |

### 7.8 M08 Learning Player, Progress & Study Streaks

*Capabilities:* Mobile-first lesson player, resume position, completion tracking, progress_pct calculation, daily Asia/Phnom_Penh streaks, notes/bookmarks/Q&A. *Depends on:* CUR, VID, QIZ, ENR.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-054 | M | My Learning portal endpoint | The system shall return the logged-in student's active and completed enrollments with bilingual titles, thumbnail, progress_pct, next unfinished lesson, streak_days, and earned certificate code. **Acceptance:** AC-054 (Section 22). **Trace:** Tables: enrollments, courses, lesson_progress, certificates; API: API-LRN-001, API-LRN-002; UI: UI-LRN-02, UI-LRN-01 |
| FR-055 | M | Update lesson progress and resume position | The system shall upsert lesson_progress.watched_secs and auto-mark video lessons completed when watched_secs >= duration_secs * video_complete_threshold_pct (default 90%), and mark article/download lessons complete on user action. **Acceptance:** AC-055 (Section 22). **Trace:** Rules: BR-VID-03; Tables: lesson_progress, academy_settings; API: API-LRN-004, API-LRN-003; UI: UI-LRN-01 |
| FR-056 | M | Recalculate course progress_pct | The system shall recompute enrollments.progress_pct inside the same transaction as every lesson completion or quiz pass using only is_required=TRUE lessons. **Acceptance:** AC-056 (Section 22). **Trace:** Rules: BR-LRN-01; Tables: enrollments, lessons, lesson_progress; API: API-LRN-004; UI: UI-LRN-01 |
| FR-057 | M | Daily study streak tracking | The system shall compute and update users.streak_days and insert study_streak_logs using the Asia/Phnom_Penh calendar date whenever meaningful lesson progress occurs. **Acceptance:** AC-057 (Section 22). **Trace:** Rules: BR-LRN-02; Tables: users, study_streak_logs; API: API-LRN-004, API-LRN-005; UI: UI-LRN-01, UI-LRN-02 |
| FR-058 | M | Auto-queue ARQ certificate on completion | The system shall atomically set enrollments.status='completed' and enqueue an ARQ certificate PDF job when progress_pct=100.00, all required quizzes are passed, and courses.certificate_enabled=TRUE. **Acceptance:** AC-058 (Section 22). **Trace:** Rules: BR-LRN-03; Tables: enrollments, certificates, arq_jobs; API: API-LRN-004; UI: UI-LRN-01 |
| FR-059 | M | Timestamped student lesson notes | The system shall allow enrolled students to create, edit, delete, and list private EN/KH notes anchored to optional video_timestamp_secs. **Acceptance:** AC-059 (Section 22). **Trace:** Tables: lesson_notes; API: API-LRN-007, API-LRN-009, API-LRN-010, API-LRN-006, API-LRN-008; UI: UI-LRN-01 |
| FR-060 | M | Lesson bookmarks | The system shall allow students to bookmark and unbookmark lessons for quick access inside My Learning. **Acceptance:** AC-060 (Section 22). **Trace:** Tables: lesson_bookmarks; API: API-LRN-012, API-LRN-013, API-LRN-011; UI: UI-LRN-01 |
| FR-061 | M | Lesson Q&A discussions | The system shall support threaded student/instructor discussions on lessons and allow instructors to flag official answers (is_instructor_answer=TRUE). **Acceptance:** AC-061 (Section 22). **Trace:** Tables: lesson_discussions; API: API-LRN-015, API-LRN-017, API-LRN-018, API-LRN-014, API-LRN-016, API-LRN-019; UI: UI-LRN-01 |

### 7.9 M09 Certificates & Public QR Verification

*Capabilities:* ARQ async bilingual PDF certificate generation with QR code, unique code verification page, template management, revocation. *Depends on:* LRN, QIZ, NTF.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-062 | M | Async ARQ bilingual PDF certificate generation | The system shall generate an A4 landscape bilingual PDF certificate (WeasyPrint or ReportLab with embedded Noto Sans Khmer) via an ARQ background worker containing frozen student name, English/Khmer course titles, issue date, unique certificate_code, and QR code linking to /[locale]/verify/[certificate_code]. **Acceptance:** AC-062 (Section 22). **Trace:** Rules: BR-CRT-01, BR-LRN-03; Tables: certificates, certificate_templates, arq_jobs; API: API-CRT-005, API-CRT-003, API-CRT-001, API-CRT-002; UI: UI-CRT-01, UI-LRN-02 |
| FR-063 | M | Certificate PDF download and export | The system shall serve issued certificate PDFs via short-lived signed download URLs to the owning student or authorized staff, and export certificate registers to XLSX/CSV. **Acceptance:** AC-063 (Section 22). **Trace:** Tables: certificates; API: API-CRT-007, API-CRT-006; UI: UI-CRT-01, UI-LRN-01, UI-LRN-02 |
| FR-064 | M | Public QR certificate verification endpoint | The system shall expose an unauthenticated verification endpoint confirming graduate name, course titles, issue date, verified badge, and status (issued or revoked), logging a salted IP hash in certificate_verifications. **Acceptance:** AC-064 (Section 22). **Trace:** Rules: BR-CRT-02; Tables: certificates, certificate_verifications; API: API-CRT-008; UI: UI-CRT-02 |
| FR-065 | M | Certificate revocation with reason | The system shall allow Super Admin or Academy Admin to revoke an issued certificate with a mandatory reason, immediately reflecting status='revoked' on the public verification page. **Acceptance:** AC-065 (Section 22). **Trace:** Rules: BR-CRT-02, BR-AUD-01; Tables: certificates, certificate_revocations, audit_logs; API: API-CRT-004; UI: UI-CRT-01 |
| FR-066 | M | Certificate template management | The system shall maintain bilingual HTML/PDF certificate templates with preview rendering and a single active default template. **Acceptance:** AC-066 (Section 22). **Trace:** Rules: BR-CRT-01; Tables: certificate_templates; API: API-CRT-010, API-CRT-012, API-CRT-013, API-CRT-009, API-CRT-011, API-CRT-014, API-CRT-015; UI: UI-CRT-03 |

### 7.10 M10 Telegram Bot & Mini App Integration

*Capabilities:* Account linking, Mini App initData HMAC auth, webhook handler, /mycourses command, enrollment/quiz/certificate alerts, daily streak nudges. *Depends on:* IAM, ENR, LRN, CRT.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-067 | M | Telegram Bot webhook ingestion and idempotency | The system shall validate X-Telegram-Bot-Api-Secret-Token on incoming webhook updates, deduplicate by update_id in telegram_webhook_events, and process /start, /mycourses, /streak, and /help commands. **Acceptance:** AC-067 (Section 22). **Trace:** Rules: BR-TGB-02; Tables: telegram_webhook_events; API: API-TGB-002, API-TGB-001; UI: UI-TGB-01 |
| FR-068 | M | Telegram /mycourses and /streak commands | The system shall respond to /mycourses with the linked student's active courses, progress_pct, and Telegram Mini App deep links, and to /streak with current consecutive study days. **Acceptance:** AC-068 (Section 22). **Trace:** Rules: BR-TGB-02; Tables: enrollments, telegram_bot_commands, users; API: API-TGB-002, API-TGB-007, API-TGB-008, API-TGB-009; UI: UI-TGB-01 |
| FR-069 | M | Link and unlink Telegram account | The system shall let authenticated students generate a one-time deep-link token to connect their Telegram chat ID to their ELMS account, and allow unlinking at any time. **Acceptance:** AC-069 (Section 22). **Trace:** Tables: telegram_links, users; API: API-TGB-004, API-TGB-006, API-TGB-003, API-TGB-005; UI: UI-LRN-02, UI-TGB-01 |
| FR-070 | M | Daily study-streak reminder ARQ cron | The system shall run a daily ARQ cron at academy_settings.streak_reminder_hour_local (default 19:00 Asia/Phnom_Penh) sending one Telegram nudge per student who has unfinished courses, reminders_opt_in=TRUE, and no study activity today. **Acceptance:** AC-070 (Section 22). **Trace:** Rules: BR-TGB-03; Tables: study_reminder_schedules, study_streak_logs, enrollments, notification_deliveries; API: API-TGB-011, API-TGB-010; UI: UI-TGB-01 |
| FR-071 | M | Transactional Telegram alerts | The system shall dispatch Telegram alerts (respecting users.preferred_locale) for enrollment welcome confirmations, quiz pass/fail score alerts, and newly issued certificate download links. **Acceptance:** AC-071 (Section 22). **Trace:** Rules: BR-ORD-04, BR-CRT-01; Tables: notification_deliveries, notification_templates; API: API-NTF-009; UI: UI-NTF-01 |

### 7.11 M11 Instructor Management & Payouts

*Capabilities:* Instructor profiles, multi-instructor course assignments, revenue share calculation, payout batches and statements. *Depends on:* CAT, ORD, IAM. *Optional module enabled by feature flag.*

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-072 | O | Instructor profile management | The system shall maintain bilingual instructor profiles (headline, bio, avatar, revenue_share_pct, encrypted bank details) linked to users with role=instructor. **Acceptance:** AC-072 (Section 22). **Trace:** Rules: BR-CAT-01; Tables: instructor_profiles, users; API: API-INS-002, API-INS-004, API-INS-005, API-INS-001, API-INS-003; UI: UI-INS-01 |
| FR-073 | O | Multi-instructor course assignments | The system shall assign co-instructors and teaching assistants to courses with split percentages summing to 100%. **Acceptance:** AC-073 (Section 22). **Trace:** Rules: BR-INS-01; Tables: course_instructors; API: API-INS-007, API-INS-008, API-INS-009, API-INS-006; UI: UI-INS-01 |
| FR-074 | O | Calculate instructor payout batch | The system shall compute monthly instructor payout batches from net paid orders minus refunds inside the date range using Decimal revenue share arithmetic. **Acceptance:** AC-074 (Section 22). **Trace:** Rules: BR-INS-01; Tables: instructor_payouts, instructor_payout_items, orders, refunds; API: API-INS-015, API-INS-010, API-INS-011; UI: UI-INS-02 |
| FR-075 | O | Approve, pay and export instructor payouts | The system shall allow Finance Officers to approve, record bank payment reference (mark paid), cancel draft payouts, and download/export bilingual payout statements. **Acceptance:** AC-075 (Section 22). **Trace:** Rules: BR-AUD-01; Tables: instructor_payouts, audit_logs; API: API-INS-012, API-INS-013, API-INS-014, API-INS-017, API-INS-016; UI: UI-INS-02 |

### 7.12 M12 Student Engagement & Announcements

*Capabilities:* Course announcements, read tracking, FAQs, student support tickets and threaded replies. *Depends on:* ENR, NTF. *Optional module enabled by feature flag.*

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-076 | O | Course and academy announcements | The system shall allow admins and assigned instructors to create, schedule, publish, and archive bilingual announcements with optional Telegram broadcast and read tracking. **Acceptance:** AC-076 (Section 22). **Trace:** Tables: announcements, announcement_reads; API: API-COM-002, API-COM-004, API-COM-005, API-COM-001, API-COM-003, API-COM-006, API-COM-007, API-COM-008; UI: UI-COM-01, UI-COM-03 |
| FR-077 | O | Course FAQs management | The system shall maintain ordered bilingual FAQs displayed on each course detail page. **Acceptance:** AC-077 (Section 22). **Trace:** Tables: course_faqs; API: API-COM-010, API-COM-012, API-COM-013, API-COM-009, API-COM-011; UI: UI-COM-01, UI-CAT-02 |
| FR-078 | O | Student support tickets | The system shall allow students to open support tickets (payment, video, quiz, certificate, account) and exchange threaded replies with support specialists, supporting internal staff notes. **Acceptance:** AC-078 (Section 22). **Trace:** Tables: support_tickets, support_ticket_messages; API: API-COM-015, API-COM-017, API-COM-014, API-COM-016, API-COM-018, API-COM-019, API-COM-020, API-COM-021; UI: UI-COM-02, UI-COM-03 |

### 7.13 M13 Reports & Learning Analytics

*Capabilities:* Operational, revenue, KHQR settlement, completion, quiz, streak, video, certificate and payout reports with XLSX/PDF export. *Depends on:* All transactional modules.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-079 | M | Report catalogue and execution | The system shall expose a catalogue of 24 operational, financial, learning, quiz, streak, video, certificate, and payout reports with validated filter parameters. **Acceptance:** AC-079 (Section 22). **Trace:** Tables: report_runs, orders, enrollments, certificates; API: API-RPT-003, API-RPT-002, API-RPT-001; UI: UI-RPT-01 |
| FR-080 | M | Async report exports (XLSX/CSV/PDF) | The system shall execute exports exceeding 5,000 rows asynchronously via ARQ and provide a signed download endpoint once completed. **Acceptance:** AC-080 (Section 22). **Trace:** Tables: report_runs, arq_jobs; API: API-RPT-002, API-RPT-004; UI: UI-RPT-01 |
| FR-081 | M | Saved report filter presets | The system shall allow staff users to save, update, list, and delete personal report filter presets. **Acceptance:** AC-081 (Section 22). **Trace:** Tables: saved_report_filters; API: API-RPT-006, API-RPT-008, API-RPT-009, API-RPT-005, API-RPT-007; UI: UI-RPT-01 |

### 7.14 M14 Identity, Users & RBAC

*Capabilities:* Email/password and Telegram Mini App auth, JWT + rotating refresh tokens, MFA, users, configurable roles, permissions, sessions, audit log. *Depends on:* ADM.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-082 | M | Email/password registration and login | The system shall register student accounts with Argon2id password hashing and normalized E.164 Cambodian phone numbers, and authenticate users via JWT access tokens (15 min) and rotating HttpOnly refresh tokens. **Acceptance:** AC-082 (Section 22). **Trace:** Tables: users, user_sessions, refresh_tokens, login_attempts; API: API-IAM-002, API-IAM-001, API-IAM-004, API-IAM-005; UI: UI-AUT-02, UI-AUT-01, UI-IAM-04 |
| FR-083 | M | Account lockout and refresh reuse protection | The system shall lock accounts for 15 minutes after 5 failed login attempts within 15 minutes (423 ACCOUNT_LOCKED) and revoke the entire token family if a rotated refresh token is reused (401 TOKEN_REUSED). **Acceptance:** AC-083 (Section 22). **Trace:** Tables: users, refresh_tokens, login_attempts; API: API-IAM-001, API-IAM-004, API-IAM-016; UI: UI-AUT-01, UI-IAM-01 |
| FR-084 | M | Telegram Mini App HMAC authentication | The system shall authenticate Telegram Mini App sessions by verifying WebApp initData HMAC-SHA256 signature and auth_date freshness (<= 300 s), linking or auto-provisioning a student user. **Acceptance:** AC-084 (Section 22). **Trace:** Rules: BR-TGB-01; Tables: users, telegram_links, user_sessions; API: API-IAM-003; UI: UI-AUT-01 |
| FR-085 | M | Multi-factor authentication (TOTP) | The system shall enforce RFC 6238 TOTP MFA for Super Admin, Academy Admin, and Finance Officer roles with encrypted secrets and challenge verification. **Acceptance:** AC-085 (Section 22). **Trace:** Tables: users; API: API-IAM-031, API-IAM-032, API-IAM-033, API-IAM-006; UI: UI-IAM-04, UI-AUT-01 |
| FR-086 | M | Password reset flow and profile endpoint | The system shall provide expiring one-time password reset tokens sent via email and return the authenticated user's profile, role, permissions, locale, and streak on /auth/me. **Acceptance:** AC-086 (Section 22). **Trace:** Tables: users; API: API-IAM-007, API-IAM-008, API-IAM-009; UI: UI-AUT-01, UI-AUT-03, UI-IAM-04 |
| FR-087 | M | User administration and sessions | The system shall allow admins to create, edit, activate/deactivate, unlock, reset passwords, list active sessions, and revoke sessions for staff, instructors, and students. **Acceptance:** AC-087 (Section 22). **Trace:** Rules: BR-SEC-01; Tables: users, user_sessions; API: API-IAM-010, API-IAM-012, API-IAM-011, API-IAM-013, API-IAM-014, API-IAM-015, API-IAM-017, API-IAM-018, API-IAM-029, API-IAM-030; UI: UI-IAM-01 |
| FR-088 | M | Configurable RBAC roles and permissions | The system shall seed the 7 default roles and full `<module>.<resource>:<letter>` permission catalogue, allowing Super Admin to manage custom roles and user role assignments with record scope. **Acceptance:** AC-088 (Section 22). **Trace:** Rules: BR-SEC-01; Tables: roles, permissions, role_permissions, user_roles; API: API-IAM-019, API-IAM-021, API-IAM-020, API-IAM-022, API-IAM-023, API-IAM-024, API-IAM-026, API-IAM-027, API-IAM-028, API-IAM-025; UI: UI-IAM-02 |
| FR-089 | M | Hash-chained audit log viewer and integrity check | The system shall record critical events in an INSERT-only SHA-256 hash-chained audit_logs table, allow filtered search and export, and expose an integrity verification endpoint. **Acceptance:** AC-089 (Section 22). **Trace:** Rules: BR-AUD-01; Tables: audit_logs; API: API-IAM-034, API-IAM-035, API-IAM-036, API-IAM-037; UI: UI-IAM-03 |

### 7.15 M15 Academy Settings & Platform Administration

*Capabilities:* Academy profile, currencies, exchange rates, tax codes, numbering sequences, payment methods, integration adapters, ARQ jobs, imports, backups. *Depends on:* IAM.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-090 | M | Academy profile and operational settings | The system shall maintain single-brand academy settings including EN/KH names, logo, base/secondary currencies, default exchange rate, Asia/Phnom_Penh timezone, video completion threshold %, signed URL TTL, and streak reminder hour. **Acceptance:** AC-090 (Section 22). **Trace:** Rules: BR-VID-03; Tables: academy_settings; API: API-ADM-001, API-ADM-002; UI: UI-ADM-01 |
| FR-091 | M | Currencies and effective-dated exchange rates | The system shall manage USD/KHR currency metadata and effective-dated exchange rates with a conversion helper endpoint. **Acceptance:** AC-091 (Section 22). **Trace:** Rules: BR-ORD-02; Tables: currencies, exchange_rates; API: API-ADM-003, API-ADM-004, API-ADM-005, API-ADM-006, API-ADM-008, API-ADM-007, API-ADM-009, API-ADM-010, API-ADM-011; UI: UI-ADM-01 |
| FR-092 | M | Tax codes and numbering sequences | The system shall maintain configurable tax codes (NT 0%, VAT10 10%) and atomic document numbering sequences (ORD, CRT, PAY, RFD) allocated via SELECT FOR UPDATE. **Acceptance:** AC-092 (Section 22). **Trace:** Rules: BR-ORD-03; Tables: tax_codes, numbering_sequences; API: API-ADM-012, API-ADM-014, API-ADM-013, API-ADM-015, API-ADM-016, API-ADM-017, API-ADM-018, API-ADM-019, API-ADM-020; UI: UI-ADM-01 |
| FR-093 | M | Payment methods and integration adapters | The system shall manage payment methods (khqr, free, manual_bank) and encrypted integration adapter configs (video_hls, khqr, telegram, smtp, sms, s3) supporting sandbox/production mode and connectivity tests. **Acceptance:** AC-093 (Section 22). **Trace:** Rules: BR-VID-02; Tables: payment_methods, integration_configs; API: API-ADM-021, API-ADM-023, API-ADM-022, API-ADM-024, API-ADM-025, API-ADM-026, API-ADM-028, API-ADM-027, API-ADM-029, API-ADM-030, API-ADM-031, API-ADM-032; UI: UI-ADM-02 |
| FR-094 | M | ARQ background jobs monitor | The system shall track ARQ jobs (certificate PDF, daily streak reminders, video transcode, report export) with status, attempts, error traceback summary, retry, and cancel actions. **Acceptance:** AC-094 (Section 22). **Trace:** Tables: arq_jobs; API: API-ADM-033, API-ADM-034, API-ADM-035, API-ADM-036; UI: UI-ADM-03 |
| FR-095 | M | Bulk import jobs workflow | The system shall support uploading XLSX/CSV import files, validating rows asynchronously, reporting per-row errors, and committing valid rows atomically. **Acceptance:** AC-095 (Section 22). **Trace:** Tables: import_jobs; API: API-ADM-037, API-ADM-039, API-ADM-038, API-ADM-040, API-ADM-041, API-ADM-042; UI: UI-ADM-03 |
| FR-096 | M | Backups and service health checks | The system shall record automated database/MinIO backup runs, support controlled restore requests, and expose unauthenticated liveness and readiness endpoints. **Acceptance:** AC-096 (Section 22). **Trace:** Tables: backup_runs; API: API-ADM-043, API-ADM-044, API-ADM-046, API-ADM-045, API-ADM-047, API-ADM-048; UI: UI-ADM-03 |

### 7.16 M16 Notifications, Templates & Files

*Capabilities:* In-app, email, Telegram and SMS notifications, bilingual templates, delivery logs and private/signed file attachments. *Depends on:* IAM, ADM.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
|---|---|---|---|
| FR-097 | M | In-app notification inbox | The system shall store bilingual in-app notifications and let authenticated users list unread alerts, mark one read, or mark all read. **Acceptance:** AC-097 (Section 22). **Trace:** Tables: notifications; API: API-NTF-001, API-NTF-002, API-NTF-003; UI: UI-NTF-01, UI-IAM-04 |
| FR-098 | M | Bilingual notification templates | The system shall manage Jinja2 sandboxed EN/KH notification templates for email, Telegram, SMS, and in-app channels with live preview rendering. **Acceptance:** AC-098 (Section 22). **Trace:** Tables: notification_templates; API: API-NTF-004, API-NTF-006, API-NTF-005, API-NTF-007, API-NTF-008; UI: UI-NTF-01 |
| FR-099 | M | Outbound delivery log and retry | The system shall record every outbound email, Telegram, and SMS delivery attempt in append-only notification_deliveries and allow admins to retry failed deliveries. **Acceptance:** AC-099 (Section 22). **Trace:** Tables: notification_deliveries; API: API-NTF-009, API-NTF-010; UI: UI-NTF-01 |
| FR-100 | M | Secure private file attachments | The system shall store uploaded files (bank transfer slips, course assets, certificate PDFs) in MinIO/S3 with magic-byte MIME verification, malware scan status, and short-lived signed download URLs. **Acceptance:** AC-100 (Section 22). **Trace:** Tables: attachments; API: API-NTF-011, API-NTF-012, API-NTF-013, API-NTF-014; UI: UI-NTF-01, UI-ORD-02 |

# 8. Business Rules

Business rules are enforced in the backend domain services (`backend/app/services/`) and reinforced by PostgreSQL constraints. Any client (`frontend-admin`, `frontend-web`, Telegram Mini App, or API consumer) is governed by the same rules. Monetary arithmetic uses Python `Decimal` and PostgreSQL `NUMERIC` with `ROUND_HALF_UP` unless specified otherwise. Illustrative exchange rate used in examples: **USD 1 = KHR 4,100** (configurable in `exchange_rates`). Illustrative tax codes: **`NT` (0% educational exempt)** and **`VAT10` (10% taxable B2B training)** — configuration examples only, to be confirmed by a licensed Cambodian tax adviser (Appendix M).

### 8.1 Business Rule Register

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
|---|---|---|---|
| BR-CAT-01 | Single-brand catalog scope | All courses belong to the single ICT BMC Digital Academy brand; there is no multi-tenant isolation or open self-service marketplace. Only users holding `admin` role may create instructor accounts and assign instructors to courses via `courses.instructor_id` or `course_instructors`. | Future multi-brand or marketplace expansion requires a dedicated architecture Change Request. |
| BR-CAT-02 | Bilingual EN/KH mandatory fields | Every published category, course, module, lesson, and quiz question shall populate non-empty English (`_en`) and Khmer (`_kh`) title/prompt fields. Publishing a course with missing Khmer text returns 422 BILINGUAL_TEXT_REQUIRED. | Draft courses may temporarily save English-only or Khmer-only placeholders. |
| BR-CAT-03 | Unique course slug and catalog visibility | `courses.slug` is lowercase ASCII kebab-case and unique across the academy. Only courses with `status = 'published'` appear in `GET /api/v1/catalog`; `draft` and `archived` courses return 404 to public visitors while enrolled students retain access to `archived` courses. | Admins and assigned instructors may preview `draft` courses in the admin portal. |
| BR-CAT-04 | Verified course reviews | Only students with an active or completed enrollment in a course may submit a rating (integer 1–5) and review. One review per `(user_id, course_id)` is allowed; `courses.avg_rating` is recomputed transactionally from published reviews. | Content Moderators may hide abusive reviews (`is_published = FALSE`) with audit logging. |
| BR-CUR-01 | Course publication completeness gate | Transitioning a course `draft → published` requires at least 1 module, at least 1 lesson, bilingual titles/summaries, a valid category and instructor, `price_usd = 0` when `is_free = TRUE` (or `> 0` when FALSE), and every video lesson linked to a ready HLS manifest or external video key. | Publishing creates an immutable snapshot in `course_versions`. |
| BR-CUR-02 | Atomic curriculum ordering | Modules within a course and lessons within a module maintain contiguous `sort_order` integers starting at 0. Reorder operations execute inside a single transaction updating all sibling rows atomically. | Concurrent reorders using stale `row_version` return 409 STALE_VERSION. |
| BR-CUR-03 | Free preview lesson rules | Lessons flagged `is_free_preview = TRUE` allow unauthenticated or unenrolled visitors to view article content or request a short-lived signed HLS preview URL. Quiz lessons cannot be flagged `is_free_preview = TRUE`. | Preview playback tokens are rate-limited per IP and logged with `is_preview = TRUE`. |
| BR-VID-01 | Protected HLS signed playback URLs | `video_service.py` issues short-lived signed HLS (`.m3u8`) playback URLs (default TTL `900` seconds = 15 minutes, configurable via `academy_settings.signed_url_ttl_secs`) only when the caller is enrolled (`enrollments.status IN ('active','completed')`), is an admin/assigned instructor, or `lessons.is_free_preview = TRUE`. Unenrolled requests return 403 NOT_ENROLLED. | Raw MinIO object keys and unsigned permanent CDN URLs are never exposed to student clients. |
| BR-VID-02 | Video adapter abstraction | Video storage and streaming operate behind a unified adapter interface supporting `local_minio` (MinIO + FFmpeg ABR transcode to 360p/720p/1080p `.m3u8`), `cloudflare_stream`, and `bunny_net`, selected via `integration_configs`. Switching adapters requires no database schema change. | Local dev defaults to `local_minio` mock/FFmpeg mode. |
| BR-VID-03 | Video watch completion threshold | A video lesson is marked `is_completed = TRUE` automatically when `watched_secs ÷ duration_secs × 100 >= video_complete_threshold_pct` (default **90.00%**). Example: for a `600` s video at 90%, reaching **540 s** marks the lesson complete. | Students cannot mark video lessons complete early via a spoofed client flag without reaching the threshold unless overridden by an Academy Admin for accessibility. |
| BR-QIZ-01 | Server-side quiz grading and answer secrecy | `quiz_questions.correct_option_index` is strictly stripped from student API responses during `start` and active attempts. Grading runs exclusively on the backend: `score_pct = round(correct_count ÷ total_questions × 100, 2)` (`ROUND_HALF_UP`); `passed = (score_pct >= passing_score_pct)`. Example: `8 / 10 = 80.00%` passes an 80% threshold; `7 / 10 = 70.00%` fails. | Explanations (`explanation_en`, `explanation_kh`) are returned only after the attempt is submitted. |
| BR-QIZ-02 | Quiz max attempts and timer enforcement | Students may not start or submit a new attempt once `attempt_count >= quizzes.max_attempts` (when `max_attempts > 0`), returning 409 MAX_ATTEMPTS_EXCEEDED. When `time_limit_mins` is set, submissions arriving after `started_at + time_limit_mins + 30 s grace` return 409 QUIZ_TIME_EXPIRED. | Academy Admins or assigned instructors may grant an extra attempt via an audited reset action. |
| BR-QIZ-03 | Required quiz pass unlocks certificate | A quiz lesson is marked `is_completed = TRUE` only when at least one attempt has `passed = TRUE`. If `quizzes.is_required_for_cert = TRUE`, a student cannot receive a course certificate until passing even if all video lessons are watched. | Non-required practice quizzes do not block certificate issuance. |
| BR-ORD-01 | Server-side pricing and coupon calculation | Course prices are stored in USD (`price_usd NUMERIC(18,4)`). Coupons apply either `percent` or `fixed_usd` discount, never reducing `amount_usd` below `0.00`. Worked example: `CRS-001` priced **USD 49.00** with 15% coupon `KHMER15` → discount = `round(49.00 × 15 ÷ 100, 2) =` **USD 7.35**; net = **USD 41.65**. All client-submitted totals are ignored. | Expired, inactive or exhausted coupons (`used_count >= max_uses`) return 422 COUPON_INVALID. |
| BR-ORD-02 | Dual-currency USD/KHR conversion and rounding | Equivalent KHR is calculated at the effective `exchange_rates` row on checkout date: `raw_khr = amount_usd × rate`; cash/KHQR KHR payable is rounded to the nearest **100 KHR** (`ROUND_HALF_UP`), storing `rounding_diff_khr = amount_khr − raw_khr`. Example at **4,100**: USD 49.00 → **KHR 200,900** (diff `0`); USD 41.65 × 4,100 = `170,765` → **KHR 170,800** (diff `+35`). | USD payments keep 2 decimal places (`rounding_unit = 0.01`). |
| BR-ORD-03 | Configurable tax calculation | Tax is calculated per line from `tax_codes` (`NT` 0% default for educational courses, `VAT10` 10% example for taxable B2B training). Exclusive example: net **USD 120.00** at 10% → tax **USD 12.00**, total **USD 132.00** (`KHR 541,200` at 4,100). Tax rules are never hard-coded. | Final VAT classification for digital education in Cambodia must be confirmed by a licensed tax adviser (Appendix M, OD-02). |
| BR-ORD-04 | Bakong KHQR atomic unlock | On verified KHQR webhook (or sandbox confirm endpoint), `payment_service.py` locks the `orders` row (`SELECT ... FOR UPDATE`), validates `amount` and `currency` match the order, marks `orders.status = 'paid'`, stamps `paid_at`, increments `coupons.used_count` if applicable, inserts `enrollments` (`source = 'khqr'`), increments `courses.enrolled_count`, writes an `audit_logs` row and queues a Telegram welcome notification — all in **one database transaction**. Duplicate webhooks with the same `khqr_ref` are idempotent and return 200 without double enrollment. | Amount or currency mismatch marks `khqr_transactions.webhook_status = 'mismatch'`, does NOT unlock the course, and alerts Finance. |
| BR-ORD-05 | Free course instant enrollment | When `courses.is_free = TRUE` and `price_usd = 0.00`, checkout bypasses Bakong KHQR, creates an `orders` record with `payment_method = 'free'`, `status = 'paid'`, `amount_usd = 0.00`, and immediately creates `enrollments` (`source = 'free'`). | Duplicate enrollment for the same `(user_id, course_id)` returns 409 ALREADY_ENROLLED. |
| BR-ORD-06 | Manual bank transfer verification | Students selecting `manual_bank` upload a transfer slip (`bank_transfer_proofs`) with a unique `transfer_ref` (duplicates return 409 DUPLICATE_REFERENCE). Only a Finance & Orders Officer (`ord.proofs:A`) may approve, which atomically marks the order `paid` and unlocks enrollment. Rejections require a mandatory reason and notify the student. | Approver cannot be the submitting student. |
| BR-ORD-07 | Refund limits and enrollment revocation | Refund `amount_usd` must be `> 0` and `<= order.amount_usd − Σ prior processed refunds`. Processing a refund transitions `orders.status = 'refunded'` (when fully refunded) and, if `revoke_enrollment = TRUE`, marks `enrollments.status = 'revoked'` and writes an `enrollment_events` entry. | Partial refunds without revoking access require Finance Officer or Super Admin reason. |
| BR-ENR-01 | Unique active enrollment per course | At most one `enrollments` row may exist per `(user_id, course_id)`. Manual admin grants (`source = 'admin_grant'`) create an enrollment with `order_id = NULL` and require an audit reason. | Revoked enrollments may be reactivated via manual admin grant rather than creating a duplicate row. |
| BR-LRN-01 | Course progress_pct recalculation | `progress_service.py` computes `enrollments.progress_pct = round(completed_required_lessons ÷ total_required_lessons × 100, 2)` (`ROUND_HALF_UP`). Example: `9 / 12 =` **75.00%**; `12 / 12 =` **100.00%**. Optional lessons (`is_required = FALSE`) do not block 100% completion. | Recalculated inside the same transaction as every lesson completion or quiz pass. |
| BR-LRN-02 | Daily study streak in Asia/Phnom_Penh | Any meaningful progress event (lesson watch increment ≥ 30 s, lesson complete, or quiz attempt) evaluates `today_local` in **Asia/Phnom_Penh** (`UTC+7`): if `last_study_date == today_local`, streak is unchanged; if `last_study_date == today_local − 1 day`, `streak_days += 1`; otherwise `streak_days = 1`. Example: activity at `23:50` ICT followed by `00:10` ICT next calendar day advances the streak. | At most one `study_streak_logs` row is written per `(user_id, study_date)`. |
| BR-LRN-03 | Automatic certificate eligibility gate | When `enrollments.progress_pct == 100.00`, all required quizzes (`is_required_for_cert = TRUE`) are passed, and `courses.certificate_enabled = TRUE`, the backend atomically sets `enrollments.status = 'completed'`, `completed_at = now()`, inserts a `certificates` row in `queued` status with a unique `certificate_code` (Appendix G), and enqueues an **ARQ background job** to render the PDF. | Re-saving progress on an already completed enrollment must never create a duplicate certificate (`UQ(user_id, course_id)`). |
| BR-CRT-01 | Verifiable bilingual PDF certificates | `certificate_service.py` renders an A4 landscape PDF with embedded `Noto Sans Khmer` containing the frozen graduate name, English & Khmer course titles, completion date, unique `certificate_code` (e.g. `ELMS-2026-000142`), and a **QR code** encoding `/[locale]/verify/[certificate_code]`. Once stored in MinIO, status becomes `issued` and a Telegram/email link is dispatched. | Changing a student's name later does NOT alter previously issued certificate snapshots. |
| BR-CRT-02 | Public QR verification and revocation | `GET /api/v1/public/verify/{certificate_code}` requires no authentication and returns the authenticity badge, graduate name, course titles, issue date, and status (`issued` or `revoked` with reason). Every lookup inserts a privacy-hashed row into `certificate_verifications`. Only Super Admin / Academy Admin may revoke a certificate with a mandatory reason. | Unknown codes return 404 CERTIFICATE_NOT_FOUND. |
| BR-TGB-01 | Telegram Mini App initData authentication | `POST /api/v1/auth/telegram-login` verifies the Telegram WebApp `initData` HMAC-SHA256 signature using the Bot Token secret and checks `auth_date` is within **300 seconds** (5 minutes). Invalid signatures or stale payloads return 401 INVALID_TELEGRAM_SIGNATURE. | Auto-provisions a `student` user if `telegram_user_id` is unseen, or logs into the linked account. |
| BR-TGB-02 | Telegram webhook security and idempotency | `POST /api/v1/telegram/webhook` rejects calls missing a valid `X-Telegram-Bot-Api-Secret-Token` header with 401. Each `update_id` is persisted in `telegram_webhook_events` (`UQ`); duplicate retries return 200 immediately. `/mycourses` returns active enrollments with `progress_pct` and deep links. | Unlinked Telegram users receive instructions and a one-time link button. |
| BR-TGB-03 | Daily study-streak nudge cron | An ARQ cron job runs daily at `academy_settings.streak_reminder_hour_local` (default **19:00 Asia/Phnom_Penh**) selecting active students with `reminders_opt_in = TRUE`, linked Telegram chat, unfinished active enrollments (`progress_pct < 100`), and no `study_streak_logs` entry for `today_local`. One nudge per `(user_id, scheduled_date)` is enforced via `study_reminder_schedules`. | Students who studied today or opted out are skipped. |
| BR-INS-01 | Instructor revenue share calculation | When optional Module M11 payouts are enabled, net order amount = paid `amount_usd − tax_usd − refunded_usd`. Instructor share = `round(net × revenue_share_pct ÷ 100, 2)` (`ROUND_HALF_UP`). Worked example: 10 orders × USD 49.00 (`490.00`) + 2 coupon orders × USD 41.65 (`83.30`) − 1 refund × USD 49.00 = **USD 524.30** net; at **30.00%**, instructor payout = **USD 157.29** and academy retains **USD 367.01**. | Co-instructors split the instructor pool according to `course_instructors.split_pct` summing to 100%. |
| BR-SEC-01 | Instructor record scope and privacy | Users with `users.role = 'instructor'` and `record_scope = 'assigned'` see only courses assigned via `courses.instructor_id` or `course_instructors`, plus quizzes, Q&A, and progress aggregates for those courses. Direct access to unassigned courses returns 404. Student passwords, MFA secrets and raw Bakong tokens are never returned to any role. | Admins hold `all` scope; students hold `own` scope for orders, progress and certificates. |
| BR-AUD-01 | Immutable hash-chained audit trail | Every critical event (login/logout/lockout, role change, course publish/unpublish, KHQR confirm, manual bank approval, refund, manual enrollment, quiz attempt reset, certificate issue/revoke, integration secret update) writes an INSERT-only `audit_logs` row chained via SHA-256 (`prev_hash → row_hash`). | UPDATE and DELETE privileges are revoked from the application DB role; nightly job verifies chain integrity. |

# 9. Non-Functional Requirements

Non-functional requirements are measurable. Targets marked "Proposed" are ICT BMC proposals pending stakeholder confirmation (Appendix M). The reference workload for performance targets is defined in NFR rows "Concurrent users" and "Large dataset handling". Security requirements are specified separately in Section 19.

### 9.1 Quality Attribute Requirements

| NFR ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
| NFR-01 | Performance | API response time | Proposed: p95 <= 250 ms and p99 <= 600 ms for catalog reads, course details, and progress updates; p95 <= 800 ms for KHQR checkout, webhook unlock, and quiz grading under reference load. |
| NFR-02 | Performance | Page load time (Web & Mini App) | Proposed: mobile LCP <= 2.2 s and FCP <= 1.2 s on simulated 4G Cambodia networks (10 Mbps, 80 ms RTT) for /[locale] catalog and /[locale]/my-learning. |
| NFR-03 | Performance | HLS video playback startup | Proposed: time-to-first-frame (TTFF) <= 2.0 s for 360p/720p adaptive HLS streams over CDN/MinIO and automatic bitrate switching without manual reload. |
| NFR-04 | Performance | Signed playback URL issuance | Proposed: GET /api/v1/videos/{lesson_id}/playback-url responds in <= 120 ms p95 including enrollment verification and token audit logging. |
| NFR-05 | Performance | ARQ certificate generation SLA | Proposed: bilingual PDF certificate with embedded Noto Sans Khmer and QR code renders, uploads to MinIO, and transitions queued -> issued within 15 s p95. |
| NFR-06 | Performance | Telegram webhook latency | Proposed: POST /api/v1/telegram/webhook acknowledges Telegram within 500 ms p95 (heavy work offloaded asynchronously). |
| NFR-07 | Performance | Concurrent users | Proposed reference load: 2,000 concurrent students browsing/streaming, 200 concurrent quiz submissions, and 50 concurrent admins/instructors on one scalable cluster. |
| NFR-08 | Performance | Transaction throughput | Proposed: sustain 100 lesson progress heartbeats/sec and 30 KHQR order/webhook confirmations/sec without deadlocks or double enrollments. |
| NFR-09 | Performance | Large dataset handling | Reference test dataset: 100,000 students, 500 courses, 15,000 lessons, 500,000 enrollments, 10,000,000 lesson_progress/watch events, 200,000 orders and 100,000 certificates. |
| NFR-10 | Performance | Report generation | Proposed: dashboard KPIs <= 1.5 s; standard reports <= 4 s; exports > 5,000 rows execute asynchronously via ARQ and finish within 2 minutes for 100,000 rows. |
| NFR-11 | Performance | Daily reminder batch processing | Proposed: ARQ daily streak nudge cron dispatches 10,000 Telegram reminders within 10 minutes respecting Telegram Bot API rate limits (<= 30 msg/sec). |
| NFR-12 | Availability | Service availability | Proposed SLA: 99.5% monthly availability for web, API, KHQR webhook, and public verify endpoints excluding announced Sunday 00:00–03:00 ICT maintenance. |
| NFR-13 | Availability | Zero-downtime migrations | Database schema changes follow expand/contract patterns with Alembic; planned maintenance announced >= 72 hours ahead. |
| NFR-14 | Reliability | Atomic payment unlock durability | Synchronous PostgreSQL commit guarantees no confirmed KHQR order is lost or unlocked twice; duplicate webhook retries return 200 idempotently. |
| NFR-15 | Reliability | Recovery point objective (RPO) | Proposed RPO <= 15 minutes with continuous WAL archiving and daily encrypted MinIO bucket sync. |
| NFR-16 | Reliability | Recovery time objective (RTO) | Proposed RTO <= 4 hours for full service restoration validated via quarterly runbook drills. |
| NFR-17 | Reliability | Idempotency guarantees | Checkout, KHQR webhook, proof approval, enrollment grant, certificate generate, and Telegram webhook endpoints support idempotency keys or natural unique guards. |
| NFR-18 | Reliability | ARQ job retry resilience | Failed ARQ jobs (certificate PDF, transcode, Telegram nudge, report export) retry up to 3 times with exponential backoff and surface in Admin › Ops & Jobs. |
| NFR-19 | Scalability | Horizontal scaling | Stateless FastAPI API replicas, Next.js frontends, and ARQ worker pools scale independently using shared PostgreSQL, Redis, and MinIO/S3. |
| NFR-20 | Scalability | Video delivery offloading | Production deployments can switch video_hls adapter from local_minio to Cloudflare Stream or Bunny.net CDN without database schema modifications. |
| NFR-21 | Maintainability | Monorepo modularity | Clean 4-folder monorepo (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`); backend separates routers, schemas, models, services, adapters, and ARQ worker tasks. |
| NFR-22 | Maintainability | Code quality gates | Backend: Python 3.12+, ruff, mypy, pytest >= 80% coverage across payment/video/progress/quiz/certificate services. Frontends: TypeScript strict, ESLint, Vitest. |
| NFR-23 | Maintainability | Database migrations | All schema mutations managed by versioned Alembic scripts; seed script provides reproducible demo data (1 admin, 1 instructor, 1 student, 2 bilingual courses). |
| NFR-24 | Maintainability | API versioning and OpenAPI | All endpoints prefixed `/api/v1`; auto-generated OpenAPI 3.1 schema drives typed TypeScript clients in both Next.js apps. |
| NFR-25 | Maintainability | Configuration over code | Exchange rates, tax codes, KHQR mode, HLS provider, video completion %, signed URL TTL, and reminder hour are stored in DB/env configuration — never hard-coded. |
| NFR-26 | Usability | Mobile-first learning UX | Students on 360 px smartphones can discover a course, pay via Bakong KHQR, play HLS lessons, complete a quiz, and view certificates with one-thumb navigation. |
| NFR-27 | Usability | Telegram Mini App ergonomics | frontend-web adapts cleanly inside Telegram WebView respecting theme parameters, safe-area insets, and BackButton/MainButton events. |
| NFR-28 | Usability | Admin authoring efficiency | An instructor can create a course with 1 module, 3 lessons, and a 5-question bilingual quiz in <= 10 minutes. |
| NFR-29 | Accessibility | WCAG 2.2 Level AA | Web and admin UIs satisfy WCAG 2.2 AA contrast, focus indicators, keyboard navigation, ARIA labels, and video player captions/controls. |
| NFR-30 | Compatibility | Browser and WebView support | Latest two versions of Chrome, Safari, Edge, Firefox, Android Chrome WebView, and iOS/Android Telegram embedded Mini App WebView. |
| NFR-31 | Compatibility | Responsive breakpoints | frontend-admin optimized for >= 1024 px desktop/tablet; frontend-web responsive across 360 px mobile, 768 px tablet, and >= 1280 px desktop. |
| NFR-32 | Localization | Khmer Unicode rendering | All web pages, Telegram messages, XLSX exports, and generated PDF certificates render Khmer script accurately using embedded Noto Sans Khmer without clipped subscripts. |
| NFR-33 | Localization | Bilingual routing (next-intl) | Full `[locale]` routing (`/en`, `/km`) in both Next.js apps with missing-translation CI checks and native Khmer editorial review. |
| NFR-34 | Localization | Dual currency & Phnom Penh timezone | Base prices stored in USD NUMERIC(18,4); KHR displayed rounded to 100 KHR with ៛ symbol; all business dates and streaks evaluated in Asia/Phnom_Penh (UTC+7). |
| NFR-35 | Data | Exact numeric precision | All monetary fields NUMERIC(18,4), exchange rates NUMERIC(18,8), percentages NUMERIC(5,2); FLOAT/DOUBLE/REAL prohibited across PostgreSQL schema and Python calculations. |
| NFR-36 | Data | Data retention | Proposed: financial orders, refunds, certificates, and audit logs retained 7–10 years (pending legal/tax confirmation); transient video watch heartbeats pruned/aggregated after 180 days. |
| NFR-37 | Privacy | Personal data minimization | Public certificate verification displays frozen name/course snapshots only and hashes viewer IPs; Telegram IDs and phone numbers are hidden from public APIs. |
| NFR-38 | Auditability | Immutable audit coverage | Every security, payment, manual enrollment, quiz reset, and certificate revocation event writes a SHA-256 hash-chained audit_logs row. |
| NFR-39 | Auditability | Financial reconciliation | Every paid order, coupon redemption, refund, and optional instructor payout reconciles line-to-header and exports balanced daily journal summaries. |
| NFR-40 | Operability | Structured observability | JSON structured logs with request_id, user_id, and job_key; Prometheus metrics for API latency, ARQ queue depth, transcode duration, and webhook failure counts. |
| NFR-41 | Operability | Health checks | Container healthchecks call `/api/v1/health/live` and `/api/v1/health/ready` verifying PostgreSQL, Redis, and storage connectivity. |
| NFR-42 | Backup | Automated backup schedule | Daily encrypted PostgreSQL dump + continuous WAL archiving + daily MinIO sync for certificates and uploaded slips; retained 35 daily, 12 monthly. |
| NFR-43 | Backup | Monthly restore verification | Automated monthly restore test into an isolated container checking row counts, audit hash chain, and sample certificate PDF integrity. |
| NFR-44 | Deployment | Docker Compose parity | Root `docker-compose.yml` orchestrates PostgreSQL, Redis, MinIO, backend, arq-worker, frontend-admin, frontend-web, and Nginx using identical non-root container images. |
| NFR-45 | Supportability | Traceable error responses | Every API error JSON includes a unique `request_id` and machine-readable `code` enabling rapid support triage without logging secrets. |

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

# 10. Database Design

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

### 10.2 Normalized PostgreSQL Table Specifications

The data dictionary defines 77 tables. Each table lists its standard columns followed by table-specific columns; audit and versioning columns follow the kind definitions in Section 10.1. Single-brand academy schema (no tenant_id required). All tables are in third normal form except deliberate, documented projections (`enrollments.progress_pct`, `users.streak_days`, `courses.avg_rating`) which are maintained transactionally from their source records and checked by nightly reconciliation jobs.

#### 10.2.1 categories

Bilingual course catalog categories with display ordering. Module: M02 Course Catalog & Categories. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| slug | VARCHAR(80) | UQ | N | — | URL-friendly unique slug. |
| name_en | VARCHAR(120) | — | N | — | Category name (English). |
| name_kh | VARCHAR(120) | — | N | — | Category name (Khmer). |
| icon | VARCHAR(60) | — | Y | NULL | Lucide icon name or image URL. |
| sort_order | INTEGER | IDX | N | 0 | Display sort order ascending. |
| is_active | BOOLEAN | — | N | TRUE | Visible on public catalog. |

#### 10.2.2 courses

Bilingual course master record with pricing, instructor assignment and publication state. Module: M02 Course Catalog & Categories. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| category_id | UUID | FK→categories; IDX | N | — | Primary course category. |
| instructor_id | UUID | FK→users; IDX | N | — | Lead assigned instructor. |
| slug | VARCHAR(140) | UQ | N | — | Public URL slug for /[locale]/courses/[slug]. |
| title_en | VARCHAR(200) | — | N | — | Course title (English). |
| title_kh | VARCHAR(200) | — | N | — | Course title (Khmer). |
| summary_en | TEXT | — | N | — | Short marketing summary (English). |
| summary_kh | TEXT | — | N | — | Short marketing summary (Khmer). |
| description_en | TEXT | — | Y | NULL | Full syllabus overview (English, Markdown). |
| description_kh | TEXT | — | Y | NULL | Full syllabus overview (Khmer, Markdown). |
| level | VARCHAR(20) | IDX | N | 'beginner' | CHECK IN ('beginner','intermediate','advanced'). |
| price_usd | NUMERIC(18,4) | — | N | 0.0000 | Base price in USD, CHECK >= 0. |
| is_free | BOOLEAN | — | N | FALSE | TRUE when price_usd = 0; enables direct free enroll. |
| thumbnail_url | VARCHAR(500) | — | Y | NULL | Public thumbnail asset URL. |
| promo_video_key | VARCHAR(300) | — | Y | NULL | Optional public preview HLS key. |
| certificate_enabled | BOOLEAN | — | N | TRUE | Issues QR certificate on 100% completion + quizzes passed. |
| avg_rating | NUMERIC(3,2) | — | N | 0.00 | Projection from approved course_reviews. |
| enrolled_count | INTEGER | — | N | 0 | Projection of active enrollments. |
| total_duration_secs | INTEGER | — | N | 0 | Sum of lesson durations in seconds. |
| tax_code_id | UUID | FK→tax_codes | Y | NULL | Default tax code (usually NT 0%). |
| published_at | TIMESTAMPTZ | — | Y | NULL | First publication timestamp. |

#### 10.2.3 course_tags

Reusable bilingual tags for catalog discovery and filtering. Module: M02 Course Catalog & Categories. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| slug | VARCHAR(60) | UQ | N | — | URL slug. |
| name_en | VARCHAR(80) | — | N | — | English tag label. |
| name_kh | VARCHAR(80) | — | Y | NULL | Khmer tag label. |

#### 10.2.4 course_tag_links

Many-to-many join between courses and course_tags. Module: M02 Course Catalog & Categories. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| course_id | UUID | FK→courses; PK(course_id,tag_id) | N | — | Course. |
| tag_id | UUID | FK→course_tags | N | — | Tag. |

#### 10.2.5 course_prerequisites

Optional prerequisite course dependencies. Module: M02 Course Catalog & Categories. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| course_id | UUID | FK→courses; PK(course_id,prerequisite_course_id) | N | — | Target course. |
| prerequisite_course_id | UUID | FK→courses | N | — | Required prior course, CHECK <> course_id. |

#### 10.2.6 course_reviews

Student course ratings and written reviews (moderated). Module: M02 Course Catalog & Categories. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| course_id | UUID | FK→courses; IDX | N | — | Reviewed course. |
| user_id | UUID | FK→users; UQ(course_id,user_id) | N | — | Enrolled student reviewer. |
| rating | SMALLINT | — | N | — | Star rating, CHECK BETWEEN 1 AND 5. |
| comment | TEXT | — | Y | NULL | Review comment text. |
| is_published | BOOLEAN | — | N | TRUE | Hidden by moderator when FALSE. |

#### 10.2.7 modules

Ordered curriculum sections belonging to a course. Module: M03 Curriculum & Course Builder. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| course_id | UUID | FK→courses; IDX | N | — | Parent course. |
| title_en | VARCHAR(200) | — | N | — | Module title (English). |
| title_kh | VARCHAR(200) | — | N | — | Module title (Khmer). |
| sort_order | INTEGER | IDX(course_id,sort_order) | N | 0 | Display sequence within course. |

#### 10.2.8 lessons

Individual learning items inside a module (video, article, quiz, download). Module: M03 Curriculum & Course Builder. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| module_id | UUID | FK→modules; IDX | N | — | Parent module. |
| title_en | VARCHAR(200) | — | N | — | Lesson title (English). |
| title_kh | VARCHAR(200) | — | N | — | Lesson title (Khmer). |
| type | VARCHAR(20) | IDX | N | 'video' | CHECK IN ('video','article','quiz','download'). |
| video_url_or_key | VARCHAR(500) | — | Y | NULL | HLS manifest key, Cloudflare/Bunny ID or URL. |
| media_asset_id | UUID | FK→media_assets | Y | NULL | Linked uploaded video/file asset. |
| duration_secs | INTEGER | — | N | 0 | Expected duration in seconds, CHECK >= 0. |
| content_en | TEXT | — | Y | NULL | Bilingual article/notes (English, Markdown). |
| content_kh | TEXT | — | Y | NULL | Bilingual article/notes (Khmer, Markdown). |
| attachment_url | VARCHAR(500) | — | Y | NULL | Downloadable PDF/worksheet asset URL or key. |
| is_free_preview | BOOLEAN | — | N | FALSE | Accessible via signed preview URL without enrollment. |
| is_required | BOOLEAN | — | N | TRUE | Counts toward enrollments.progress_pct when TRUE. |
| sort_order | INTEGER | IDX(module_id,sort_order) | N | 0 | Display sequence within module. |

#### 10.2.9 lesson_resources

Additional downloadable files and reference links attached to a lesson. Module: M03 Curriculum & Course Builder. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| lesson_id | UUID | FK→lessons; IDX | N | — | Parent lesson. |
| title_en | VARCHAR(150) | — | N | — | Resource label (English). |
| title_kh | VARCHAR(150) | — | Y | NULL | Resource label (Khmer). |
| resource_type | VARCHAR(20) | — | N | 'file' | CHECK IN ('file','external_link'). |
| url_or_key | VARCHAR(500) | — | N | — | MinIO object key or HTTPS link. |
| sort_order | INTEGER | — | N | 0 | Display sequence. |

#### 10.2.10 course_versions

Immutable snapshot created each time a course is published. Module: M03 Curriculum & Course Builder. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| course_id | UUID | FK→courses; IDX | N | — | Source course. |
| version_no | INTEGER | UQ(course_id,version_no) | N | — | Sequential publish version. |
| snapshot_json | JSONB | — | N | '{}' | Serialized modules, lessons and pricing snapshot. |
| published_by | UUID | FK→users | N | — | Approving admin/instructor. |

#### 10.2.11 media_assets

Uploaded video, PDF, image and HLS package records stored in MinIO/S3. Module: M04 Video Streaming & Media Management. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| course_id | UUID | FK→courses; IDX | Y | NULL | Associated course (optional). |
| asset_type | VARCHAR(20) | IDX | N | 'video' | CHECK IN ('video','pdf','image','archive'). |
| provider | VARCHAR(30) | — | N | 'local_minio' | CHECK IN ('local_minio','cloudflare_stream','bunny_net'). |
| raw_object_key | VARCHAR(500) | — | N | — | Original upload object key. |
| hls_manifest_key | VARCHAR(500) | — | Y | NULL | Adaptive .m3u8 master playlist key. |
| external_video_id | VARCHAR(150) | — | Y | NULL | Cloudflare Stream or Bunny video UID. |
| mime_type | VARCHAR(100) | — | N | — | Verified MIME type. |
| size_bytes | BIGINT | — | N | — | File size in bytes. |
| duration_secs | INTEGER | — | Y | NULL | Extracted duration from FFmpeg/provider. |
| resolution_max | VARCHAR(20) | — | Y | NULL | Highest rendition (e.g. 1080p, 720p). |
| ready_for_playback | BOOLEAN | — | N | FALSE | TRUE once HLS transcode succeeds. |

#### 10.2.12 video_transcode_jobs

Asynchronous HLS transcoding jobs via ARQ + FFmpeg or external provider. Module: M04 Video Streaming & Media Management. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| media_asset_id | UUID | FK→media_assets; IDX | N | — | Source media asset. |
| provider | VARCHAR(30) | — | N | 'local_ffmpeg' | Transcode backend adapter. |
| target_renditions | JSONB | — | N | '["360p","720p","1080p"]' | ABR ladder requested. |
| progress_pct | NUMERIC(5,2) | — | N | 0.00 | Transcode progress %. |
| error_message | TEXT | — | Y | NULL | Failure details. |
| completed_at | TIMESTAMPTZ | — | Y | NULL | Finish timestamp. |

#### 10.2.13 video_playback_tokens

Audit log of issued short-lived signed HLS playback URLs. Module: M04 Video Streaming & Media Management. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| user_id | UUID | FK→users; IDX | Y | NULL | Requesting user (NULL for anonymous free preview). |
| lesson_id | UUID | FK→lessons; IDX | N | — | Target video lesson. |
| token_hash | CHAR(64) | UQ | N | — | SHA-256 hash of signed playback token. |
| is_preview | BOOLEAN | — | N | FALSE | TRUE if issued under is_free_preview rule. |
| ip_address | INET | — | Y | NULL | Client IP bound to token policy. |
| expires_at | TIMESTAMPTZ | IDX | N | — | Expiry timestamp (default +900 s). |

#### 10.2.14 video_watch_events

Periodic player telemetry for engagement analytics and drop-off heatmaps. Module: M04 Video Streaming & Media Management. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| user_id | UUID | FK→users; IDX | N | — | Watching student. |
| lesson_id | UUID | FK→lessons; IDX | N | — | Video lesson. |
| session_id | UUID | — | N | — | Client player session UUID. |
| position_secs | INTEGER | — | N | — | Current playhead position in seconds. |
| playback_rate | NUMERIC(3,2) | — | N | 1.00 | Speed (e.g. 1.00, 1.50). |
| rendition | VARCHAR(10) | — | Y | NULL | Active HLS level (360p/720p/1080p). |
| event_type | VARCHAR(20) | — | N | 'heartbeat' | CHECK IN ('play','pause','seek','heartbeat','complete'). |

#### 10.2.15 quizzes

Assessment configuration attached one-to-one with a quiz lesson. Module: M05 Quizzes & Assessments. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| lesson_id | UUID | FK→lessons; UQ | N | — | Owning quiz lesson. |
| passing_score_pct | NUMERIC(5,2) | — | N | 80.00 | Minimum % required to pass, CHECK 1–100. |
| time_limit_mins | INTEGER | — | Y | NULL | Optional countdown timer in minutes. |
| max_attempts | SMALLINT | — | N | 3 | Maximum allowed attempts per student (0 = unlimited). |
| shuffle_questions | BOOLEAN | — | N | FALSE | Randomizes question order per attempt. |
| is_required_for_cert | BOOLEAN | — | N | TRUE | Must be passed before certificate generation. |

#### 10.2.16 quiz_questions

Bilingual multiple-choice questions for a quiz. Module: M05 Quizzes & Assessments. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| quiz_id | UUID | FK→quizzes; IDX | N | — | Parent quiz. |
| question_en | TEXT | — | N | — | Question prompt (English). |
| question_kh | TEXT | — | N | — | Question prompt (Khmer). |
| options_json | JSONB | — | N | '[]' | Array of {en, kh} answer options (min 2, max 6). |
| correct_option_index | SMALLINT | — | N | — | Zero-based index of correct option; hidden from student API. |
| explanation_en | TEXT | — | Y | NULL | Post-submission explanation (English). |
| explanation_kh | TEXT | — | Y | NULL | Post-submission explanation (Khmer). |
| sort_order | INTEGER | IDX(quiz_id,sort_order) | N | 0 | Display order. |

#### 10.2.17 quiz_attempts

Recorded student quiz submission with server-calculated score. Module: M05 Quizzes & Assessments. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| user_id | UUID | FK→users; IDX | N | — | Attempting student. |
| quiz_id | UUID | FK→quizzes; IDX | N | — | Target quiz. |
| attempt_no | SMALLINT | UQ(user_id,quiz_id,attempt_no) | N | — | Sequential attempt number. |
| answers_json | JSONB | — | N | '{}' | Submitted map of question_id → selected_option_index. |
| correct_count | SMALLINT | — | N | 0 | Number of correctly answered questions. |
| total_questions | SMALLINT | — | N | 0 | Total questions graded. |
| score_pct | NUMERIC(5,2) | — | N | 0.00 | Computed percentage score (ROUND_HALF_UP). |
| passed | BOOLEAN | — | N | FALSE | TRUE when score_pct >= passing_score_pct. |
| started_at | TIMESTAMPTZ | — | N | — | Attempt start timestamp for timer check. |
| attempted_at | TIMESTAMPTZ | — | N | — | Submission timestamp. |

#### 10.2.18 quiz_attempt_answers

Normalized per-question grading rows for item analysis reports. Module: M05 Quizzes & Assessments. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| attempt_id | UUID | FK→quiz_attempts; IDX | N | — | Parent attempt. |
| question_id | UUID | FK→quiz_questions; IDX | N | — | Graded question. |
| selected_index | SMALLINT | — | Y | NULL | Option chosen by student. |
| is_correct | BOOLEAN | — | N | — | Grading outcome. |

#### 10.2.19 orders

Course purchase orders supporting Bakong KHQR, free enroll and manual bank transfer. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| user_id | UUID | FK→users; IDX | N | — | Purchasing student. |
| course_id | UUID | FK→courses; IDX | N | — | Purchased course (primary single-course checkout). |
| coupon_id | UUID | FK→coupons | Y | NULL | Applied promotional coupon. |
| subtotal_usd | NUMERIC(18,4) | — | N | 0.0000 | Pre-discount USD price. |
| discount_usd | NUMERIC(18,4) | — | N | 0.0000 | Coupon discount in USD. |
| tax_usd | NUMERIC(18,4) | — | N | 0.0000 | Calculated tax in USD (0 for NT). |
| amount_usd | NUMERIC(18,4) | — | N | 0.0000 | Final payable amount in USD, CHECK >= 0. |
| amount_khr | NUMERIC(18,4) | — | N | 0.0000 | Final payable rounded KHR equivalent. |
| rounding_diff_khr | NUMERIC(18,4) | — | N | 0.0000 | KHR cash-rounding difference applied. |
| payment_method | VARCHAR(20) | IDX | N | 'khqr' | CHECK IN ('khqr','free','manual_bank'). |
| khqr_ref | VARCHAR(100) | UQ | Y | NULL | Unique Bakong KHQR bill/MD5 transaction reference. |
| paid_at | TIMESTAMPTZ | — | Y | NULL | Payment confirmation timestamp. |
| expires_at | TIMESTAMPTZ | — | Y | NULL | KHQR checkout expiration timestamp. |

#### 10.2.20 order_items

Line-level order breakdown enabling future bundles or corporate seat packs. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: line.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "line": id (UUID PK), parent_id (FK→orders ON DELETE CASCADE while draft), line_no; UQ(parent_id, line_no), created_at/by, updated_at/by, row_version. |
| course_id | UUID | FK→courses; IDX | N | — | Ordered course. |
| qty | SMALLINT | — | N | 1 | Seat quantity, CHECK >= 1. |
| unit_price_usd | NUMERIC(18,4) | — | N | 0.0000 | Snapshot unit price in USD. |
| discount_usd | NUMERIC(18,4) | — | N | 0.0000 | Line discount in USD. |
| tax_code_id | UUID | FK→tax_codes | Y | NULL | Applied tax code. |
| tax_usd | NUMERIC(18,4) | — | N | 0.0000 | Computed line tax. |
| line_total_usd | NUMERIC(18,4) | — | N | 0.0000 | Net + tax. |

#### 10.2.21 coupons

Promotional discount codes with expiry and usage limits. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(40) | UQ | N | — | Uppercase code, e.g. KHMER15. |
| discount_type | VARCHAR(15) | — | N | 'percent' | CHECK IN ('percent','fixed_usd'). |
| discount_value | NUMERIC(18,4) | — | N | — | Percent (1–100) or fixed USD amount. |
| course_id | UUID | FK→courses | Y | NULL | NULL = valid for all paid courses. |
| max_uses | INTEGER | — | Y | NULL | Global redemption limit. |
| used_count | INTEGER | — | N | 0 | Incremented transactionally on paid order. |
| valid_from | TIMESTAMPTZ | — | N | — | Start validity timestamp. |
| valid_until | TIMESTAMPTZ | — | N | — | End validity timestamp. |
| is_active | BOOLEAN | — | N | TRUE | Active flag. |

#### 10.2.22 coupon_redemptions

Records each coupon redemption against a paid order. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| coupon_id | UUID | FK→coupons; IDX | N | — | Redeemed coupon. |
| order_id | UUID | FK→orders; UQ | N | — | Paid order. |
| user_id | UUID | FK→users; IDX | N | — | Student user. |
| discount_usd | NUMERIC(18,4) | — | N | — | Actual discount granted. |

#### 10.2.23 khqr_transactions

Bakong KHQR payload generation, polling and webhook confirmation log. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| order_id | UUID | FK→orders; IDX | N | — | Parent order. |
| khqr_md5 | CHAR(32) | UQ | N | — | Bakong MD5 hash for status verification. |
| qr_payload | TEXT | — | N | — | EMVCo KHQR string rendered to QR code. |
| currency | CHAR(3) | — | N | 'USD' | Requested QR currency (USD or KHR). |
| amount | NUMERIC(18,4) | — | N | — | QR amount requested. |
| bakong_hash | VARCHAR(128) | UQ | Y | NULL | Confirmed NBC Bakong transaction hash. |
| webhook_status | VARCHAR(20) | — | N | 'generated' | CHECK IN ('generated','confirmed','expired','mismatch','failed'). |
| raw_callback_json | JSONB | — | Y | NULL | Verified callback payload (sensitive fields redacted). |
| confirmed_at | TIMESTAMPTZ | — | Y | NULL | Confirmation timestamp. |

#### 10.2.24 bank_transfer_proofs

Manual bank slip submissions awaiting Finance Officer verification. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| order_id | UUID | FK→orders; IDX | N | — | Linked pending order. |
| user_id | UUID | FK→users; IDX | N | — | Submitting student. |
| bank_name | VARCHAR(80) | — | N | — | e.g. ABA, ACLEDA, Wing. |
| transfer_ref | VARCHAR(80) | UQ | N | — | Bank reference number (duplicate blocked). |
| transfer_amount | NUMERIC(18,4) | — | N | — | Transferred amount claimed. |
| transfer_currency | CHAR(3) | — | N | 'USD' | USD or KHR. |
| proof_attachment_id | UUID | FK→attachments | N | — | Uploaded slip image/PDF. |
| reviewed_by | UUID | FK→users | Y | NULL | Finance Officer who approved/rejected. |
| reviewed_at | TIMESTAMPTZ | — | Y | NULL | Review timestamp. |
| reject_reason | TEXT | — | Y | NULL | Mandatory reason when rejected. |

#### 10.2.25 refunds

Order refund requests with approval workflow and accounting export reference. Module: M06 Orders, Pricing & Bakong KHQR Payments. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| order_id | UUID | FK→orders; IDX | N | — | Original paid order. |
| amount_usd | NUMERIC(18,4) | — | N | — | Refund amount in USD (<= order paid amount). |
| amount_khr | NUMERIC(18,4) | — | N | — | Refund amount in KHR equivalent. |
| reason | TEXT | — | N | — | Mandatory refund reason. |
| revoke_enrollment | BOOLEAN | — | N | TRUE | Revokes course access when processed. |
| approved_by | UUID | FK→users | Y | NULL | Approving Finance/Academy Admin. |
| processed_at | TIMESTAMPTZ | — | Y | NULL | Payout completion timestamp. |

#### 10.2.26 enrollments

Active student access grant linking a user to a course. Module: M07 Enrollments & Student Management. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ(user_id,course_id) | N | — | Enrolled student. |
| course_id | UUID | FK→courses; IDX | N | — | Unlocked course. |
| order_id | UUID | FK→orders | Y | NULL | Originating order (NULL for free/admin manual enroll). |
| source | VARCHAR(20) | — | N | 'khqr' | CHECK IN ('khqr','free','manual_bank','admin_grant'). |
| status | VARCHAR(20) | IDX | N | 'active' | CHECK IN ('active','completed','revoked'). |
| enrolled_at | TIMESTAMPTZ | — | N | — | Unlock timestamp. |
| completed_at | TIMESTAMPTZ | — | Y | NULL | Timestamp when progress_pct hit 100% and quizzes passed. |
| progress_pct | NUMERIC(5,2) | — | N | 0.00 | Completion projection (0.00–100.00). |

#### 10.2.27 student_profiles

Extended demographic and learning preferences for students. Module: M07 Enrollments & Student Management. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ | N | — | Student user. |
| province | VARCHAR(80) | — | Y | NULL | Cambodian province/city (e.g. Phnom Penh, Siem Reap). |
| occupation | VARCHAR(100) | — | Y | NULL | Optional learner occupation. |
| education_level | VARCHAR(60) | — | Y | NULL | Optional highest education level. |
| bio | TEXT | — | Y | NULL | Optional learner bio. |
| reminders_opt_in | BOOLEAN | — | N | TRUE | Receives daily Telegram study-streak nudges. |

#### 10.2.28 enrollment_events

Append-only lifecycle events on enrollments (granted, completed, revoked). Module: M07 Enrollments & Student Management. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| enrollment_id | UUID | FK→enrollments; IDX | N | — | Target enrollment. |
| event_type | VARCHAR(30) | IDX | N | — | granted, manual_grant, progress_100, completed, revoked. |
| actor_user_id | UUID | FK→users | Y | NULL | Staff or system actor. |
| note | TEXT | — | Y | NULL | Context or revocation reason. |

#### 10.2.29 cohort_groups

Optional structured learner batches (e.g. corporate or bootcamp cohorts). Module: M07 Enrollments & Student Management. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| course_id | UUID | FK→courses; IDX | N | — | Assigned course. |
| name | VARCHAR(120) | UQ(course_id,name) | N | — | Cohort title. |
| start_date | DATE | — | Y | NULL | Cohort start date. |
| end_date | DATE | — | Y | NULL | Cohort end date. |

#### 10.2.30 cohort_members

Assigns enrolled students to a cohort group. Module: M07 Enrollments & Student Management. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| cohort_id | UUID | FK→cohort_groups; PK(cohort_id,user_id) | N | — | Cohort. |
| user_id | UUID | FK→users | N | — | Enrolled student. |

#### 10.2.31 lesson_progress

Per-student watch progress and completion status for each lesson. Module: M08 Learning Player, Progress & Study Streaks. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ(user_id,lesson_id) | N | — | Student user. |
| lesson_id | UUID | FK→lessons; IDX | N | — | Lesson. |
| watched_secs | INTEGER | — | N | 0 | Max/latest watched seconds for resume playback. |
| is_completed | BOOLEAN | IDX | N | FALSE | TRUE when lesson completion rule satisfied. |
| completed_at | TIMESTAMPTZ | — | Y | NULL | Completion timestamp. |

#### 10.2.32 study_streak_logs

Daily study activity records per student (Asia/Phnom_Penh date). Module: M08 Learning Player, Progress & Study Streaks. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| user_id | UUID | FK→users; UQ(user_id,study_date) | N | — | Student user. |
| study_date | DATE | IDX | N | — | Local Asia/Phnom_Penh calendar date. |
| lessons_touched | SMALLINT | — | N | 1 | Count of lessons progressed on that date. |
| minutes_studied | SMALLINT | — | N | 0 | Estimated minutes studied. |
| streak_value | INTEGER | — | N | 1 | Calculated streak count as of this date. |

#### 10.2.33 lesson_notes

Private timestamped notes written by students inside the player. Module: M08 Learning Player, Progress & Study Streaks. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; IDX | N | — | Author student. |
| lesson_id | UUID | FK→lessons; IDX | N | — | Target lesson. |
| video_timestamp_secs | INTEGER | — | Y | NULL | Optional playback bookmark offset. |
| body | TEXT | — | N | — | Note text (Unicode EN/KH). |

#### 10.2.34 lesson_bookmarks

Saved favorite lessons for quick return inside My Learning. Module: M08 Learning Player, Progress & Study Streaks. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| user_id | UUID | FK→users; PK(user_id,lesson_id) | N | — | Student user. |
| lesson_id | UUID | FK→lessons | N | — | Bookmarked lesson. |

#### 10.2.35 lesson_discussions

Q&A comments attached to a lesson between students and instructors. Module: M08 Learning Player, Progress & Study Streaks. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| lesson_id | UUID | FK→lessons; IDX | N | — | Lesson. |
| user_id | UUID | FK→users; IDX | N | — | Author. |
| parent_id | UUID | FK→lesson_discussions | Y | NULL | Reply parent message ID. |
| body | TEXT | — | N | — | Comment text. |
| is_instructor_answer | BOOLEAN | — | N | FALSE | Highlighted official answer. |

#### 10.2.36 certificates

Verifiable bilingual PDF certificates issued asynchronously via ARQ. Module: M09 Certificates & Public QR Verification. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| user_id | UUID | FK→users; UQ(user_id,course_id) | N | — | Graduate student. |
| course_id | UUID | FK→courses; IDX | N | — | Completed course. |
| template_id | UUID | FK→certificate_templates | Y | NULL | Template version used to render PDF. |
| certificate_code | VARCHAR(40) | UQ | N | — | Unique human-readable code, e.g. ELMS-2026-000142. |
| qr_verify_url | VARCHAR(500) | — | N | — | Public URL /[locale]/verify/[certificate_code]. |
| pdf_url | VARCHAR(500) | — | Y | NULL | MinIO signed/stored PDF object key or URL. |
| student_name_snapshot | VARCHAR(150) | — | N | — | Frozen graduate name at issue time. |
| course_title_en_snapshot | VARCHAR(200) | — | N | — | Frozen English course title. |
| course_title_kh_snapshot | VARCHAR(200) | — | N | — | Frozen Khmer course title. |
| issued_at | TIMESTAMPTZ | — | Y | NULL | Timestamp when PDF finished and status = issued. |

#### 10.2.37 certificate_templates

Configurable bilingual HTML/PDF certificate layout templates. Module: M09 Certificates & Public QR Verification. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(40) | UQ | N | — | Template identifier. |
| name | VARCHAR(120) | — | N | — | Display name. |
| html_template | TEXT | — | N | — | Sandboxed Jinja2 HTML with Noto Sans Khmer styling. |
| background_url | VARCHAR(500) | — | Y | NULL | Background image URL in MinIO. |
| signatory_name | VARCHAR(150) | — | Y | NULL | Director/signatory name. |
| signatory_title | VARCHAR(150) | — | Y | NULL | Signatory title. |
| is_default | BOOLEAN | — | N | FALSE | Default academy template flag. |

#### 10.2.38 certificate_verifications

Public verification scan logs for employer authenticity analytics. Module: M09 Certificates & Public QR Verification. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| certificate_id | UUID | FK→certificates; IDX | N | — | Verified certificate. |
| locale | VARCHAR(5) | — | N | 'en' | Locale used on verification page. |
| ip_hash | CHAR(64) | — | Y | NULL | Salted SHA-256 hash of viewer IP. |
| user_agent | VARCHAR(300) | — | Y | NULL | Browser/scanner user agent. |

#### 10.2.39 certificate_revocations

Immutable record of certificate revocations with reason. Module: M09 Certificates & Public QR Verification. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| certificate_id | UUID | FK→certificates; UQ | N | — | Revoked certificate. |
| revoked_by | UUID | FK→users | N | — | Admin user executing revocation. |
| reason | TEXT | — | N | — | Mandatory revocation reason. |

#### 10.2.40 telegram_links

Verified link between an ELMS user and a Telegram chat account. Module: M10 Telegram Bot & Mini App Integration. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ | N | — | ELMS user. |
| telegram_user_id | BIGINT | UQ | N | — | Telegram numeric user ID. |
| chat_id | BIGINT | UQ | N | — | Telegram DM chat ID. |
| username | VARCHAR(80) | — | Y | NULL | Optional @username. |
| link_token_hash | CHAR(64) | — | Y | NULL | Hash of one-time deep-link token. |
| is_active | BOOLEAN | — | N | TRUE | FALSE when user blocks bot or unlinks. |

#### 10.2.41 telegram_webhook_events

Append-only deduplicated Telegram Bot webhook updates. Module: M10 Telegram Bot & Mini App Integration. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| update_id | BIGINT | UQ | N | — | Telegram sequential update_id (idempotency). |
| update_type | VARCHAR(30) | IDX | N | — | message, callback_query, command. |
| payload_json | JSONB | — | N | '{}' | Raw sanitized update payload. |
| processed_status | VARCHAR(20) | — | N | 'processed' | processed, ignored, failed. |

#### 10.2.42 telegram_bot_commands

Registered bot commands and bilingual descriptions. Module: M10 Telegram Bot & Mini App Integration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| command | VARCHAR(30) | UQ | N | — | e.g. start, mycourses, streak, help. |
| description_en | VARCHAR(120) | — | N | — | English command description. |
| description_kh | VARCHAR(120) | — | N | — | Khmer command description. |
| is_enabled | BOOLEAN | — | N | TRUE | Active command flag. |

#### 10.2.43 study_reminder_schedules

Daily ARQ reminder dispatch records preventing duplicate nudges. Module: M10 Telegram Bot & Mini App Integration. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ(user_id,scheduled_date) | N | — | Target student. |
| scheduled_date | DATE | IDX | N | — | Local Asia/Phnom_Penh date. |
| unfinished_courses | SMALLINT | — | N | 0 | Count of incomplete active enrollments. |
| next_lesson_id | UUID | FK→lessons | Y | NULL | Recommended next lesson linked in message. |
| sent_at | TIMESTAMPTZ | — | Y | NULL | Delivery timestamp. |

#### 10.2.44 instructor_profiles

Extended bio, credentials and payout terms for assigned instructors. Module: M11 Instructor Management & Payouts. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; UQ | N | — | Instructor user (users.role = instructor). |
| headline_en | VARCHAR(200) | — | Y | NULL | Professional headline (English). |
| headline_kh | VARCHAR(200) | — | Y | NULL | Professional headline (Khmer). |
| bio_en | TEXT | — | Y | NULL | Biography (English). |
| bio_kh | TEXT | — | Y | NULL | Biography (Khmer). |
| avatar_url | VARCHAR(500) | — | Y | NULL | Profile portrait URL. |
| revenue_share_pct | NUMERIC(5,2) | — | N | 30.00 | Default revenue share % on paid net orders. |
| bank_details_encrypted | BYTEA | — | Y | NULL | AES-256-GCM encrypted payout bank details. |

#### 10.2.45 course_instructors

Co-instructor assignments and optional split percentages per course. Module: M11 Instructor Management & Payouts. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| course_id | UUID | FK→courses; PK(course_id,user_id) | N | — | Assigned course. |
| user_id | UUID | FK→users | N | — | Instructor user. |
| role_label | VARCHAR(30) | — | N | 'co_instructor' | CHECK IN ('lead','co_instructor','teaching_assistant'). |
| split_pct | NUMERIC(5,2) | — | N | 100.00 | Share of instructor revenue pool %. |

#### 10.2.46 instructor_payouts

Monthly instructor payout batch header (optional module). Module: M11 Instructor Management & Payouts. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| instructor_id | UUID | FK→users; IDX | N | — | Recipient instructor. |
| period_start | DATE | — | N | — | Reporting window start date. |
| period_end | DATE | — | N | — | Reporting window end date. |
| gross_sales_usd | NUMERIC(18,4) | — | N | 0.0000 | Total paid orders net of refunds in USD. |
| share_pct | NUMERIC(5,2) | — | N | 30.00 | Snapshot share percentage. |
| payout_amount_usd | NUMERIC(18,4) | — | N | 0.0000 | Computed instructor payout USD. |
| payout_amount_khr | NUMERIC(18,4) | — | N | 0.0000 | Equivalent KHR amount at batch rate. |
| payment_ref | VARCHAR(100) | — | Y | NULL | Bank transfer reference on payment. |
| paid_at | TIMESTAMPTZ | — | Y | NULL | Payout settlement timestamp. |

#### 10.2.47 instructor_payout_items

Order-level revenue attribution lines for an instructor payout batch. Module: M11 Instructor Management & Payouts. Kind: line.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "line": id (UUID PK), parent_id (FK→instructor_payouts ON DELETE CASCADE while draft), line_no; UQ(parent_id, line_no), created_at/by, updated_at/by, row_version. |
| order_id | UUID | FK→orders; IDX | N | — | Originating paid or refunded order. |
| course_id | UUID | FK→courses | N | — | Course sold. |
| net_amount_usd | NUMERIC(18,4) | — | N | — | Signed order net amount (negative for refund). |
| share_usd | NUMERIC(18,4) | — | N | — | Computed instructor share for this order. |

#### 10.2.48 announcements

Broadcast announcements scoped to all students or one course. Module: M12 Student Engagement & Announcements. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| course_id | UUID | FK→courses; IDX | Y | NULL | NULL = academy-wide broadcast. |
| title_en | VARCHAR(200) | — | N | — | English headline. |
| title_kh | VARCHAR(200) | — | Y | NULL | Khmer headline. |
| body_en | TEXT | — | N | — | English body. |
| body_kh | TEXT | — | Y | NULL | Khmer body. |
| publish_at | TIMESTAMPTZ | — | Y | NULL | Scheduled publish timestamp. |
| send_telegram | BOOLEAN | — | N | FALSE | Also dispatch via Telegram Bot. |

#### 10.2.49 announcement_reads

Read receipt tracking per student and announcement. Module: M12 Student Engagement & Announcements. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| announcement_id | UUID | FK→announcements; PK(announcement_id,user_id) | N | — | Announcement. |
| user_id | UUID | FK→users | N | — | Reader user. |

#### 10.2.50 course_faqs

Bilingual frequently asked questions displayed on course detail pages. Module: M12 Student Engagement & Announcements. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| course_id | UUID | FK→courses; IDX | N | — | Target course. |
| question_en | VARCHAR(300) | — | N | — | Question (English). |
| question_kh | VARCHAR(300) | — | Y | NULL | Question (Khmer). |
| answer_en | TEXT | — | N | — | Answer (English). |
| answer_kh | TEXT | — | Y | NULL | Answer (Khmer). |
| sort_order | INTEGER | — | N | 0 | Display order. |

#### 10.2.51 support_tickets

Student support tickets (payment issues, technical help, certificates). Module: M12 Student Engagement & Announcements. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| user_id | UUID | FK→users; IDX | N | — | Reporting student. |
| assigned_to | UUID | FK→users; IDX | Y | NULL | Support specialist handling ticket. |
| category | VARCHAR(30) | — | N | 'general' | CHECK IN ('payment','video','quiz','certificate','account','general'). |
| priority | VARCHAR(15) | — | N | 'normal' | CHECK IN ('low','normal','high','urgent'). |
| subject | VARCHAR(200) | — | N | — | Ticket subject. |
| resolved_at | TIMESTAMPTZ | — | Y | NULL | Resolution timestamp. |

#### 10.2.52 support_ticket_messages

Threaded conversation messages inside a support ticket. Module: M12 Student Engagement & Announcements. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| ticket_id | UUID | FK→support_tickets; IDX | N | — | Parent ticket. |
| sender_id | UUID | FK→users | N | — | Message author. |
| body | TEXT | — | N | — | Message content. |
| is_internal_note | BOOLEAN | — | N | FALSE | Hidden from student when TRUE. |

#### 10.2.53 report_runs

History of executed analytical reports and exported files. Module: M13 Reports & Learning Analytics. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| report_code | VARCHAR(20) | IDX | N | — | e.g. RPT-01 through RPT-24. |
| requested_by | UUID | FK→users; IDX | N | — | Requesting staff user. |
| format | VARCHAR(10) | — | N | 'json' | CHECK IN ('json','xlsx','csv','pdf'). |
| params_json | JSONB | — | N | '{}' | Executed filter parameters. |
| status | VARCHAR(20) | — | N | 'completed' | queued, running, completed, failed. |
| file_key | VARCHAR(400) | — | Y | NULL | MinIO object key for exported artifact. |
| row_count | INTEGER | — | Y | NULL | Rows returned. |

#### 10.2.54 saved_report_filters

User-saved filter presets for recurring analytics views. Module: M13 Reports & Learning Analytics. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; IDX | N | — | Owner user. |
| report_code | VARCHAR(20) | — | N | — | Target report code. |
| name | VARCHAR(100) | — | N | — | Preset name. |
| params_json | JSONB | — | N | '{}' | Saved filter JSON. |

#### 10.2.55 users

User identity for Admins, Instructors and Students (single-brand academy). Module: M14 Identity, Users & RBAC. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| full_name | VARCHAR(150) | — | N | — | Full display name (Latin or Khmer). |
| email | CITEXT | UQ | N | — | Login email address, unique across the academy. |
| phone | VARCHAR(20) | UQ | Y | NULL | Normalized E.164 Cambodian phone, e.g. +85512889900. |
| hashed_password | VARCHAR(255) | — | Y | NULL | Argon2id password hash; NULL allowed for Telegram-only accounts; never returned by API. |
| role | VARCHAR(20) | IDX | N | 'student' | CHECK IN ('admin','instructor','student'); coarse portal role. |
| telegram_user_id | BIGINT | UQ | Y | NULL | Linked Telegram numeric user ID for Mini App and bot alerts. |
| preferred_locale | VARCHAR(5) | — | N | 'km' | CHECK IN ('en','km'); drives UI routing and Telegram messages. |
| streak_days | INTEGER | — | N | 0 | Current consecutive study days projection (Asia/Phnom_Penh). |
| last_study_date | DATE | — | Y | NULL | Most recent study date in Asia/Phnom_Penh for streak rollover. |
| is_active | BOOLEAN | IDX | N | TRUE | Inactive accounts cannot log in or receive reminders. |
| mfa_enabled | BOOLEAN | — | N | FALSE | TOTP MFA enabled flag for privileged staff. |
| mfa_secret_encrypted | BYTEA | — | Y | NULL | AES-256-GCM encrypted TOTP secret. |
| failed_login_count | SMALLINT | — | N | 0 | Reset on successful authentication. |
| locked_until | TIMESTAMPTZ | — | Y | NULL | Temporary account lockout expiry. |
| last_login_at | TIMESTAMPTZ | — | Y | NULL | Timestamp of most recent login. |

#### 10.2.56 roles

Named fine-grained RBAC role assigned to staff and portal users. Module: M14 Identity, Users & RBAC. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(40) | UQ | N | — | Unique role code, e.g. ACADEMY_ADMIN, FINANCE_OFFICER. |
| name | VARCHAR(100) | — | N | — | Display name. |
| is_system | BOOLEAN | — | N | FALSE | Seeded system role cannot be deleted. |
| description | TEXT | — | Y | NULL | Summary of duties and scope. |

#### 10.2.57 permissions

Permission catalogue `<module>.<resource>:<letter>` seeded by migration. Module: M14 Identity, Users & RBAC. Kind: global.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "global": id (UUID PK), created_at, updated_at. |
| code | VARCHAR(80) | UQ | N | — | e.g. cur.courses:P, ord.orders:A. |
| module_code | VARCHAR(5) | IDX | N | — | Module key. |
| action | CHAR(1) | — | N | — | CHECK IN ('V','C','U','D','A','J','P','R','X','E','M'). |
| description | VARCHAR(200) | — | N | — | Human-readable meaning. |

#### 10.2.58 role_permissions

Grants a permission code to a role. Module: M14 Identity, Users & RBAC. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| role_id | UUID | FK→roles; PK(role_id,permission_id) | N | — | Role. |
| permission_id | UUID | FK→permissions | N | — | Permission. |

#### 10.2.59 user_roles

Assigns fine-grained RBAC roles to users with optional record scope. Module: M14 Identity, Users & RBAC. Kind: link.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "link": id (UUID PK), created_at, created_by. |
| user_id | UUID | FK→users; IDX | N | — | User. |
| role_id | UUID | FK→roles | N | — | Role. |
| record_scope | VARCHAR(10) | — | N | 'all' | CHECK IN ('all','assigned','own'); instructors default to 'assigned'. |

#### 10.2.60 user_sessions

Active user login sessions across web, admin and Telegram Mini App. Module: M14 Identity, Users & RBAC. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; IDX | N | — | Session owner. |
| client_app | VARCHAR(20) | — | N | 'web' | CHECK IN ('web','admin','telegram_mini_app'). |
| ip_address | INET | — | Y | NULL | Client IP address. |
| user_agent | VARCHAR(400) | — | Y | NULL | Client user agent string. |
| expires_at | TIMESTAMPTZ | — | N | — | Absolute session expiry. |
| revoked_at | TIMESTAMPTZ | — | Y | NULL | Revocation or logout timestamp. |

#### 10.2.61 refresh_tokens

Rotating refresh tokens (SHA-256 hash stored only). Module: M14 Identity, Users & RBAC. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| session_id | UUID | FK→user_sessions; IDX | N | — | Parent session. |
| token_hash | CHAR(64) | UQ | N | — | SHA-256 hex digest of token. |
| family_id | UUID | IDX | N | — | Rotation family; reuse revokes entire family. |
| expires_at | TIMESTAMPTZ | — | N | — | Expiry timestamp. |
| rotated_at | TIMESTAMPTZ | — | Y | NULL | Timestamp when rotated. |

#### 10.2.62 login_attempts

Append-only record of authentication attempts for lockout and forensics. Module: M14 Identity, Users & RBAC. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| email | CITEXT | IDX | N | — | Submitted login identifier. |
| channel | VARCHAR(20) | — | N | 'password' | CHECK IN ('password','telegram','mfa'). |
| ip_address | INET | IDX | Y | NULL | Source IP address. |
| succeeded | BOOLEAN | — | N | — | Authentication outcome. |
| failure_reason | VARCHAR(40) | — | Y | NULL | Reason code on failure. |

#### 10.2.63 audit_logs

Append-only hash-chained audit trail of security and business events. Module: M14 Identity, Users & RBAC. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| user_id | UUID | FK→users; IDX | Y | NULL | Acting user (NULL for webhook/system). |
| event_type | VARCHAR(60) | IDX | N | — | e.g. order.khqr_confirmed, certificate.issued. |
| entity_type | VARCHAR(60) | IDX(entity_type,entity_id) | Y | NULL | Target table or domain entity. |
| entity_id | UUID | — | Y | NULL | Target record ID. |
| ip_address | INET | — | Y | NULL | Caller IP address. |
| request_id | VARCHAR(64) | — | Y | NULL | Correlation ID from request header. |
| before_json | JSONB | — | Y | NULL | Masked state prior to change. |
| after_json | JSONB | — | Y | NULL | Masked state after change. |
| prev_hash | CHAR(64) | — | Y | NULL | SHA-256 hash of preceding audit row. |
| row_hash | CHAR(64) | UQ | N | — | SHA-256 hash of current row + prev_hash. |

#### 10.2.64 academy_settings

Single-brand academy profile and operational parameters (single active row). Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| academy_name_en | VARCHAR(200) | — | N | — | Academy legal/brand name (English). |
| academy_name_kh | VARCHAR(200) | — | Y | NULL | Academy legal/brand name (Khmer). |
| tax_id | VARCHAR(30) | — | Y | NULL | GDT taxpayer identification number if registered. |
| vat_registered | BOOLEAN | — | N | FALSE | Applies configured VAT code when TRUE. |
| base_currency | CHAR(3) | FK→currencies | N | 'USD' | Base pricing currency (USD). |
| display_secondary_currency | CHAR(3) | FK→currencies | N | 'KHR' | Secondary display currency (KHR). |
| default_exchange_rate | NUMERIC(18,8) | — | N | 4100.00000000 | Fallback KHR per 1 USD rate if daily rate unset. |
| time_zone | VARCHAR(40) | — | N | 'Asia/Phnom_Penh' | Business timezone for streaks and daily reports. |
| video_complete_threshold_pct | NUMERIC(5,2) | — | N | 90.00 | Watched % required to auto-complete a video lesson. |
| signed_url_ttl_secs | INTEGER | — | N | 900 | Default signed HLS URL expiry (15 minutes). |
| streak_reminder_hour_local | SMALLINT | — | N | 19 | Local Phnom Penh hour (0–23) for daily Telegram nudge. |
| support_email | VARCHAR(150) | — | Y | NULL | Student support contact email. |
| support_telegram | VARCHAR(80) | — | Y | NULL | Official Telegram support handle. |
| logo_url | VARCHAR(500) | — | Y | NULL | Brand logo URL for web, receipts and certificates. |

#### 10.2.65 currencies

Supported ISO 4217 currencies and rounding parameters. Module: M15 Academy Settings & Platform Administration. Kind: global.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | — | N | — | created_at, updated_at (natural key code). |
| code | CHAR(3) | UQ | N | — | ISO currency code: USD or KHR. |
| name | VARCHAR(60) | — | N | — | Currency name. |
| symbol | VARCHAR(10) | — | N | — | Display symbol ($ or ៛). |
| decimal_places | SMALLINT | — | N | 2 | Display decimals (2 for USD, 0 for KHR). |
| rounding_unit | NUMERIC(18,4) | — | N | 0.0100 | Cash rounding increment (0.01 USD, 100 KHR). |
| is_active | BOOLEAN | — | N | TRUE | Active flag. |

#### 10.2.66 exchange_rates

Effective-dated USD-to-KHR exchange rates. Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| from_currency | CHAR(3) | FK→currencies; IDX | N | 'USD' | Source currency. |
| to_currency | CHAR(3) | FK→currencies | N | 'KHR' | Target currency. |
| rate | NUMERIC(18,8) | — | N | — | Conversion multiplier, CHECK > 0. |
| effective_from | DATE | UQ(from_currency,to_currency,effective_from) | N | — | Effective date (Asia/Phnom_Penh). |
| source | VARCHAR(40) | — | N | 'manual' | Rate source (NBC, bank, manual). |

#### 10.2.67 tax_codes

Configurable tax codes (e.g. NT 0% education, VAT10 10% B2B). Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(20) | UQ(code,effective_from) | N | — | Short tax code. |
| name_en | VARCHAR(100) | — | N | — | English label. |
| name_kh | VARCHAR(100) | — | Y | NULL | Khmer label. |
| rate_pct | NUMERIC(5,2) | — | N | 0.00 | Percentage rate, CHECK 0–100. |
| is_inclusive | BOOLEAN | — | N | FALSE | TRUE when price already includes tax. |
| effective_from | DATE | — | N | — | Effective start date. |
| is_active | BOOLEAN | — | N | TRUE | Active flag. |

#### 10.2.68 numbering_sequences

Atomic sequence counters for human-readable document numbers. Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| doc_type | VARCHAR(20) | UQ(doc_type,period_key) | N | — | e.g. ORD, CRT, PAY, RFD. |
| pattern | VARCHAR(60) | — | N | — | e.g. {DT}-{YYYY}-{SEQ:6}. |
| period_key | VARCHAR(10) | — | N | 'GLOBAL' | Year key (e.g. 2026) or GLOBAL. |
| next_value | BIGINT | — | N | 1 | Next integer allocated via SELECT FOR UPDATE. |

#### 10.2.69 payment_methods

Enabled payment methods (Bakong KHQR, Free, Manual Bank). Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(30) | UQ | N | — | khqr, free, manual_bank. |
| name_en | VARCHAR(80) | — | N | — | English label. |
| name_kh | VARCHAR(80) | — | Y | NULL | Khmer label. |
| requires_manual_approval | BOOLEAN | — | N | FALSE | TRUE for manual bank transfers. |
| bank_account_info | JSONB | — | Y | NULL | Account number/QR display details for manual transfer. |
| is_active | BOOLEAN | — | N | TRUE | Active flag. |

#### 10.2.70 integration_configs

Adapter settings for Video HLS, Bakong KHQR, Telegram, SMTP and S3. Module: M15 Academy Settings & Platform Administration. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| provider_type | VARCHAR(30) | IDX | N | — | CHECK IN ('video_hls','khqr','telegram','smtp','sms','s3'). |
| adapter_name | VARCHAR(50) | UQ(provider_type,adapter_name) | N | — | e.g. cloudflare_stream, bunny, local_ffmpeg, sandbox_khqr. |
| mode | VARCHAR(20) | — | N | 'sandbox' | CHECK IN ('sandbox','production'). |
| config_json | JSONB | — | N | '{}' | Non-secret configuration (bucket, CDN domain, bot username). |
| secrets_encrypted | BYTEA | — | Y | NULL | AES-256-GCM encrypted credentials/tokens. |
| is_active | BOOLEAN | — | N | FALSE | Active adapter flag per provider_type. |
| last_tested_at | TIMESTAMPTZ | — | Y | NULL | Last health-check timestamp. |

#### 10.2.71 arq_jobs

Tracking ledger for ARQ asynchronous background jobs and daily crons. Module: M15 Academy Settings & Platform Administration. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| job_key | VARCHAR(120) | UQ | N | — | ARQ deterministic or UUID job ID. |
| job_type | VARCHAR(50) | IDX | N | — | certificate_pdf, streak_reminder, video_transcode, report_export. |
| status | VARCHAR(20) | IDX | N | 'queued' | CHECK IN ('queued','running','succeeded','failed','cancelled'). |
| payload_json | JSONB | — | N | '{}' | Job arguments (no secrets). |
| result_json | JSONB | — | Y | NULL | Summary output or generated file key. |
| attempts | SMALLINT | — | N | 0 | Retry attempt count. |
| error_message | TEXT | — | Y | NULL | Last error traceback summary. |
| started_at | TIMESTAMPTZ | — | Y | NULL | Execution start time. |
| finished_at | TIMESTAMPTZ | — | Y | NULL | Execution finish time. |

#### 10.2.72 import_jobs

Bulk XLSX/CSV import jobs (students, catalog, quiz questions). Module: M15 Academy Settings & Platform Administration. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date). |
| import_type | VARCHAR(30) | IDX | N | — | students, courses, quiz_questions, coupons. |
| file_key | VARCHAR(400) | — | N | — | MinIO object key of uploaded source file. |
| total_rows | INTEGER | — | N | 0 | Total rows detected. |
| valid_rows | INTEGER | — | N | 0 | Rows passing validation. |
| error_rows | INTEGER | — | N | 0 | Rows with validation errors. |
| errors_json | JSONB | — | Y | NULL | Per-row validation error list. |
| committed_at | TIMESTAMPTZ | — | Y | NULL | Commit completion timestamp. |

#### 10.2.73 backup_runs

Automated PostgreSQL and MinIO backup and restore-test logs. Module: M15 Academy Settings & Platform Administration. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| backup_type | VARCHAR(20) | IDX | N | 'full' | CHECK IN ('full','wal','minio_sync','restore_test'). |
| status | VARCHAR(20) | — | N | 'running' | CHECK IN ('running','succeeded','failed'). |
| storage_uri | VARCHAR(500) | — | Y | NULL | Encrypted off-site artifact path. |
| size_bytes | BIGINT | — | Y | NULL | Artifact size in bytes. |
| checksum_sha256 | CHAR(64) | — | Y | NULL | Integrity hash. |
| finished_at | TIMESTAMPTZ | — | Y | NULL | Completion timestamp. |

#### 10.2.74 notifications

In-app notification inbox for users. Module: M16 Notifications, Templates & Files. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| user_id | UUID | FK→users; IDX | N | — | Recipient user. |
| type | VARCHAR(40) | IDX | N | — | enrollment, quiz_result, certificate, order, announcement, system. |
| title_en | VARCHAR(200) | — | N | — | English notification title. |
| title_kh | VARCHAR(200) | — | Y | NULL | Khmer notification title. |
| body_en | TEXT | — | N | — | English notification body. |
| body_kh | TEXT | — | Y | NULL | Khmer notification body. |
| link_url | VARCHAR(400) | — | Y | NULL | Relative portal deep link. |
| read_at | TIMESTAMPTZ | — | Y | NULL | Read timestamp (NULL = unread). |

#### 10.2.75 notification_templates

Bilingual templates for Email, Telegram, SMS and In-App alerts. Module: M16 Notifications, Templates & Files. Kind: config.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "config": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| code | VARCHAR(50) | UQ(code,channel) | N | — | e.g. welcome_enrollment, daily_streak_nudge, cert_ready. |
| channel | VARCHAR(20) | — | N | — | CHECK IN ('in_app','email','telegram','sms'). |
| subject_en | VARCHAR(200) | — | Y | NULL | English subject line. |
| subject_kh | VARCHAR(200) | — | Y | NULL | Khmer subject line. |
| body_en | TEXT | — | N | — | Jinja2 sandboxed English template. |
| body_kh | TEXT | — | N | — | Jinja2 sandboxed Khmer template. |
| is_active | BOOLEAN | — | N | TRUE | Active flag. |

#### 10.2.76 notification_deliveries

Append-only outbound message delivery log across channels. Module: M16 Notifications, Templates & Files. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": id (UUID PK), created_at, created_by — append-only, no update columns. |
| template_code | VARCHAR(50) | IDX | Y | NULL | Template key used. |
| user_id | UUID | FK→users; IDX | Y | NULL | Recipient user. |
| channel | VARCHAR(20) | — | N | — | CHECK IN ('email','telegram','sms'). |
| recipient_addr | VARCHAR(200) | — | N | — | Masked email, phone or Telegram chat ID. |
| status | VARCHAR(20) | IDX | N | 'queued' | CHECK IN ('queued','sent','failed','skipped'). |
| provider_msg_id | VARCHAR(120) | — | Y | NULL | External message ID. |
| error_detail | TEXT | — | Y | NULL | Delivery failure reason. |
| sent_at | TIMESTAMPTZ | — | Y | NULL | Sent timestamp. |

#### 10.2.77 attachments

Metadata for private and public files stored in MinIO/S3. Module: M16 Notifications, Templates & Files. Kind: tenant.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
|---|---|---|---|---|---|
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "tenant": id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version. |
| owner_entity | VARCHAR(50) | IDX(owner_entity,owner_id) | N | — | e.g. courses, lessons, bank_transfer_proofs, certificates. |
| owner_id | UUID | — | N | — | Owning record ID. |
| object_key | VARCHAR(500) | UQ | N | — | S3/MinIO object key. |
| file_name | VARCHAR(255) | — | N | — | Sanitized original filename. |
| mime_type | VARCHAR(100) | — | N | — | Verified MIME type via magic bytes. |
| size_bytes | BIGINT | — | N | — | File size in bytes. |
| visibility | VARCHAR(15) | — | N | 'private' | CHECK IN ('public','private','signed'). |
| scan_status | VARCHAR(20) | — | N | 'clean' | CHECK IN ('pending','clean','infected'). |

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

# 11. Entity Relationship Diagram (ERD)

The ERDs are generated from the foreign keys of the data dictionary, so cardinalities always match Section 10.2: `||--o{` mandatory parent with zero or more children; `|o--o{` optional parent; `||--|{` header with one or more lines. Standard ownership references (tenant, branch, created_by) are omitted from the drawings for legibility. The first diagram is a conceptual overview of core entities; the following diagrams cover each functional area.

### 11.1 Conceptual Overview

[[FIG:erd_core|Conceptual ERD of core entities]]
### 11.2 Identity, access and administration

[[FIG:erd_02|ERD — Identity, access and administration]]
Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): `login_attempts`, `tax_codes`, `numbering_sequences`, `payment_methods`, `integration_configs`, `arq_jobs`, `import_jobs`, `backup_runs`.

### 11.3 Catalog, curriculum and reviews

[[FIG:erd_03|ERD — Catalog, curriculum and reviews]]
### 11.4 Video streaming and quizzes

[[FIG:erd_04|ERD — Video streaming and quizzes]]
### 11.5 Orders, pricing and Bakong KHQR payments

[[FIG:erd_05|ERD — Orders, pricing and Bakong KHQR payments]]
Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): `payment_methods`.

### 11.6 Enrollments, learning player and streaks

[[FIG:erd_06|ERD — Enrollments, learning player and streaks]]
### 11.7 Certificates and Telegram integration

[[FIG:erd_07|ERD — Certificates and Telegram integration]]
Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): `telegram_webhook_events`, `telegram_bot_commands`.

### 11.8 Instructors, engagement and reporting

[[FIG:erd_08|ERD — Instructors, engagement and reporting]]
### 11.9 Notifications, templates and files

[[FIG:erd_09|ERD — Notifications, templates and files]]
Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): `notification_templates`, `attachments`.

# 12. System Architecture

The ELMS platform uses a **4-folder monorepo** (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`) deployed via root `docker-compose.yml`. The backend is a FastAPI modular service layer with an ARQ background worker sharing Redis and PostgreSQL.


[[FIG:three_tier|Three-tier architecture with modular monolith backend]]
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

[[FIG:deploy|Docker deployment architecture]]
**Authentication flow.** The sequence below shows login, MFA and token use; see the identity and access requirements in Section 7 and Section 19.

[[FIG:auth|Authentication and token sequence]]
**Bakong KHQR atomic unlock flow.** Confirming a KHQR payment (via Bakong webhook or sandbox confirm endpoint) executes order status transition, enrollment unlock, audit logging and Telegram welcome outbox queueing inside one database transaction (Section 10.4).

[[FIG:posting|Bakong KHQR Atomic Unlock Transaction Sequence]]
# 13. System Workflows

This section specifies 15 end-to-end business workflows. Each workflow lists actors, preconditions, trigger, main and alternative flows, exceptions, document statuses, approval gates, database changes, accounting impact, related functional requirements, audit requirements and acceptance criteria. Diagrams are provided for the critical workflows; document state machines are in Appendix H.

### 13.1 WF-01 End-to-End Learning & Bakong KHQR Certification Lifecycle

| Element | Specification |
|---|---|
| Actors | Student, Academy Admin, Finance Officer, ARQ Worker, Employer |
| Preconditions | Published bilingual course with ready HLS videos, quiz, active USD/KHR rate, Bakong KHQR adapter and Telegram Bot configured. |
| Trigger | Student discovers a course on frontend-web or Telegram Mini App. |
| Main flow | (1) Step 1 Discovery: Student browses /[locale] catalog, filters by category/level, reads course detail and watches a free preview lesson. (2) Step 2 Checkout: Student applies optional coupon (e.g. KHMER15) and chooses Buy with Bakong KHQR; backend calculates USD/KHR total. (3) Step 3 Atomic Unlock: Bakong webhook (or sandbox confirm) marks order paid, inserts enrollment and queues Telegram welcome alert. (4) Step 4 HLS Learning: Student opens /[locale]/learn/[slug], requests short-lived signed .m3u8 URL, watches videos and tracks notes. (5) Step 5 Progress & Streak: Backend marks videos complete at 90%, recalculates progress_pct and updates Asia/Phnom_Penh streak_days. (6) Step 6 Quiz Assessment: Student starts timed MCQ quiz, submits answers, backend grades server-side and sends Telegram score alert. (7) Step 7 ARQ Certificate: At progress_pct = 100% with required quizzes passed, ARQ worker renders bilingual PDF with QR code. (8) Step 8 Verification: Graduate shares certificate; employer scans QR opening /[locale]/verify/[code] showing verified badge. |
| Alternative flows | (A1) Free course skips Step 2/3 KHQR and unlocks instantly. (A2) Manual bank transfer uses Finance Officer approval (WF-05) instead of KHQR webhook. |
| Exceptions | (E1) Mismatched KHQR amount leaves order pending. (E2) Unenrolled HLS request returns 403 NOT_ENROLLED. (E3) Failed required quiz blocks Step 7 until passed. |
| Document statuses | Order: pending → paid. Enrollment: active → completed. Certificate: queued → issued. |
| Approval gates | Payment signature verification; required quiz pass threshold; completion gate. |
| Database changes | orders, khqr_transactions, enrollments, video_playback_tokens, lesson_progress, study_streak_logs, quiz_attempts, certificates, arq_jobs, certificate_verifications. |
| Financial and learning impact | Revenue recognized on paid order (Dr KHQR Clearing / Cr Course Tuition Revenue); optional instructor payout accrual (Appendix F). |
| Related functional requirements | FR-010, FR-011, FR-012, FR-016, FR-029, FR-036, FR-037, FR-038, FR-040, FR-041, FR-042, FR-043, FR-055, FR-056, FR-057, FR-058, FR-062, FR-064 |
| Audit requirements | Course publish, KHQR confirm, enrollment unlock, quiz reset, certificate issue and revocation per BR-AUD-01. |
| Acceptance criteria | Student transitions seamlessly from catalog discovery to verified employer QR scan with zero duplicate enrollments or certificates. |

[[FIG:wf_e2e|End-to-End Student Learning & Certification Lifecycle]]
### 13.2 WF-02 Course Authoring, Bilingual Review and Publication

| Element | Specification |
|---|---|
| Actors | Instructor, Content Moderator, Academy Admin |
| Preconditions | Instructor user assigned and categories seeded. |
| Trigger | New course initiative approved for the academy. |
| Main flow | (1) Create draft course with slug, category, instructor, USD price (or free), EN/KH titles and summaries. (2) Add ordered modules and lessons (video, article, quiz, download) and toggle free previews. (3) Upload MP4 videos and PDF attachments to MinIO; trigger HLS transcoding until ready. (4) Configure quiz questions in EN/KH with explanations. (5) Content Moderator reviews Khmer Unicode quality and Academy Admin clicks Publish. (6) System validates completeness (BR-CUR-01), sets status=published and writes course_versions snapshot. |
| Alternative flows | (A1) Draft can be duplicated as a template for a related course. (A2) Published course can be archived while keeping enrolled access. |
| Exceptions | (E1) Missing Khmer fields → 422 BILINGUAL_TEXT_REQUIRED. (E2) Zero lessons or unready video → 422 COURSE_INCOMPLETE. |
| Document statuses | Course: draft → published → archived; published → draft. |
| Approval gates | Completeness gate and moderator approval. |
| Database changes | courses, modules, lessons, lesson_resources, media_assets, course_versions, audit_logs. |
| Financial and learning impact | None until sold. |
| Related functional requirements | FR-017, FR-018, FR-021, FR-022, FR-026, FR-027, FR-028 |
| Audit requirements | Course publish/unpublish/archive audited with version number. |
| Acceptance criteria | Published course appears immediately on /[locale] catalog in both languages. |

### 13.3 WF-03 Bakong KHQR Instant Checkout and Atomic Unlock

| Element | Specification |
|---|---|
| Actors | Student, Bakong KHQR Gateway, Telegram Bot |
| Preconditions | Student authenticated; course published with price_usd > 0. |
| Trigger | Student clicks Buy with Bakong KHQR. |
| Main flow | (1) Backend calculates subtotal_usd, coupon discount, tax_usd, amount_usd and rounded amount_khr using active exchange_rates. (2) Creates pending order and generates EMVCo KHQR payload + khqr_md5 expiring in 15 minutes. (3) Student scans QR in Bakong/ABA/ACLEDA mobile app (or clicks Simulate Paid in sandbox mode). (4) Webhook verifies signature, locks order row, checks amount/currency, marks order paid, inserts enrollment and increments counters. (5) Queues bilingual Telegram welcome alert and email receipt inside the same transaction via outbox/ARQ. |
| Alternative flows | (A1) Duplicate webhook retry with same khqr_ref returns 200 idempotently. (A2) Student pays in KHR rounded to nearest 100 KHR. |
| Exceptions | (E1) Amount mismatch flags webhook_status=mismatch and alerts Finance. (E2) Expired QR requires generating a fresh order. |
| Document statuses | Order: pending → paid \| failed. |
| Approval gates | Bakong signature and exact amount/currency match. |
| Database changes | orders, order_items, khqr_transactions, coupons, coupon_redemptions, enrollments, enrollment_events, courses, audit_logs. |
| Financial and learning impact | Dr 1130 KHQR Clearing / Cr 4100 Tuition Revenue (+ Dr 4800 Coupon Discounts if coupon used). |
| Related functional requirements | FR-040, FR-041, FR-042, FR-043, FR-044 |
| Audit requirements | Order paid event and webhook reference hashed in audit_logs. |
| Acceptance criteria | Course unlocks instantaneously (< 2 s) with zero double enrollments. |

[[FIG:wf_khqr_wf|Bakong KHQR Checkout & Atomic Unlock Flow]]
### 13.4 WF-04 Free Course Instant Enrollment

| Element | Specification |
|---|---|
| Actors | Student |
| Preconditions | Course has is_free = TRUE and price_usd = 0.00. |
| Trigger | Student clicks Enroll Free. |
| Main flow | (1) Student submits checkout for the free course. (2) Backend creates order with payment_method=free, status=paid, amount_usd=0.00. (3) Inserts active enrollment (source=free) and increments courses.enrolled_count. (4) Dispatches Telegram welcome notification. |
| Alternative flows | (A1) Already enrolled returns 409 ALREADY_ENROLLED. |
| Exceptions | (E1) Course archived before submit → 404. |
| Document statuses | Order: paid. Enrollment: active. |
| Approval gates | None. |
| Database changes | orders, enrollments, enrollment_events, courses, notification_deliveries. |
| Financial and learning impact | Zero monetary impact. |
| Related functional requirements | FR-040, FR-041 |
| Audit requirements | Enrollment granted event. |
| Acceptance criteria | Student opens learning player immediately without payment modal. |

### 13.5 WF-05 Manual Bank Transfer Proof Verification

| Element | Specification |
|---|---|
| Actors | Student, Finance Officer |
| Preconditions | Student has pending order and selected manual_bank. |
| Trigger | Student transfers funds via ABA/ACLEDA/Wing and uploads slip. |
| Main flow | (1) Student uploads slip attachment and submits bank_name, transfer_ref, amount and currency. (2) Finance Officer inspects slip side-by-side against order amount in Admin › Bank Transfer Proofs. (3) Officer approves proof → atomically marks order paid, creates enrollment and queues welcome alert. (4) Or Officer rejects proof with mandatory reason → notifies student to resubmit. |
| Alternative flows | (A1) Student may switch to KHQR checkout while order remains pending. |
| Exceptions | (E1) Duplicate transfer_ref → 409 DUPLICATE_REFERENCE. (E2) Reject without reason → 422. |
| Document statuses | Proof: pending → approved \| rejected. Order: pending → paid. |
| Approval gates | Finance Officer permission ord.proofs:A. |
| Database changes | bank_transfer_proofs, attachments, orders, enrollments, audit_logs. |
| Financial and learning impact | Dr 1120 Bank / Cr 4100 Tuition Revenue. |
| Related functional requirements | FR-046, FR-047 |
| Audit requirements | Approval/rejection and reviewer ID logged. |
| Acceptance criteria | Approved proof unlocks course once; duplicate bank slips cannot be reused. |

### 13.6 WF-06 Media Upload, HLS Transcoding and Protected Streaming

| Element | Specification |
|---|---|
| Actors | Instructor, ARQ Worker, Student |
| Preconditions | Video adapter configured in integration_configs. |
| Trigger | Instructor uploads MP4 lecture video. |
| Main flow | (1) Validate file MIME via magic bytes and upload raw video to MinIO. (2) ARQ worker invokes configured adapter (local FFmpeg → 360p/720p/1080p .m3u8, or Cloudflare Stream / Bunny.net). (3) Worker updates media_assets.ready_for_playback=TRUE and extracts duration_secs. (4) Enrolled student (or preview visitor) requests playback URL; video_service.py verifies access and returns 900 s signed .m3u8 URL. (5) Player streams adaptive HLS and posts periodic telemetry heartbeats. |
| Alternative flows | (A1) Switching provider adapter routes new uploads without altering existing playable keys. |
| Exceptions | (E1) Disguised executable → 422 INVALID_FILE_TYPE. (E2) Unenrolled request → 403 NOT_ENROLLED. (E3) Expired URL → 403. |
| Document statuses | Transcode job: queued → processing → ready \| failed. |
| Approval gates | Enrollment or is_free_preview check. |
| Database changes | media_assets, video_transcode_jobs, video_playback_tokens, video_watch_events, arq_jobs. |
| Financial and learning impact | None. |
| Related functional requirements | FR-026, FR-027, FR-028, FR-029, FR-031 |
| Audit requirements | Playback token hashes logged with IP and expiry. |
| Acceptance criteria | Videos play smoothly on mobile Cambodia bandwidths; raw keys remain private. |

[[FIG:wf_hls_wf|Media Upload & Protected HLS Transcode Flow]]
[[FIG:hls_flow|Protected HLS Playback Authorization Sequence]]
### 13.7 WF-07 Interactive Quiz Attempt and Auto-Grading

| Element | Specification |
|---|---|
| Actors | Student, Backend Quiz Service, Telegram Bot |
| Preconditions | Enrolled student accesses a quiz lesson with active questions. |
| Trigger | Student clicks Start Quiz. |
| Main flow | (1) Backend checks enrollment and attempt_count < max_attempts, creates quiz_attempts row with started_at. (2) Returns shuffled bilingual questions without correct_option_index or explanations. (3) Student selects answers within countdown timer and clicks Submit. (4) Backend validates elapsed time (<= limit + 30 s grace), grades answers, saves score_pct/passed and answer rows. (5) If passed, marks lesson completed, updates progress_pct, checks certificate gate and sends Telegram score alert. |
| Alternative flows | (A1) Failed attempt allows retry while attempts remain. |
| Exceptions | (E1) Attempts exhausted → 409 MAX_ATTEMPTS_EXCEEDED. (E2) Timer exceeded → 409 QUIZ_TIME_EXPIRED. |
| Document statuses | Lesson progress: incomplete → completed on pass. |
| Approval gates | Server-side grading only. |
| Database changes | quiz_attempts, quiz_attempt_answers, lesson_progress, enrollments, notification_deliveries. |
| Financial and learning impact | None. |
| Related functional requirements | FR-036, FR-037, FR-038, FR-039 |
| Audit requirements | Admin attempt resets audited. |
| Acceptance criteria | Zero answer leakage; accurate grading and certificate unlocking. |

### 13.8 WF-08 Lesson Progress, Study Streak and Auto-Completion Gate

| Element | Specification |
|---|---|
| Actors | Student, Progress Service, ARQ Worker |
| Preconditions | Student actively enrolled in a course. |
| Trigger | Student watches video, finishes article, or downloads worksheet. |
| Main flow | (1) Upsert lesson_progress.watched_secs and compare against video_complete_threshold_pct (90%). (2) If threshold met, stamp is_completed=TRUE and completed_at. (3) Update users.streak_days and study_streak_logs using Asia/Phnom_Penh calendar date. (4) Recalculate enrollments.progress_pct over required lessons. (5) If progress_pct = 100.00 and all required quizzes passed and certificate_enabled = TRUE, queue ARQ certificate PDF job. |
| Alternative flows | (A1) Same-day additional lessons do not double-increment streak. |
| Exceptions | (E1) Unenrolled user → 403 NOT_ENROLLED. (E2) Missing required quiz blocks certificate queue. |
| Document statuses | Enrollment: active → completed. Certificate: queued. |
| Approval gates | 90% watch rule; required quiz gate. |
| Database changes | lesson_progress, study_streak_logs, users, enrollments, certificates, arq_jobs. |
| Financial and learning impact | None. |
| Related functional requirements | FR-055, FR-056, FR-057, FR-058 |
| Audit requirements | Completion event recorded in enrollment_events. |
| Acceptance criteria | Progress and streaks stay exact across midnight Phnom Penh. |

### 13.9 WF-09 Async ARQ Bilingual Certificate Generation

| Element | Specification |
|---|---|
| Actors | ARQ Worker, Certificate Service, MinIO, Telegram Bot |
| Preconditions | certificates row created in queued status with unique certificate_code. |
| Trigger | ARQ worker dequeues certificate_pdf job. |
| Main flow | (1) Load frozen student/course snapshots and default certificate_templates HTML. (2) Generate QR code pointing to /[locale]/verify/[certificate_code]. (3) Render A4 landscape bilingual PDF (Noto Sans Khmer embedded) using WeasyPrint/ReportLab. (4) Upload PDF to MinIO, update pdf_url, stamp issued_at and status=issued. (5) Dispatch Telegram and email alerts containing download link and verify URL. |
| Alternative flows | (A1) Admin may retry failed generation jobs from Settings › Ops & Jobs. |
| Exceptions | (E1) Rendering error retries up to 3 times with exponential backoff and alerts admins. |
| Document statuses | Certificate: queued → issued. |
| Approval gates | Uniqueness via UQ(user_id, course_id) and atomic numbering. |
| Database changes | certificates, certificate_templates, arq_jobs, attachments, notification_deliveries. |
| Financial and learning impact | None. |
| Related functional requirements | FR-062, FR-063 |
| Audit requirements | Certificate issuance audited. |
| Acceptance criteria | Issued PDF displays crisp Khmer glyphs and scannable QR code. |

[[FIG:wf_cert_wf|ARQ Bilingual QR Certificate Generation Flow]]
### 13.10 WF-10 Public QR Certificate Verification and Revocation

| Element | Specification |
|---|---|
| Actors | Employer / Verifier, Academy Admin |
| Preconditions | Certificate issued with unique code. |
| Trigger | Employer scans QR code printed on graduate PDF. |
| Main flow | (1) Browser opens /[locale]/verify/[certificate_code] calling unauthenticated lookup endpoint. (2) Backend retrieves certificate snapshot and logs salted viewer IP hash in certificate_verifications. (3) Page displays Verified Authentic badge (or Revoked badge with reason), student name, EN/KH course titles and issue date. |
| Alternative flows | (A1) Admin revokes a certificate with mandatory reason; next QR scan immediately reflects revoked. |
| Exceptions | (E1) Unknown code → 404 CERTIFICATE_NOT_FOUND. |
| Document statuses | Certificate: issued → revoked. |
| Approval gates | Admin role required for revocation. |
| Database changes | certificates, certificate_verifications, certificate_revocations, audit_logs. |
| Financial and learning impact | None. |
| Related functional requirements | FR-064, FR-065 |
| Audit requirements | Revocation immutable and hash-chained. |
| Acceptance criteria | Employers verify authenticity in under 1 second without creating an account. |

### 13.11 WF-11 Telegram Mini App Login and /mycourses Bot Command

| Element | Specification |
|---|---|
| Actors | Student, Telegram Bot API |
| Preconditions | Telegram Bot webhook registered with secret header. |
| Trigger | Student opens Mini App or sends /mycourses in Telegram. |
| Main flow | (1) Mini App sends signed WebApp initData to POST /api/v1/auth/telegram-login. (2) Backend verifies HMAC-SHA256 signature and auth_date <= 300 s, returns JWT. (3) Alternatively, user sends /mycourses to Bot; webhook checks secret header and deduplicates update_id. (4) Bot replies with active courses, progress_pct and deep-link buttons opening the Mini App player. |
| Alternative flows | (A1) Unlinked user runs /start <token> from profile page to bind chat ID. |
| Exceptions | (E1) Tampered initData → 401 INVALID_TELEGRAM_SIGNATURE. (E2) Missing webhook secret → 401. |
| Document statuses | Active linked chat. |
| Approval gates | HMAC-SHA256 signature verification. |
| Database changes | users, telegram_links, telegram_webhook_events, user_sessions. |
| Financial and learning impact | None. |
| Related functional requirements | FR-067, FR-068, FR-069, FR-084 |
| Audit requirements | Telegram login attempts logged. |
| Acceptance criteria | Seamless mobile learning inside Telegram with secure session issuance. |

[[FIG:wf_tg_wf|Telegram Mini App & /mycourses Sequence]]
### 13.12 WF-12 Daily Study-Streak Reminder ARQ Cron

| Element | Specification |
|---|---|
| Actors | ARQ Scheduler, Telegram Bot |
| Preconditions | Cron configured for 19:00 Asia/Phnom_Penh. |
| Trigger | Scheduled daily trigger fires. |
| Main flow | (1) Query active students with reminders_opt_in=TRUE, linked Telegram chat, unfinished enrollments and no study_streak_logs today. (2) Insert unique study_reminder_schedules row per (user_id, scheduled_date). (3) Send localized EN/KH nudge naming the student's streak days and linking directly to the next unfinished lesson. (4) Log delivery outcome in notification_deliveries. |
| Alternative flows | (A1) Admin can trigger manual batch run from Admin › Telegram Bot. |
| Exceptions | (E1) Blocked bot marks telegram_links.is_active=FALSE to avoid future errors. |
| Document statuses | Reminder scheduled → sent. |
| Approval gates | Unique daily schedule guard prevents duplicate nudges. |
| Database changes | study_reminder_schedules, study_streak_logs, enrollments, telegram_links, notification_deliveries. |
| Financial and learning impact | None. |
| Related functional requirements | FR-070 |
| Audit requirements | ARQ job execution logged. |
| Acceptance criteria | Zero duplicate nudges; inactive students prompted gently before midnight. |

### 13.13 WF-13 Refund Processing and Access Revocation

| Element | Specification |
|---|---|
| Actors | Finance Officer, Academy Admin, Student |
| Preconditions | Paid order exists with no prior full refund. |
| Trigger | Student requests refund via support ticket. |
| Main flow | (1) Finance Officer creates draft refund (<= paid net remaining) specifying reason and revoke_enrollment flag. (2) Approver approves refund; Officer processes refund payout externally and marks processed. (3) If full refund, orders.status becomes refunded; if revoke_enrollment=TRUE, enrollment becomes revoked and playback stops. |
| Alternative flows | (A1) Partial goodwill refund keeps enrollment active when explicitly approved. |
| Exceptions | (E1) Refund > remaining paid amount → 422. |
| Document statuses | Refund: draft → approved → processed \| rejected \| cancelled. |
| Approval gates | Finance approval gate. |
| Database changes | refunds, orders, enrollments, enrollment_events, audit_logs. |
| Financial and learning impact | Dr 4900 Sales Refunds / Cr 1120 Bank (or 1130 KHQR). |
| Related functional requirements | FR-048 |
| Audit requirements | Refund audited with reason and actor. |
| Acceptance criteria | Refunded students immediately lose video access when revoked. |

### 13.14 WF-14 Monthly Instructor Payout Calculation and Settlement (Optional M11)

| Element | Specification |
|---|---|
| Actors | Finance Officer, Instructor |
| Preconditions | Module M11 enabled; paid orders and refunds recorded in period. |
| Trigger | End of monthly accounting period. |
| Main flow | (1) Finance Officer selects date range and clicks Calculate Payout Batch. (2) Backend sums net paid order amounts less refunds per instructor using revenue_share_pct and split_pct. (3) Creates draft instructor_payouts header and itemized instructor_payout_items lines. (4) Finance Officer approves batch, executes bank transfer, records payment_ref and marks paid. (5) Instructor downloads bilingual PDF payout statement. |
| Alternative flows | (A1) Co-instructors automatically split the course pool by split_pct. |
| Exceptions | (E1) Paying draft without approval → 409 INVALID_STATE. |
| Document statuses | Payout: draft → approved → paid \| cancelled. |
| Approval gates | Finance Officer approval. |
| Database changes | instructor_payouts, instructor_payout_items, orders, refunds, audit_logs. |
| Financial and learning impact | Dr 5200 Instructor Expense / Cr 2100 Instructor Payable; on pay Dr 2100 / Cr 1120 Bank. |
| Related functional requirements | FR-074, FR-075 |
| Audit requirements | Batch calculation and settlement audited. |
| Acceptance criteria | Batch totals reconcile exactly to net orders less refunds. |

### 13.15 WF-15 Student Support Ticket Lifecycle (Optional M12)

| Element | Specification |
|---|---|
| Actors | Student, Student Support Specialist |
| Preconditions | Student authenticated on web portal. |
| Trigger | Student encounters payment, playback or certificate issue. |
| Main flow | (1) Student creates ticket selecting category and priority. (2) Support specialist triages (open → in_progress), posts internal notes if needed, and replies. (3) Once resolved, specialist marks resolved; student or staff closes ticket (or reopens if issue persists). |
| Alternative flows | (A1) Payment tickets link directly to the student's order ID. |
| Exceptions | (E1) Internal notes never returned to student API calls. |
| Document statuses | Ticket: open → in_progress → resolved → closed. |
| Approval gates | Staff permission for internal notes. |
| Database changes | support_tickets, support_ticket_messages, notifications. |
| Financial and learning impact | None. |
| Related functional requirements | FR-078 |
| Audit requirements | Status transitions logged. |
| Acceptance criteria | Full communication thread retained for QA and learner satisfaction. |

# 14. User Interface Requirements

The platform provides two Next.js (App Router, TypeScript) web applications built with Tailwind CSS, shadcn/ui, Lucide icons, React Hook Form with Zod, TanStack Query/Table, Recharts and `next-intl` with `Noto Sans Khmer`: `frontend-admin/` (desktop-first console for Admins and Instructors) and `frontend-web/` (mobile-first student portal and Telegram Mini App). Every screen in this section maps to authorized backend endpoints (Section 14.4); controls for actions the user is not permitted to perform are hidden, and the backend enforces the same permissions.

### 14.1 Design System, Navigation and Wireframes

Both Next.js frontends share a cohesive slate/navy/sky design token palette, crisp typography pairing Inter/Calibri with **Noto Sans Khmer**, clear status badges, accessible touch targets (`>= 44 px` on mobile), and instant EN/ខ្មែរ language switching.

**Navigation groups:**

[[FIG:nav|Application navigation map (top-level sidebar groups)]]
**Representative wireframes.** The wireframes below are low-fidelity layouts for key screens; final visual design follows the component library and ICT BMC branding.

[[FIG:wire_login|Wireframe — Login (UI-AUT-01)]]
[[FIG:wire_admin_dash|Wireframe — Admin Dashboard (UI-DSH-01)]]
[[FIG:wire_course_builder|Wireframe — Course Builder (UI-CUR-01)]]
[[FIG:wire_quiz_editor|Wireframe — Quiz Editor (UI-QIZ-01)]]
[[FIG:wire_orders_khqr|Wireframe — Orders & Bakong KHQR Management (UI-ORD-01)]]
[[FIG:wire_students|Wireframe — Students & Enrollments (UI-ENR-01)]]
[[FIG:wire_web_catalog|Wireframe — Web Catalog & Landing Page (UI-CAT-01)]]
[[FIG:wire_course_detail|Wireframe — Course Detail & KHQR Checkout Modal (UI-CAT-02)]]
[[FIG:wire_player|Wireframe — Mobile-First HLS Learning Player (UI-LRN-01)]]
[[FIG:wire_quiz_runner|Wireframe — Interactive Quiz Runner (UI-QIZ-02)]]
[[FIG:wire_my_learning|Wireframe — My Learning & Telegram Mini App (UI-LRN-02)]]
[[FIG:wire_verify_cert|Wireframe — Public QR Certificate Verification (UI-CRT-02)]]
[[FIG:wire_reports|Wireframe — Reports & Analytics (UI-RPT-01)]]
[[FIG:wire_rbac_settings|Wireframe — Roles, Permissions & Settings (UI-IAM-02)]]
### 14.2 Module-by-Module UI Specifications

#### 14.2.1 M01 Dashboard & Analytics Overview

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-DSH-01 | Admin › Dashboard | /[locale]/dashboard | Executive overview for Admins and scoped stats for Instructors. | Date range selector (Today, 7d, Month, Year, Custom); KPI cards (students, enrollments, USD/KHR revenue, completion %, certificates, streaks); Recharts trend/funnel bars; top courses; recent orders; operational alerts. | Filter dates; Drill down; Open alert target | dsh.dashboard: API-DSH-001–005 |

#### 14.2.2 M02 Course Catalog & Categories

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CAT-03 | Admin › Categories | /[locale]/categories | Manage bilingual course categories and display ordering. | Sortable table with slug, icon, EN/KH names, course count, active switch; create/edit dialog. | New; Edit; Reorder; Delete (unused) | cat.categories: API-CAT-001–006 |
| UI-CAT-04 | Admin › Course Tags & Reviews | /[locale]/reviews | Manage discovery tags and moderate student course reviews. | Two tabs: Tags CRUD; Reviews table with star filter, comment preview, publish/hide toggle. | Add tag; Hide/Restore review; Delete | cat.tags: API-CAT-009–013; cat.reviews: API-CAT-014–019 |
| UI-CAT-01 | Web › Catalog & Landing | /[locale] | Coursera-style bilingual academy landing page and filterable course catalog. | Mobile-first hero with EN/KH headline, category icon pills, search bar, level/free filters, course cards with thumbnail, EN/KH title, level badge, star rating, USD/KHR dual price. | Search; Filter category/level; Switch EN/ខ្មែរ; Open course | cat.catalog: API-CAT-007; cat.categories: API-CAT-001 |
| UI-CAT-02 | Web › Course Detail & KHQR | /[locale]/courses/[slug] | Public course syllabus, free preview modal, instructor card, FAQs, reviews and Bakong KHQR checkout modal. | Hero banner + sticky enroll card (USD/KHR price, coupon input, Pay with Bakong KHQR / Enroll Free / Bank Transfer); expandable module syllabus with Preview pills; instructor card; reviews; FAQs. | Preview free lesson; Apply coupon; Pay with Bakong KHQR; Sandbox Confirm; Upload bank slip; Enroll Free | cat.catalog: API-CAT-008; vid.stream: API-VID-011; ord.coupons: API-ORD-030; ord.orders: API-ORD-005; ord.khqr: API-ORD-010–011; ord.proofs: API-ORD-013; cat.reviews: API-CAT-014; com.faqs: API-COM-009 |

#### 14.2.3 M03 Curriculum & Course Builder

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CUR-01 | Admin › Course Builder | /[locale]/courses | Manage all courses, publish status, pricing and curriculum builder entry. | Filter bar (status, category, level, instructor); course cards/table with EN/KH titles, USD/KHR price, status badge, enrollment count. | New course; Edit; Publish; Unpublish; Archive; Duplicate; Export | cur.courses: API-CUR-001–010 |
| UI-CUR-02 | Admin › Course Builder › Detail | /[locale]/courses/[id] | Full bilingual course editor, module/lesson drag-and-drop tree, asset uploads and preview toggles. | Tabs: Details (EN/KH, category, instructor, USD price, free toggle, cert toggle), Curriculum (sortable modules & lessons, video/article/quiz/download, free preview switch, MinIO uploader), Versions, FAQs. | Save draft; Add module/lesson; Drag reorder; Upload asset; Toggle free preview; Preview; Publish | cur.courses: API-CUR-003–011; cur.modules: API-CUR-012–016; cur.lessons: API-CUR-017–022; cur.resources: API-CUR-023–026; cur.versions: API-CUR-027–028; vid.assets: API-VID-006 |

#### 14.2.4 M04 Video Streaming & Media Management

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-VID-01 | Admin › Media Library | /[locale]/media | Manage uploaded videos, PDFs, thumbnails and HLS transcoding queue. | Storage filter (video/pdf/image); media grid with resolution, duration, adapter badge (MinIO/Cloudflare/Bunny), ready status; transcode job status tab. | Upload MP4/PDF; Trigger transcode; Retry failed job; Delete unused | vid.assets: API-VID-001–006; vid.transcode_jobs: API-VID-007–009 |

#### 14.2.5 M05 Quizzes & Assessments

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-QIZ-01 | Admin › Quiz Editor | /[locale]/quizzes/[id] | Configure quiz rules and author bilingual MCQ questions with explanations. | Header config (passing score %, time limit, max attempts, shuffle, cert required); sortable question cards with EN/KH prompt, 2–6 options, correct answer radio, EN/KH explanations; bulk import drawer. | Save config; Add/Edit/Delete question; Reorder; Import XLSX/CSV; View analytics | qiz.quizzes: API-QIZ-003–008; qiz.questions: API-QIZ-009–015 |
| UI-QIZ-03 | Admin › Quiz Attempts | /[locale]/quizzes/attempts | Review student quiz submissions, pass rates and item difficulty. | Filter by course, quiz, passed/failed; table with student, attempt #, score %, timestamp; drill-down modal showing answers. | Filter; Inspect attempt; View item analysis | qiz.attempts: API-QIZ-016–018 |
| UI-QIZ-02 | Web › Interactive Quiz Runner | /[locale]/learn/[slug]/quiz/[lessonId] | Timed mobile-first MCQ runner with EN/KH toggle, progress indicator and graded feedback. | Countdown timer banner, attempt counter, paginated/stacked question cards, submit confirmation modal, graded score card showing pass/fail badge and explanations. | Start attempt; Select answers; Submit quiz; View past attempts | qiz.quizzes: API-QIZ-006–007; qiz.attempts: API-QIZ-016–018 |

#### 14.2.6 M06 Orders, Pricing & Bakong KHQR Payments

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-ORD-01 | Admin › Orders & Payments | /[locale]/orders | Monitor course orders, Bakong KHQR statuses, PDF receipts and exports. | Filters (status, payment method, date range); table showing order no., student, course, method, USD/KHR amount, rounding diff, khqr_ref, status; detail drawer. | Inspect KHQR; Confirm (sandbox); Cancel pending; Download receipt; Export XLSX | ord.orders: API-ORD-001–007; ord.khqr: API-ORD-008–011 |
| UI-ORD-02 | Admin › Bank Transfer Proofs | /[locale]/payments/proofs | Review ABA/ACLEDA/Wing transfer slips uploaded by students. | Queue table with status tabs (pending/approved/rejected); side-by-side preview of uploaded slip image/PDF and order total. | Approve & unlock; Reject with reason; Download slip | ord.proofs: API-ORD-012–016; ntf.attachments: API-NTF-014 |
| UI-ORD-03 | Admin › Refunds | /[locale]/payments/refunds | Request, approve and process full or partial order refunds. | List table + creation modal linked to paid order; checkbox to revoke enrollment. | Create; Approve; Reject; Process; Cancel | ord.refunds: API-ORD-017–023 |
| UI-ORD-04 | Admin › Coupons | /[locale]/coupons | Manage promotional discount codes and track redemptions. | Table: code, type (percent/fixed USD), value, course scope, used/max, validity window, active toggle. | New coupon; Edit; Deactivate; Delete | ord.coupons: API-ORD-024–030 |

#### 14.2.7 M07 Enrollments & Student Management

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-ENR-01 | Admin › Students & Enrollments | /[locale]/students | Manage enrolled learners, grant manual access, revoke enrollments and inspect progress. | Tabs: Enrollments (course, source, progress %, status), Students (contact, Telegram linked, streak days, completed count), Cohorts. | Manual enroll; Revoke; Force complete; Edit profile; Export roster | enr.enrollments: API-ENR-001–006; enr.students: API-ENR-007–011; enr.cohorts: API-ENR-012–017 |

#### 14.2.8 M08 Learning Player, Progress & Study Streaks

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-LRN-01 | Web › Learning Player | /[locale]/learn/[slug] | Mobile-first HLS adaptive video player with syllabus sidebar, notes, downloads, Q&A and completion banner. | Responsive 16:9 HLS (.m3u8) player (quality selector, speed, resume), collapsible lesson sidebar with checkmarks and progress bar, tabs (Notes EN/KH, Downloads, Q&A, My Notes), Download Certificate button at 100%. | Stream HLS video; Report progress; Complete article/download; Save note; Bookmark; Ask Q&A; Download PDF cert | lrn.my_learning: API-LRN-002; vid.stream: API-VID-011–010; lrn.progress: API-LRN-004; lrn.notes: API-LRN-006–010; lrn.bookmarks: API-LRN-011–013; lrn.discussions: API-LRN-014–019; crt.certificates: API-CRT-007 |
| UI-LRN-02 | Web › My Learning (Mini App) | /[locale]/my-learning | Student dashboard & Telegram Mini App home with active courses, streak badge and certificates. | Mobile-first header with flame streak badge (`streak_days`), tabs (In Progress, Completed, Certificates, Orders), course cards with progress bar and Resume button, Telegram Bot link card. | Resume lesson; Download certificate; Link/Unlink Telegram; View order receipt | lrn.my_learning: API-LRN-001; lrn.progress: API-LRN-005; crt.certificates: API-CRT-001–007; ord.orders: API-ORD-001–007; tgb.links: API-TGB-006–005 |

#### 14.2.9 M09 Certificates & Public QR Verification

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-CRT-01 | Admin › Certificates | /[locale]/certificates | View issued/queued certificates, download PDFs, trigger generation and revoke codes. | Table: certificate_code, student, course EN/KH, status, issued date; manual generate modal; revoke reason dialog. | Generate; Issue/Retry; Download PDF; Revoke; Export CSV/XLSX | crt.certificates: API-CRT-001–007 |
| UI-CRT-03 | Admin › Certificate Templates | /[locale]/certificates/templates | Edit bilingual HTML/PDF certificate templates with QR placeholder and preview. | Template cards + HTML/style editor with Noto Sans Khmer live preview panel. | New; Edit; Preview PDF; Set default | crt.templates: API-CRT-009–015 |
| UI-CRT-02 | Web › Verify Certificate | /[locale]/verify/[code] | Public employer-friendly verification page reached by scanning the certificate QR code. | Centered clean badge card displaying Verified Authentic (green) or Revoked (red), graduate name, EN/KH course titles, issue date, certificate code, ICT BMC Academy seal. | Switch EN/ខ្មែរ; Print / Copy link | crt.verify: API-CRT-008 |

#### 14.2.10 M10 Telegram Bot & Mini App Integration

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-TGB-01 | Admin › Telegram Bot | /[locale]/telegram | Monitor bot commands, webhook delivery events, linked users and daily streak reminder cron. | Tabs: Bot Commands (EN/KH), Reminders Log (trigger manual run), Webhook Events, Linked Accounts. | Edit command descriptions; Send streak nudges now; Inspect payload | tgb.commands: API-TGB-007–009; tgb.reminders: API-TGB-010–011; tgb.webhook: API-TGB-001; tgb.links: API-TGB-003 |

#### 14.2.11 M11 Instructor Management & Payouts

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-INS-01 | Admin › Instructors | /[locale]/instructors | Manage instructor profiles, course assignments and revenue split rules. | Directory table with avatar, EN/KH headline, assigned courses, default share %; profile drawer & assignment modal. | New profile; Edit; Assign course/split; Delete | ins.profiles: API-INS-001–005; ins.assignments: API-INS-006–009 |
| UI-INS-02 | Admin › Instructor Payouts | /[locale]/instructors/payouts | Calculate, approve, pay and export monthly instructor payout batches. | Period selector + batch table (instructor, net sales USD, share %, payout USD/KHR, status); itemized order breakdown drawer. | Calculate batch; Approve; Mark paid; Cancel; Download PDF; Export | ins.payouts: API-INS-010–017 |

#### 14.2.12 M12 Student Engagement & Announcements

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-COM-01 | Admin › Announcements & FAQs | /[locale]/announcements | Publish bilingual course/academy announcements and manage course FAQs. | Tabs: Announcements (schedule, Telegram toggle, status), Course FAQs editor. | New; Schedule; Publish; Archive; Manage FAQs | com.announcements: API-COM-001–008; com.faqs: API-COM-009–013 |
| UI-COM-02 | Admin › Support Tickets | /[locale]/support | Triage and reply to student support requests with optional internal staff notes. | Split inbox: filtered ticket list (category, priority, status) + threaded conversation composer with Internal Note toggle. | Reply; Resolve; Close; Reopen | com.tickets: API-COM-014–021 |
| UI-COM-03 | Web › Student Help & Tickets | /[locale]/support | Allow students to read academy announcements and submit/track support tickets. | Announcements banner + My Tickets list + New Ticket form with category/subject/description. | Submit ticket; Reply; Read announcement | com.tickets: API-COM-015–018; com.announcements: API-COM-001 |

#### 14.2.13 M13 Reports & Learning Analytics

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-RPT-01 | Admin › Reports & Analytics | /[locale]/reports | Run and export 24 operational, financial, learning and certificate reports. | Grouped report catalogue sidebar; dynamic parameter panel; data preview table with totals; saved presets; export history. | Run; Save filter; Export XLSX/CSV/PDF; Download | rpt.reports: API-RPT-001–004; rpt.filters: API-RPT-005–009 |

#### 14.2.14 M14 Identity, Users & RBAC

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-IAM-01 | Admin › Users & Sessions | /[locale]/users | Manage staff, instructor and student accounts and active sessions. | Table: name, email, phone, portal role, RBAC roles, MFA, streak, active; sessions tab. | Invite/Create; Edit; Activate/Deactivate; Unlock; Reset password; Revoke session | iam.users: API-IAM-010–018; iam.sessions: API-IAM-029–030 |
| UI-IAM-02 | Admin › Roles & Permissions | /[locale]/roles | Configure fine-grained RBAC roles and permission matrix across modules. | Role selector + matrix grid (V C U D A J P R X E M); user role assignments tab with record scope. | Create role; Save matrix; Assign role | iam.roles: API-IAM-019–023; iam.permissions: API-IAM-024; iam.user_roles: API-IAM-025–028 |
| UI-IAM-03 | Admin › Audit Logs | /[locale]/audit-logs | Search immutable hash-chained audit trail and verify integrity. | Filters (event type, user, entity, date range); JSON before/after diff drawer; Verify Chain button. | Search; Verify hash chain; Export | iam.audit_logs: API-IAM-034–037 |
| UI-IAM-04 | Web › Profile & Settings | /[locale]/profile | Student account settings, locale preference, password change, MFA (for staff) and notification opt-in. | Clean profile form (name, phone, province, EN/ខ្មែរ locale, Telegram reminder opt-in), security section. | Save profile; Toggle streak reminders; Enrol MFA; Logout | iam.auth: API-IAM-009–005; iam.mfa: API-IAM-031–033; enr.students: API-ENR-009; ntf.notifications: API-NTF-001–003 |

#### 14.2.15 M15 Academy Settings & Platform Administration

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-ADM-01 | Admin › Settings › General | /[locale]/settings | Academy profile, localization defaults, video threshold, signed URL TTL and reminder hour. | Tabs: Academy Profile (EN/KH, logo, VAT), Currencies & Exchange Rates, Tax Codes, Numbering Sequences. | Save settings; Add exchange rate; Convert test; Edit numbering | adm.settings: API-ADM-001–002; adm.currencies: API-ADM-003–005; adm.exchange_rates: API-ADM-006–011; adm.tax_codes: API-ADM-012–016; adm.numbering: API-ADM-017–020 |
| UI-ADM-02 | Admin › Settings › Integrations | /[locale]/settings/integrations | Configure Video HLS adapter, Bakong KHQR mode, Telegram Bot, SMTP and payment methods. | Adapter cards (sandbox/production badge, encrypted secret fields, Test Connection button); Payment methods tab. | Configure; Test adapter; Activate/Deactivate | adm.integrations: API-ADM-026–032; adm.payment_methods: API-ADM-021–025 |
| UI-ADM-03 | Admin › Settings › Ops & Jobs | /[locale]/settings/operations | Monitor ARQ worker jobs, bulk imports and encrypted backups. | Tabs: ARQ Jobs (retry/cancel), Bulk Imports (validate/commit wizard), Backups (run/restore log). | Retry job; Upload/Validate/Commit import; Run backup | adm.jobs: API-ADM-033–036; adm.imports: API-ADM-037–042; adm.backups: API-ADM-043–046 |

#### 14.2.16 M16 Notifications, Templates & Files

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-NTF-01 | Admin › Notifications & Templates | /[locale]/notifications | Manage bilingual notification templates, outbound delivery logs and in-app inbox. | Tabs: In-App Inbox, Templates (EN/KH Jinja2 editor + preview), Outbound Delivery Log (retry failed). | Mark read; Edit/Preview template; Retry delivery | ntf.notifications: API-NTF-001–003; ntf.templates: API-NTF-004–008; ntf.deliveries: API-NTF-009–010; ntf.attachments: API-NTF-011–014 |

#### 14.2.17 Authentication

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
|---|---|---|---|---|---|---|
| UI-AUT-01 | Login | /[locale]/login | Authenticate Admins, Instructors and Students with email/password and optional MFA. | Centered card with ICT BMC Digital Academy logo, email, password, EN/ខ្មែរ switch, Telegram Login button (web), MFA TOTP step. | Sign in; Forgot password; Verify MFA; Login with Telegram | iam.auth: API-IAM-001–003 |
| UI-AUT-02 | Register | /[locale]/register | Self-service student registration with Cambodian phone normalization. | Card form: full name, email, phone (+855), password, preferred locale (EN/ខ្មែរ). | Create account; Sign in link | iam.auth: API-IAM-002 |
| UI-AUT-03 | Reset password | /[locale]/reset-password | Set a new password from expiring email link. | Form: new password, confirm password, strength meter. | Reset password | iam.auth: API-IAM-008 |

### 14.3 Screen Inventory and Application Sitemap

The application has 39 screens. Routes are prefixed by the locale (`/en`, `/km`). Detail routes follow `/<list route>/[id]` and creation routes `/<list route>/new`.

| Screen ID | Module | Sidebar path | Route |
|---|---|---|---|
| UI-AUT-01 | M14 Identity, Users & RBAC | Login | /[locale]/login |
| UI-AUT-02 | M14 Identity, Users & RBAC | Register | /[locale]/register |
| UI-AUT-03 | M14 Identity, Users & RBAC | Reset password | /[locale]/reset-password |
| UI-DSH-01 | M01 Dashboard & Analytics Overview | Admin › Dashboard | /[locale]/dashboard |
| UI-CAT-03 | M02 Course Catalog & Categories | Admin › Categories | /[locale]/categories |
| UI-CAT-04 | M02 Course Catalog & Categories | Admin › Course Tags & Reviews | /[locale]/reviews |
| UI-CUR-01 | M03 Curriculum & Course Builder | Admin › Course Builder | /[locale]/courses |
| UI-CUR-02 | M03 Curriculum & Course Builder | Admin › Course Builder › Detail | /[locale]/courses/[id] |
| UI-VID-01 | M04 Video Streaming & Media Management | Admin › Media Library | /[locale]/media |
| UI-QIZ-01 | M05 Quizzes & Assessments | Admin › Quiz Editor | /[locale]/quizzes/[id] |
| UI-QIZ-03 | M05 Quizzes & Assessments | Admin › Quiz Attempts | /[locale]/quizzes/attempts |
| UI-ORD-01 | M06 Orders, Pricing & Bakong KHQR Payments | Admin › Orders & Payments | /[locale]/orders |
| UI-ORD-02 | M06 Orders, Pricing & Bakong KHQR Payments | Admin › Bank Transfer Proofs | /[locale]/payments/proofs |
| UI-ORD-03 | M06 Orders, Pricing & Bakong KHQR Payments | Admin › Refunds | /[locale]/payments/refunds |
| UI-ORD-04 | M06 Orders, Pricing & Bakong KHQR Payments | Admin › Coupons | /[locale]/coupons |
| UI-ENR-01 | M07 Enrollments & Student Management | Admin › Students & Enrollments | /[locale]/students |
| UI-CRT-01 | M09 Certificates & Public QR Verification | Admin › Certificates | /[locale]/certificates |
| UI-CRT-03 | M09 Certificates & Public QR Verification | Admin › Certificate Templates | /[locale]/certificates/templates |
| UI-TGB-01 | M10 Telegram Bot & Mini App Integration | Admin › Telegram Bot | /[locale]/telegram |
| UI-INS-01 | M11 Instructor Management & Payouts | Admin › Instructors | /[locale]/instructors |
| UI-INS-02 | M11 Instructor Management & Payouts | Admin › Instructor Payouts | /[locale]/instructors/payouts |
| UI-COM-01 | M12 Student Engagement & Announcements | Admin › Announcements & FAQs | /[locale]/announcements |
| UI-COM-02 | M12 Student Engagement & Announcements | Admin › Support Tickets | /[locale]/support |
| UI-RPT-01 | M13 Reports & Learning Analytics | Admin › Reports & Analytics | /[locale]/reports |
| UI-IAM-01 | M14 Identity, Users & RBAC | Admin › Users & Sessions | /[locale]/users |
| UI-IAM-02 | M14 Identity, Users & RBAC | Admin › Roles & Permissions | /[locale]/roles |
| UI-IAM-03 | M14 Identity, Users & RBAC | Admin › Audit Logs | /[locale]/audit-logs |
| UI-ADM-01 | M15 Academy Settings & Platform Administration | Admin › Settings › General | /[locale]/settings |
| UI-ADM-02 | M15 Academy Settings & Platform Administration | Admin › Settings › Integrations | /[locale]/settings/integrations |
| UI-ADM-03 | M15 Academy Settings & Platform Administration | Admin › Settings › Ops & Jobs | /[locale]/settings/operations |
| UI-NTF-01 | M16 Notifications, Templates & Files | Admin › Notifications & Templates | /[locale]/notifications |
| UI-CAT-01 | M02 Course Catalog & Categories | Web › Catalog & Landing | /[locale] |
| UI-CAT-02 | M02 Course Catalog & Categories | Web › Course Detail & KHQR | /[locale]/courses/[slug] |
| UI-LRN-01 | M08 Learning Player, Progress & Study Streaks | Web › Learning Player | /[locale]/learn/[slug] |
| UI-QIZ-02 | M05 Quizzes & Assessments | Web › Interactive Quiz Runner | /[locale]/learn/[slug]/quiz/[lessonId] |
| UI-LRN-02 | M08 Learning Player, Progress & Study Streaks | Web › My Learning (Mini App) | /[locale]/my-learning |
| UI-CRT-02 | M09 Certificates & Public QR Verification | Web › Verify Certificate | /[locale]/verify/[code] |
| UI-COM-03 | M12 Student Engagement & Announcements | Web › Student Help & Tickets | /[locale]/support |
| UI-IAM-04 | M14 Identity, Users & RBAC | Web › Profile & Settings | /[locale]/profile |

### 14.4 UI and API Mapping

Every functional requirement that has a user interface is mapped to its screens; requirements without a screen are backend-only behaviours (listed in Appendix N). Each screen action invokes the endpoints listed for that screen in Section 14.2, and each endpoint carries the permission code shown in Section 15.

| Screen ID | Functional requirements implemented | Endpoints (count) |
|---|---|---|
| UI-AUT-01 | FR-082, FR-083, FR-084, FR-085, FR-086 | 4 |
| UI-AUT-02 | FR-082 | 1 |
| UI-AUT-03 | FR-086 | 1 |
| UI-DSH-01 | FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007 | 5 |
| UI-CAT-03 | FR-008, FR-009 | 6 |
| UI-CAT-04 | FR-013, FR-014, FR-015 | 11 |
| UI-CUR-01 | FR-017, FR-018, FR-019, FR-025 | 9 |
| UI-CUR-02 | FR-017, FR-020, FR-021, FR-022, FR-023, FR-024, FR-025, FR-026 | 21 |
| UI-VID-01 | FR-026, FR-027, FR-028, FR-032 | 9 |
| UI-QIZ-01 | FR-033, FR-034, FR-035, FR-039 | 11 |
| UI-QIZ-03 | FR-039 | 3 |
| UI-ORD-01 | FR-040, FR-041, FR-042, FR-044, FR-048 | 9 |
| UI-ORD-02 | FR-046, FR-047, FR-100 | 6 |
| UI-ORD-03 | FR-048 | 7 |
| UI-ORD-04 | FR-045 | 7 |
| UI-ENR-01 | FR-049, FR-050, FR-051, FR-052, FR-053 | 17 |
| UI-CRT-01 | FR-062, FR-063, FR-065 | 7 |
| UI-CRT-03 | FR-066 | 7 |
| UI-TGB-01 | FR-067, FR-068, FR-069, FR-070 | 7 |
| UI-INS-01 | FR-072, FR-073 | 9 |
| UI-INS-02 | FR-074, FR-075 | 8 |
| UI-COM-01 | FR-076, FR-077 | 13 |
| UI-COM-02 | FR-078 | 8 |
| UI-RPT-01 | FR-079, FR-080, FR-081 | 9 |
| UI-IAM-01 | FR-083, FR-087 | 11 |
| UI-IAM-02 | FR-088 | 10 |
| UI-IAM-03 | FR-089 | 4 |
| UI-ADM-01 | FR-090, FR-091, FR-092 | 20 |
| UI-ADM-02 | FR-093 | 12 |
| UI-ADM-03 | FR-094, FR-095, FR-096 | 14 |
| UI-NTF-01 | FR-071, FR-097, FR-098, FR-099, FR-100 | 14 |
| UI-CAT-01 | FR-009, FR-010, FR-011 | 2 |
| UI-CAT-02 | FR-011, FR-012, FR-015, FR-016, FR-029, FR-040, FR-041, FR-042, FR-044, FR-045, FR-046, FR-077 | 9 |
| UI-LRN-01 | FR-029, FR-030, FR-031, FR-054, FR-055, FR-056, FR-057, FR-058, FR-059, FR-060, FR-061, FR-063 | 20 |
| UI-QIZ-02 | FR-036, FR-037, FR-038, FR-039 | 4 |
| UI-LRN-02 | FR-040, FR-048, FR-054, FR-057, FR-062, FR-063, FR-069 | 9 |
| UI-CRT-02 | FR-064 | 1 |
| UI-COM-03 | FR-076, FR-078 | 5 |
| UI-IAM-04 | FR-052, FR-082, FR-085, FR-086, FR-097 | 9 |

# 15. API Specifications

### 15.1 API Conventions and Standards

- **Base URL:** `/api/v1` (OpenAPI 3.1 served at `/api/v1/openapi.json` and Swagger UI in non-production environments).
- **Authentication:** `Authorization: Bearer <access_jwt>` for protected routes; Telegram Mini App exchanges `initData` at `POST /api/v1/auth/telegram-login`; public routes marked explicitly in tables below.
- **Response envelope:** Paginated lists return `{ "items": [...], "total": int, "page": int, "page_size": int }`. Monetary amounts serialize as **strings** (e.g. `"41.65"`, `"170800"`) to avoid IEEE-754 rounding drift.
- **Idempotency:** Endpoints marked `Idempotency-Key` cache responses in Redis/DB for 24 hours.
- **Errors:** Consistent JSON `{ "code": "ERROR_CODE", "message": "...", "details": {...}, "request_id": "..." }`.

### 15.2 M01 Dashboard & Analytics Overview Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-DSH-001 | GET | /api/v1/dashboard/kpis | Read-only view "kpis" of admin dashboard. | dsh.dashboard:V | Query parameters → 200 KpisResponse. |
| API-DSH-002 | GET | /api/v1/dashboard/charts | Read-only view "charts" of admin dashboard. | dsh.dashboard:V | Query parameters → 200 ChartsResponse. |
| API-DSH-003 | GET | /api/v1/dashboard/top_courses | Read-only view "top_courses" of admin dashboard. | dsh.dashboard:V | Query parameters → 200 TopCoursesResponse. |
| API-DSH-004 | GET | /api/v1/dashboard/recent | Read-only view "recent" of admin dashboard. | dsh.dashboard:V | Query parameters → 200 RecentResponse. |
| API-DSH-005 | GET | /api/v1/dashboard/alerts | Read-only view "alerts" of admin dashboard. | dsh.dashboard:V | Query parameters → 200 AlertsResponse. |

### 15.3 M02 Course Catalog & Categories Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CAT-001 | GET | /api/v1/categories | List categories (paged, filtered, sorted, scoped). | Public (Public category list) | Query: page, page_size, sort, filter, q → 200 Page[CategorieListItem]; 401/403/422. |
| API-CAT-002 | POST | /api/v1/categories | Create categories (draft for documents). | cat.categories:C | CategorieCreate → 201 CategorieRead; 409 DUPLICATE_*, 422. |
| API-CAT-003 | GET | /api/v1/categories/{id} | Get one categories with lines and links. | cat.categories:V | → 200 CategorieRead; 404. |
| API-CAT-004 | PATCH | /api/v1/categories/{id} | Update categories (draft/editable fields only). | cat.categories:U | CategorieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-005 | DELETE | /api/v1/categories/{id} | Delete draft or unused categories. | cat.categories:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CAT-006 | POST | /api/v1/categories/reorder | Atomically update sort_order values across modules, lessons or categories. | cat.categories:M | ReorderRequest (row_version, parameters) → 200 CategorieRead; 409 INVALID_STATE, 422. |
| API-CAT-007 | GET | /api/v1/catalog/list | List public course catalog (paged, filtered, sorted, scoped). | Public (Public catalog) | Query: page, page_size, sort, filter, q → 200 Page[CatalogListItem]; 401/403/422. |
| API-CAT-008 | GET | /api/v1/catalog/{id}/get | Get one public course catalog with lines and links. | Public (Public course detail by slug) | → 200 CatalogRead; 404. |
| API-CAT-009 | GET | /api/v1/catalog/tags | List course tags (paged, filtered, sorted, scoped). | cat.tags:V | Query: page, page_size, sort, filter, q → 200 Page[TagListItem]; 401/403/422. |
| API-CAT-010 | POST | /api/v1/catalog/tags | Create course tags (draft for documents). | cat.tags:C | TagCreate → 201 TagRead; 409 DUPLICATE_*, 422. |
| API-CAT-011 | GET | /api/v1/catalog/tags/{id} | Get one course tags with lines and links. | cat.tags:V | → 200 TagRead; 404. |
| API-CAT-012 | PATCH | /api/v1/catalog/tags/{id} | Update course tags (draft/editable fields only). | cat.tags:U | TagUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-013 | DELETE | /api/v1/catalog/tags/{id} | Delete draft or unused course tags. | cat.tags:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CAT-014 | GET | /api/v1/courses/reviews | List course reviews (paged, filtered, sorted, scoped). | cat.reviews:V | Query: page, page_size, sort, filter, q → 200 Page[ReviewListItem]; 401/403/422. |
| API-CAT-015 | POST | /api/v1/courses/reviews | Create course reviews (draft for documents). | cat.reviews:C | ReviewCreate → 201 ReviewRead; 409 DUPLICATE_*, 422. |
| API-CAT-016 | GET | /api/v1/courses/reviews/{id} | Get one course reviews with lines and links. | cat.reviews:V | → 200 ReviewRead; 404. |
| API-CAT-017 | PATCH | /api/v1/courses/reviews/{id} | Update course reviews (draft/editable fields only). | cat.reviews:U | ReviewUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-018 | DELETE | /api/v1/courses/reviews/{id} | Delete draft or unused course reviews. | cat.reviews:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CAT-019 | POST | /api/v1/courses/reviews/{id}/moderate | Moderate action on course reviews. | cat.reviews:M | ModerateRequest (row_version, parameters) → 200 ReviewRead; 409 INVALID_STATE, 422. |

### 15.4 M03 Curriculum & Course Builder Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CUR-001 | GET | /api/v1/courses | List courses (paged, filtered, sorted, scoped). | cur.courses:V | Query: page, page_size, sort, filter, q → 200 Page[CourseListItem]; 401/403/422. |
| API-CUR-002 | POST | /api/v1/courses | Create courses (draft for documents). | cur.courses:C | CourseCreate → 201 CourseRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-CUR-003 | GET | /api/v1/courses/{id} | Get one courses with lines and links. | cur.courses:V | → 200 CourseRead; 404. |
| API-CUR-004 | PATCH | /api/v1/courses/{id} | Update courses (draft/editable fields only). | cur.courses:U | CourseUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CUR-005 | DELETE | /api/v1/courses/{id} | Delete draft or unused courses. | cur.courses:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CUR-006 | POST | /api/v1/courses/{id}/publish | Validate completeness (at least 1 module & 1 lesson, bilingual titles) and transition course to published. | cur.courses:P | PublishRequest (row_version, parameters) → 200 CourseRead; 409 INVALID_STATE, 422. |
| API-CUR-007 | POST | /api/v1/courses/{id}/unpublish | Move a published course back to draft for major curriculum edits. | cur.courses:M | UnpublishRequest (row_version, parameters) → 200 CourseRead; 409 INVALID_STATE, 422. |
| API-CUR-008 | POST | /api/v1/courses/{id}/archive | Archive the record so it is hidden from public views while retaining enrolled learner history. | cur.courses:M | ArchiveRequest (row_version, reason) → 200 CourseRead; 409 INVALID_STATE, 422. |
| API-CUR-009 | POST | /api/v1/courses/{id}/duplicate | Clone a course structure (modules, lessons, quizzes) as a new draft. | cur.courses:C | DuplicateRequest (row_version, parameters) → 200 CourseRead; 409 INVALID_STATE, 422. |
| API-CUR-010 | POST | /api/v1/courses/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | cur.courses:E | ExportRequest (row_version, parameters) → 200 CourseRead; 409 INVALID_STATE, 422. |
| API-CUR-011 | GET | /api/v1/courses/{id}/preview | Read-only view "preview" of courses. | cur.courses:V | Query parameters → 200 PreviewResponse. |
| API-CUR-012 | GET | /api/v1/modules | List course modules (paged, filtered, sorted, scoped). | cur.modules:V | Query: page, page_size, sort, filter, q → 200 Page[ModuleListItem]; 401/403/422. |
| API-CUR-013 | POST | /api/v1/modules | Create course modules (draft for documents). | cur.modules:C | ModuleCreate → 201 ModuleRead; 409 DUPLICATE_*, 422. |
| API-CUR-014 | PATCH | /api/v1/modules/{id} | Update course modules (draft/editable fields only). | cur.modules:U | ModuleUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CUR-015 | DELETE | /api/v1/modules/{id} | Delete draft or unused course modules. | cur.modules:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CUR-016 | POST | /api/v1/modules/reorder | Atomically update sort_order values across modules, lessons or categories. | cur.modules:M | ReorderRequest (row_version, parameters) → 200 ModuleRead; 409 INVALID_STATE, 422. |
| API-CUR-017 | GET | /api/v1/lessons | List lessons (paged, filtered, sorted, scoped). | cur.lessons:V | Query: page, page_size, sort, filter, q → 200 Page[LessonListItem]; 401/403/422. |
| API-CUR-018 | POST | /api/v1/lessons | Create lessons (draft for documents). | cur.lessons:C | LessonCreate → 201 LessonRead; 409 DUPLICATE_*, 422. |
| API-CUR-019 | GET | /api/v1/lessons/{id} | Get one lessons with lines and links. | cur.lessons:V | → 200 LessonRead; 404. |
| API-CUR-020 | PATCH | /api/v1/lessons/{id} | Update lessons (draft/editable fields only). | cur.lessons:U | LessonUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CUR-021 | DELETE | /api/v1/lessons/{id} | Delete draft or unused lessons. | cur.lessons:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CUR-022 | POST | /api/v1/lessons/reorder | Atomically update sort_order values across modules, lessons or categories. | cur.lessons:M | ReorderRequest (row_version, parameters) → 200 LessonRead; 409 INVALID_STATE, 422. |
| API-CUR-023 | GET | /api/v1/lessons/resources | List lesson resources (paged, filtered, sorted, scoped). | cur.resources:V | Query: page, page_size, sort, filter, q → 200 Page[ResourceListItem]; 401/403/422. |
| API-CUR-024 | POST | /api/v1/lessons/resources | Create lesson resources (draft for documents). | cur.resources:C | ResourceCreate → 201 ResourceRead; 409 DUPLICATE_*, 422. |
| API-CUR-025 | PATCH | /api/v1/lessons/resources/{id} | Update lesson resources (draft/editable fields only). | cur.resources:U | ResourceUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CUR-026 | DELETE | /api/v1/lessons/resources/{id} | Delete draft or unused lesson resources. | cur.resources:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CUR-027 | GET | /api/v1/courses/versions | List course versions (paged, filtered, sorted, scoped). | cur.versions:V | Query: page, page_size, sort, filter, q → 200 Page[VersionListItem]; 401/403/422. |
| API-CUR-028 | GET | /api/v1/courses/versions/{id} | Get one course versions with lines and links. | cur.versions:V | → 200 VersionRead; 404. |

### 15.5 M04 Video Streaming & Media Management Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-VID-001 | GET | /api/v1/media/assets | List media assets (paged, filtered, sorted, scoped). | vid.assets:V | Query: page, page_size, sort, filter, q → 200 Page[AssetListItem]; 401/403/422. |
| API-VID-002 | POST | /api/v1/media/assets | Create media assets (draft for documents). | vid.assets:C | AssetCreate → 201 AssetRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-VID-003 | GET | /api/v1/media/assets/{id} | Get one media assets with lines and links. | vid.assets:V | → 200 AssetRead; 404. |
| API-VID-004 | DELETE | /api/v1/media/assets/{id} | Delete draft or unused media assets. | vid.assets:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-VID-005 | POST | /api/v1/media/assets/{id}/transcode | Queue an ARQ + FFmpeg (or external adapter) HLS adaptive transcode job. | vid.assets:P | TranscodeRequest (row_version, parameters) → 200 AssetRead / 202 job; 409 INVALID_STATE, 422. |
| API-VID-006 | POST | /api/v1/media/assets/upload | Upload action on media assets. | vid.assets:C | UploadRequest (row_version, parameters) → 200 AssetRead; 409 INVALID_STATE, 422. |
| API-VID-007 | GET | /api/v1/media/transcode-jobs | List video transcode jobs (paged, filtered, sorted, scoped). | vid.transcode_jobs:V | Query: page, page_size, sort, filter, q → 200 Page[TranscodeJobListItem]; 401/403/422. |
| API-VID-008 | GET | /api/v1/media/transcode-jobs/{id} | Get one video transcode jobs with lines and links. | vid.transcode_jobs:V | → 200 TranscodeJobRead; 404. |
| API-VID-009 | POST | /api/v1/media/transcode-jobs/{id}/retry | Retry action on video transcode jobs. | vid.transcode_jobs:M | RetryRequest (row_version, parameters) → 200 TranscodeJobRead; 409 INVALID_STATE, 422. |
| API-VID-010 | POST | /api/v1/videos/telemetry | Record video player heartbeat/play/pause/complete events. | vid.stream:C | TelemetryRequest (row_version, parameters) → 200 StreamRead; 409 INVALID_STATE, 422. |
| API-VID-011 | GET | /api/v1/videos/{id}/playback_url | Read-only view "playback_url" of protected video streaming. | vid.stream:V | Query parameters → 200 PlaybackUrlResponse. |
| API-VID-012 | GET | /api/v1/videos/{id}/download | Read-only view "download" of protected video streaming. | vid.stream:V | Query parameters → 200 DownloadResponse. |

### 15.6 M05 Quizzes & Assessments Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-QIZ-001 | GET | /api/v1/quizzes | List quizzes (paged, filtered, sorted, scoped). | qiz.quizzes:V | Query: page, page_size, sort, filter, q → 200 Page[QuizzeListItem]; 401/403/422. |
| API-QIZ-002 | POST | /api/v1/quizzes | Create quizzes (draft for documents). | qiz.quizzes:C | QuizzeCreate → 201 QuizzeRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-QIZ-003 | GET | /api/v1/quizzes/{id} | Get one quizzes with lines and links. | qiz.quizzes:V | → 200 QuizzeRead; 404. |
| API-QIZ-004 | PATCH | /api/v1/quizzes/{id} | Update quizzes (draft/editable fields only). | qiz.quizzes:U | QuizzeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-QIZ-005 | DELETE | /api/v1/quizzes/{id} | Delete draft or unused quizzes. | qiz.quizzes:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-QIZ-006 | POST | /api/v1/quizzes/{id}/start | Open a timed quiz attempt; enforces max_attempts and returns questions without correct_option_index. | qiz.quizzes:C | StartRequest (row_version, parameters) → 200 QuizzeRead; 409 INVALID_STATE / MAX_ATTEMPTS_EXCEEDED, 422. |
| API-QIZ-007 | POST | /api/v1/quizzes/{id}/submit | Grade submitted answers server-side, store score_pct/passed, update lesson progress and check certificate eligibility. | qiz.quizzes:P | SubmitRequest (row_version, parameters) → 200 QuizzeRead; 409 INVALID_STATE / MAX_ATTEMPTS_EXCEEDED / QUIZ_TIME_EXPIRED, 422. Idempotency-Key. |
| API-QIZ-008 | GET | /api/v1/quizzes/{id}/summary | Read-only view "summary" of quizzes. | qiz.quizzes:V | Query parameters → 200 SummaryResponse. |
| API-QIZ-009 | GET | /api/v1/quizzes/questions | List quiz questions (paged, filtered, sorted, scoped). | qiz.questions:V | Query: page, page_size, sort, filter, q → 200 Page[QuestionListItem]; 401/403/422. |
| API-QIZ-010 | POST | /api/v1/quizzes/questions | Create quiz questions (draft for documents). | qiz.questions:C | QuestionCreate → 201 QuestionRead; 409 DUPLICATE_*, 422. |
| API-QIZ-011 | GET | /api/v1/quizzes/questions/{id} | Get one quiz questions with lines and links. | qiz.questions:V | → 200 QuestionRead; 404. |
| API-QIZ-012 | PATCH | /api/v1/quizzes/questions/{id} | Update quiz questions (draft/editable fields only). | qiz.questions:U | QuestionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-QIZ-013 | DELETE | /api/v1/quizzes/questions/{id} | Delete draft or unused quiz questions. | qiz.questions:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-QIZ-014 | POST | /api/v1/quizzes/questions/reorder | Atomically update sort_order values across modules, lessons or categories. | qiz.questions:M | ReorderRequest (row_version, parameters) → 200 QuestionRead; 409 INVALID_STATE, 422. |
| API-QIZ-015 | POST | /api/v1/quizzes/questions/import | Import action on quiz questions. | qiz.questions:M | ImportRequest (row_version, parameters) → 200 QuestionRead / 202 job; 409 INVALID_STATE, 422. |
| API-QIZ-016 | GET | /api/v1/quizzes/attempts | List quiz attempts (paged, filtered, sorted, scoped). | qiz.attempts:V | Query: page, page_size, sort, filter, q → 200 Page[AttemptListItem]; 401/403/422. |
| API-QIZ-017 | GET | /api/v1/quizzes/attempts/{id} | Get one quiz attempts with lines and links. | qiz.attempts:V | → 200 AttemptRead; 404. |
| API-QIZ-018 | GET | /api/v1/quizzes/attempts/{id}/result | Read-only view "result" of quiz attempts. | qiz.attempts:V | Query parameters → 200 ResultResponse. |

### 15.7 M06 Orders, Pricing & Bakong KHQR Payments Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-ORD-001 | GET | /api/v1/orders | List orders (paged, filtered, sorted, scoped). | ord.orders:V | Query: page, page_size, sort, filter, q → 200 Page[OrderListItem]; 401/403/422. |
| API-ORD-002 | GET | /api/v1/orders/{id} | Get one orders with lines and links. | ord.orders:V | → 200 OrderRead; 404. |
| API-ORD-003 | POST | /api/v1/orders/{id}/cancel | Cancel action on orders. | ord.orders:X | CancelRequest (row_version, reason) → 200 OrderRead; 409 INVALID_STATE, 422. |
| API-ORD-004 | POST | /api/v1/orders/{id}/confirm | Confirm payment and execute atomic enrollment unlock inside one database transaction. | ord.orders:P | ConfirmRequest (row_version, parameters) → 200 OrderRead; 409 INVALID_STATE / PAYMENT_NOT_CONFIRMED, 422. Idempotency-Key. |
| API-ORD-005 | POST | /api/v1/orders/checkout | Checkout action on orders. | ord.orders:C | CheckoutRequest (row_version, parameters) → 200 OrderRead; 409 INVALID_STATE, 422. |
| API-ORD-006 | POST | /api/v1/orders/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | ord.orders:E | ExportRequest (row_version, parameters) → 200 OrderRead; 409 INVALID_STATE, 422. |
| API-ORD-007 | GET | /api/v1/orders/{id}/pdf | Read-only view "pdf" of orders. | ord.orders:E | Query parameters → 200 PdfResponse. |
| API-ORD-008 | GET | /api/v1/payments/khqr | List Bakong KHQR transactions (paged, filtered, sorted, scoped). | ord.khqr:V | Query: page, page_size, sort, filter, q → 200 Page[KhqrListItem]; 401/403/422. |
| API-ORD-009 | POST | /api/v1/payments/khqr/webhook | Receive verified Bakong KHQR callback and atomically mark order paid, create enrollment and queue Telegram alert. | Public (HMAC/Bakong signature verified) | WebhookRequest (row_version, parameters) → 200 KhqrRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-ORD-010 | GET | /api/v1/payments/khqr/{id}/khqr_payload | Read-only view "khqr_payload" of Bakong KHQR transactions. | ord.khqr:C | Query parameters → 200 KhqrPayloadResponse. |
| API-ORD-011 | GET | /api/v1/payments/khqr/{id}/sandbox_confirm | Read-only view "sandbox_confirm" of Bakong KHQR transactions. | ord.khqr:P | Query parameters → 200 SandboxConfirmResponse. |
| API-ORD-012 | GET | /api/v1/payments/bank-proofs | List manual bank transfer proofs (paged, filtered, sorted, scoped). | ord.proofs:V | Query: page, page_size, sort, filter, q → 200 Page[ProofListItem]; 401/403/422. |
| API-ORD-013 | POST | /api/v1/payments/bank-proofs | Create manual bank transfer proofs (draft for documents). | ord.proofs:C | ProofCreate → 201 ProofRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-ORD-014 | GET | /api/v1/payments/bank-proofs/{id} | Get one manual bank transfer proofs with lines and links. | ord.proofs:V | → 200 ProofRead; 404. |
| API-ORD-015 | POST | /api/v1/payments/bank-proofs/{id}/approve | Approve a bank transfer proof, refund or instructor payout with audit trail. | ord.proofs:A | ApproveRequest (row_version, parameters) → 200 ProofRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-ORD-016 | POST | /api/v1/payments/bank-proofs/{id}/reject | Reject a bank transfer proof or refund with mandatory reason. | ord.proofs:J | RejectRequest (row_version, reason) → 200 ProofRead; 409 INVALID_STATE, 422. |
| API-ORD-017 | GET | /api/v1/payments/refunds | List refunds (paged, filtered, sorted, scoped). | ord.refunds:V | Query: page, page_size, sort, filter, q → 200 Page[RefundListItem]; 401/403/422. |
| API-ORD-018 | POST | /api/v1/payments/refunds | Create refunds (draft for documents). | ord.refunds:C | RefundCreate → 201 RefundRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-ORD-019 | GET | /api/v1/payments/refunds/{id} | Get one refunds with lines and links. | ord.refunds:V | → 200 RefundRead; 404. |
| API-ORD-020 | POST | /api/v1/payments/refunds/{id}/approve | Approve a bank transfer proof, refund or instructor payout with audit trail. | ord.refunds:A | ApproveRequest (row_version, parameters) → 200 RefundRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-ORD-021 | POST | /api/v1/payments/refunds/{id}/reject | Reject a bank transfer proof or refund with mandatory reason. | ord.refunds:J | RejectRequest (row_version, reason) → 200 RefundRead; 409 INVALID_STATE, 422. |
| API-ORD-022 | POST | /api/v1/payments/refunds/{id}/process | Finalize an approved refund and optionally revoke course enrollment. | ord.refunds:P | ProcessRequest (row_version, parameters) → 200 RefundRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-ORD-023 | POST | /api/v1/payments/refunds/{id}/cancel | Cancel action on refunds. | ord.refunds:X | CancelRequest (row_version, reason) → 200 RefundRead; 409 INVALID_STATE, 422. |
| API-ORD-024 | GET | /api/v1/coupons | List coupons (paged, filtered, sorted, scoped). | ord.coupons:V | Query: page, page_size, sort, filter, q → 200 Page[CouponListItem]; 401/403/422. |
| API-ORD-025 | POST | /api/v1/coupons | Create coupons (draft for documents). | ord.coupons:C | CouponCreate → 201 CouponRead; 409 DUPLICATE_*, 422. |
| API-ORD-026 | GET | /api/v1/coupons/{id} | Get one coupons with lines and links. | ord.coupons:V | → 200 CouponRead; 404. |
| API-ORD-027 | PATCH | /api/v1/coupons/{id} | Update coupons (draft/editable fields only). | ord.coupons:U | CouponUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ORD-028 | DELETE | /api/v1/coupons/{id} | Delete draft or unused coupons. | ord.coupons:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-ORD-029 | POST | /api/v1/coupons/{id}/deactivate | Deactivate action on coupons. | ord.coupons:M | DeactivateRequest (row_version, reason) → 200 CouponRead; 409 INVALID_STATE, 422. |
| API-ORD-030 | POST | /api/v1/coupons/validate-coupon | Validate coupon action on coupons. | ord.coupons:V | ValidateCouponRequest (row_version, parameters) → 200 CouponRead; 409 INVALID_STATE, 422. |

### 15.8 M07 Enrollments & Student Management Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-ENR-001 | GET | /api/v1/enrollments | List enrollments (paged, filtered, sorted, scoped). | enr.enrollments:V | Query: page, page_size, sort, filter, q → 200 Page[EnrollmentListItem]; 401/403/422. |
| API-ENR-002 | GET | /api/v1/enrollments/{id} | Get one enrollments with lines and links. | enr.enrollments:V | → 200 EnrollmentRead; 404. |
| API-ENR-003 | POST | /api/v1/enrollments/{id}/revoke | Revoke course enrollment or certificate with mandatory reason. | enr.enrollments:R | RevokeRequest (row_version, reason) → 200 EnrollmentRead; 409 INVALID_STATE, 422. |
| API-ENR-004 | POST | /api/v1/enrollments/{id}/complete | Complete action on enrollments. | enr.enrollments:P | CompleteRequest (row_version, parameters) → 200 EnrollmentRead; 409 INVALID_STATE, 422. |
| API-ENR-005 | POST | /api/v1/enrollments/enroll | Manually enroll a student into a course (admin override or free enrollment). | enr.enrollments:C | EnrollRequest (row_version, parameters) → 200 EnrollmentRead; 409 INVALID_STATE / PAYMENT_NOT_CONFIRMED, 422. Idempotency-Key. |
| API-ENR-006 | POST | /api/v1/enrollments/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | enr.enrollments:E | ExportRequest (row_version, parameters) → 200 EnrollmentRead; 409 INVALID_STATE, 422. |
| API-ENR-007 | GET | /api/v1/students | List students (paged, filtered, sorted, scoped). | enr.students:V | Query: page, page_size, sort, filter, q → 200 Page[StudentListItem]; 401/403/422. |
| API-ENR-008 | GET | /api/v1/students/{id} | Get one students with lines and links. | enr.students:V | → 200 StudentRead; 404. |
| API-ENR-009 | PATCH | /api/v1/students/{id} | Update students (draft/editable fields only). | enr.students:U | StudentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ENR-010 | POST | /api/v1/students/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | enr.students:E | ExportRequest (row_version, parameters) → 200 StudentRead; 409 INVALID_STATE, 422. |
| API-ENR-011 | GET | /api/v1/students/{id}/progress | Read-only view "progress" of students. | enr.students:V | Query parameters → 200 ProgressResponse. |
| API-ENR-012 | GET | /api/v1/cohorts | List cohort groups (paged, filtered, sorted, scoped). | enr.cohorts:V | Query: page, page_size, sort, filter, q → 200 Page[CohortListItem]; 401/403/422. |
| API-ENR-013 | POST | /api/v1/cohorts | Create cohort groups (draft for documents). | enr.cohorts:C | CohortCreate → 201 CohortRead; 409 DUPLICATE_*, 422. |
| API-ENR-014 | GET | /api/v1/cohorts/{id} | Get one cohort groups with lines and links. | enr.cohorts:V | → 200 CohortRead; 404. |
| API-ENR-015 | PATCH | /api/v1/cohorts/{id} | Update cohort groups (draft/editable fields only). | enr.cohorts:U | CohortUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ENR-016 | DELETE | /api/v1/cohorts/{id} | Delete draft or unused cohort groups. | enr.cohorts:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-ENR-017 | POST | /api/v1/cohorts/{id}/assign | Assign action on cohort groups. | enr.cohorts:M | AssignRequest (row_version, parameters) → 200 CohortRead; 409 INVALID_STATE, 422. |

### 15.9 M08 Learning Player, Progress & Study Streaks Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-LRN-001 | GET | /api/v1/learning/list | List my learning portal (paged, filtered, sorted, scoped). | Authenticated user (own data) | Query: page, page_size, sort, filter, q → 200 Page[MyLearningListItem]; 401/403/422. |
| API-LRN-002 | GET | /api/v1/learning/{id}/progress | Read-only view "progress" of my learning portal. | lrn.my_learning:V | Query parameters → 200 ProgressResponse. |
| API-LRN-003 | GET | /api/v1/learning/progress | List lesson progress and streaks (paged, filtered, sorted, scoped). | lrn.progress:V | Query: page, page_size, sort, filter, q → 200 Page[ProgresListItem]; 401/403/422. |
| API-LRN-004 | POST | /api/v1/learning/progress/record-progress | Upsert watched_secs, evaluate completion threshold, recalculate progress_pct, update streak_days and queue ARQ certificate if 100%. | lrn.progress:U | RecordProgressRequest (row_version, parameters) → 200 ProgresRead; 409 INVALID_STATE / NOT_ENROLLED, 422. |
| API-LRN-005 | GET | /api/v1/learning/progress/streak | Read-only view "streak" of lesson progress and streaks. | lrn.progress:V | Query parameters → 200 StreakResponse. |
| API-LRN-006 | GET | /api/v1/learning/notes | List lesson notes (paged, filtered, sorted, scoped). | lrn.notes:V | Query: page, page_size, sort, filter, q → 200 Page[NoteListItem]; 401/403/422. |
| API-LRN-007 | POST | /api/v1/learning/notes | Create lesson notes (draft for documents). | lrn.notes:C | NoteCreate → 201 NoteRead; 409 DUPLICATE_*, 422. |
| API-LRN-008 | GET | /api/v1/learning/notes/{id} | Get one lesson notes with lines and links. | lrn.notes:V | → 200 NoteRead; 404. |
| API-LRN-009 | PATCH | /api/v1/learning/notes/{id} | Update lesson notes (draft/editable fields only). | lrn.notes:U | NoteUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-LRN-010 | DELETE | /api/v1/learning/notes/{id} | Delete draft or unused lesson notes. | lrn.notes:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-LRN-011 | GET | /api/v1/learning/bookmarks | List lesson bookmarks (paged, filtered, sorted, scoped). | lrn.bookmarks:V | Query: page, page_size, sort, filter, q → 200 Page[BookmarkListItem]; 401/403/422. |
| API-LRN-012 | POST | /api/v1/learning/bookmarks | Create lesson bookmarks (draft for documents). | lrn.bookmarks:C | BookmarkCreate → 201 BookmarkRead; 409 DUPLICATE_*, 422. |
| API-LRN-013 | DELETE | /api/v1/learning/bookmarks/{id} | Delete draft or unused lesson bookmarks. | lrn.bookmarks:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-LRN-014 | GET | /api/v1/learning/discussions | List lesson Q&A discussions (paged, filtered, sorted, scoped). | lrn.discussions:V | Query: page, page_size, sort, filter, q → 200 Page[DiscussionListItem]; 401/403/422. |
| API-LRN-015 | POST | /api/v1/learning/discussions | Create lesson Q&A discussions (draft for documents). | lrn.discussions:C | DiscussionCreate → 201 DiscussionRead; 409 DUPLICATE_*, 422. |
| API-LRN-016 | GET | /api/v1/learning/discussions/{id} | Get one lesson Q&A discussions with lines and links. | lrn.discussions:V | → 200 DiscussionRead; 404. |
| API-LRN-017 | PATCH | /api/v1/learning/discussions/{id} | Update lesson Q&A discussions (draft/editable fields only). | lrn.discussions:U | DiscussionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-LRN-018 | DELETE | /api/v1/learning/discussions/{id} | Delete draft or unused lesson Q&A discussions. | lrn.discussions:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-LRN-019 | POST | /api/v1/learning/discussions/{id}/reply | Reply action on lesson Q&A discussions. | lrn.discussions:C | ReplyRequest (row_version, parameters) → 200 DiscussionRead; 409 INVALID_STATE, 422. |

### 15.10 M09 Certificates & Public QR Verification Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-CRT-001 | GET | /api/v1/certificates | List certificates (paged, filtered, sorted, scoped). | crt.certificates:V | Query: page, page_size, sort, filter, q → 200 Page[CertificateListItem]; 401/403/422. |
| API-CRT-002 | GET | /api/v1/certificates/{id} | Get one certificates with lines and links. | crt.certificates:V | → 200 CertificateRead; 404. |
| API-CRT-003 | POST | /api/v1/certificates/{id}/issue | Issue action on certificates. | crt.certificates:P | IssueRequest (row_version, parameters) → 200 CertificateRead; 409 INVALID_STATE / PREREQUISITES_NOT_MET, 422. Idempotency-Key. |
| API-CRT-004 | POST | /api/v1/certificates/{id}/revoke | Revoke course enrollment or certificate with mandatory reason. | crt.certificates:R | RevokeRequest (row_version, reason) → 200 CertificateRead; 409 INVALID_STATE, 422. |
| API-CRT-005 | POST | /api/v1/certificates/generate | Queue an ARQ background job to render the bilingual PDF certificate with QR code. | crt.certificates:C | GenerateRequest (row_version, parameters) → 200 CertificateRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRT-006 | POST | /api/v1/certificates/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | crt.certificates:E | ExportRequest (row_version, parameters) → 200 CertificateRead; 409 INVALID_STATE, 422. |
| API-CRT-007 | GET | /api/v1/certificates/{id}/pdf | Read-only view "pdf" of certificates. | crt.certificates:E | Query parameters → 200 PdfResponse. |
| API-CRT-008 | GET | /api/v1/public/verify/{id}/lookup | Read-only view "lookup" of public certificate verification. | Public (Public QR certificate verification) | Query parameters → 200 LookupResponse. |
| API-CRT-009 | GET | /api/v1/certificates/templates | List certificate templates (paged, filtered, sorted, scoped). | crt.templates:V | Query: page, page_size, sort, filter, q → 200 Page[TemplateListItem]; 401/403/422. |
| API-CRT-010 | POST | /api/v1/certificates/templates | Create certificate templates (draft for documents). | crt.templates:C | TemplateCreate → 201 TemplateRead; 409 DUPLICATE_*, 422. |
| API-CRT-011 | GET | /api/v1/certificates/templates/{id} | Get one certificate templates with lines and links. | crt.templates:V | → 200 TemplateRead; 404. |
| API-CRT-012 | PATCH | /api/v1/certificates/templates/{id} | Update certificate templates (draft/editable fields only). | crt.templates:U | TemplateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CRT-013 | DELETE | /api/v1/certificates/templates/{id} | Delete draft or unused certificate templates. | crt.templates:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-CRT-014 | POST | /api/v1/certificates/templates/{id}/preview | Preview action on certificate templates. | crt.templates:V | PreviewRequest (row_version, parameters) → 200 TemplateRead; 409 INVALID_STATE, 422. |
| API-CRT-015 | POST | /api/v1/certificates/templates/{id}/set-default | Set default action on certificate templates. | crt.templates:M | SetDefaultRequest (row_version, parameters) → 200 TemplateRead; 409 INVALID_STATE, 422. |

### 15.11 M10 Telegram Bot & Mini App Integration Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-TGB-001 | GET | /api/v1/telegram/webhook | List Telegram Bot webhook (paged, filtered, sorted, scoped). | tgb.webhook:V | Query: page, page_size, sort, filter, q → 200 Page[WebhookListItem]; 401/403/422. |
| API-TGB-002 | POST | /api/v1/telegram/webhook/receive | Telegram Bot webhook receiver verifying X-Telegram-Bot-Api-Secret-Token and handling /mycourses, /start, /streak. | Public (Telegram secret token verified) | ReceiveRequest (row_version, parameters) → 200 WebhookRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-TGB-003 | GET | /api/v1/telegram/links | List Telegram account links (paged, filtered, sorted, scoped). | tgb.links:V | Query: page, page_size, sort, filter, q → 200 Page[LinkListItem]; 401/403/422. |
| API-TGB-004 | POST | /api/v1/telegram/links | Create Telegram account links (draft for documents). | Authenticated user (own data) | LinkCreate → 201 LinkRead; 409 DUPLICATE_*, 422. |
| API-TGB-005 | DELETE | /api/v1/telegram/links/{id} | Delete draft or unused Telegram account links. | Authenticated user (own data) | → 204; 409 INVALID_STATE/IN_USE. |
| API-TGB-006 | GET | /api/v1/telegram/links/me | Read-only view "me" of Telegram account links. | Authenticated user (own data) | Query parameters → 200 MeResponse. |
| API-TGB-007 | GET | /api/v1/telegram/commands | List Telegram bot commands (paged, filtered, sorted, scoped). | tgb.commands:V | Query: page, page_size, sort, filter, q → 200 Page[CommandListItem]; 401/403/422. |
| API-TGB-008 | GET | /api/v1/telegram/commands/{id} | Get one Telegram bot commands with lines and links. | tgb.commands:V | → 200 CommandRead; 404. |
| API-TGB-009 | PATCH | /api/v1/telegram/commands/{id} | Update Telegram bot commands (draft/editable fields only). | tgb.commands:U | CommandUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-TGB-010 | GET | /api/v1/telegram/reminders | List daily study-streak reminders (paged, filtered, sorted, scoped). | tgb.reminders:V | Query: page, page_size, sort, filter, q → 200 Page[ReminderListItem]; 401/403/422. |
| API-TGB-011 | POST | /api/v1/telegram/reminders/send-nudges | Trigger the daily ARQ study-streak reminder job for students with unfinished courses. | tgb.reminders:P | SendNudgesRequest (row_version, parameters) → 200 ReminderRead / 202 job; 409 INVALID_STATE, 422. |

### 15.12 M11 Instructor Management & Payouts Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-INS-001 | GET | /api/v1/instructors | List instructor profiles (paged, filtered, sorted, scoped). | ins.profiles:V | Query: page, page_size, sort, filter, q → 200 Page[ProfileListItem]; 401/403/422. |
| API-INS-002 | POST | /api/v1/instructors | Create instructor profiles (draft for documents). | ins.profiles:C | ProfileCreate → 201 ProfileRead; 409 DUPLICATE_*, 422. |
| API-INS-003 | GET | /api/v1/instructors/{id} | Get one instructor profiles with lines and links. | ins.profiles:V | → 200 ProfileRead; 404. |
| API-INS-004 | PATCH | /api/v1/instructors/{id} | Update instructor profiles (draft/editable fields only). | ins.profiles:U | ProfileUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-INS-005 | DELETE | /api/v1/instructors/{id} | Delete draft or unused instructor profiles. | ins.profiles:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-INS-006 | GET | /api/v1/instructors/courses | List course instructor assignments (paged, filtered, sorted, scoped). | ins.assignments:V | Query: page, page_size, sort, filter, q → 200 Page[AssignmentListItem]; 401/403/422. |
| API-INS-007 | POST | /api/v1/instructors/courses | Create course instructor assignments (draft for documents). | ins.assignments:C | AssignmentCreate → 201 AssignmentRead; 409 DUPLICATE_*, 422. |
| API-INS-008 | PATCH | /api/v1/instructors/courses/{id} | Update course instructor assignments (draft/editable fields only). | ins.assignments:U | AssignmentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-INS-009 | DELETE | /api/v1/instructors/courses/{id} | Delete draft or unused course instructor assignments. | ins.assignments:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-INS-010 | GET | /api/v1/instructors/payouts | List instructor payouts (paged, filtered, sorted, scoped). | ins.payouts:V | Query: page, page_size, sort, filter, q → 200 Page[PayoutListItem]; 401/403/422. |
| API-INS-011 | GET | /api/v1/instructors/payouts/{id} | Get one instructor payouts with lines and links. | ins.payouts:V | → 200 PayoutRead; 404. |
| API-INS-012 | POST | /api/v1/instructors/payouts/{id}/approve | Approve a bank transfer proof, refund or instructor payout with audit trail. | ins.payouts:A | ApproveRequest (row_version, parameters) → 200 PayoutRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INS-013 | POST | /api/v1/instructors/payouts/{id}/pay | Mark an approved instructor payout batch as paid with bank transfer reference. | ins.payouts:P | PayRequest (row_version, parameters) → 200 PayoutRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INS-014 | POST | /api/v1/instructors/payouts/{id}/cancel | Cancel action on instructor payouts. | ins.payouts:X | CancelRequest (row_version, reason) → 200 PayoutRead; 409 INVALID_STATE, 422. |
| API-INS-015 | POST | /api/v1/instructors/payouts/calculate | Compute instructor payout batch lines from paid orders less refunds for a date range. | ins.payouts:C | CalculateRequest (row_version, parameters) → 200 PayoutRead; 409 INVALID_STATE, 422. |
| API-INS-016 | POST | /api/v1/instructors/payouts/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | ins.payouts:E | ExportRequest (row_version, parameters) → 200 PayoutRead; 409 INVALID_STATE, 422. |
| API-INS-017 | GET | /api/v1/instructors/payouts/{id}/pdf | Read-only view "pdf" of instructor payouts. | ins.payouts:E | Query parameters → 200 PdfResponse. |

### 15.13 M12 Student Engagement & Announcements Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-COM-001 | GET | /api/v1/announcements | List announcements (paged, filtered, sorted, scoped). | com.announcements:V | Query: page, page_size, sort, filter, q → 200 Page[AnnouncementListItem]; 401/403/422. |
| API-COM-002 | POST | /api/v1/announcements | Create announcements (draft for documents). | com.announcements:C | AnnouncementCreate → 201 AnnouncementRead; 409 DUPLICATE_*, 422. |
| API-COM-003 | GET | /api/v1/announcements/{id} | Get one announcements with lines and links. | com.announcements:V | → 200 AnnouncementRead; 404. |
| API-COM-004 | PATCH | /api/v1/announcements/{id} | Update announcements (draft/editable fields only). | com.announcements:U | AnnouncementUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-COM-005 | DELETE | /api/v1/announcements/{id} | Delete draft or unused announcements. | com.announcements:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-COM-006 | POST | /api/v1/announcements/{id}/schedule | Schedule action on announcements. | com.announcements:P | ScheduleRequest (row_version, parameters) → 200 AnnouncementRead; 409 INVALID_STATE, 422. |
| API-COM-007 | POST | /api/v1/announcements/{id}/publish | Validate completeness (at least 1 module & 1 lesson, bilingual titles) and transition course to published. | com.announcements:P | PublishRequest (row_version, parameters) → 200 AnnouncementRead; 409 INVALID_STATE, 422. |
| API-COM-008 | POST | /api/v1/announcements/{id}/archive | Archive the record so it is hidden from public views while retaining enrolled learner history. | com.announcements:M | ArchiveRequest (row_version, reason) → 200 AnnouncementRead; 409 INVALID_STATE, 422. |
| API-COM-009 | GET | /api/v1/courses/faqs | List course FAQs (paged, filtered, sorted, scoped). | com.faqs:V | Query: page, page_size, sort, filter, q → 200 Page[FaqListItem]; 401/403/422. |
| API-COM-010 | POST | /api/v1/courses/faqs | Create course FAQs (draft for documents). | com.faqs:C | FaqCreate → 201 FaqRead; 409 DUPLICATE_*, 422. |
| API-COM-011 | GET | /api/v1/courses/faqs/{id} | Get one course FAQs with lines and links. | com.faqs:V | → 200 FaqRead; 404. |
| API-COM-012 | PATCH | /api/v1/courses/faqs/{id} | Update course FAQs (draft/editable fields only). | com.faqs:U | FaqUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-COM-013 | DELETE | /api/v1/courses/faqs/{id} | Delete draft or unused course FAQs. | com.faqs:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-COM-014 | GET | /api/v1/support/tickets | List support tickets (paged, filtered, sorted, scoped). | com.tickets:V | Query: page, page_size, sort, filter, q → 200 Page[TicketListItem]; 401/403/422. |
| API-COM-015 | POST | /api/v1/support/tickets | Create support tickets (draft for documents). | com.tickets:C | TicketCreate → 201 TicketRead; 409 DUPLICATE_*, 422. |
| API-COM-016 | GET | /api/v1/support/tickets/{id} | Get one support tickets with lines and links. | com.tickets:V | → 200 TicketRead; 404. |
| API-COM-017 | PATCH | /api/v1/support/tickets/{id} | Update support tickets (draft/editable fields only). | com.tickets:U | TicketUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-COM-018 | POST | /api/v1/support/tickets/{id}/reply | Reply action on support tickets. | com.tickets:C | ReplyRequest (row_version, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. |
| API-COM-019 | POST | /api/v1/support/tickets/{id}/resolve | Resolve action on support tickets. | com.tickets:P | ResolveRequest (row_version, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. |
| API-COM-020 | POST | /api/v1/support/tickets/{id}/close | Close action on support tickets. | com.tickets:M | CloseRequest (row_version, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. |
| API-COM-021 | POST | /api/v1/support/tickets/{id}/reopen | Reopen action on support tickets. | com.tickets:M | ReopenRequest (row_version, parameters) → 200 TicketRead; 409 INVALID_STATE, 422. |

### 15.14 M13 Reports & Learning Analytics Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-RPT-001 | GET | /api/v1/reports | List reports and analytics (paged, filtered, sorted, scoped). | rpt.reports:V | Query: page, page_size, sort, filter, q → 200 Page[ReportListItem]; 401/403/422. |
| API-RPT-002 | POST | /api/v1/reports/run | Execute an analytical report with validated parameters. | rpt.reports:M | RunRequest (row_version, parameters) → 200 ReportRead / 202 job; 409 INVALID_STATE, 422. |
| API-RPT-003 | GET | /api/v1/reports/catalogue | Read-only view "catalogue" of reports and analytics. | rpt.reports:V | Query parameters → 200 CatalogueResponse. |
| API-RPT-004 | GET | /api/v1/reports/{id}/download | Read-only view "download" of reports and analytics. | rpt.reports:V | Query parameters → 200 DownloadResponse. |
| API-RPT-005 | GET | /api/v1/reports/filters | List saved report filters (paged, filtered, sorted, scoped). | rpt.filters:V | Query: page, page_size, sort, filter, q → 200 Page[FilterListItem]; 401/403/422. |
| API-RPT-006 | POST | /api/v1/reports/filters | Create saved report filters (draft for documents). | rpt.filters:C | FilterCreate → 201 FilterRead; 409 DUPLICATE_*, 422. |
| API-RPT-007 | GET | /api/v1/reports/filters/{id} | Get one saved report filters with lines and links. | rpt.filters:V | → 200 FilterRead; 404. |
| API-RPT-008 | PATCH | /api/v1/reports/filters/{id} | Update saved report filters (draft/editable fields only). | rpt.filters:U | FilterUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RPT-009 | DELETE | /api/v1/reports/filters/{id} | Delete draft or unused saved report filters. | rpt.filters:D | → 204; 409 INVALID_STATE/IN_USE. |

### 15.15 M14 Identity, Users & RBAC Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-IAM-001 | POST | /api/v1/auth/login | Login action on authentication. | Public | LoginRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-002 | POST | /api/v1/auth/register | Register action on authentication. | Public | RegisterRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-003 | POST | /api/v1/auth/telegram-login | Authenticate a Telegram Mini App user by validating WebApp initData HMAC-SHA256 signature. | Public (Telegram Mini App HMAC initData) | TelegramLoginRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-004 | POST | /api/v1/auth/refresh | Refresh action on authentication. | Public | RefreshRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-005 | POST | /api/v1/auth/logout | Logout action on authentication. | Authenticated user (own data) | LogoutRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-006 | POST | /api/v1/auth/mfa-verify | Mfa verify action on authentication. | Public (MFA challenge token) | MfaVerifyRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-007 | POST | /api/v1/auth/password-forgot | Password forgot action on authentication. | Public | PasswordForgotRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-008 | POST | /api/v1/auth/password-reset | Password reset action on authentication. | Public | PasswordResetRequest (row_version, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-009 | GET | /api/v1/auth/me | Read-only view "me" of authentication. | Authenticated user (own data) | Query parameters → 200 MeResponse. |
| API-IAM-010 | GET | /api/v1/users | List users (paged, filtered, sorted, scoped). | iam.users:V | Query: page, page_size, sort, filter, q → 200 Page[UserListItem]; 401/403/422. |
| API-IAM-011 | POST | /api/v1/users | Create users (draft for documents). | iam.users:C | UserCreate → 201 UserRead; 409 DUPLICATE_*, 422. |
| API-IAM-012 | GET | /api/v1/users/{id} | Get one users with lines and links. | iam.users:V | → 200 UserRead; 404. |
| API-IAM-013 | PATCH | /api/v1/users/{id} | Update users (draft/editable fields only). | iam.users:U | UserUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-014 | POST | /api/v1/users/{id}/activate | Activate action on users. | iam.users:M | ActivateRequest (row_version, parameters) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-015 | POST | /api/v1/users/{id}/deactivate | Deactivate action on users. | iam.users:M | DeactivateRequest (row_version, reason) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-016 | POST | /api/v1/users/{id}/unlock | Unlock action on users. | iam.users:M | UnlockRequest (row_version, parameters) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-017 | POST | /api/v1/users/{id}/reset | Reset action on users. | iam.users:M | ResetRequest (row_version, parameters) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-018 | POST | /api/v1/users/{id}/revoke | Revoke course enrollment or certificate with mandatory reason. | iam.users:R | RevokeRequest (row_version, reason) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-019 | GET | /api/v1/users/roles | List roles (paged, filtered, sorted, scoped). | iam.roles:V | Query: page, page_size, sort, filter, q → 200 Page[RoleListItem]; 401/403/422. |
| API-IAM-020 | POST | /api/v1/users/roles | Create roles (draft for documents). | iam.roles:C | RoleCreate → 201 RoleRead; 409 DUPLICATE_*, 422. |
| API-IAM-021 | GET | /api/v1/users/roles/{id} | Get one roles with lines and links. | iam.roles:V | → 200 RoleRead; 404. |
| API-IAM-022 | PATCH | /api/v1/users/roles/{id} | Update roles (draft/editable fields only). | iam.roles:U | RoleUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-023 | DELETE | /api/v1/users/roles/{id} | Delete draft or unused roles. | iam.roles:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-IAM-024 | GET | /api/v1/users/permissions | List permission catalogue (paged, filtered, sorted, scoped). | iam.permissions:V | Query: page, page_size, sort, filter, q → 200 Page[PermissionListItem]; 401/403/422. |
| API-IAM-025 | GET | /api/v1/users/role-assignments | List role assignments (paged, filtered, sorted, scoped). | iam.user_roles:V | Query: page, page_size, sort, filter, q → 200 Page[UserRoleListItem]; 401/403/422. |
| API-IAM-026 | POST | /api/v1/users/role-assignments | Create role assignments (draft for documents). | iam.user_roles:C | UserRoleCreate → 201 UserRoleRead; 409 DUPLICATE_*, 422. |
| API-IAM-027 | PATCH | /api/v1/users/role-assignments/{id} | Update role assignments (draft/editable fields only). | iam.user_roles:U | UserRoleUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-028 | DELETE | /api/v1/users/role-assignments/{id} | Delete draft or unused role assignments. | iam.user_roles:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-IAM-029 | GET | /api/v1/users/sessions | List sessions (paged, filtered, sorted, scoped). | iam.sessions:V | Query: page, page_size, sort, filter, q → 200 Page[SessionListItem]; 401/403/422. |
| API-IAM-030 | POST | /api/v1/users/sessions/{id}/revoke | Revoke course enrollment or certificate with mandatory reason. | iam.sessions:R | RevokeRequest (row_version, reason) → 200 SessionRead; 409 INVALID_STATE, 422. |
| API-IAM-031 | POST | /api/v1/users/mfa/enrol | Enrol action on MFA enrolment. | Authenticated user (own data) | EnrolRequest (row_version, parameters) → 200 MfaRead; 409 INVALID_STATE, 422. |
| API-IAM-032 | POST | /api/v1/users/mfa/verify | Verify action on MFA enrolment. | Authenticated user (own data) | VerifyRequest (row_version, parameters) → 200 MfaRead; 409 INVALID_STATE, 422. |
| API-IAM-033 | POST | /api/v1/users/mfa/disable | Disable action on MFA enrolment. | iam.mfa:M | DisableRequest (row_version, parameters) → 200 MfaRead; 409 INVALID_STATE, 422. |
| API-IAM-034 | GET | /api/v1/users/audit-logs | List audit logs (paged, filtered, sorted, scoped). | iam.audit_logs:V | Query: page, page_size, sort, filter, q → 200 Page[AuditLogListItem]; 401/403/422. |
| API-IAM-035 | GET | /api/v1/users/audit-logs/{id} | Get one audit logs with lines and links. | iam.audit_logs:V | → 200 AuditLogRead; 404. |
| API-IAM-036 | POST | /api/v1/users/audit-logs/export | Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows). | iam.audit_logs:E | ExportRequest (row_version, parameters) → 200 AuditLogRead; 409 INVALID_STATE, 422. |
| API-IAM-037 | POST | /api/v1/users/audit-logs/verify | Verify action on audit logs. | iam.audit_logs:V | VerifyRequest (row_version, parameters) → 200 AuditLogRead; 409 INVALID_STATE, 422. |

### 15.16 M15 Academy Settings & Platform Administration Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-ADM-001 | GET | /api/v1/settings | List academy settings (paged, filtered, sorted, scoped). | adm.settings:V | Query: page, page_size, sort, filter, q → 200 Page[SettingListItem]; 401/403/422. |
| API-ADM-002 | PATCH | /api/v1/settings/{id} | Update academy settings (draft/editable fields only). | adm.settings:U | SettingUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-003 | GET | /api/v1/settings/currencies | List currencies (paged, filtered, sorted, scoped). | adm.currencies:V | Query: page, page_size, sort, filter, q → 200 Page[CurrencieListItem]; 401/403/422. |
| API-ADM-004 | GET | /api/v1/settings/currencies/{id} | Get one currencies with lines and links. | adm.currencies:V | → 200 CurrencieRead; 404. |
| API-ADM-005 | PATCH | /api/v1/settings/currencies/{id} | Update currencies (draft/editable fields only). | adm.currencies:U | CurrencieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-006 | GET | /api/v1/settings/exchange-rates | List exchange rates (paged, filtered, sorted, scoped). | adm.exchange_rates:V | Query: page, page_size, sort, filter, q → 200 Page[ExchangeRateListItem]; 401/403/422. |
| API-ADM-007 | POST | /api/v1/settings/exchange-rates | Create exchange rates (draft for documents). | adm.exchange_rates:C | ExchangeRateCreate → 201 ExchangeRateRead; 409 DUPLICATE_*, 422. |
| API-ADM-008 | GET | /api/v1/settings/exchange-rates/{id} | Get one exchange rates with lines and links. | adm.exchange_rates:V | → 200 ExchangeRateRead; 404. |
| API-ADM-009 | PATCH | /api/v1/settings/exchange-rates/{id} | Update exchange rates (draft/editable fields only). | adm.exchange_rates:U | ExchangeRateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-010 | DELETE | /api/v1/settings/exchange-rates/{id} | Delete draft or unused exchange rates. | adm.exchange_rates:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-ADM-011 | GET | /api/v1/settings/exchange-rates/convert | Read-only view "convert" of exchange rates. | adm.exchange_rates:V | Query parameters → 200 ConvertResponse. |
| API-ADM-012 | GET | /api/v1/settings/tax-codes | List tax codes (paged, filtered, sorted, scoped). | adm.tax_codes:V | Query: page, page_size, sort, filter, q → 200 Page[TaxCodeListItem]; 401/403/422. |
| API-ADM-013 | POST | /api/v1/settings/tax-codes | Create tax codes (draft for documents). | adm.tax_codes:C | TaxCodeCreate → 201 TaxCodeRead; 409 DUPLICATE_*, 422. |
| API-ADM-014 | GET | /api/v1/settings/tax-codes/{id} | Get one tax codes with lines and links. | adm.tax_codes:V | → 200 TaxCodeRead; 404. |
| API-ADM-015 | PATCH | /api/v1/settings/tax-codes/{id} | Update tax codes (draft/editable fields only). | adm.tax_codes:U | TaxCodeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-016 | POST | /api/v1/settings/tax-codes/{id}/deactivate | Deactivate action on tax codes. | adm.tax_codes:M | DeactivateRequest (row_version, reason) → 200 TaxCodeRead; 409 INVALID_STATE, 422. |
| API-ADM-017 | GET | /api/v1/settings/numbering | List numbering sequences (paged, filtered, sorted, scoped). | adm.numbering:V | Query: page, page_size, sort, filter, q → 200 Page[NumberingListItem]; 401/403/422. |
| API-ADM-018 | POST | /api/v1/settings/numbering | Create numbering sequences (draft for documents). | adm.numbering:C | NumberingCreate → 201 NumberingRead; 409 DUPLICATE_*, 422. |
| API-ADM-019 | PATCH | /api/v1/settings/numbering/{id} | Update numbering sequences (draft/editable fields only). | adm.numbering:U | NumberingUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-020 | GET | /api/v1/settings/numbering/{id}/preview | Read-only view "preview" of numbering sequences. | adm.numbering:V | Query parameters → 200 PreviewResponse. |
| API-ADM-021 | GET | /api/v1/settings/payment-methods | List payment methods (paged, filtered, sorted, scoped). | adm.payment_methods:V | Query: page, page_size, sort, filter, q → 200 Page[PaymentMethodListItem]; 401/403/422. |
| API-ADM-022 | POST | /api/v1/settings/payment-methods | Create payment methods (draft for documents). | adm.payment_methods:C | PaymentMethodCreate → 201 PaymentMethodRead; 409 DUPLICATE_*, 422. |
| API-ADM-023 | GET | /api/v1/settings/payment-methods/{id} | Get one payment methods with lines and links. | adm.payment_methods:V | → 200 PaymentMethodRead; 404. |
| API-ADM-024 | PATCH | /api/v1/settings/payment-methods/{id} | Update payment methods (draft/editable fields only). | adm.payment_methods:U | PaymentMethodUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-025 | POST | /api/v1/settings/payment-methods/{id}/deactivate | Deactivate action on payment methods. | adm.payment_methods:M | DeactivateRequest (row_version, reason) → 200 PaymentMethodRead; 409 INVALID_STATE, 422. |
| API-ADM-026 | GET | /api/v1/settings/integrations | List integration adapters (paged, filtered, sorted, scoped). | adm.integrations:V | Query: page, page_size, sort, filter, q → 200 Page[IntegrationListItem]; 401/403/422. |
| API-ADM-027 | POST | /api/v1/settings/integrations | Create integration adapters (draft for documents). | adm.integrations:C | IntegrationCreate → 201 IntegrationRead; 409 DUPLICATE_*, 422. |
| API-ADM-028 | GET | /api/v1/settings/integrations/{id} | Get one integration adapters with lines and links. | adm.integrations:V | → 200 IntegrationRead; 404. |
| API-ADM-029 | PATCH | /api/v1/settings/integrations/{id} | Update integration adapters (draft/editable fields only). | adm.integrations:U | IntegrationUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-ADM-030 | POST | /api/v1/settings/integrations/{id}/test | Test action on integration adapters. | adm.integrations:M | TestRequest (row_version, parameters) → 200 IntegrationRead; 409 INVALID_STATE, 422. |
| API-ADM-031 | POST | /api/v1/settings/integrations/{id}/activate | Activate action on integration adapters. | adm.integrations:M | ActivateRequest (row_version, parameters) → 200 IntegrationRead; 409 INVALID_STATE, 422. |
| API-ADM-032 | POST | /api/v1/settings/integrations/{id}/deactivate | Deactivate action on integration adapters. | adm.integrations:M | DeactivateRequest (row_version, reason) → 200 IntegrationRead; 409 INVALID_STATE, 422. |
| API-ADM-033 | GET | /api/v1/settings/jobs | List ARQ background jobs (paged, filtered, sorted, scoped). | adm.jobs:V | Query: page, page_size, sort, filter, q → 200 Page[JobListItem]; 401/403/422. |
| API-ADM-034 | GET | /api/v1/settings/jobs/{id} | Get one ARQ background jobs with lines and links. | adm.jobs:V | → 200 JobRead; 404. |
| API-ADM-035 | POST | /api/v1/settings/jobs/{id}/retry | Retry action on ARQ background jobs. | adm.jobs:M | RetryRequest (row_version, parameters) → 200 JobRead; 409 INVALID_STATE, 422. |
| API-ADM-036 | POST | /api/v1/settings/jobs/{id}/cancel | Cancel action on ARQ background jobs. | adm.jobs:X | CancelRequest (row_version, reason) → 200 JobRead; 409 INVALID_STATE, 422. |
| API-ADM-037 | GET | /api/v1/settings/imports | List import jobs (paged, filtered, sorted, scoped). | adm.imports:V | Query: page, page_size, sort, filter, q → 200 Page[ImportListItem]; 401/403/422. |
| API-ADM-038 | POST | /api/v1/settings/imports | Create import jobs (draft for documents). | adm.imports:C | ImportCreate → 201 ImportRead; 409 DUPLICATE_*, 422. Idempotency-Key. |
| API-ADM-039 | GET | /api/v1/settings/imports/{id} | Get one import jobs with lines and links. | adm.imports:V | → 200 ImportRead; 404. |
| API-ADM-040 | POST | /api/v1/settings/imports/{id}/validate | Validate action on import jobs. | adm.imports:M | ValidateRequest (row_version, parameters) → 200 ImportRead / 202 job; 409 INVALID_STATE, 422. |
| API-ADM-041 | POST | /api/v1/settings/imports/{id}/commit | Commit action on import jobs. | adm.imports:M | CommitRequest (row_version, parameters) → 200 ImportRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-ADM-042 | POST | /api/v1/settings/imports/{id}/cancel | Cancel action on import jobs. | adm.imports:X | CancelRequest (row_version, reason) → 200 ImportRead; 409 INVALID_STATE, 422. |
| API-ADM-043 | GET | /api/v1/settings/backups | List backups (paged, filtered, sorted, scoped). | adm.backups:V | Query: page, page_size, sort, filter, q → 200 Page[BackupListItem]; 401/403/422. |
| API-ADM-044 | GET | /api/v1/settings/backups/{id} | Get one backups with lines and links. | adm.backups:V | → 200 BackupRead; 404. |
| API-ADM-045 | POST | /api/v1/settings/backups/{id}/restore | Restore action on backups. | adm.backups:M | RestoreRequest (row_version, parameters) → 200 BackupRead; 409 INVALID_STATE, 422. |
| API-ADM-046 | POST | /api/v1/settings/backups/backup | Backup action on backups. | adm.backups:M | BackupRequest (row_version, parameters) → 200 BackupRead / 202 job; 409 INVALID_STATE, 422. |
| API-ADM-047 | GET | /api/v1/health/live | Read-only view "live" of health checks. | Public | Query parameters → 200 LiveResponse. |
| API-ADM-048 | GET | /api/v1/health/ready | Read-only view "ready" of health checks. | Public | Query parameters → 200 ReadyResponse. |

### 15.17 M16 Notifications, Templates & Files Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
|---|---|---|---|---|---|
| API-NTF-001 | GET | /api/v1/notifications | List notifications (paged, filtered, sorted, scoped). | Authenticated user (own data) | Query: page, page_size, sort, filter, q → 200 Page[NotificationListItem]; 401/403/422. |
| API-NTF-002 | POST | /api/v1/notifications/{id}/read | Read action on notifications. | Authenticated user (own data) | ReadRequest (row_version, parameters) → 200 NotificationRead; 409 INVALID_STATE, 422. |
| API-NTF-003 | POST | /api/v1/notifications/readall | Readall action on notifications. | Authenticated user (own data) | ReadallRequest (row_version, parameters) → 200 NotificationRead; 409 INVALID_STATE, 422. |
| API-NTF-004 | GET | /api/v1/notifications/templates | List notification templates (paged, filtered, sorted, scoped). | ntf.templates:V | Query: page, page_size, sort, filter, q → 200 Page[TemplateListItem]; 401/403/422. |
| API-NTF-005 | POST | /api/v1/notifications/templates | Create notification templates (draft for documents). | ntf.templates:C | TemplateCreate → 201 TemplateRead; 409 DUPLICATE_*, 422. |
| API-NTF-006 | GET | /api/v1/notifications/templates/{id} | Get one notification templates with lines and links. | ntf.templates:V | → 200 TemplateRead; 404. |
| API-NTF-007 | PATCH | /api/v1/notifications/templates/{id} | Update notification templates (draft/editable fields only). | ntf.templates:U | TemplateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-NTF-008 | POST | /api/v1/notifications/templates/{id}/preview | Preview action on notification templates. | ntf.templates:V | PreviewRequest (row_version, parameters) → 200 TemplateRead; 409 INVALID_STATE, 422. |
| API-NTF-009 | GET | /api/v1/notifications/deliveries | List delivery log (paged, filtered, sorted, scoped). | ntf.deliveries:V | Query: page, page_size, sort, filter, q → 200 Page[DeliverieListItem]; 401/403/422. |
| API-NTF-010 | POST | /api/v1/notifications/deliveries/{id}/retry | Retry action on delivery log. | ntf.deliveries:M | RetryRequest (row_version, parameters) → 200 DeliverieRead; 409 INVALID_STATE, 422. |
| API-NTF-011 | GET | /api/v1/attachments | List file attachments (paged, filtered, sorted, scoped). | ntf.attachments:V | Query: page, page_size, sort, filter, q → 200 Page[AttachmentListItem]; 401/403/422. |
| API-NTF-012 | POST | /api/v1/attachments | Create file attachments (draft for documents). | ntf.attachments:C | AttachmentCreate → 201 AttachmentRead; 409 DUPLICATE_*, 422. |
| API-NTF-013 | DELETE | /api/v1/attachments/{id} | Delete draft or unused file attachments. | ntf.attachments:D | → 204; 409 INVALID_STATE/IN_USE. |
| API-NTF-014 | GET | /api/v1/attachments/{id}/download | Read-only view "download" of file attachments. | ntf.attachments:V | Query parameters → 200 DownloadResponse. |

### 15.18 Representative Request and Response Examples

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

# 16. Role and Permission Matrix

Permissions are granted per module resource using the letters V View, C Create, U Update, D Delete permitted draft records, A Approve, J Reject, P Process (publish, confirm, submit, issue, pay, transcode), R Reverse/Revoke, X Cancel or refund, E Export or download PDF, M Manage (configure, reorder, assign, import, retry). The `users.role` column holds the coarse portal role (`admin`, `instructor`, `student`) while fine-grained admin staff permissions are assigned through `roles` and `role_permissions` subject to record scope (16.3), field restrictions (16.4) and segregation of duties (16.5).

### 16.1 Roles

| Code | Role | Description |
|---|---|---|
| SA | Super Administrator | Platform owner with full technical, security, integration, backup, RBAC and emergency override authority across the single-brand academy. |
| AD | Academy Administrator | Academy operations manager (users.role=admin): manages catalog, courses, instructors, enrollments, certificates, announcements, Telegram nudges and reports. |
| FN | Finance & Orders Officer | Finance specialist (users.role=admin): reviews Bakong KHQR orders, approves/rejects manual bank proofs, processes refunds, manages coupons, exchange rates and instructor payouts. |
| IN | Instructor | Assigned educator (users.role=instructor): builds modules/lessons/quizzes for assigned courses, uploads videos, answers student Q&A and views course progress/payout statements. |
| CM | Content Moderator | Quality specialist (users.role=admin): reviews bilingual EN/KH copy, course reviews, discussions, FAQs and approves course publication. |
| SP | Student Support Specialist | Learner care agent (users.role=admin): handles support tickets, views student enrollments/orders, assists manual enrollment requests and resends certificates. |
| ST | Student / Learner | End learner (users.role=student): browses public catalog, checks out via Bakong KHQR/free/bank transfer, streams enrolled HLS videos, takes quizzes, tracks streaks and downloads certificates. |

### 16.2 Role-by-Module Permission Matrix

[[LANDSCAPE_START]]
| Role | DSH | CAT | CUR | VID | QIZ | ORD | ENR | LRN | CRT | TGB | INS | COM | RPT | IAM | ADM | NTF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Super Administrator | V | VCUDM | VCUDPEM | VCUDPM | VCUDPM | VCUDAPXREM | VCUDPREM | V | VCUDPREM | VCUPM | VCUDAPXEM | VCUDPM | VCUDEM | VCUDREM | VCUDXPEM | VCUDPM |
| Academy Administrator | V | VCUDM | VCUDPEM | VCUDPM | VCUDPM | VCEM | VCUPREM | V | VCUDPREM | VCUPM | VCUDM | VCUDPM | VCUDEM | VCUREM | VUM | VCUPM |
| Finance & Orders Officer | V | V | VE | — | — | VCUDAJPXREM | VE | — | V | — | VCAJPXEM | — | VCUDEM | — | VCU | VC |
| Instructor | V | V | VCUDPM | VCP | VCUDPM | — | V | VCU | V | — | VE | VCUP | V | — | — | VC |
| Content Moderator | V | VCUM | VUPM | V | V | — | — | VUD | — | — | — | VCUDPM | — | — | — | V |
| Student Support Specialist | V | V | V | — | — | V | VCU | V | VE | V | — | VCUPM | — | — | — | VC |
| Student / Learner | — | VCUD | — | VC | VCP | VCX | V | VCUD | VE | VCD | — | VCU | — | — | — | VC |

[[LANDSCAPE_END]]
**Permission catalogue.** The backend defines 216 permission codes (one per resource and action letter used by an endpoint). Examples: `cur.courses:P`, `ord.proofs:A`, `enr.enrollments:C`, `crt.certificates:R`, `iam.roles:U`. The full list is generated from the API inventory (Appendix D) and seeded by migration.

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

# 17. Data Validation Rules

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

# 18. Error Handling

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

# 19. Security Requirements

Security controls align to **OWASP ASVS 5.0 Level 2** and **OWASP Top 10:2025**. Key attack surfaces specific to ELMS — short-lived HLS video URL sharing, Bakong KHQR webhook spoofing/replay, Telegram Mini App `initData` forgery, quiz answer leakage, and public certificate enumeration — have dedicated defenses below.

| SEC ID | Category | Attribute | Measurable Requirement Specification |
|---|---|---|---|
| SEC-01 | Authentication | Password hashing | Passwords hashed using Argon2id (memory >= 64 MiB, iterations >= 3, parallelism 1); plaintext never logged or serialized. |
| SEC-02 | Authentication | MFA for privileged roles | RFC 6238 TOTP MFA enforced for Super Admin, Academy Admin, and Finance Officer roles; secrets encrypted with AES-256-GCM. |
| SEC-03 | Authentication | JWT & rotating refresh tokens | Access JWT expires in 15 minutes (RS256/EdDSA); opaque refresh tokens rotate on use, store SHA-256 hashes only, and revoke entire token family on reuse. |
| SEC-04 | Authentication | Session cookie hygiene | Refresh cookies set HttpOnly, Secure, SameSite=Strict; absolute session expiry 7 days (admin 12 hours). |
| SEC-05 | Authentication | Telegram initData HMAC verification | POST /api/v1/auth/telegram-login validates Telegram WebApp initData HMAC-SHA256 using Bot Token secret and enforces auth_date age <= 300 s. |
| SEC-06 | Authentication | Brute-force account lockout | 5 consecutive failed logins within 15 minutes lock the account for 15 minutes (423 ACCOUNT_LOCKED); generic error messages avoid email enumeration. |
| SEC-07 | Authorization | Deny-by-default RBAC | Every protected route declares an explicit permission dependency; automated CI test verifies no endpoint is accidentally unauthenticated. |
| SEC-08 | Authorization | Object-level & instructor scoping | Instructors access only assigned courses/quizzes/Q&A; students access only their own orders, notes, attempts, and certificates (404 on IDOR probe). |
| SEC-09 | Authorization | Segregation of duties | Finance proof approvers cannot approve their own orders; quiz attempt answers hide correct_option_index from student APIs until submission. |
| SEC-10 | Payments | KHQR webhook signature & integrity | Bakong KHQR webhooks verify cryptographic signature/secret token, exact amount, and currency before unlocking; sandbox endpoint disabled when mode=production. |
| SEC-11 | Payments | Idempotent payment processing | Row-level SELECT FOR UPDATE and unique khqr_ref / transfer_ref constraints prevent replay double-unlocking or bank slip reuse. |
| SEC-12 | Payments | No raw card storage | Platform supports Bakong KHQR, free enrollment, and manual bank transfer slips only — zero credit card numbers or CVV are ever processed or stored. |
| SEC-13 | Video Security | Short-lived signed HLS URLs | Raw MinIO video paths stay private; playback URLs carry HMAC/presigned expiry (default 900 s) bound to lesson access checks and logged in video_playback_tokens. |
| SEC-14 | Video Security | Anti-sharing & download deterrence | Signed playback tokens expire rapidly and optionally bind client IP/User-Agent prefix; attachments require separate authorized signed URLs. |
| SEC-15 | Telegram Security | Webhook secret header validation | POST /api/v1/telegram/webhook requires constant-time verified X-Telegram-Bot-Api-Secret-Token; duplicate update_id values ignored idempotently. |
| SEC-16 | Transport | TLS & HSTS | TLS 1.2+ (1.3 preferred), HTTP-to-HTTPS redirect, HSTS max-age >= 1 year with includeSubDomains; internal Docker network isolates DB/Redis/MinIO. |
| SEC-17 | Web | Strict CORS & CSRF protection | CORS restricts origins strictly to configured admin/web domains (no wildcard with credentials); refresh endpoint enforces SameSite=Strict + Origin check. |
| SEC-18 | Web | XSS & template injection prevention | React auto-escaping with CSP headers; Jinja2 email/Telegram/certificate templates rendered in sandboxed autoescape environment. |
| SEC-19 | Web | Security headers | CSP, X-Content-Type-Options: nosniff, Referrer-Policy: strict-origin-when-cross-origin, Permissions-Policy, and controlled frame-ancestors (Telegram WebApp allowed on frontend-web only). |
| SEC-20 | Data | SQL injection prevention | All queries use SQLAlchemy 2.0 async parameterized bindings; dynamic sort/filter fields validated against explicit allow-lists. |
| SEC-21 | Data | Encryption at rest | Integration credentials, instructor bank details, and MFA secrets encrypted at application level with AES-256-GCM; backup archives encrypted before off-site sync. |
| SEC-22 | Data | Secrets management | All API keys, DB passwords, JWT private keys, Bakong tokens, and Telegram Bot tokens injected via environment/Docker secrets; gitleaks CI scan blocks accidental commits. |
| SEC-23 | API | Rate limiting | Redis-backed sliding-window limits: 300 req/min per user, 30 req/min on auth/login/verify, 10 req/min on exports/uploads; 429 with Retry-After. |
| SEC-24 | API | Strict input validation | Pydantic v2 schemas with `extra="forbid"`, strict string lengths, enums, and URL sanitization; client-submitted monetary totals always ignored. |
| SEC-25 | Files | Secure file upload validation | Allow-listed MIME types verified by magic bytes, strict size limits (2 GB video, 50 MB PDF, 10 MB image), sanitized UUID object keys, ClamAV malware scan hook. |
| SEC-26 | Audit | Tamper-evident hash chain | audit_logs revokes UPDATE/DELETE from application DB user and chains rows with SHA-256 hashes verified by nightly ARQ integrity job. |
| SEC-27 | Audit | Security alerting | Automated alerts on repeated failed logins, MFA disables, KHQR amount mismatches, certificate revocations, and audit chain failures. |
| SEC-28 | Supply chain | Dependency & container scanning | CI runs pip-audit, npm audit, Trivy container scans, and emits CycloneDX SBOM per release; critical CVEs patched within 7 days. |
| SEC-29 | Verification | OWASP ASVS 5.0 L2 & Top 10:2025 | Security controls aligned to OWASP ASVS 5.0 Level 2 and OWASP Top 10:2025; independent penetration test prior to production launch. |
| SEC-30 | Operations | Least-privilege containers | All backend, worker, and Next.js containers run as non-root UID; PostgreSQL application role lacks SUPERUSER and DDL privileges. |
| SEC-31 | Operations | Logging hygiene | Structured logs mask passwords, JWTs, signed HLS query tokens, Telegram initData, and bank transfer references. |
| SEC-32 | Privacy | Public verification privacy | Public verification endpoint returns minimal frozen certificate metadata, hashes viewer IPs with rotating salt, and applies anti-enumeration rate limits. |

# 20. Reporting Requirements

ELMS provides **24 operational, financial, learning, quiz, streak, video, certificate, payout, and technical reports** accessible in `frontend-admin/`. Standard reports render in `<= 4 s`; exports exceeding **5,000 rows** run asynchronously via the ARQ worker returning a signed download URL.

### 20.1 Report Catalogue

| Report ID | Report Title | Domain | Mandatory Parameters | Output Columns and Aggregations |
|---|---|---|---|---|
| RPT-01 | Daily Revenue & Orders | Financial | Date range, payment method | Date, orders count, gross USD, discounts USD, tax USD, net USD, KHR total, rounding diff KHR |
| RPT-02 | Monthly Revenue Summary | Financial | Year | Month, paid orders, free enrollments, gross USD, refunds USD, net revenue USD, change % |
| RPT-03 | Revenue by Course | Financial | Date range, category | Course code/slug, title EN/KH, category, paid orders, coupon orders, refunds, net USD, share % |
| RPT-04 | Bakong KHQR Settlement Reconciliation | Financial | Date range, status | Order no., khqr_ref, bakong_hash, currency, expected, confirmed, mismatch flag, paid_at |
| RPT-05 | Active Enrollments & Funnel | Operational | Date range, course, source | Course, enrolled count, started %, >=50% %, completed %, revoked count |
| RPT-06 | Course Completion Rates | Learning | Date range, category, level | Course, level, active, completed, completion rate %, avg progress %, avg days to complete |
| RPT-07 | Manual Bank Transfer Audit | Financial | Date range, status, bank | Submitted at, order no., student, bank, transfer_ref, amount, status, reviewer, reject reason |
| RPT-08 | Coupon ROI & Redemptions | Financial | Date range, coupon code | Code, type, uses, gross USD, total discount USD, net revenue USD, avg order USD |
| RPT-09 | Refunds Register | Financial | Date range, status | Refund no., order no., student, course, amount USD/KHR, revoked flag, reason, approved_by |
| RPT-10 | Student Directory & Activity | Operational | Province, locale, streak min | Student, email, phone, locale, enrolled, completed, certs, streak_days, last_study_date, Telegram linked |
| RPT-11 | Daily Study-Streak Retention | Learning | Date range | Study date, active learners, new streaks (day 1), 7+ day streaks, 30+ day streaks, avg lessons/day |
| RPT-12 | Quiz Performance Summary | Learning | Course, quiz, date range | Course, quiz lesson, attempts, unique students, pass count, pass rate %, avg score %, avg attempts to pass |
| RPT-13 | Quiz Question Item Analysis | Learning | Quiz ID | Question #, prompt EN, total answers, correct %, distractor distribution |
| RPT-14 | Video Watch Engagement & Drop-Off | Learning | Course, lesson | Lesson, duration, views, avg watched_secs, completion rate %, dominant rendition (360p/720p/1080p) |
| RPT-15 | Issued Certificates Register | Operational | Date range, course, status | Certificate code, student snapshot, course EN/KH, status, issued_at, verifications count |
| RPT-16 | Public Certificate Verification Traffic | Operational | Date range, locale | Date, certificate code, locale (en/km), unique hashed IP count, status returned |
| RPT-17 | Telegram Bot & Reminder Effectiveness | Engagement | Date range | Scheduled date, nudges sent, failed/blocked, learners who studied within 24 h, conversion % |
| RPT-18 | Course Reviews & Ratings Breakdown | Operational | Course, status | Course, total reviews, avg rating, 5★/4★/3★/2★/1★ counts, hidden count |
| RPT-19 | Instructor Payout Summary (M11) | Financial | Period, instructor, status | Batch no., instructor, period, gross sales USD, share %, payout USD, payout KHR, status, paid_at |
| RPT-20 | Tax Summary (NT vs VAT10) | Financial | Date range | Tax code, rate %, taxable base USD, tax USD, order count, KHR equivalent |
| RPT-21 | Support Ticket SLA Report (M12) | Engagement | Date range, category, status | Ticket no., category, priority, created, resolved, resolution hours, specialist |
| RPT-22 | Media Storage & HLS Transcode Health | Technical | Provider, status | Asset type, provider, count, total GB, transcode ready, failed, avg transcode seconds |
| RPT-23 | ARQ Background Jobs Health | Technical | Date range, job_type | Job type, queued, running, succeeded, failed, failure %, avg duration seconds |
| RPT-24 | Security & Audit Events Digest | Technical | Date range, event_type | Date, event type, actor, count, lockout events, revoked certs, manual enrolls |

### 20.2 Report Logic, Sources, Permissions and Currency Treatment

| Report ID | Formulas and logic | Source tables | Permission | Grouping and totals | Currency treatment |
|---|---|---|---|---|---|
| RPT-01 | Paid orders dated in Asia/Phnom_Penh; Net = gross − discount. | orders, order_items | ord.orders:V (SA, AD, FN) | Day; totals | USD & KHR |
| RPT-02 | Change % = (month − prev) ÷ prev × 100. | orders, refunds | ord.orders:V (SA, AD, FN) | Month; year total | USD & KHR equiv. |
| RPT-03 | Share % = course net ÷ total net × 100. | orders, courses, categories, refunds | ord.orders:V, cur.courses:V | Category → course | USD & KHR |
| RPT-04 | Flags any webhook_status = mismatch or expired QR with funds. | khqr_transactions, orders | ord.khqr:V (SA, FN) | Status; daily totals | Order currency & USD |
| RPT-05 | Started % = enrollments with progress_pct > 0 ÷ total. | enrollments, courses | enr.enrollments:V (SA, AD, IN) | Course; source | n/a |
| RPT-06 | Completion = completed ÷ (active + completed) × 100. | enrollments, courses, categories | enr.enrollments:V | Category → course | n/a |
| RPT-07 | Lists all slip submissions with approval SLA hours. | bank_transfer_proofs, orders, users | ord.proofs:V (SA, FN) | Bank → status | Transfer currency |
| RPT-08 | Discount ROI = net revenue ÷ total discount. | coupons, coupon_redemptions, orders | ord.coupons:V (SA, AD, FN) | Coupon code | USD |
| RPT-09 | Sum of processed refunds only in net deduction. | refunds, orders, users, courses | ord.refunds:V (SA, FN) | Status; totals | USD & KHR |
| RPT-10 | Aggregated live across enrollments and certificates. | users, student_profiles, enrollments, certificates | enr.students:V (SA, AD, SP) | Province; totals | n/a |
| RPT-11 | Count distinct user_id per study_date in Asia/Phnom_Penh. | study_streak_logs, users | lrn.progress:V (SA, AD) | Date | n/a |
| RPT-12 | Pass rate = passed attempts ÷ total attempts × 100. | quizzes, quiz_attempts, lessons, courses | qiz.quizzes:V (SA, AD, IN) | Course → quiz | n/a |
| RPT-13 | Identifies ambiguous questions with correct % < 40%. | quiz_questions, quiz_attempt_answers | qiz.quizzes:V (SA, AD, IN) | Question sort_order | n/a |
| RPT-14 | Drop-off computed from video_watch_events playhead buckets. | lessons, lesson_progress, video_watch_events | vid.assets:V (SA, AD, IN) | Course → lesson | n/a |
| RPT-15 | Counts linked public QR scans. | certificates, certificate_verifications, courses | crt.certificates:V (SA, AD, SP) | Course → status | n/a |
| RPT-16 | Privacy-preserving hashed IP analytics. | certificate_verifications, certificates | crt.certificates:V (SA, AD) | Date; locale | n/a |
| RPT-17 | Conversion = nudged users with study_streak_logs next day ÷ sent. | study_reminder_schedules, notification_deliveries, study_streak_logs | tgb.reminders:V (SA, AD) | Date | n/a |
| RPT-18 | Matches courses.avg_rating projection. | course_reviews, courses | cat.reviews:V (SA, AD, CM) | Course | n/a |
| RPT-19 | Reconciles sum of instructor_payout_items. | instructor_payouts, instructor_payout_items, users | ins.payouts:V (SA, FN, IN own) | Instructor → period | USD & KHR |
| RPT-20 | Supports periodic tax filing review by adviser. | order_items, tax_codes, orders | ord.orders:V (SA, FN) | Tax code | USD & KHR |
| RPT-21 | Avg resolution = mean(resolved_at − created_at). | support_tickets, users | com.tickets:V (SA, AD, SP) | Category → priority | n/a |
| RPT-22 | Sums media_assets.size_bytes and job durations. | media_assets, video_transcode_jobs | vid.assets:V (SA, AD) | Provider → type | n/a |
| RPT-23 | Tracks certificate, reminder and export reliability. | arq_jobs | adm.jobs:V (SA) | Job type | n/a |
| RPT-24 | Reads immutable audit_logs and login_attempts. | audit_logs, login_attempts | iam.audit_logs:V (SA) | Date → event type | n/a |

# 21. Integration Requirements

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

# 22. Acceptance Criteria

Every functional requirement (`FR-NNN`) maps 1:1 to a measurable functional acceptance criterion (`AC-NNN`) below, and every NFR/SEC requirement maps to a verification criterion in Section 22.2. Verification executes through automated `pytest` smoke/integration suites, Playwright E2E flows, and manual UAT sign-off.

### 22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-001 | Executive KPI cards | FR-001 | All KPI totals equal the matching report totals (RPT-01, RPT-05, RPT-09) for the selected date range; confirming a USD 49.00 KHQR order increments active enrollments by 1 and USD revenue by 49.00 on refresh. |
| AC-002 | Dashboard date range filter | FR-002 | Selecting "This month" on 31 December 2026 includes orders paid from 1 Dec 2026 00:00 ICT through 31 Dec 2026 23:59 ICT and excludes 30 Nov 2026 23:30 ICT. |
| AC-003 | Revenue and enrollment trend charts | FR-003; BR-ORD-02 | Chart point totals match RPT-01 Daily/Monthly Revenue report for identical filter parameters. |
| AC-004 | Top performing courses widget | FR-004 | A course with USD 1,470.00 net sales ranks above one with USD 980.00 under revenue sort. |
| AC-005 | Recent orders and certificates feed | FR-005 | A KHQR order confirmed now appears at the top of Recent Orders within one refresh. |
| AC-006 | Operational alerts panel | FR-006 | A failed transcode job surfaces in alerts within 60 seconds with a deep link to its retry screen. |
| AC-007 | Instructor dashboard view (optional feature) | FR-007; BR-SEC-01 | An instructor assigned only to CRS-001 sees zero revenue or enrollments from CRS-003. |
| AC-008 | Manage bilingual categories | FR-008; BR-CAT-02 | Creating a category without name_kh returns 422 BILINGUAL_TEXT_REQUIRED; reordering updates sort_order atomically. |
| AC-009 | Public category listing | FR-009 | Inactive categories are excluded from GET /api/v1/categories. |
| AC-010 | Public bilingual course catalog | FR-010; BR-CAT-01, BR-CAT-03 | Searching Khmer keyword "គេហទំព័រ" returns matching courses; draft and archived courses never appear. |
| AC-011 | Dual-currency catalog pricing | FR-011; BR-ORD-02 | At rate 4,100, CRS-001 priced USD 49.00 returns KHR 200,900; changing rate to 4,050 returns KHR 198,500. |
| AC-012 | Public course detail by slug | FR-012; BR-CAT-03, BR-VID-01 | Requesting a draft course slug publicly returns 404; private video_url_or_key fields are omitted. |
| AC-013 | Course tags management | FR-013 | Duplicate tag slugs return 409 DUPLICATE_SLUG. |
| AC-014 | Verified student course reviews | FR-014; BR-CAT-04 | An unenrolled user submitting a review receives 403 NOT_ENROLLED; submitting a second review updates or returns 409. |
| AC-015 | Review moderation | FR-015; BR-CAT-04, BR-AUD-01 | Hiding a 1-star review updates avg_rating immediately. |
| AC-016 | Course prerequisites display (optional feature) | FR-016 | Completed prerequisites display a green badge. |
| AC-017 | Create and update bilingual course | FR-017; BR-CAT-01, BR-CAT-02, BR-CAT-03 | Setting is_free=TRUE with price_usd=10.00 returns 422; duplicate slug returns 409 DUPLICATE_SLUG. |
| AC-018 | Course publication completeness validation | FR-018; BR-CUR-01, BR-CAT-02 | Publishing a course lacking Khmer titles or having zero lessons returns 422 BILINGUAL_TEXT_REQUIRED or 422 COURSE_INCOMPLETE. |
| AC-019 | Unpublish, archive and duplicate course | FR-019; BR-CAT-03 | An archived course returns 404 on public catalog but remains playable for enrolled students. |
| AC-020 | Admin course preview | FR-020; BR-SEC-01 | An unassigned instructor requesting preview returns 404. |
| AC-021 | Manage course modules | FR-021; BR-CUR-02 | Reordering 3 modules executes in one transaction with contiguous sort_order 0, 1, 2; stale row_version returns 409. |
| AC-022 | Manage bilingual lessons | FR-022; BR-CUR-03 | Creating a quiz lesson with is_free_preview=TRUE returns 422 INVALID_PREVIEW_TYPE. |
| AC-023 | Atomic lesson reordering | FR-023; BR-CUR-02 | Moving a lesson updates sort_order on both source and destination modules inside one transaction. |
| AC-024 | Lesson downloadable resources | FR-024 | Uploaded resource keys are stored privately in MinIO and served only via signed download URLs. |
| AC-025 | Course version history and export | FR-025; BR-CUR-01 | Publishing CRS-001 twice produces version_no 1 and 2 with frozen JSON snapshots. |
| AC-026 | Upload media assets to MinIO | FR-026; BR-VID-02 | Uploading an executable disguised as .mp4 returns 422 INVALID_FILE_TYPE; valid upload creates a media_assets row. |
| AC-027 | Pluggable HLS adaptive streaming adapter | FR-027; BR-VID-02 | Switching provider in integration_configs from local_minio to cloudflare_stream routes new transcode and playback requests with zero code change. |
| AC-028 | Async FFmpeg HLS transcode job | FR-028; BR-VID-02 | Job status progresses queued -> processing -> ready; FFmpeg failure records error_message and enables retry. |
| AC-029 | Short-lived signed playback URLs | FR-029; BR-VID-01 | An unenrolled student calling GET /api/v1/videos/{lesson_id}/playback-url receives 403 NOT_ENROLLED; an expired URL returns 403 from storage/proxy. |
| AC-030 | Signed attachment download URLs | FR-030; BR-VID-01 | Unenrolled requests for private PDF worksheets return 403 NOT_ENROLLED. |
| AC-031 | Video watch telemetry ingestion | FR-031 | Heartbeat event stores row in video_watch_events with validated position_secs <= duration_secs + 5. |
| AC-032 | Thumbnail and poster extraction (optional feature) | FR-032 | Completed transcode attaches a thumbnail key usable as course/lesson preview poster. |
| AC-033 | Create and configure quizzes | FR-033; BR-QIZ-03 | Setting passing_score_pct to 105 or 0 returns 422; attaching a second quiz to the same lesson returns 409. |
| AC-034 | Bilingual MCQ question editor | FR-034; BR-CAT-02 | Creating a question with correct_option_index out of bounds or missing Khmer text returns 422. |
| AC-035 | Bulk import quiz questions | FR-035 | Rows with invalid correct_option_index are reported with row numbers without corrupting valid rows. |
| AC-036 | Start timed quiz attempt | FR-036; BR-QIZ-01, BR-QIZ-02 | An enrolled student exceeding max_attempts=3 receives 409 MAX_ATTEMPTS_EXCEEDED; correct_option_index is absent in JSON response. |
| AC-037 | Server-side quiz auto-grading | FR-037; BR-QIZ-01, BR-QIZ-02 | Submitting 8 of 10 correct returns score_pct 80.00 and passed=TRUE for passing_score_pct=80.00; late submissions return 409 QUIZ_TIME_EXPIRED. |
| AC-038 | Quiz pass triggers progress and certificate check | FR-038; BR-QIZ-03, BR-LRN-01, BR-LRN-03 | Passing the final required quiz when all other lessons are complete transitions enrollment to completed and queues ARQ certificate generation. |
| AC-039 | Quiz attempts history and review | FR-039; BR-SEC-01 | A student requesting another student's attempt ID receives 404. |
| AC-040 | Dual-currency checkout and order creation | FR-040; BR-ORD-01, BR-ORD-02, BR-ORD-03 | For CRS-001 (USD 49.00) with KHMER15 (15%) at rate 4,100, stored values are discount 7.35, amount_usd 41.65, amount_khr 170,800, rounding_diff_khr 35. |
| AC-041 | Free course instant enrollment checkout | FR-041; BR-ORD-05 | Checking out CRS-002 (free) creates paid order and enrollment in one transaction without generating a KHQR payload. |
| AC-042 | Bakong KHQR payload generation | FR-042; BR-ORD-04 | Calling GET /api/v1/payments/khqr/{order_id}/khqr-payload persists khqr_transactions row and returns qr_payload + khqr_md5. |
| AC-043 | Bakong KHQR webhook atomic unlock | FR-043; BR-ORD-04, BR-AUD-01 | Replaying an identical confirmed webhook returns 200 idempotently with zero duplicate enrollments; mismatched amount logs webhook_status='mismatch' and does NOT unlock. |
| AC-044 | KHQR sandbox confirm endpoint | FR-044; BR-ORD-04 | In sandbox mode it executes the exact atomic unlock flow; in production mode it returns 403/404. |
| AC-045 | Coupon management and validation | FR-045; BR-ORD-01 | Expired or exhausted coupons return 422 COUPON_INVALID; valid KHMER15 returns 15% discount preview. |
| AC-046 | Manual bank transfer proof submission | FR-046; BR-ORD-06 | Duplicate transfer_ref returns 409 DUPLICATE_REFERENCE; valid submission creates pending bank_transfer_proofs row. |
| AC-047 | Finance approval/rejection of bank proofs | FR-047; BR-ORD-06, BR-AUD-01 | Rejecting without a reason returns 422; approving unlocks enrollment and writes audit_logs. |
| AC-048 | Order cancellation, refunds and receipt PDF | FR-048; BR-ORD-07 | Refunding USD 60.00 against a USD 49.00 order returns 422; processing USD 49.00 refund transitions order to refunded and revokes enrollment. |
| AC-049 | List and view enrollments | FR-049 | Filtering status='completed' returns only enrollments with completed_at IS NOT NULL. |
| AC-050 | Manual admin enrollment grant | FR-050; BR-ENR-01, BR-AUD-01 | Enrolling an already active student returns 409 ALREADY_ENROLLED; new grant sends Telegram welcome alert. |
| AC-051 | Revoke or manually complete enrollment | FR-051; BR-VID-01, BR-AUD-01 | Revoked student immediately loses video playback URL access (403 NOT_ENROLLED). |
| AC-052 | Student directory and profile management | FR-052; BR-TGB-03 | Updating reminders_opt_in=FALSE stops future daily Telegram streak nudges. |
| AC-053 | Cohort group management (optional feature) | FR-053 | Assigning a student creates a cohort_members row and filters progress reports by cohort. |
| AC-054 | My Learning portal endpoint | FR-054 | Unauthenticated access returns 401; student sees only their own enrollments. |
| AC-055 | Update lesson progress and resume position | FR-055; BR-VID-03 | For a 600 s video at 90%, posting watched_secs=540 sets is_completed=TRUE; watched_secs=300 keeps is_completed=FALSE. |
| AC-056 | Recalculate course progress_pct | FR-056; BR-LRN-01 | Completing 9 of 12 required lessons updates progress_pct to 75.00; completing all 12 sets 100.00. |
| AC-057 | Daily study streak tracking | FR-057; BR-LRN-02 | Studying at 23:50 ICT on Day 1 and 00:10 ICT on Day 2 increments streak_days by 1. |
| AC-058 | Auto-queue ARQ certificate on completion | FR-058; BR-LRN-03 | Repeated completion requests never duplicate the certificates row thanks to UQ(user_id,course_id). |
| AC-059 | Timestamped student lesson notes | FR-059 | Student A cannot read or delete Student B's notes (404). |
| AC-060 | Lesson bookmarks | FR-060 | Duplicate bookmark requests are idempotent or return 409. |
| AC-061 | Lesson Q&A discussions | FR-061 | Instructor reply sets badge flag and notifies the original student. |
| AC-062 | Async ARQ bilingual PDF certificate generation | FR-062; BR-CRT-01, BR-LRN-03 | Certificate status moves queued -> issued within 15 s under reference load; PDF embeds Noto Sans Khmer and scannable QR code. |
| AC-063 | Certificate PDF download and export | FR-063 | Student A requesting Student B's certificate PDF receives 404; valid download returns application/pdf. |
| AC-064 | Public QR certificate verification endpoint | FR-064; BR-CRT-02 | Scanning QR for ELMS-2026-000142 returns 200 with status='issued'; unknown code returns 404 CERTIFICATE_NOT_FOUND. |
| AC-065 | Certificate revocation with reason | FR-065; BR-CRT-02, BR-AUD-01 | Revoking without a reason returns 422; public verify endpoint displays revoked badge and reason. |
| AC-066 | Certificate template management | FR-066; BR-CRT-01 | Setting a new template default clears is_default on the previous default template atomically. |
| AC-067 | Telegram Bot webhook ingestion and idempotency | FR-067; BR-TGB-02 | Missing or wrong secret header returns 401; replaying an existing update_id returns 200 without sending a duplicate reply. |
| AC-068 | Telegram /mycourses and /streak commands | FR-068; BR-TGB-02 | A student with CRS-001 at 75.00% receives formatted bilingual message listing CRS-001 (75%) and a Learn Now button. |
| AC-069 | Link and unlink Telegram account | FR-069 | Linking sets users.telegram_user_id and creates telegram_links; unlinking sets is_active=FALSE. |
| AC-070 | Daily study-streak reminder ARQ cron | FR-070; BR-TGB-03 | Student who studied today or already received a nudge today is skipped; study_reminder_schedules enforces uniqueness. |
| AC-071 | Transactional Telegram alerts | FR-071; BR-ORD-04, BR-CRT-01 | Confirming a KHQR order queues welcome_enrollment delivery in notification_deliveries in the student's preferred_locale. |
| AC-072 | Instructor profile management (optional feature) | FR-072; BR-CAT-01 | Bank details are encrypted at rest and never exposed in public catalog responses. |
| AC-073 | Multi-instructor course assignments (optional feature) | FR-073; BR-INS-01 | Assigning splits totaling 110% returns 422 INVALID_SPLIT_TOTAL. |
| AC-074 | Calculate instructor payout batch (optional feature) | FR-074; BR-INS-01 | For net USD 524.30 at 30.00%, payout_amount_usd equals 157.29 with itemized order lines. |
| AC-075 | Approve, pay and export instructor payouts (optional feature) | FR-075; BR-AUD-01 | Paying a draft payout without approval returns 409 INVALID_STATE. |
| AC-076 | Course and academy announcements (optional feature) | FR-076 | Publishing an announcement with send_telegram=TRUE queues deliveries to enrolled students. |
| AC-077 | Course FAQs management (optional feature) | FR-077 | FAQs appear ordered by sort_order ASC on /[locale]/courses/[slug]. |
| AC-078 | Student support tickets (optional feature) | FR-078 | Internal notes (is_internal_note=TRUE) are hidden from student responses; lifecycle follows open -> in_progress -> resolved -> closed. |
| AC-079 | Report catalogue and execution | FR-079 | Running RPT-01 for December 2026 returns exact totals matching Dashboard KPIs and order ledger sums. |
| AC-080 | Async report exports (XLSX/CSV/PDF) | FR-080 | Requesting XLSX export of 10,000 enrollments returns 202 with job status and download link on completion. |
| AC-081 | Saved report filter presets | FR-081 | Saved preset is private to the owning user. |
| AC-082 | Email/password registration and login | FR-082 | Valid login returns 200 + access JWT + HttpOnly refresh cookie; duplicate email returns 409 DUPLICATE_EMAIL; password never returned. |
| AC-083 | Account lockout and refresh reuse protection | FR-083 | Sixth attempt after 5 failures returns 423; presenting a rotated token returns 401 TOKEN_REUSED and clears sessions. |
| AC-084 | Telegram Mini App HMAC authentication | FR-084; BR-TGB-01 | Tampered hash or auth_date older than 300 s returns 401 INVALID_TELEGRAM_SIGNATURE; valid initData returns JWT. |
| AC-085 | Multi-factor authentication (TOTP) | FR-085 | Admin without MFA cannot access protected management endpoints until MFA enrolment completes. |
| AC-086 | Password reset flow and profile endpoint | FR-086 | Expired reset token returns 400; /auth/me reflects updated preferred_locale and streak_days. |
| AC-087 | User administration and sessions | FR-087; BR-SEC-01 | Deactivating a user immediately revokes their active sessions and returns 401 on next request. |
| AC-088 | Configurable RBAC roles and permissions | FR-088; BR-SEC-01 | Removing ord.proofs:A from a role immediately causes 403 PERMISSION_DENIED on bank proof approval. |
| AC-089 | Hash-chained audit log viewer and integrity check | FR-089; BR-AUD-01 | Modifying a row directly in PostgreSQL causes GET/POST audit verify to report chain failure at the tampered row. |
| AC-090 | Academy profile and operational settings | FR-090; BR-VID-03 | Updating video_complete_threshold_pct to 85% applies immediately to subsequent watch progress evaluations. |
| AC-091 | Currencies and effective-dated exchange rates | FR-091; BR-ORD-02 | Converting USD 49.00 at rate 4,100 returns KHR 200,900; negative rates return 422. |
| AC-092 | Tax codes and numbering sequences | FR-092; BR-ORD-03 | Two concurrent certificate issuances never receive the same certificate_code. |
| AC-093 | Payment methods and integration adapters | FR-093; BR-VID-02 | Integration secrets are encrypted with AES-256-GCM and masked in API responses; test action validates reachability. |
| AC-094 | ARQ background jobs monitor | FR-094 | Retrying a failed certificate job transitions status to queued and produces the PDF. |
| AC-095 | Bulk import jobs workflow | FR-095 | Validating an import with 1 bad row reports the error row number before commit. |
| AC-096 | Backups and service health checks | FR-096 | GET /api/v1/health/ready returns 503 if PostgreSQL or Redis is unreachable, and 200 when healthy. |
| AC-097 | In-app notification inbox | FR-097 | Marking all read stamps read_at on all unread notifications of the authenticated user only. |
| AC-098 | Bilingual notification templates | FR-098 | Unsafe Jinja2 syntax is rejected by sandbox; preview substitutes sample variables cleanly. |
| AC-099 | Outbound delivery log and retry | FR-099 | Retrying a failed Telegram alert re-queues dispatch and records a new attempt row. |
| AC-100 | Secure private file attachments | FR-100 | Downloading a bank transfer slip without ord.proofs:V or owner identity returns 403/404. |

### 22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
|---|---|---|---|
| AC-NFR-01 | Performance: API response time | NFR-01 | Proposed: p95 <= 250 ms and p99 <= 600 ms for catalog reads, course details, and progress updates; p95 <= 800 ms for KHQR checkout, webhook unlock, and quiz grading under reference load. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-02 | Performance: Page load time (Web & Mini App) | NFR-02 | Proposed: mobile LCP <= 2.2 s and FCP <= 1.2 s on simulated 4G Cambodia networks (10 Mbps, 80 ms RTT) for /[locale] catalog and /[locale]/my-learning. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-03 | Performance: HLS video playback startup | NFR-03 | Proposed: time-to-first-frame (TTFF) <= 2.0 s for 360p/720p adaptive HLS streams over CDN/MinIO and automatic bitrate switching without manual reload. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-04 | Performance: Signed playback URL issuance | NFR-04 | Proposed: GET /api/v1/videos/{lesson_id}/playback-url responds in <= 120 ms p95 including enrollment verification and token audit logging. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-05 | Performance: ARQ certificate generation SLA | NFR-05 | Proposed: bilingual PDF certificate with embedded Noto Sans Khmer and QR code renders, uploads to MinIO, and transitions queued -> issued within 15 s p95. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-06 | Performance: Telegram webhook latency | NFR-06 | Proposed: POST /api/v1/telegram/webhook acknowledges Telegram within 500 ms p95 (heavy work offloaded asynchronously). Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-07 | Performance: Concurrent users | NFR-07 | Proposed reference load: 2,000 concurrent students browsing/streaming, 200 concurrent quiz submissions, and 50 concurrent admins/instructors on one scalable cluster. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-08 | Performance: Transaction throughput | NFR-08 | Proposed: sustain 100 lesson progress heartbeats/sec and 30 KHQR order/webhook confirmations/sec without deadlocks or double enrollments. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-09 | Performance: Large dataset handling | NFR-09 | Reference test dataset: 100,000 students, 500 courses, 15,000 lessons, 500,000 enrollments, 10,000,000 lesson_progress/watch events, 200,000 orders and 100,000 certificates. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-10 | Performance: Report generation | NFR-10 | Proposed: dashboard KPIs <= 1.5 s; standard reports <= 4 s; exports > 5,000 rows execute asynchronously via ARQ and finish within 2 minutes for 100,000 rows. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-11 | Performance: Daily reminder batch processing | NFR-11 | Proposed: ARQ daily streak nudge cron dispatches 10,000 Telegram reminders within 10 minutes respecting Telegram Bot API rate limits (<= 30 msg/sec). Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-12 | Availability: Service availability | NFR-12 | Proposed SLA: 99.5% monthly availability for web, API, KHQR webhook, and public verify endpoints excluding announced Sunday 00:00–03:00 ICT maintenance. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-13 | Availability: Zero-downtime migrations | NFR-13 | Database schema changes follow expand/contract patterns with Alembic; planned maintenance announced >= 72 hours ahead. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-14 | Reliability: Atomic payment unlock durability | NFR-14 | Synchronous PostgreSQL commit guarantees no confirmed KHQR order is lost or unlocked twice; duplicate webhook retries return 200 idempotently. Verified by: Fault-injection and restore tests. |
| AC-NFR-15 | Reliability: Recovery point objective (RPO) | NFR-15 | Proposed RPO <= 15 minutes with continuous WAL archiving and daily encrypted MinIO bucket sync. Verified by: Fault-injection and restore tests. |
| AC-NFR-16 | Reliability: Recovery time objective (RTO) | NFR-16 | Proposed RTO <= 4 hours for full service restoration validated via quarterly runbook drills. Verified by: Fault-injection and restore tests. |
| AC-NFR-17 | Reliability: Idempotency guarantees | NFR-17 | Checkout, KHQR webhook, proof approval, enrollment grant, certificate generate, and Telegram webhook endpoints support idempotency keys or natural unique guards. Verified by: Fault-injection and restore tests. |
| AC-NFR-18 | Reliability: ARQ job retry resilience | NFR-18 | Failed ARQ jobs (certificate PDF, transcode, Telegram nudge, report export) retry up to 3 times with exponential backoff and surface in Admin › Ops & Jobs. Verified by: Fault-injection and restore tests. |
| AC-NFR-19 | Scalability: Horizontal scaling | NFR-19 | Stateless FastAPI API replicas, Next.js frontends, and ARQ worker pools scale independently using shared PostgreSQL, Redis, and MinIO/S3. Verified by: Scale-out test adding API replicas. |
| AC-NFR-20 | Scalability: Video delivery offloading | NFR-20 | Production deployments can switch video_hls adapter from local_minio to Cloudflare Stream or Bunny.net CDN without database schema modifications. Verified by: Scale-out test adding API replicas. |
| AC-NFR-21 | Maintainability: Monorepo modularity | NFR-21 | Clean 4-folder monorepo (`docs/`, `backend/`, `frontend-admin/`, `frontend-web/`); backend separates routers, schemas, models, services, adapters, and ARQ worker tasks. Verified by: CI quality gates and code review checklist. |
| AC-NFR-22 | Maintainability: Code quality gates | NFR-22 | Backend: Python 3.12+, ruff, mypy, pytest >= 80% coverage across payment/video/progress/quiz/certificate services. Frontends: TypeScript strict, ESLint, Vitest. Verified by: CI quality gates and code review checklist. |
| AC-NFR-23 | Maintainability: Database migrations | NFR-23 | All schema mutations managed by versioned Alembic scripts; seed script provides reproducible demo data (1 admin, 1 instructor, 1 student, 2 bilingual courses). Verified by: CI quality gates and code review checklist. |
| AC-NFR-24 | Maintainability: API versioning and OpenAPI | NFR-24 | All endpoints prefixed `/api/v1`; auto-generated OpenAPI 3.1 schema drives typed TypeScript clients in both Next.js apps. Verified by: CI quality gates and code review checklist. |
| AC-NFR-25 | Maintainability: Configuration over code | NFR-25 | Exchange rates, tax codes, KHQR mode, HLS provider, video completion %, signed URL TTL, and reminder hour are stored in DB/env configuration — never hard-coded. Verified by: CI quality gates and code review checklist. |
| AC-NFR-26 | Usability: Mobile-first learning UX | NFR-26 | Students on 360 px smartphones can discover a course, pay via Bakong KHQR, play HLS lessons, complete a quiz, and view certificates with one-thumb navigation. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-27 | Usability: Telegram Mini App ergonomics | NFR-27 | frontend-web adapts cleanly inside Telegram WebView respecting theme parameters, safe-area insets, and BackButton/MainButton events. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-28 | Usability: Admin authoring efficiency | NFR-28 | An instructor can create a course with 1 module, 3 lessons, and a 5-question bilingual quiz in <= 10 minutes. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-29 | Accessibility: WCAG 2.2 Level AA | NFR-29 | Web and admin UIs satisfy WCAG 2.2 AA contrast, focus indicators, keyboard navigation, ARIA labels, and video player captions/controls. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-30 | Compatibility: Browser and WebView support | NFR-30 | Latest two versions of Chrome, Safari, Edge, Firefox, Android Chrome WebView, and iOS/Android Telegram embedded Mini App WebView. Verified by: Cross-browser and device test matrix. |
| AC-NFR-31 | Compatibility: Responsive breakpoints | NFR-31 | frontend-admin optimized for >= 1024 px desktop/tablet; frontend-web responsive across 360 px mobile, 768 px tablet, and >= 1280 px desktop. Verified by: Cross-browser and device test matrix. |
| AC-NFR-32 | Localization: Khmer Unicode rendering | NFR-32 | All web pages, Telegram messages, XLSX exports, and generated PDF certificates render Khmer script accurately using embedded Noto Sans Khmer without clipped subscripts. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-33 | Localization: Bilingual routing (next-intl) | NFR-33 | Full `[locale]` routing (`/en`, `/km`) in both Next.js apps with missing-translation CI checks and native Khmer editorial review. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-34 | Localization: Dual currency & Phnom Penh timezone | NFR-34 | Base prices stored in USD NUMERIC(18,4); KHR displayed rounded to 100 KHR with ៛ symbol; all business dates and streaks evaluated in Asia/Phnom_Penh (UTC+7). Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-35 | Data: Exact numeric precision | NFR-35 | All monetary fields NUMERIC(18,4), exchange rates NUMERIC(18,8), percentages NUMERIC(5,2); FLOAT/DOUBLE/REAL prohibited across PostgreSQL schema and Python calculations. Verified by: Schema CI check and unit tests. |
| AC-NFR-36 | Data: Data retention | NFR-36 | Proposed: financial orders, refunds, certificates, and audit logs retained 7–10 years (pending legal/tax confirmation); transient video watch heartbeats pruned/aggregated after 180 days. Verified by: Schema CI check and unit tests. |
| AC-NFR-37 | Privacy: Personal data minimization | NFR-37 | Public certificate verification displays frozen name/course snapshots only and hashes viewer IPs; Telegram IDs and phone numbers are hidden from public APIs. Verified by: Access review and log inspection. |
| AC-NFR-38 | Auditability: Immutable audit coverage | NFR-38 | Every security, payment, manual enrollment, quiz reset, and certificate revocation event writes a SHA-256 hash-chained audit_logs row. Verified by: Audit coverage test per event type. |
| AC-NFR-39 | Auditability: Financial reconciliation | NFR-39 | Every paid order, coupon redemption, refund, and optional instructor payout reconciles line-to-header and exports balanced daily journal summaries. Verified by: Audit coverage test per event type. |
| AC-NFR-40 | Operability: Structured observability | NFR-40 | JSON structured logs with request_id, user_id, and job_key; Prometheus metrics for API latency, ARQ queue depth, transcode duration, and webhook failure counts. Verified by: Dashboard and alert test. |
| AC-NFR-41 | Operability: Health checks | NFR-41 | Container healthchecks call `/api/v1/health/live` and `/api/v1/health/ready` verifying PostgreSQL, Redis, and storage connectivity. Verified by: Dashboard and alert test. |
| AC-NFR-42 | Backup: Automated backup schedule | NFR-42 | Daily encrypted PostgreSQL dump + continuous WAL archiving + daily MinIO sync for certificates and uploaded slips; retained 35 daily, 12 monthly. Verified by: Monthly restore test record. |
| AC-NFR-43 | Backup: Monthly restore verification | NFR-43 | Automated monthly restore test into an isolated container checking row counts, audit hash chain, and sample certificate PDF integrity. Verified by: Monthly restore test record. |
| AC-NFR-44 | Deployment: Docker Compose parity | NFR-44 | Root `docker-compose.yml` orchestrates PostgreSQL, Redis, MinIO, backend, arq-worker, frontend-admin, frontend-web, and Nginx using identical non-root container images. Verified by: Image scan and deployment rehearsal. |
| AC-NFR-45 | Supportability: Traceable error responses | NFR-45 | Every API error JSON includes a unique `request_id` and machine-readable `code` enabling rapid support triage without logging secrets. Verified by: Error trace exercise. |
| AC-SEC-01 | Authentication: Password hashing | SEC-01 | Passwords hashed using Argon2id (memory >= 64 MiB, iterations >= 3, parallelism 1); plaintext never logged or serialized. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-02 | Authentication: MFA for privileged roles | SEC-02 | RFC 6238 TOTP MFA enforced for Super Admin, Academy Admin, and Finance Officer roles; secrets encrypted with AES-256-GCM. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-03 | Authentication: JWT & rotating refresh tokens | SEC-03 | Access JWT expires in 15 minutes (RS256/EdDSA); opaque refresh tokens rotate on use, store SHA-256 hashes only, and revoke entire token family on reuse. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-04 | Authentication: Session cookie hygiene | SEC-04 | Refresh cookies set HttpOnly, Secure, SameSite=Strict; absolute session expiry 7 days (admin 12 hours). Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-05 | Authentication: Telegram initData HMAC verification | SEC-05 | POST /api/v1/auth/telegram-login validates Telegram WebApp initData HMAC-SHA256 using Bot Token secret and enforces auth_date age <= 300 s. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-06 | Authentication: Brute-force account lockout | SEC-06 | 5 consecutive failed logins within 15 minutes lock the account for 15 minutes (423 ACCOUNT_LOCKED); generic error messages avoid email enumeration. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-07 | Authorization: Deny-by-default RBAC | SEC-07 | Every protected route declares an explicit permission dependency; automated CI test verifies no endpoint is accidentally unauthenticated. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-08 | Authorization: Object-level & instructor scoping | SEC-08 | Instructors access only assigned courses/quizzes/Q&A; students access only their own orders, notes, attempts, and certificates (404 on IDOR probe). Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-09 | Authorization: Segregation of duties | SEC-09 | Finance proof approvers cannot approve their own orders; quiz attempt answers hide correct_option_index from student APIs until submission. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-10 | Payments: KHQR webhook signature & integrity | SEC-10 | Bakong KHQR webhooks verify cryptographic signature/secret token, exact amount, and currency before unlocking; sandbox endpoint disabled when mode=production. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-11 | Payments: Idempotent payment processing | SEC-11 | Row-level SELECT FOR UPDATE and unique khqr_ref / transfer_ref constraints prevent replay double-unlocking or bank slip reuse. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-12 | Payments: No raw card storage | SEC-12 | Platform supports Bakong KHQR, free enrollment, and manual bank transfer slips only — zero credit card numbers or CVV are ever processed or stored. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-13 | Video Security: Short-lived signed HLS URLs | SEC-13 | Raw MinIO video paths stay private; playback URLs carry HMAC/presigned expiry (default 900 s) bound to lesson access checks and logged in video_playback_tokens. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-14 | Video Security: Anti-sharing & download deterrence | SEC-14 | Signed playback tokens expire rapidly and optionally bind client IP/User-Agent prefix; attachments require separate authorized signed URLs. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-15 | Telegram Security: Webhook secret header validation | SEC-15 | POST /api/v1/telegram/webhook requires constant-time verified X-Telegram-Bot-Api-Secret-Token; duplicate update_id values ignored idempotently. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-16 | Transport: TLS & HSTS | SEC-16 | TLS 1.2+ (1.3 preferred), HTTP-to-HTTPS redirect, HSTS max-age >= 1 year with includeSubDomains; internal Docker network isolates DB/Redis/MinIO. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-17 | Web: Strict CORS & CSRF protection | SEC-17 | CORS restricts origins strictly to configured admin/web domains (no wildcard with credentials); refresh endpoint enforces SameSite=Strict + Origin check. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-18 | Web: XSS & template injection prevention | SEC-18 | React auto-escaping with CSP headers; Jinja2 email/Telegram/certificate templates rendered in sandboxed autoescape environment. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-19 | Web: Security headers | SEC-19 | CSP, X-Content-Type-Options: nosniff, Referrer-Policy: strict-origin-when-cross-origin, Permissions-Policy, and controlled frame-ancestors (Telegram WebApp allowed on frontend-web only). Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-20 | Data: SQL injection prevention | SEC-20 | All queries use SQLAlchemy 2.0 async parameterized bindings; dynamic sort/filter fields validated against explicit allow-lists. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-21 | Data: Encryption at rest | SEC-21 | Integration credentials, instructor bank details, and MFA secrets encrypted at application level with AES-256-GCM; backup archives encrypted before off-site sync. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-22 | Data: Secrets management | SEC-22 | All API keys, DB passwords, JWT private keys, Bakong tokens, and Telegram Bot tokens injected via environment/Docker secrets; gitleaks CI scan blocks accidental commits. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-23 | API: Rate limiting | SEC-23 | Redis-backed sliding-window limits: 300 req/min per user, 30 req/min on auth/login/verify, 10 req/min on exports/uploads; 429 with Retry-After. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-24 | API: Strict input validation | SEC-24 | Pydantic v2 schemas with `extra="forbid"`, strict string lengths, enums, and URL sanitization; client-submitted monetary totals always ignored. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-25 | Files: Secure file upload validation | SEC-25 | Allow-listed MIME types verified by magic bytes, strict size limits (2 GB video, 50 MB PDF, 10 MB image), sanitized UUID object keys, ClamAV malware scan hook. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-26 | Audit: Tamper-evident hash chain | SEC-26 | audit_logs revokes UPDATE/DELETE from application DB user and chains rows with SHA-256 hashes verified by nightly ARQ integrity job. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-27 | Audit: Security alerting | SEC-27 | Automated alerts on repeated failed logins, MFA disables, KHQR amount mismatches, certificate revocations, and audit chain failures. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-28 | Supply chain: Dependency & container scanning | SEC-28 | CI runs pip-audit, npm audit, Trivy container scans, and emits CycloneDX SBOM per release; critical CVEs patched within 7 days. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-29 | Verification: OWASP ASVS 5.0 L2 & Top 10:2025 | SEC-29 | Security controls aligned to OWASP ASVS 5.0 Level 2 and OWASP Top 10:2025; independent penetration test prior to production launch. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-30 | Operations: Least-privilege containers | SEC-30 | All backend, worker, and Next.js containers run as non-root UID; PostgreSQL application role lacks SUPERUSER and DDL privileges. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-31 | Operations: Logging hygiene | SEC-31 | Structured logs mask passwords, JWTs, signed HLS query tokens, Telegram initData, and bank transfer references. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-32 | Privacy: Public verification privacy | SEC-32 | Public verification endpoint returns minimal frozen certificate metadata, hashes viewer IPs with rotating salt, and applies anti-enumeration rate limits. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |

# 23. Test Scenarios (Given-When-Then)

The Given-When-Then scenarios below exercise positive flows, negative/security boundaries, exact decimal calculations, timezone edge cases, and concurrency races (duplicate KHQR webhooks, simultaneous certificate numbering). Each acceptance criterion in Section 22 also executes as acceptance test case `AT-NNN`.

In addition to the scenarios below, every acceptance criterion in Section 22 is executed as an acceptance test case with ID AT-NNN equal to its AC number (e.g. AT-045 verifies AC-045 and FR-045); the traceability matrix lists both.

### 23.1 Payments & KHQR

**TS-001 — Concurrent KHQR webhook delivery for same order** (Concurrency; traces: FR-043; BR-ORD-04)

GIVEN a pending order ORD-2026-000101 for CRS-001 (USD 49.00) with khqr_ref MD5-ABC,  
WHEN two identical verified Bakong KHQR webhooks arrive simultaneously,  
THEN exactly one transaction transitions the order to paid and inserts one enrollment; the second returns 200 idempotently with zero duplicate enrollments or Telegram alerts.

**TS-002 — Free course instant enrollment** (Positive; traces: FR-040, FR-041; BR-ORD-05)

GIVEN student Sreypov Pich authenticated and viewing free course CRS-002 (USD 0.00),  
WHEN she clicks Enroll Free,  
THEN order is created with payment_method='free', status='paid', amount_usd=0.00 and active enrollment is created immediately without KHQR.

**TS-003 — Coupon discount and KHR rounding** (Calculation; traces: FR-040, FR-041; BR-ORD-01, BR-ORD-02)

GIVEN CRS-001 priced USD 49.00, active coupon KHMER15 (15%), exchange rate 4,100 KHR/USD,  
WHEN student checks out applying KHMER15,  
THEN discount_usd is 7.35, amount_usd is 41.65, raw KHR 170,765 rounds to amount_khr 170,800 with rounding_diff_khr 35.

**TS-004 — B2B taxable order VAT calculation** (Calculation; traces: FR-040, FR-041; BR-ORD-03)

GIVEN corporate order line net USD 120.00 assigned tax code VAT10 (10% exclusive),  
WHEN backend computes order totals,  
THEN tax_usd is 12.00, amount_usd is 132.00, and amount_khr at 4,100 is 541,200.

**TS-005 — Client-submitted manipulated order total ignored** (Negative; traces: FR-040, FR-041; BR-ORD-01)

GIVEN CRS-001 priced USD 49.00,  
WHEN client posts manipulated amount_usd=1.00,  
THEN backend ignores submitted amount and stores amount_usd=49.00.

**TS-006 — KHQR webhook amount mismatch rejected** (Negative; traces: FR-043; BR-ORD-04)

GIVEN pending order USD 49.00,  
WHEN signed webhook reports paid amount USD 10.00,  
THEN khqr_transactions.webhook_status is set to mismatch, order stays pending, course is NOT unlocked and Finance is alerted.

**TS-007 — Sandbox KHQR confirm instant unlock** (Positive; traces: FR-044; BR-ORD-04)

GIVEN integration_configs.mode='sandbox' and pending order ORD-2026-000102,  
WHEN student clicks Simulate Paid in demo modal,  
THEN order becomes paid, enrollment unlocked, audit row written and welcome_enrollment Telegram alert queued.

**TS-008 — Sandbox confirm disabled in production** (Negative; traces: FR-044; BR-ORD-04)

GIVEN integration_configs.mode='production',  
WHEN caller hits sandbox confirm endpoint,  
THEN 403/404 is returned and order remains pending.

**TS-009 — Expired coupon rejected** (Negative; traces: FR-045; BR-ORD-01)

GIVEN coupon OLD2025 with valid_until in the past,  
WHEN student applies OLD2025 at checkout,  
THEN 422 COUPON_INVALID is returned.

**TS-010 — Manual bank transfer approval unlocks course** (Positive; traces: FR-046, FR-047; BR-ORD-06)

GIVEN pending order with ABA transfer slip uploaded by student,  
WHEN Finance Officer approves the proof,  
THEN proof becomes approved, order becomes paid, enrollment is created and audit log records approver.

**TS-011 — Duplicate bank transfer reference blocked** (Negative; traces: FR-046; BR-ORD-06)

GIVEN transfer_ref ABA-99887766 already submitted,  
WHEN another order submits the same transfer_ref,  
THEN 409 DUPLICATE_REFERENCE is returned.

**TS-012 — Manual bank rejection requires reason** (Negative; traces: FR-047; BR-ORD-06)

GIVEN pending bank transfer proof,  
WHEN Finance Officer submits reject with empty reason,  
THEN 422 validation error is returned.

**TS-013 — Refund exceeding paid amount blocked** (Negative; traces: FR-048; BR-ORD-07)

GIVEN paid order for USD 49.00,  
WHEN Finance Officer requests refund of USD 60.00,  
THEN 422 validation error is returned.

**TS-014 — Full refund revokes enrollment** (Positive; traces: FR-048; BR-ORD-07)

GIVEN approved refund of USD 49.00 with revoke_enrollment=TRUE,  
WHEN Finance Officer processes the refund,  
THEN order transitions to refunded, enrollment becomes revoked and video playback URLs return 403.

### 23.2 Enrollments

**TS-015 — Duplicate enrollment prevented** (Negative; traces: FR-050; BR-ENR-01)

GIVEN student already actively enrolled in CRS-001,  
WHEN admin tries manual enrollment grant again,  
THEN 409 ALREADY_ENROLLED is returned.

**TS-016 — Admin manual enrollment grant succeeds** (Positive; traces: FR-050; BR-ENR-01)

GIVEN student not enrolled in CRS-003,  
WHEN Academy Admin grants manual enrollment with note,  
THEN enrollment created with source='admin_grant', order_id=NULL and audit event logged.

**TS-017 — Revoked student loses HLS access immediately** (Negative; traces: FR-029, FR-051; BR-VID-01)

GIVEN student enrollment revoked with reason,  
WHEN student requests HLS playback URL for lesson 2,  
THEN 403 NOT_ENROLLED is returned.

### 23.3 Catalog & Curriculum

**TS-018 — Publish course with missing Khmer title rejected** (Negative; traces: FR-018; BR-CAT-02)

GIVEN draft course with title_en set and title_kh empty,  
WHEN instructor clicks Publish,  
THEN 422 BILINGUAL_TEXT_REQUIRED is returned.

**TS-019 — Publish incomplete course rejected** (Negative; traces: FR-018; BR-CUR-01)

GIVEN draft course with 0 lessons,  
WHEN admin clicks Publish,  
THEN 422 COURSE_INCOMPLETE is returned.

**TS-020 — Publish valid course creates version snapshot** (Positive; traces: FR-018; BR-CUR-01)

GIVEN draft course with bilingual titles, 1 module, 2 ready video lessons,  
WHEN admin publishes course,  
THEN status becomes published, course_versions row version_no=1 is created and course appears on public catalog.

**TS-021 — Draft course hidden from public catalog** (Negative; traces: FR-011, FR-012, FR-016; BR-CAT-03)

GIVEN course status='draft',  
WHEN anonymous visitor requests /api/v1/catalog/{slug},  
THEN 404 is returned.

**TS-022 — Archived course playable by enrolled student** (Edge; traces: FR-019, FR-029; BR-CAT-03)

GIVEN student enrolled in CRS-001 before it is archived,  
WHEN student opens learning player,  
THEN public catalog hides CRS-001 but enrolled student still receives signed HLS URL.

**TS-023 — Atomic module reordering** (Positive; traces: FR-021; BR-CUR-02)

GIVEN course has 3 modules ordered 0, 1, 2,  
WHEN instructor drags module 2 to position 0,  
THEN all 3 rows update to contiguous 0, 1, 2 inside one transaction.

**TS-024 — Quiz lesson cannot be free preview** (Negative; traces: FR-022; BR-CUR-03)

GIVEN module in draft course,  
WHEN instructor creates lesson type='quiz' with is_free_preview=TRUE,  
THEN 422 INVALID_PREVIEW_TYPE is returned.

**TS-064 — Verified review updates average rating** (Calculation; traces: FR-014; BR-CAT-04)

GIVEN enrolled student posts 5-star review on course with one 4-star review,  
WHEN review saved,  
THEN courses.avg_rating recalculates transactionally to 4.50.

**TS-065 — Unenrolled user cannot submit course review** (Negative; traces: FR-014; BR-CAT-04)

GIVEN user not enrolled in CRS-001,  
WHEN user submits rating=5,  
THEN 403 NOT_ENROLLED is returned.

### 23.4 Video Streaming

**TS-025 — Unenrolled student denied signed HLS URL** (Negative; traces: FR-029; BR-VID-01)

GIVEN lesson has is_free_preview=FALSE and student is not enrolled,  
WHEN student requests playback URL,  
THEN 403 NOT_ENROLLED is returned.

**TS-026 — Free preview signed HLS URL issued** (Positive; traces: FR-029; BR-VID-01, BR-CUR-03)

GIVEN lesson 1 has is_free_preview=TRUE,  
WHEN anonymous visitor requests playback URL,  
THEN 200 returns signed .m3u8 URL expiring in 900 s and logs is_preview=TRUE in video_playback_tokens.

**TS-027 — Expired signed HLS URL rejected** (Negative; traces: FR-029; BR-VID-01)

GIVEN signed HLS token older than signed_url_ttl_secs (900 s),  
WHEN client requests manifest with expired token,  
THEN 403 Forbidden is returned.

**TS-028 — FFmpeg HLS transcode job succeeds** (Positive; traces: FR-027, FR-028; BR-VID-02)

GIVEN raw MP4 uploaded to MinIO,  
WHEN ARQ worker executes transcode job,  
THEN job moves queued -> processing -> ready, 360p/720p/1080p .m3u8 created and ready_for_playback=TRUE.

**TS-029 — Video adapter switch without schema change** (Positive; traces: FR-093; BR-VID-02)

GIVEN integration_configs switches video_hls to cloudflare_stream,  
WHEN new video asset transcode is queued,  
THEN adapter routes call to Cloudflare Stream while old local_minio videos continue playing.

**TS-030 — Malicious upload disguised as MP4 blocked** (Negative; traces: FR-026; BR-VID-02)

GIVEN executable binary renamed to lecture.mp4,  
WHEN instructor uploads file,  
THEN magic-byte check rejects upload with 422 INVALID_FILE_TYPE.

### 23.5 Learning & Progress

**TS-031 — Video reaches 90% completion threshold** (Calculation; traces: FR-055, FR-056, FR-057, FR-058; BR-VID-03)

GIVEN 600 s video lesson with 90.00% threshold,  
WHEN student reports watched_secs=540,  
THEN is_completed becomes TRUE and completed_at is stamped.

**TS-032 — Video below completion threshold remains incomplete** (Edge; traces: FR-055, FR-056, FR-057, FR-058; BR-VID-03)

GIVEN 600 s video lesson with 90.00% threshold,  
WHEN student reports watched_secs=539,  
THEN watched_secs saves for resume but is_completed remains FALSE.

**TS-033 — Progress percentage calculation** (Calculation; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-01)

GIVEN course with 12 required lessons and 2 optional lessons,  
WHEN student completes 9 required lessons and 1 optional lesson,  
THEN enrollments.progress_pct equals 75.00 (9 / 12).

**TS-034 — Daily streak advances across midnight Phnom Penh** (Edge; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-02)

GIVEN student studied at 23:50 Asia/Phnom_Penh on Day 1 (streak=5),  
WHEN student completes a lesson at 00:10 Asia/Phnom_Penh on Day 2,  
THEN users.streak_days increments to 6 and new study_streak_logs row is inserted.

**TS-035 — Streak resets after missed day** (Edge; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-02)

GIVEN student last_study_date is 3 days ago with streak=12,  
WHEN student studies today,  
THEN users.streak_days resets to 1.

**TS-036 — Same-day study does not double-increment streak** (Edge; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-02)

GIVEN student already studied earlier today with streak=5,  
WHEN student completes 2 more lessons today,  
THEN users.streak_days remains 5 and lessons_touched increments to 3.

**TS-037 — Completion triggers ARQ certificate job** (Positive; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-03)

GIVEN 11/12 required lessons complete and required quiz passed,  
WHEN student finishes 12th required lesson,  
THEN progress_pct=100.00, enrollment status=completed, certificates row queued and ARQ job enqueued.

**TS-038 — Duplicate completion does not duplicate certificate** (Concurrency; traces: FR-055, FR-056, FR-057, FR-058; BR-LRN-03)

GIVEN completed enrollment with queued certificate,  
WHEN two simultaneous progress requests hit 100%,  
THEN exactly one certificates row exists due to UQ(user_id,course_id).

**TS-066 — Private notes isolated per student** (Negative; traces: FR-059; BR-SEC-01)

GIVEN Student A creates timestamped note,  
WHEN Student B requests Student A's note ID,  
THEN 404 Not Found is returned.

### 23.6 Quizzes

**TS-039 — Quiz start strips correct answers** (Negative; traces: FR-036; BR-QIZ-01)

GIVEN enrolled student starts 10-question quiz,  
WHEN GET/POST start response is inspected,  
THEN correct_option_index and explanation fields are absent from JSON payload.

**TS-040 — Quiz passing score calculation** (Calculation; traces: FR-037, FR-038; BR-QIZ-01)

GIVEN 10-question quiz with passing_score_pct=80.00,  
WHEN student submits 8 correct answers,  
THEN score_pct is 80.00, passed is TRUE, quiz lesson marks completed and explanations are returned.

**TS-041 — Quiz failing score calculation** (Calculation; traces: FR-037, FR-038; BR-QIZ-01)

GIVEN 10-question quiz with passing_score_pct=80.00,  
WHEN student submits 7 correct answers,  
THEN score_pct is 70.00, passed is FALSE and quiz lesson stays incomplete.

**TS-042 — Quiz max attempts exceeded** (Negative; traces: FR-036; BR-QIZ-02)

GIVEN quiz with max_attempts=3 and student has 3 attempts,  
WHEN student tries to start attempt 4,  
THEN 409 MAX_ATTEMPTS_EXCEEDED is returned.

**TS-043 — Quiz timer expiration rejected** (Negative; traces: FR-037, FR-038; BR-QIZ-02)

GIVEN quiz time_limit_mins=15 started 16 minutes ago (past 30 s grace),  
WHEN student submits answers,  
THEN 409 QUIZ_TIME_EXPIRED is returned.

**TS-044 — Required quiz blocks certificate at 100% videos** (Edge; traces: FR-055, FR-056, FR-057, FR-058; BR-QIZ-03)

GIVEN all video lessons done but required quiz not passed,  
WHEN student checks enrollment status,  
THEN enrollment is not completed and no certificate job is queued.

### 23.7 Certificates

**TS-045 — Bilingual PDF certificate rendered via ARQ** (Positive; traces: FR-062; BR-CRT-01)

GIVEN queued certificate ELMS-2026-000142 for student Sreypov Pich,  
WHEN ARQ worker finishes rendering,  
THEN PDF stored in MinIO with Noto Sans Khmer and QR code; status becomes issued and Telegram link sent.

**TS-046 — Certificate snapshot immune to name change** (Edge; traces: FR-064; BR-CRT-01)

GIVEN issued certificate for Sreypov Pich,  
WHEN student updates users.full_name later,  
THEN public verify page still shows frozen student_name_snapshot.

**TS-047 — Public QR verification succeeds without login** (Positive; traces: FR-064; BR-CRT-02)

GIVEN issued certificate ELMS-2026-000142,  
WHEN employer scans QR with no auth token,  
THEN 200 returns verified badge, student name, EN/KH course titles, issue date and logs hashed IP.

**TS-048 — Revoked certificate displays revoked status** (Positive; traces: FR-064, FR-065; BR-CRT-02)

GIVEN certificate revoked with reason "Academic misconduct",  
WHEN employer scans QR code,  
THEN public verification returns status='revoked' with revocation reason.

**TS-049 — Unknown certificate code returns 404** (Negative; traces: FR-064; BR-CRT-02)

GIVEN no certificate matches ELMS-2026-999999,  
WHEN employer queries verify endpoint,  
THEN 404 CERTIFICATE_NOT_FOUND is returned.

### 23.8 Telegram

**TS-050 — Valid Telegram Mini App login** (Positive; traces: FR-084; BR-TGB-01)

GIVEN fresh initData signed with Bot Token (auth_date < 300 s),  
WHEN student opens Telegram Mini App,  
THEN 200 returns JWT access token linked to student's telegram_user_id.

**TS-051 — Tampered Telegram initData rejected** (Negative; traces: FR-084; BR-TGB-01)

GIVEN initData with altered user ID or expired auth_date,  
WHEN client posts to /auth/telegram-login,  
THEN 401 INVALID_TELEGRAM_SIGNATURE is returned.

**TS-052 — Telegram webhook secret header enforced** (Negative; traces: FR-067, FR-068; BR-TGB-02)

GIVEN POST to /telegram/webhook missing secret header,  
WHEN caller submits update,  
THEN 401 Unauthorized is returned.

**TS-053 — Telegram /mycourses command returns progress** (Positive; traces: FR-067, FR-068; BR-TGB-02)

GIVEN linked student with CRS-001 at 75.00% sends /mycourses,  
WHEN webhook processes update_id 9001,  
THEN bot replies with CRS-001 (75%) and deep link to Mini App player.

**TS-054 — Telegram webhook duplicate update_id ignored** (Edge; traces: FR-067, FR-068; BR-TGB-02)

GIVEN update_id 9001 already recorded,  
WHEN Telegram retries update_id 9001,  
THEN 200 OK returned immediately with no second bot reply.

**TS-055 — Daily streak reminder cron skips active learners** (Positive; traces: FR-070; BR-TGB-03)

GIVEN Student A studied today, Student B has unfinished course and did not study today,  
WHEN daily 19:00 ICT ARQ cron executes,  
THEN Student A is skipped; Student B receives exactly one Telegram streak nudge.

**TS-072 — Telegram deep-link account binding** (Positive; traces: FR-067, FR-068, FR-069; BR-TGB-02)

GIVEN logged-in student generates link token,  
WHEN student taps link opening bot with /start token,  
THEN users.telegram_user_id bound and welcome confirmation sent.

### 23.9 Instructors

**TS-056 — Instructor payout revenue share calculation** (Calculation; traces: FR-074; BR-INS-01)

GIVEN 10 orders at USD 49.00, 2 coupon orders at USD 41.65, 1 refund USD 49.00, share 30.00%,  
WHEN Finance Officer calculates payout batch,  
THEN net sales equal USD 524.30 and instructor payout equals USD 157.29.

**TS-057 — Instructor scoped to assigned courses only** (Negative; traces: FR-017; BR-SEC-01)

GIVEN instructor assigned to CRS-001 only,  
WHEN instructor requests CRS-003 by ID,  
THEN 404 Not Found is returned.

### 23.10 Security & IAM

**TS-058 — Account lockout after 5 failed logins** (Negative; traces: FR-082, FR-083; no rule)

GIVEN active user account,  
WHEN 5 wrong passwords submitted within 15 minutes then correct password on 6th,  
THEN 423 ACCOUNT_LOCKED is returned.

**TS-059 — Refresh token reuse revokes family** (Negative; traces: FR-082, FR-083; no rule)

GIVEN previously rotated refresh token,  
WHEN attacker presents old token again,  
THEN 401 TOKEN_REUSED is returned and all tokens in family are revoked.

**TS-060 — Audit chain tampering detected** (Negative; traces: FR-089; BR-AUD-01)

GIVEN one audit_logs row manually altered in DB,  
WHEN admin executes chain verification,  
THEN verification endpoint reports checksum mismatch at tampered row.

**TS-070 — Password reset token expiration** (Negative; traces: FR-086; no rule)

GIVEN reset token older than TTL,  
WHEN user submits new password,  
THEN 400 invalid/expired token error returned.

**TS-071 — Certificate revocation hidden from non-admins** (Negative; traces: FR-065; BR-CRT-02)

GIVEN student or instructor attempts revocation,  
WHEN POST /certificates/{id}/revoke,  
THEN 403 PERMISSION_DENIED returned and audited.

### 23.11 Concurrency & Integrity

**TS-061 — Concurrent certificate numbering uniqueness** (Concurrency; traces: FR-062; BR-CRT-01)

GIVEN two students complete courses at the exact same millisecond,  
WHEN both transactions allocate certificate_code via SELECT FOR UPDATE,  
THEN distinct sequential codes ELMS-2026-000142 and ELMS-2026-000143 are issued with zero collisions.

### 23.12 Localization

**TS-062 — Khmer Unicode search and catalog filtering** (Positive; traces: FR-010, FR-011; BR-CAT-02)

GIVEN course CRS-002 titled in Khmer,  
WHEN visitor searches Khmer substring "ឌីជីថល",  
THEN CRS-002 is returned accurately with intact Khmer diacritics.

**TS-063 — Dual-currency catalog conversion updates on new rate** (Calculation; traces: FR-010, FR-011, FR-091; BR-ORD-02)

GIVEN CRS-001 USD 49.00, rate updated from 4,100 to 4,000,  
WHEN visitor reloads catalog,  
THEN price_khr displays KHR 196,000 (49.00 × 4,000).

### 23.13 Engagement

**TS-067 — Support ticket internal note hidden from student** (Negative; traces: FR-078; BR-SEC-01)

GIVEN support specialist posts reply with is_internal_note=TRUE,  
WHEN student fetches ticket thread,  
THEN internal note is omitted from response.

### 23.14 Reports

**TS-068 — Export > 5,000 rows runs asynchronously via ARQ** (Positive; traces: FR-079, FR-080; no rule)

GIVEN 10,000 enrollment records exist,  
WHEN admin exports RPT-05 to XLSX,  
THEN 202 Accepted returned with ARQ job reference; download succeeds once complete.

### 23.15 Administration

**TS-069 — Readiness probe detects database outage** (Negative; traces: FR-096; no rule)

GIVEN PostgreSQL container stopped temporarily,  
WHEN load balancer polls /api/v1/health/ready,  
THEN 503 Service Unavailable returned.

| Scenario type | Count |
|---|---|
| Concurrency | 3 |
| Positive | 20 |
| Calculation | 9 |
| Negative | 32 |
| Edge | 8 |
| Total | 72 |

# 24. Project Scope and Implementation Phases

### 24.1 Phased Implementation Roadmap

| Phase | Duration (est.) | Modules & Scope | Exit Criteria |
|---|---|---|---|
| **Phase 1 — Foundation & Authoring** | Weeks 1–3 | Monorepo + `docker-compose.yml`, Alembic initial schema, seed script, IAM/RBAC, Academy Settings, Catalog, Course Builder, MinIO upload & local FFmpeg HLS adapter | `pytest` migration & RBAC checks pass; admin creates bilingual course with HLS video |
| **Phase 2 — Payments & Learning Loop** | Weeks 4–6 | Bakong KHQR adapter (sandbox + webhook), free enroll, manual bank proofs, Enrollments, HLS Player, Progress & `Asia/Phnom_Penh` Streaks, Quizzes, Admin Dashboard | Smoke tests pass for atomic KHQR unlock, signed HLS expiry, quiz grading & streak rollover |
| **Phase 3 — Certificates, Telegram & Reporting** | Weeks 7–9 | ARQ bilingual PDF+QR certificates, public `/[locale]/verify/[code]`, Telegram Bot `/mycourses` + Mini App auth + daily nudges, 24 Reports, optional M11 Instructor Payouts | Employer verifies QR certificate with crisp Khmer font; daily cron verified with zero duplicates |
| **Phase 4 — Engagement & Hardening** | Weeks 10–11 | Optional M12 announcements/FAQs/support tickets, load testing, OWASP ASVS L2 & ZAP baseline scan, Khmer native editorial review | Performance targets & security gates met; critical CVEs = 0 |
| **Phase 5 — Production Go-Live** | Week 12 | Switch Bakong KHQR to production, optional Cloudflare Stream/Bunny.net cutover, backups & restore drill, staff training, `DEPLOYMENT.md` sign-off | Pilot launch live with monitoring & rollback plan |

# 25. Risks and Mitigation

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

# 26. Appendices

The appendices provide deployment, traceability, inventory and reference material. Appendices B, C, D, E and H are generated from the same requirement registry as Sections 7–23, so identifiers are consistent.

## Appendix A. Docker Compose Deployment Blueprint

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

## Appendix B. Requirements Traceability Matrix

Every mandatory functional requirement is mapped to business rules, database entities, API endpoints, UI screens, acceptance criteria, acceptance test cases and Given-When-Then scenarios. Optional requirements follow the same pattern when enabled.

[[LANDSCAPE_START]]
| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
|---|---|---|---|---|---|---|---|---|
| FR-001 | Executive KPI cards | 2 | — | users, enrollments, orders, certificates, bank_transfer_proofs | API-DSH-001 | UI-DSH-01 | AC-001 | AT-001 |
| FR-002 | Dashboard date range filter | 2 | — | orders, enrollments | API-DSH-001, API-DSH-002 | UI-DSH-01 | AC-002 | AT-002 |
| FR-003 | Revenue and enrollment trend charts | 2 | BR-ORD-02 | orders, enrollments | API-DSH-002 | UI-DSH-01 | AC-003 | AT-003 |
| FR-004 | Top performing courses widget | 2 | — | courses, orders, enrollments | API-DSH-003 | UI-DSH-01 | AC-004 | AT-004 |
| FR-005 | Recent orders and certificates feed | 2 | — | orders, certificates | API-DSH-004 | UI-DSH-01 | AC-005 | AT-005 |
| FR-006 | Operational alerts panel | 2 | — | bank_transfer_proofs, video_transcode_jobs, arq_jobs, notification_deliveries, support_tickets | API-DSH-005 | UI-DSH-01 | AC-006 | AT-006 |
| FR-008 | Manage bilingual categories | 1 | BR-CAT-02 | categories | API-CAT-002, API-CAT-004, API-CAT-005, API-CAT-006 | UI-CAT-03 | AC-008 | AT-008 |
| FR-009 | Public category listing | 1 | — | categories, courses | API-CAT-001 | UI-CAT-03, UI-CAT-01 | AC-009 | AT-009 |
| FR-010 | Public bilingual course catalog | 1 | BR-CAT-01, BR-CAT-03 | courses, categories | API-CAT-007 | UI-CAT-01 | AC-010 | AT-010 ; TS-062, TS-063 |
| FR-011 | Dual-currency catalog pricing | 1 | BR-ORD-02 | courses, exchange_rates | API-CAT-007, API-CAT-008 | UI-CAT-01, UI-CAT-02 | AC-011 | AT-011 ; TS-021, TS-062, TS-063 |
| FR-012 | Public course detail by slug | 1 | BR-CAT-03, BR-VID-01 | courses, modules, lessons, instructor_profiles | API-CAT-008 | UI-CAT-02 | AC-012 | AT-012 ; TS-021 |
| FR-013 | Course tags management | 1 | — | course_tags, course_tag_links | API-CAT-009, API-CAT-010, API-CAT-012, API-CAT-013 | UI-CAT-04 | AC-013 | AT-013 |
| FR-014 | Verified student course reviews | 1 | BR-CAT-04 | course_reviews, courses | API-CAT-015, API-CAT-017, API-CAT-018 | UI-CAT-04 | AC-014 | AT-014 ; TS-064, TS-065 |
| FR-015 | Review moderation | 1 | BR-CAT-04, BR-AUD-01 | course_reviews, audit_logs | API-CAT-014, API-CAT-019 | UI-CAT-04, UI-CAT-02 | AC-015 | AT-015 |
| FR-017 | Create and update bilingual course | 1 | BR-CAT-01, BR-CAT-02, BR-CAT-03 | courses | API-CUR-002, API-CUR-004, API-CUR-003, API-CUR-001 | UI-CUR-01, UI-CUR-02 | AC-017 | AT-017 ; TS-057 |
| FR-018 | Course publication completeness validation | 1 | BR-CUR-01, BR-CAT-02 | courses, course_versions, modules, lessons | API-CUR-006 | UI-CUR-01 | AC-018 | AT-018 ; TS-018, TS-019, TS-020 |
| FR-019 | Unpublish, archive and duplicate course | 1 | BR-CAT-03 | courses, modules, lessons | API-CUR-007, API-CUR-008, API-CUR-009 | UI-CUR-01 | AC-019 | AT-019 ; TS-022 |
| FR-020 | Admin course preview | 1 | BR-SEC-01 | courses, modules, lessons | API-CUR-011 | UI-CUR-02 | AC-020 | AT-020 |
| FR-021 | Manage course modules | 1 | BR-CUR-02 | modules | API-CUR-013, API-CUR-014, API-CUR-015, API-CUR-016 | UI-CUR-02 | AC-021 | AT-021 ; TS-023 |
| FR-022 | Manage bilingual lessons | 1 | BR-CUR-03 | lessons | API-CUR-018, API-CUR-020, API-CUR-021, API-CUR-019, API-CUR-017 | UI-CUR-02 | AC-022 | AT-022 ; TS-024 |
| FR-023 | Atomic lesson reordering | 1 | BR-CUR-02 | lessons | API-CUR-022 | UI-CUR-02 | AC-023 | AT-023 |
| FR-024 | Lesson downloadable resources | 1 | — | lesson_resources | API-CUR-024, API-CUR-025, API-CUR-026, API-CUR-023 | UI-CUR-02 | AC-024 | AT-024 |
| FR-025 | Course version history and export | 1 | BR-CUR-01 | course_versions, courses | API-CUR-027, API-CUR-028, API-CUR-010 | UI-CUR-02, UI-CUR-01 | AC-025 | AT-025 |
| FR-026 | Upload media assets to MinIO | 1 | BR-VID-02 | media_assets | API-VID-006, API-VID-002, API-VID-001, API-VID-003, API-VID-004 | UI-CUR-02, UI-VID-01 | AC-026 | AT-026 ; TS-030 |
| FR-027 | Pluggable HLS adaptive streaming adapter | 1 | BR-VID-02 | media_assets, video_transcode_jobs, integration_configs | API-VID-005, API-VID-007, API-VID-008 | UI-VID-01 | AC-027 | AT-027 ; TS-028 |
| FR-028 | Async FFmpeg HLS transcode job | 1 | BR-VID-02 | video_transcode_jobs, media_assets, arq_jobs | API-VID-005, API-VID-009 | UI-VID-01 | AC-028 | AT-028 ; TS-028 |
| FR-029 | Short-lived signed playback URLs | 1 | BR-VID-01 | video_playback_tokens, enrollments, lessons | API-VID-011 | UI-CAT-02, UI-LRN-01 | AC-029 | AT-029 ; TS-017, TS-022, TS-025, TS-026, TS-027 |
| FR-030 | Signed attachment download URLs | 1 | BR-VID-01 | lessons, lesson_resources, enrollments | API-VID-012 | UI-LRN-01 | AC-030 | AT-030 |
| FR-031 | Video watch telemetry ingestion | 1 | — | video_watch_events | API-VID-010 | UI-LRN-01 | AC-031 | AT-031 |
| FR-033 | Create and configure quizzes | 2 | BR-QIZ-03 | quizzes, lessons | API-QIZ-002, API-QIZ-004, API-QIZ-005, API-QIZ-003, API-QIZ-001 | UI-QIZ-01 | AC-033 | AT-033 |
| FR-034 | Bilingual MCQ question editor | 2 | BR-CAT-02 | quiz_questions | API-QIZ-010, API-QIZ-012, API-QIZ-013, API-QIZ-009, API-QIZ-011, API-QIZ-014 | UI-QIZ-01 | AC-034 | AT-034 |
| FR-035 | Bulk import quiz questions | 2 | — | quiz_questions, import_jobs | API-QIZ-015 | UI-QIZ-01 | AC-035 | AT-035 |
| FR-036 | Start timed quiz attempt | 2 | BR-QIZ-01, BR-QIZ-02 | quiz_attempts, quizzes, quiz_questions | API-QIZ-006 | UI-QIZ-02 | AC-036 | AT-036 ; TS-039, TS-042 |
| FR-037 | Server-side quiz auto-grading | 2 | BR-QIZ-01, BR-QIZ-02 | quiz_attempts, quiz_attempt_answers, quizzes | API-QIZ-007 | UI-QIZ-02 | AC-037 | AT-037 ; TS-040, TS-041, TS-043 |
| FR-038 | Quiz pass triggers progress and certificate check | 2 | BR-QIZ-03, BR-LRN-01, BR-LRN-03 | lesson_progress, enrollments, certificates, arq_jobs | API-QIZ-007 | UI-QIZ-02 | AC-038 | AT-038 ; TS-040, TS-041, TS-043 |
| FR-039 | Quiz attempts history and review | 2 | BR-SEC-01 | quiz_attempts, quiz_attempt_answers | API-QIZ-016, API-QIZ-017, API-QIZ-018, API-QIZ-008 | UI-QIZ-03, UI-QIZ-02, UI-QIZ-01 | AC-039 | AT-039 |
| FR-040 | Dual-currency checkout and order creation | 2 | BR-ORD-01, BR-ORD-02, BR-ORD-03 | orders, order_items, courses, exchange_rates, tax_codes | API-ORD-005, API-ORD-001, API-ORD-002 | UI-ORD-01, UI-CAT-02, UI-LRN-02 | AC-040 | AT-040 ; TS-002, TS-003, TS-004, TS-005 |
| FR-041 | Free course instant enrollment checkout | 2 | BR-ORD-05 | orders, enrollments | API-ORD-005 | UI-ORD-01, UI-CAT-02 | AC-041 | AT-041 ; TS-002, TS-003, TS-004, TS-005 |
| FR-042 | Bakong KHQR payload generation | 2 | BR-ORD-04 | khqr_transactions, orders | API-ORD-010, API-ORD-008 | UI-CAT-02, UI-ORD-01 | AC-042 | AT-042 |
| FR-043 | Bakong KHQR webhook atomic unlock | 2 | BR-ORD-04, BR-AUD-01 | orders, khqr_transactions, enrollments, coupons, audit_logs, notification_deliveries | API-ORD-009 | Backend | AC-043 | AT-043 ; TS-001, TS-006 |
| FR-044 | KHQR sandbox confirm endpoint | 2 | BR-ORD-04 | orders, khqr_transactions, enrollments | API-ORD-011, API-ORD-004 | UI-ORD-01, UI-CAT-02 | AC-044 | AT-044 ; TS-007, TS-008 |
| FR-045 | Coupon management and validation | 2 | BR-ORD-01 | coupons, coupon_redemptions | API-ORD-025, API-ORD-027, API-ORD-028, API-ORD-024, API-ORD-026, API-ORD-030, API-ORD-029 | UI-ORD-04, UI-CAT-02 | AC-045 | AT-045 ; TS-009 |
| FR-046 | Manual bank transfer proof submission | 2 | BR-ORD-06 | bank_transfer_proofs, attachments, orders | API-ORD-013, API-ORD-012, API-ORD-014 | UI-ORD-02, UI-CAT-02 | AC-046 | AT-046 ; TS-010, TS-011 |
| FR-047 | Finance approval/rejection of bank proofs | 2 | BR-ORD-06, BR-AUD-01 | bank_transfer_proofs, orders, enrollments, audit_logs | API-ORD-015, API-ORD-016 | UI-ORD-02 | AC-047 | AT-047 ; TS-010, TS-012 |
| FR-048 | Order cancellation, refunds and receipt PDF | 2 | BR-ORD-07 | orders, refunds, enrollments | API-ORD-003, API-ORD-007, API-ORD-006, API-ORD-018, API-ORD-017, API-ORD-019, API-ORD-020, API-ORD-021, API-ORD-022, API-ORD-023 | UI-ORD-01, UI-LRN-02, UI-ORD-03 | AC-048 | AT-048 ; TS-013, TS-014 |
| FR-049 | List and view enrollments | 2 | — | enrollments, courses, users | API-ENR-001, API-ENR-002 | UI-ENR-01 | AC-049 | AT-049 |
| FR-050 | Manual admin enrollment grant | 2 | BR-ENR-01, BR-AUD-01 | enrollments, enrollment_events, audit_logs | API-ENR-005 | UI-ENR-01 | AC-050 | AT-050 ; TS-015, TS-016 |
| FR-051 | Revoke or manually complete enrollment | 2 | BR-VID-01, BR-AUD-01 | enrollments, enrollment_events, audit_logs | API-ENR-003, API-ENR-004 | UI-ENR-01 | AC-051 | AT-051 ; TS-017 |
| FR-052 | Student directory and profile management | 2 | BR-TGB-03 | student_profiles, users, enrollments | API-ENR-007, API-ENR-008, API-ENR-009, API-ENR-011, API-ENR-010, API-ENR-006 | UI-ENR-01, UI-IAM-04 | AC-052 | AT-052 |
| FR-054 | My Learning portal endpoint | 2 | — | enrollments, courses, lesson_progress, certificates | API-LRN-001, API-LRN-002 | UI-LRN-02, UI-LRN-01 | AC-054 | AT-054 |
| FR-055 | Update lesson progress and resume position | 2 | BR-VID-03 | lesson_progress, academy_settings | API-LRN-004, API-LRN-003 | UI-LRN-01 | AC-055 | AT-055 ; TS-031, TS-032, TS-033, TS-034, TS-035, TS-036, TS-037, TS-038, TS-044 |
| FR-056 | Recalculate course progress_pct | 2 | BR-LRN-01 | enrollments, lessons, lesson_progress | API-LRN-004 | UI-LRN-01 | AC-056 | AT-056 ; TS-031, TS-032, TS-033, TS-034, TS-035, TS-036, TS-037, TS-038, TS-044 |
| FR-057 | Daily study streak tracking | 2 | BR-LRN-02 | users, study_streak_logs | API-LRN-004, API-LRN-005 | UI-LRN-01, UI-LRN-02 | AC-057 | AT-057 ; TS-031, TS-032, TS-033, TS-034, TS-035, TS-036, TS-037, TS-038, TS-044 |
| FR-058 | Auto-queue ARQ certificate on completion | 2 | BR-LRN-03 | enrollments, certificates, arq_jobs | API-LRN-004 | UI-LRN-01 | AC-058 | AT-058 ; TS-031, TS-032, TS-033, TS-034, TS-035, TS-036, TS-037, TS-038, TS-044 |
| FR-059 | Timestamped student lesson notes | 2 | — | lesson_notes | API-LRN-007, API-LRN-009, API-LRN-010, API-LRN-006, API-LRN-008 | UI-LRN-01 | AC-059 | AT-059 ; TS-066 |
| FR-060 | Lesson bookmarks | 2 | — | lesson_bookmarks | API-LRN-012, API-LRN-013, API-LRN-011 | UI-LRN-01 | AC-060 | AT-060 |
| FR-061 | Lesson Q&A discussions | 2 | — | lesson_discussions | API-LRN-015, API-LRN-017, API-LRN-018, API-LRN-014, API-LRN-016, API-LRN-019 | UI-LRN-01 | AC-061 | AT-061 |
| FR-062 | Async ARQ bilingual PDF certificate generation | 3 | BR-CRT-01, BR-LRN-03 | certificates, certificate_templates, arq_jobs | API-CRT-005, API-CRT-003, API-CRT-001, API-CRT-002 | UI-CRT-01, UI-LRN-02 | AC-062 | AT-062 ; TS-045, TS-061 |
| FR-063 | Certificate PDF download and export | 3 | — | certificates | API-CRT-007, API-CRT-006 | UI-CRT-01, UI-LRN-01, UI-LRN-02 | AC-063 | AT-063 |
| FR-064 | Public QR certificate verification endpoint | 3 | BR-CRT-02 | certificates, certificate_verifications | API-CRT-008 | UI-CRT-02 | AC-064 | AT-064 ; TS-046, TS-047, TS-048, TS-049 |
| FR-065 | Certificate revocation with reason | 3 | BR-CRT-02, BR-AUD-01 | certificates, certificate_revocations, audit_logs | API-CRT-004 | UI-CRT-01 | AC-065 | AT-065 ; TS-048, TS-071 |
| FR-066 | Certificate template management | 3 | BR-CRT-01 | certificate_templates | API-CRT-010, API-CRT-012, API-CRT-013, API-CRT-009, API-CRT-011, API-CRT-014, API-CRT-015 | UI-CRT-03 | AC-066 | AT-066 |
| FR-067 | Telegram Bot webhook ingestion and idempotency | 3 | BR-TGB-02 | telegram_webhook_events | API-TGB-002, API-TGB-001 | UI-TGB-01 | AC-067 | AT-067 ; TS-052, TS-053, TS-054, TS-072 |
| FR-068 | Telegram /mycourses and /streak commands | 3 | BR-TGB-02 | enrollments, telegram_bot_commands, users | API-TGB-002, API-TGB-007, API-TGB-008, API-TGB-009 | UI-TGB-01 | AC-068 | AT-068 ; TS-052, TS-053, TS-054, TS-072 |
| FR-069 | Link and unlink Telegram account | 3 | — | telegram_links, users | API-TGB-004, API-TGB-006, API-TGB-003, API-TGB-005 | UI-LRN-02, UI-TGB-01 | AC-069 | AT-069 ; TS-072 |
| FR-070 | Daily study-streak reminder ARQ cron | 3 | BR-TGB-03 | study_reminder_schedules, study_streak_logs, enrollments, notification_deliveries | API-TGB-011, API-TGB-010 | UI-TGB-01 | AC-070 | AT-070 ; TS-055 |
| FR-071 | Transactional Telegram alerts | 3 | BR-ORD-04, BR-CRT-01 | notification_deliveries, notification_templates | API-NTF-009 | UI-NTF-01 | AC-071 | AT-071 |
| FR-079 | Report catalogue and execution | 3 | — | report_runs, orders, enrollments, certificates | API-RPT-003, API-RPT-002, API-RPT-001 | UI-RPT-01 | AC-079 | AT-079 ; TS-068 |
| FR-080 | Async report exports (XLSX/CSV/PDF) | 3 | — | report_runs, arq_jobs | API-RPT-002, API-RPT-004 | UI-RPT-01 | AC-080 | AT-080 ; TS-068 |
| FR-081 | Saved report filter presets | 3 | — | saved_report_filters | API-RPT-006, API-RPT-008, API-RPT-009, API-RPT-005, API-RPT-007 | UI-RPT-01 | AC-081 | AT-081 |
| FR-082 | Email/password registration and login | 1 | — | users, user_sessions, refresh_tokens, login_attempts | API-IAM-002, API-IAM-001, API-IAM-004, API-IAM-005 | UI-AUT-02, UI-AUT-01, UI-IAM-04 | AC-082 | AT-082 ; TS-058, TS-059 |
| FR-083 | Account lockout and refresh reuse protection | 1 | — | users, refresh_tokens, login_attempts | API-IAM-001, API-IAM-004, API-IAM-016 | UI-AUT-01, UI-IAM-01 | AC-083 | AT-083 ; TS-058, TS-059 |
| FR-084 | Telegram Mini App HMAC authentication | 1 | BR-TGB-01 | users, telegram_links, user_sessions | API-IAM-003 | UI-AUT-01 | AC-084 | AT-084 ; TS-050, TS-051 |
| FR-085 | Multi-factor authentication (TOTP) | 1 | — | users | API-IAM-031, API-IAM-032, API-IAM-033, API-IAM-006 | UI-IAM-04, UI-AUT-01 | AC-085 | AT-085 |
| FR-086 | Password reset flow and profile endpoint | 1 | — | users | API-IAM-007, API-IAM-008, API-IAM-009 | UI-AUT-01, UI-AUT-03, UI-IAM-04 | AC-086 | AT-086 ; TS-070 |
| FR-087 | User administration and sessions | 1 | BR-SEC-01 | users, user_sessions | API-IAM-010, API-IAM-012, API-IAM-011, API-IAM-013, API-IAM-014, API-IAM-015, API-IAM-017, API-IAM-018, API-IAM-029, API-IAM-030 | UI-IAM-01 | AC-087 | AT-087 |
| FR-088 | Configurable RBAC roles and permissions | 1 | BR-SEC-01 | roles, permissions, role_permissions, user_roles | API-IAM-019, API-IAM-021, API-IAM-020, API-IAM-022, API-IAM-023, API-IAM-024, API-IAM-026, API-IAM-027, API-IAM-028, API-IAM-025 | UI-IAM-02 | AC-088 | AT-088 |
| FR-089 | Hash-chained audit log viewer and integrity check | 1 | BR-AUD-01 | audit_logs | API-IAM-034, API-IAM-035, API-IAM-036, API-IAM-037 | UI-IAM-03 | AC-089 | AT-089 ; TS-060 |
| FR-090 | Academy profile and operational settings | 1 | BR-VID-03 | academy_settings | API-ADM-001, API-ADM-002 | UI-ADM-01 | AC-090 | AT-090 |
| FR-091 | Currencies and effective-dated exchange rates | 1 | BR-ORD-02 | currencies, exchange_rates | API-ADM-003, API-ADM-004, API-ADM-005, API-ADM-006, API-ADM-008, API-ADM-007, API-ADM-009, API-ADM-010, API-ADM-011 | UI-ADM-01 | AC-091 | AT-091 ; TS-063 |
| FR-092 | Tax codes and numbering sequences | 1 | BR-ORD-03 | tax_codes, numbering_sequences | API-ADM-012, API-ADM-014, API-ADM-013, API-ADM-015, API-ADM-016, API-ADM-017, API-ADM-018, API-ADM-019, API-ADM-020 | UI-ADM-01 | AC-092 | AT-092 |
| FR-093 | Payment methods and integration adapters | 1 | BR-VID-02 | payment_methods, integration_configs | API-ADM-021, API-ADM-023, API-ADM-022, API-ADM-024, API-ADM-025, API-ADM-026, API-ADM-028, API-ADM-027, API-ADM-029, API-ADM-030, API-ADM-031, API-ADM-032 | UI-ADM-02 | AC-093 | AT-093 ; TS-029 |
| FR-094 | ARQ background jobs monitor | 1 | — | arq_jobs | API-ADM-033, API-ADM-034, API-ADM-035, API-ADM-036 | UI-ADM-03 | AC-094 | AT-094 |
| FR-095 | Bulk import jobs workflow | 1 | — | import_jobs | API-ADM-037, API-ADM-039, API-ADM-038, API-ADM-040, API-ADM-041, API-ADM-042 | UI-ADM-03 | AC-095 | AT-095 |
| FR-096 | Backups and service health checks | 1 | — | backup_runs | API-ADM-043, API-ADM-044, API-ADM-046, API-ADM-045, API-ADM-047, API-ADM-048 | UI-ADM-03 | AC-096 | AT-096 ; TS-069 |
| FR-097 | In-app notification inbox | 1 | — | notifications | API-NTF-001, API-NTF-002, API-NTF-003 | UI-NTF-01, UI-IAM-04 | AC-097 | AT-097 |
| FR-098 | Bilingual notification templates | 1 | — | notification_templates | API-NTF-004, API-NTF-006, API-NTF-005, API-NTF-007, API-NTF-008 | UI-NTF-01 | AC-098 | AT-098 |
| FR-099 | Outbound delivery log and retry | 1 | — | notification_deliveries | API-NTF-009, API-NTF-010 | UI-NTF-01 | AC-099 | AT-099 |
| FR-100 | Secure private file attachments | 1 | — | attachments | API-NTF-011, API-NTF-012, API-NTF-013, API-NTF-014 | UI-NTF-01, UI-ORD-02 | AC-100 | AT-100 |

[[LANDSCAPE_END]]
## Appendix C. Database Data Dictionary Catalogue

The complete column-level data dictionary is Section 10.2 (77 tables). This catalogue indexes every table with its module, kind, column count and the number of the subsection that defines it.

| Table | Module | Kind | Specific columns | Defined in | Description |
|---|---|---|---|---|---|
| users | M14 Identity, Users & RBAC | master | 15 | 10.2.55 | User identity for Admins, Instructors and Students (single-brand academy). |
| roles | M14 Identity, Users & RBAC | config | 4 | 10.2.56 | Named fine-grained RBAC role assigned to staff and portal users. |
| permissions | M14 Identity, Users & RBAC | global | 4 | 10.2.57 | Permission catalogue `<module>.<resource>:<letter>` seeded by migration. |
| role_permissions | M14 Identity, Users & RBAC | link | 2 | 10.2.58 | Grants a permission code to a role. |
| user_roles | M14 Identity, Users & RBAC | link | 3 | 10.2.59 | Assigns fine-grained RBAC roles to users with optional record scope. |
| user_sessions | M14 Identity, Users & RBAC | tenant | 6 | 10.2.60 | Active user login sessions across web, admin and Telegram Mini App. |
| refresh_tokens | M14 Identity, Users & RBAC | tenant | 5 | 10.2.61 | Rotating refresh tokens (SHA-256 hash stored only). |
| login_attempts | M14 Identity, Users & RBAC | ledger | 5 | 10.2.62 | Append-only record of authentication attempts for lockout and forensics. |
| audit_logs | M14 Identity, Users & RBAC | ledger | 10 | 10.2.63 | Append-only hash-chained audit trail of security and business events. |
| academy_settings | M15 Academy Settings & Platform Administration | config | 14 | 10.2.64 | Single-brand academy profile and operational parameters (single active row). |
| currencies | M15 Academy Settings & Platform Administration | global | 6 | 10.2.65 | Supported ISO 4217 currencies and rounding parameters. |
| exchange_rates | M15 Academy Settings & Platform Administration | config | 5 | 10.2.66 | Effective-dated USD-to-KHR exchange rates. |
| tax_codes | M15 Academy Settings & Platform Administration | config | 7 | 10.2.67 | Configurable tax codes (e.g. NT 0% education, VAT10 10% B2B). |
| numbering_sequences | M15 Academy Settings & Platform Administration | config | 4 | 10.2.68 | Atomic sequence counters for human-readable document numbers. |
| payment_methods | M15 Academy Settings & Platform Administration | config | 6 | 10.2.69 | Enabled payment methods (Bakong KHQR, Free, Manual Bank). |
| integration_configs | M15 Academy Settings & Platform Administration | config | 7 | 10.2.70 | Adapter settings for Video HLS, Bakong KHQR, Telegram, SMTP and S3. |
| arq_jobs | M15 Academy Settings & Platform Administration | ledger | 9 | 10.2.71 | Tracking ledger for ARQ asynchronous background jobs and daily crons. |
| import_jobs | M15 Academy Settings & Platform Administration | doc | 7 | 10.2.72 | Bulk XLSX/CSV import jobs (students, catalog, quiz questions). |
| backup_runs | M15 Academy Settings & Platform Administration | ledger | 6 | 10.2.73 | Automated PostgreSQL and MinIO backup and restore-test logs. |
| notifications | M16 Notifications, Templates & Files | tenant | 8 | 10.2.74 | In-app notification inbox for users. |
| notification_templates | M16 Notifications, Templates & Files | config | 7 | 10.2.75 | Bilingual templates for Email, Telegram, SMS and In-App alerts. |
| notification_deliveries | M16 Notifications, Templates & Files | ledger | 8 | 10.2.76 | Append-only outbound message delivery log across channels. |
| attachments | M16 Notifications, Templates & Files | tenant | 8 | 10.2.77 | Metadata for private and public files stored in MinIO/S3. |
| categories | M02 Course Catalog & Categories | master | 6 | 10.2.1 | Bilingual course catalog categories with display ordering. |
| courses | M02 Course Catalog & Categories | doc | 20 | 10.2.2 | Bilingual course master record with pricing, instructor assignment and publication state. |
| course_tags | M02 Course Catalog & Categories | master | 3 | 10.2.3 | Reusable bilingual tags for catalog discovery and filtering. |
| course_tag_links | M02 Course Catalog & Categories | link | 2 | 10.2.4 | Many-to-many join between courses and course_tags. |
| course_prerequisites | M02 Course Catalog & Categories | link | 2 | 10.2.5 | Optional prerequisite course dependencies. |
| course_reviews | M02 Course Catalog & Categories | tenant | 5 | 10.2.6 | Student course ratings and written reviews (moderated). |
| modules | M03 Curriculum & Course Builder | master | 4 | 10.2.7 | Ordered curriculum sections belonging to a course. |
| lessons | M03 Curriculum & Course Builder | master | 13 | 10.2.8 | Individual learning items inside a module (video, article, quiz, download). |
| lesson_resources | M03 Curriculum & Course Builder | master | 6 | 10.2.9 | Additional downloadable files and reference links attached to a lesson. |
| course_versions | M03 Curriculum & Course Builder | ledger | 4 | 10.2.10 | Immutable snapshot created each time a course is published. |
| media_assets | M04 Video Streaming & Media Management | master | 11 | 10.2.11 | Uploaded video, PDF, image and HLS package records stored in MinIO/S3. |
| video_transcode_jobs | M04 Video Streaming & Media Management | doc | 6 | 10.2.12 | Asynchronous HLS transcoding jobs via ARQ + FFmpeg or external provider. |
| video_playback_tokens | M04 Video Streaming & Media Management | ledger | 6 | 10.2.13 | Audit log of issued short-lived signed HLS playback URLs. |
| video_watch_events | M04 Video Streaming & Media Management | ledger | 7 | 10.2.14 | Periodic player telemetry for engagement analytics and drop-off heatmaps. |
| quizzes | M05 Quizzes & Assessments | master | 6 | 10.2.15 | Assessment configuration attached one-to-one with a quiz lesson. |
| quiz_questions | M05 Quizzes & Assessments | master | 8 | 10.2.16 | Bilingual multiple-choice questions for a quiz. |
| quiz_attempts | M05 Quizzes & Assessments | ledger | 10 | 10.2.17 | Recorded student quiz submission with server-calculated score. |
| quiz_attempt_answers | M05 Quizzes & Assessments | ledger | 4 | 10.2.18 | Normalized per-question grading rows for item analysis reports. |
| orders | M06 Orders, Pricing & Bakong KHQR Payments | doc | 13 | 10.2.19 | Course purchase orders supporting Bakong KHQR, free enroll and manual bank transfer. |
| order_items | M06 Orders, Pricing & Bakong KHQR Payments | line | 7 | 10.2.20 | Line-level order breakdown enabling future bundles or corporate seat packs. |
| coupons | M06 Orders, Pricing & Bakong KHQR Payments | master | 9 | 10.2.21 | Promotional discount codes with expiry and usage limits. |
| coupon_redemptions | M06 Orders, Pricing & Bakong KHQR Payments | link | 4 | 10.2.22 | Records each coupon redemption against a paid order. |
| khqr_transactions | M06 Orders, Pricing & Bakong KHQR Payments | ledger | 9 | 10.2.23 | Bakong KHQR payload generation, polling and webhook confirmation log. |
| bank_transfer_proofs | M06 Orders, Pricing & Bakong KHQR Payments | doc | 10 | 10.2.24 | Manual bank slip submissions awaiting Finance Officer verification. |
| refunds | M06 Orders, Pricing & Bakong KHQR Payments | doc | 7 | 10.2.25 | Order refund requests with approval workflow and accounting export reference. |
| enrollments | M07 Enrollments & Student Management | tenant | 8 | 10.2.26 | Active student access grant linking a user to a course. |
| student_profiles | M07 Enrollments & Student Management | master | 6 | 10.2.27 | Extended demographic and learning preferences for students. |
| enrollment_events | M07 Enrollments & Student Management | ledger | 4 | 10.2.28 | Append-only lifecycle events on enrollments (granted, completed, revoked). |
| cohort_groups | M07 Enrollments & Student Management | master | 4 | 10.2.29 | Optional structured learner batches (e.g. corporate or bootcamp cohorts). |
| cohort_members | M07 Enrollments & Student Management | link | 2 | 10.2.30 | Assigns enrolled students to a cohort group. |
| lesson_progress | M08 Learning Player, Progress & Study Streaks | tenant | 5 | 10.2.31 | Per-student watch progress and completion status for each lesson. |
| study_streak_logs | M08 Learning Player, Progress & Study Streaks | ledger | 5 | 10.2.32 | Daily study activity records per student (Asia/Phnom_Penh date). |
| lesson_notes | M08 Learning Player, Progress & Study Streaks | tenant | 4 | 10.2.33 | Private timestamped notes written by students inside the player. |
| lesson_bookmarks | M08 Learning Player, Progress & Study Streaks | link | 2 | 10.2.34 | Saved favorite lessons for quick return inside My Learning. |
| lesson_discussions | M08 Learning Player, Progress & Study Streaks | tenant | 5 | 10.2.35 | Q&A comments attached to a lesson between students and instructors. |
| certificates | M09 Certificates & Public QR Verification | doc | 10 | 10.2.36 | Verifiable bilingual PDF certificates issued asynchronously via ARQ. |
| certificate_templates | M09 Certificates & Public QR Verification | config | 7 | 10.2.37 | Configurable bilingual HTML/PDF certificate layout templates. |
| certificate_verifications | M09 Certificates & Public QR Verification | ledger | 4 | 10.2.38 | Public verification scan logs for employer authenticity analytics. |
| certificate_revocations | M09 Certificates & Public QR Verification | ledger | 3 | 10.2.39 | Immutable record of certificate revocations with reason. |
| telegram_links | M10 Telegram Bot & Mini App Integration | tenant | 6 | 10.2.40 | Verified link between an ELMS user and a Telegram chat account. |
| telegram_webhook_events | M10 Telegram Bot & Mini App Integration | ledger | 4 | 10.2.41 | Append-only deduplicated Telegram Bot webhook updates. |
| telegram_bot_commands | M10 Telegram Bot & Mini App Integration | config | 4 | 10.2.42 | Registered bot commands and bilingual descriptions. |
| study_reminder_schedules | M10 Telegram Bot & Mini App Integration | tenant | 5 | 10.2.43 | Daily ARQ reminder dispatch records preventing duplicate nudges. |
| instructor_profiles | M11 Instructor Management & Payouts | master | 8 | 10.2.44 | Extended bio, credentials and payout terms for assigned instructors. |
| course_instructors | M11 Instructor Management & Payouts | link | 4 | 10.2.45 | Co-instructor assignments and optional split percentages per course. |
| instructor_payouts | M11 Instructor Management & Payouts | doc | 9 | 10.2.46 | Monthly instructor payout batch header (optional module). |
| instructor_payout_items | M11 Instructor Management & Payouts | line | 4 | 10.2.47 | Order-level revenue attribution lines for an instructor payout batch. |
| announcements | M12 Student Engagement & Announcements | doc | 7 | 10.2.48 | Broadcast announcements scoped to all students or one course. |
| announcement_reads | M12 Student Engagement & Announcements | link | 2 | 10.2.49 | Read receipt tracking per student and announcement. |
| course_faqs | M12 Student Engagement & Announcements | master | 6 | 10.2.50 | Bilingual frequently asked questions displayed on course detail pages. |
| support_tickets | M12 Student Engagement & Announcements | doc | 6 | 10.2.51 | Student support tickets (payment issues, technical help, certificates). |
| support_ticket_messages | M12 Student Engagement & Announcements | ledger | 4 | 10.2.52 | Threaded conversation messages inside a support ticket. |
| report_runs | M13 Reports & Learning Analytics | ledger | 7 | 10.2.53 | History of executed analytical reports and exported files. |
| saved_report_filters | M13 Reports & Learning Analytics | config | 4 | 10.2.54 | User-saved filter presets for recurring analytics views. |

## Appendix D. API Endpoint Inventory

The API exposes 320 endpoints across 67 resources. The table summarizes endpoints per module; full specifications are in Section 15.

| Module | Resources | Endpoints | ID range | Idempotent endpoints |
|---|---|---|---|---|
| M01 Dashboard & Analytics Overview | dashboard | 5 | API-DSH-001 – API-DSH-005 | 0 |
| M02 Course Catalog & Categories | categories, catalog, tags, reviews | 19 | API-CAT-001 – API-CAT-019 | 0 |
| M03 Curriculum & Course Builder | courses, modules, lessons, resources, versions | 28 | API-CUR-001 – API-CUR-028 | 1 |
| M04 Video Streaming & Media Management | assets, transcode_jobs, stream | 12 | API-VID-001 – API-VID-012 | 1 |
| M05 Quizzes & Assessments | quizzes, questions, attempts | 18 | API-QIZ-001 – API-QIZ-018 | 2 |
| M06 Orders, Pricing & Bakong KHQR Payments | orders, khqr, proofs, refunds, coupons | 30 | API-ORD-001 – API-ORD-030 | 7 |
| M07 Enrollments & Student Management | enrollments, students, cohorts | 17 | API-ENR-001 – API-ENR-017 | 1 |
| M08 Learning Player, Progress & Study Streaks | my_learning, progress, notes, bookmarks, discussions | 19 | API-LRN-001 – API-LRN-019 | 0 |
| M09 Certificates & Public QR Verification | certificates, verify, templates | 15 | API-CRT-001 – API-CRT-015 | 2 |
| M10 Telegram Bot & Mini App Integration | webhook, links, commands, reminders | 11 | API-TGB-001 – API-TGB-011 | 1 |
| M11 Instructor Management & Payouts | profiles, assignments, payouts | 17 | API-INS-001 – API-INS-017 | 2 |
| M12 Student Engagement & Announcements | announcements, faqs, tickets | 21 | API-COM-001 – API-COM-021 | 0 |
| M13 Reports & Learning Analytics | reports, filters | 9 | API-RPT-001 – API-RPT-009 | 0 |
| M14 Identity, Users & RBAC | auth, users, roles, permissions, user_roles, sessions, mfa, audit_logs | 37 | API-IAM-001 – API-IAM-037 | 0 |
| M15 Academy Settings & Platform Administration | settings, currencies, exchange_rates, tax_codes, numbering, payment_methods, integrations, jobs, imports, backups, health | 48 | API-ADM-001 – API-ADM-048 | 2 |
| M16 Notifications, Templates & Files | notifications, templates, deliveries, attachments | 14 | API-NTF-001 – API-NTF-014 | 0 |

## Appendix E. UI Screen Inventory and Navigation Map

The sidebar hierarchy, screen inventory and routes are specified in Sections 14.1 and 14.3. The table below groups screens by top-level navigation entry.

| Navigation group | Screens |
|---|---|
| Login | Login (UI-AUT-01) |
| Register | Register (UI-AUT-02) |
| Reset password | Reset password (UI-AUT-03) |
| Admin | Dashboard (UI-DSH-01); Categories (UI-CAT-03); Course Tags & Reviews (UI-CAT-04); Course Builder (UI-CUR-01); Detail (UI-CUR-02); Media Library (UI-VID-01); Quiz Editor (UI-QIZ-01); Quiz Attempts (UI-QIZ-03); Orders & Payments (UI-ORD-01); Bank Transfer Proofs (UI-ORD-02); Refunds (UI-ORD-03); Coupons (UI-ORD-04); Students & Enrollments (UI-ENR-01); Certificates (UI-CRT-01); Certificate Templates (UI-CRT-03); Telegram Bot (UI-TGB-01); Instructors (UI-INS-01); Instructor Payouts (UI-INS-02); Announcements & FAQs (UI-COM-01); Support Tickets (UI-COM-02); Reports & Analytics (UI-RPT-01); Users & Sessions (UI-IAM-01); Roles & Permissions (UI-IAM-02); Audit Logs (UI-IAM-03); General (UI-ADM-01); Integrations (UI-ADM-02); Ops & Jobs (UI-ADM-03); Notifications & Templates (UI-NTF-01) |
| Web | Catalog & Landing (UI-CAT-01); Course Detail & KHQR (UI-CAT-02); Learning Player (UI-LRN-01); Interactive Quiz Runner (UI-QIZ-02); My Learning (Mini App) (UI-LRN-02); Verify Certificate (UI-CRT-02); Student Help & Tickets (UI-COM-03); Profile & Settings (UI-IAM-04) |

## Appendix F. Accounting Export Mapping and Debit/Credit Examples

The ELMS is an operational e-learning platform and does not keep a general ledger. It exports a daily, balanced journal summary (CSV/XLSX or API, Section 21) for import into the academy accounting system (e.g. ICT BMC ERP). The mapping below uses a sample chart of accounts (to be replaced by the academy approved accounts in Settings) and illustrative amounts in USD; every example balances and is verified programmatically. Each event runs in one database transaction (Section 10.4).

**Sample account mapping**

| Code | Account | Type | Normal balance | Group |
|---|---|---|---|---|
| 1120 | Bank - USD (ABA/ACLEDA) | asset | DR | No |
| 1130 | Bakong KHQR Clearing | asset | DR | No |
| 1200 | Accounts Receivable - Corporate | asset | DR | No |
| 2100 | Instructor Payouts Payable | liability | CR | No |
| 2200 | VAT Output Payable | liability | CR | No |
| 4100 | Course Tuition Revenue (NT) | revenue | CR | No |
| 4200 | Corporate Training Revenue (Taxable) | revenue | CR | No |
| 4800 | Promotional Coupon Discounts | revenue | DR | No |
| 4900 | Tuition Refunds & Returns | revenue | DR | No |
| 5200 | Instructor Revenue Share Expense | expense | DR | No |
| 6400 | Payment Gateway / Bank Fees | expense | DR | No |
| 6890 | KHR Rounding Differences | expense | DR | No |

| Example | Transaction | Trigger and transaction boundary | Debit | Credit | Balanced | Notes |
|---|---|---|---|---|---|---|
| EX-01 | Paid course purchase via Bakong KHQR (CRS-001) | ord.khqr.webhook — order paid + enrollment unlock in one transaction | 1130 Bakong KHQR Clearing 49.00 | 4100 Course Tuition Revenue (NT) 49.00 | Yes | USD 49.00 (KHR 200,900 at 4,100), NT 0% educational exempt. |
| EX-02 | KHQR purchase with 15% coupon KHMER15 | ord.khqr.webhook — coupon redemption logged atomically | 1130 Bakong KHQR Clearing 41.65; 4800 Promotional Coupon Discounts 7.35 | 4100 Course Tuition Revenue (NT) 49.00 | Yes | Gross 49.00 − 15% discount 7.35 = net USD 41.65 (KHR 170,800 rounded; +35 KHR diff). |
| EX-03 | KHR rounding difference adjustment (USD equiv) | Daily batch settlement export | 1130 Bakong KHQR Clearing 0.01 | 6890 KHR Rounding Differences 0.01 | Yes | Illustrative rounded gain: +35 KHR ÷ 4,100 ≈ USD 0.01. |
| EX-04 | Bakong KHQR settlement with bank fee (0.5%) | Bank statement settlement import | 1120 Bank - USD (ABA/ACLEDA) 48.75; 6400 Payment Gateway / Bank Fees 0.25 | 1130 Bakong KHQR Clearing 49.00 | Yes | Illustrative 0.5% clearing fee = round(49.00 × 0.005, 2) = 0.25. |
| EX-05 | Manual bank transfer approved (ABA) | ord.proofs.approve — proof approved + enrollment unlocked | 1120 Bank - USD (ABA/ACLEDA) 35.00 | 4100 Course Tuition Revenue (NT) 35.00 | Yes | CRS-003 Data Analytics (USD 35.00 = KHR 143,500). |
| EX-06 | B2B corporate training order (VAT10 exclusive) | ord.orders.checkout / confirm — corporate invoice | 1200 Accounts Receivable - Corporate 132.00 | 4200 Corporate Training Revenue (Taxable) 120.00; 2200 VAT Output Payable 12.00 | Yes | Net 120.00 + 10% VAT 12.00 = USD 132.00 (KHR 541,200). |
| EX-07 | Corporate receivable collected by bank | Manual bank receipt recorded | 1120 Bank - USD (ABA/ACLEDA) 132.00 | 1200 Accounts Receivable - Corporate 132.00 | Yes | Clears B2B receivable balance. |
| EX-08 | Full course refund processed | ord.refunds.process — order refunded + enrollment revoked | 4900 Tuition Refunds & Returns 49.00 | 1120 Bank - USD (ABA/ACLEDA) 49.00 | Yes | CRS-001 refund paid back via bank transfer. |
| EX-09 | Partial goodwill refund (access retained) | ord.refunds.process (revoke_enrollment = FALSE) | 4900 Tuition Refunds & Returns 10.00 | 1120 Bank - USD (ABA/ACLEDA) 10.00 | Yes | Approved by Finance Officer with reason. |
| EX-10 | Monthly instructor payout accrual (30% share) | ins.payouts.approve (M11 optional) | 5200 Instructor Revenue Share Expense 157.29 | 2100 Instructor Payouts Payable 157.29 | Yes | Net sales: 10×49.00 + 2×41.65 − 1×49.00 = 524.30 × 30% = 157.29. |
| EX-11 | Instructor payout settled by bank transfer | ins.payouts.pay (M11 optional) | 2100 Instructor Payouts Payable 157.29 | 1120 Bank - USD (ABA/ACLEDA) 157.29 | Yes | Bank transfer reference saved on payout header. |
| EX-12 | Coupon-discounted CRS-003 purchase via KHQR | ord.khqr.webhook | 1130 Bakong KHQR Clearing 29.75; 4800 Promotional Coupon Discounts 5.25 | 4100 Course Tuition Revenue (NT) 35.00 | Yes | USD 35.00 − 15% (5.25) = net USD 29.75. |

**Export controls.** Each exported line carries source type, source ID and event key so the accounting system rejects duplicates; an export batch is generated only when debits equal credits; exported days are locked unless a Super Admin re-opens the batch with a mandatory reason; refunds and corrections are exported as reversing/contra lines on the transaction date.

## Appendix G. Document Numbering Conventions

Document and certificate numbers are allocated atomically from `numbering_sequences` via `SELECT ... FOR UPDATE` inside the business transaction. Pattern tokens: `{DT}` type code, `{YYYY}` calendar year, `{SEQ:n}` zero-padded sequence.

| Document / Entity | Type Code | Default Pattern | Example | Allocated At |
|---|---|---|---|---|
| Course Order | ORD | `{DT}-{YYYY}-{SEQ:6}` | `ORD-2026-000105` | Checkout creation |
| Certificate | CRT | `ELMS-{YYYY}-{SEQ:6}` | `ELMS-2026-000142` | Completion gate (queued) |
| Refund | RFD | `{DT}-{YYYY}-{SEQ:5}` | `RFD-2026-00012` | Refund creation |
| Instructor Payout Batch | PAY | `{DT}-{YYYY}-{SEQ:5}` | `PAY-2026-00004` | Batch calculation |
| Support Ticket | TKT | `{DT}-{YYYY}-{SEQ:6}` | `TKT-2026-000310` | Ticket creation |
| Course Code (internal) | CRS | `{DT}-{SEQ:3}` | `CRS-001` | Optional manual/auto code |

## Appendix H. Business Document Status Transitions

Allowed transitions for every document table. Any other transition returns 409 INVALID_STATE. The `status` CHECK constraint of each table lists exactly these states.

| Document table | Module | Allowed transitions |
|---|---|---|
| import_jobs | M15 Academy Settings & Platform Administration | uploaded → validated → committed; uploaded/validated → failed; uploaded/validated → cancelled |
| courses | M02 Course Catalog & Categories | draft → published → archived; published → draft (unpublish for revision); archived → draft (restore) |
| video_transcode_jobs | M04 Video Streaming & Media Management | queued → processing → ready; processing → failed; failed → queued (retry) |
| orders | M06 Orders, Pricing & Bakong KHQR Payments | pending → paid → refunded; pending → failed; failed → pending (retry payment) |
| bank_transfer_proofs | M06 Orders, Pricing & Bakong KHQR Payments | pending → approved; pending → rejected |
| refunds | M06 Orders, Pricing & Bakong KHQR Payments | draft → approved → processed; draft → rejected; draft/approved → cancelled |
| certificates | M09 Certificates & Public QR Verification | queued → issued → revoked |
| instructor_payouts | M11 Instructor Management & Payouts | draft → approved → paid; draft → cancelled |
| announcements | M12 Student Engagement & Announcements | draft → scheduled → published → archived; draft → published; scheduled → draft (unschedule) |
| support_tickets | M12 Student Engagement & Announcements | open → in_progress → resolved → closed; resolved → in_progress (reopen) |

[[FIG:st_course|Course Status Transitions]]
[[FIG:st_order|Order Status Transitions]]
[[FIG:st_certificate|Certificate Status Transitions]]
## Appendix I. Sample Business Data and Transaction Scenarios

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

## Appendix J. Environment Variable and Configuration Specifications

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

## Appendix K. Business Document Templates

Standard bilingual templates rendered by the backend (all embed `Noto Sans Khmer`):

1. **Bilingual Course Completion Certificate (A4 Landscape PDF):** Academy seal & logo, "Certificate of Completion / វិញ្ញាបនបត្របញ្ជាក់ការបញ្ចប់ការសិក្សា", frozen student name, EN & KH course titles, completion date, signatory title/signature, unique `certificate_code` (e.g. `ELMS-2026-000142`), and crisp **QR code** encoding `/en/verify/ELMS-2026-000142`.
2. **Dual-Currency Payment Receipt (A4 / Mobile PDF):** Order no., payment method (`khqr` / `manual_bank` / `free`), `khqr_ref`, course title EN/KH, subtotal USD, coupon discount, tax code/amount, total USD & rounded KHR equivalent, locked exchange rate, and payment timestamp (`Asia/Phnom_Penh`).
3. **Telegram Bilingual Message Templates:** Welcome Enrollment alert (course title + Mini App Learn Now button), Quiz Score Alert (score %, pass/fail, next step), Certificate Ready Alert (code + PDF download & verify links), and Daily Study-Streak Nudge (current streak days + direct link to next unfinished lesson).
4. **Instructor Payout Statement (Optional M11, A4 PDF):** Period dates, itemized paid/refunded orders, net sales USD, revenue share %, payout amount USD/KHR, bank transfer reference.

## Appendix L. Data Migration and Reconciliation Plan

Because ELMS is a greenfield single-brand platform, Phase 1 focuses on reproducible seed data and optional CSV/XLSX onboarding of legacy learners:

1. **Initial Database Bootstrap:** `alembic upgrade head` creates all tables, indexes, and constraints; `python -m app.seed` seeds the 7 RBAC roles, permission catalogue, USD/KHR currencies, exchange rate (`4100`), `NT`/`VAT10` tax codes, numbering sequences, 1 admin, 1 instructor, 1 student, 2 bilingual sample courses, modules/lessons, and 1 quiz.
2. **Optional Legacy Student Import:** Existing Telegram/spreadsheet learners import via `Admin › Settings › Ops & Jobs` (`import_jobs`) with Cambodian phone normalization (`+855...`), email deduplication, validation preview, and atomic commit.
3. **Reconciliation Check:** After import or initial load, verify `courses.enrolled_count == COUNT(active/completed enrollments)`, `orders` header sums match `order_items`, and `audit_logs` SHA-256 hash chain passes.

## Appendix M. Outstanding Stakeholder Decisions and Assumptions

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

## Appendix N. Requirements Coverage Summary and Quality Control Report

### N.1 Coverage Summary (actual counts generated from the registry)

| Item | Count |
|---|---|
| Modules | 16 |
| Functional requirements (total) | 100 |
| — Mandatory | 89 |
| — Optional | 11 |
| Business rules | 32 |
| Non-functional requirements | 45 |
| Security requirements | 32 |
| Localization requirements | 14 |
| Database tables | 77 |
| Database columns (table-specific) | 487 |
| API resources | 67 |
| API endpoints | 320 |
| Permission codes | 216 |
| Roles | 7 |
| UI screens | 39 |
| Wireframes | 14 |
| Business workflows | 15 |
| Reports | 24 |
| Acceptance criteria (FR + NFR + SEC) | 177 |
| Given-When-Then test scenarios | 72 |
| Acceptance test cases (AT, one per FR) | 100 |
| Accounting export examples (all balanced) | 12 |
| Integration requirements | 9 |
| Diagrams (rendered) | 43 |
| Mandatory FRs with explicit GWT scenarios | 48 |
| Mandatory FRs without a UI screen (backend-only) | 1 |

### N.2 Internal Consistency Checks

The checks below were executed automatically by the document generator before export. "FAIL" items, if any, are listed with detail and are tracked in Appendix M.

| Check | Result | Detail |
|---|---|---|
| Line parent defined (2 items) | Pass |  |
| All foreign keys reference defined tables | Pass |  |
| No FLOAT/DOUBLE/REAL types in data dictionary | Pass |  |
| Monetary columns use exact NUMERIC types | Pass |  |
| Every document table has defined status transitions (Appendix H) | Pass |  |
| State diagram st_course uses only statuses defined for courses | Pass |  |
| State diagram st_order uses only statuses defined for orders | Pass |  |
| State diagram st_certificate uses only statuses defined for certificates | Pass |  |
| Resource table exists (67 items) | Pass |  |
| Every API permission code is granted to at least one role in the matrix | Pass |  |
| Business rule IDs unique | Pass | 32 rules |
| All API references in FRs resolve to defined endpoints | Pass | [] |
| All table references in FRs exist in the data dictionary | Pass | [] |
| All business-rule references in FRs exist | Pass | [] |
| FR IDs unique and sequential | Pass |  |
| All mandatory FRs use "The system shall" | Pass |  |
| All 16 modules have functional requirements | Pass |  |
| Every UI screen maps to at least one backend endpoint | Pass |  |
| All test-scenario traces resolve to endpoints or business rules | Pass | [] |
| Workflow WF-01 API references resolve | Pass |  |
| Workflow WF-01 traces to at least one FR | Pass |  |
| Workflow WF-02 API references resolve | Pass |  |
| Workflow WF-02 traces to at least one FR | Pass |  |
| Workflow WF-03 API references resolve | Pass |  |
| Workflow WF-03 traces to at least one FR | Pass |  |
| Workflow WF-04 API references resolve | Pass |  |
| Workflow WF-04 traces to at least one FR | Pass |  |
| Workflow WF-05 API references resolve | Pass |  |
| Workflow WF-05 traces to at least one FR | Pass |  |
| Workflow WF-06 API references resolve | Pass |  |
| Workflow WF-06 traces to at least one FR | Pass |  |
| Workflow WF-07 API references resolve | Pass |  |
| Workflow WF-07 traces to at least one FR | Pass |  |
| Workflow WF-08 API references resolve | Pass |  |
| Workflow WF-08 traces to at least one FR | Pass |  |
| Workflow WF-09 API references resolve | Pass |  |
| Workflow WF-09 traces to at least one FR | Pass |  |
| Workflow WF-10 API references resolve | Pass |  |
| Workflow WF-10 traces to at least one FR | Pass |  |
| Workflow WF-11 API references resolve | Pass |  |
| Workflow WF-11 traces to at least one FR | Pass |  |
| Workflow WF-12 API references resolve | Pass |  |
| Workflow WF-12 traces to at least one FR | Pass |  |
| Workflow WF-13 API references resolve | Pass |  |
| Workflow WF-13 traces to at least one FR | Pass |  |
| Workflow WF-14 API references resolve | Pass |  |
| Workflow WF-14 traces to at least one FR | Pass |  |
| Workflow WF-15 API references resolve | Pass |  |
| Workflow WF-15 traces to at least one FR | Pass |  |
| All accounting export examples are balanced (Σ debit = Σ credit) | Pass | 12 examples checked |
| Every table appears in at least one module ERD | Pass |  |
| All ERD entities are defined tables | Pass |  |
| Every table appears exactly once in Section 10.2 | Pass |  |
| All report source tables are defined | Pass | [] |
| Every mandatory FR has an acceptance criterion | Pass |  |
| Every mandatory FR has an acceptance test case (AT) in the RTM | Pass | 89 AT cases |
| Every business rule is referenced by at least one FR or test | Pass |  |
| Every FR ID referenced in the document exists | Pass |  |
| Every API ID referenced in the document exists | Pass |  |
| Every business rule ID referenced in the document exists | Pass |  |
| Every UI screen ID referenced exists | Pass |  |
| Every test scenario ID referenced exists | Pass |  |
| Declared coverage counts equal registry counts | Pass | FR 100, BR 32, tables 77, endpoints 320, screens 39, workflows 15, reports 24, TS 72 |

### N.3 Backend-Only Requirements

These mandatory requirements have no dedicated screen because they are enforced in the backend or by infrastructure; they are verified through API and integration tests: FR-043.

## Appendix O. Mermaid Diagram Source

The rendered figures in this document were produced from the Mermaid definitions below. Keep them under version control with the requirement registry and re-render when the specification changes. Wireframes are produced from HTML mock-ups and are not Mermaid diagrams.

### O.context — System context of the E-Learning Management System

```mermaid
flowchart LR
  subgraph Users["Academy users"]
    U1["Admins & Finance Officers"]
    U2["Assigned Instructors"]
    U3["Students (Mobile Web & Desktop)"]
    U4["Employers / Verifiers"]
  end
  ELMS["ICT BMC E-Learning Platform (ELMS)<br/>frontend-admin · frontend-web · backend"]
  U1 --> ELMS
  U2 --> ELMS
  U3 --> ELMS
  U4 -- "QR scan / verify link" --> ELMS
  ELMS <--> KHQR["Bakong KHQR / Banks"]
  ELMS <--> TG["Telegram Bot API & Mini App"]
  ELMS --> VID["HLS Adapter<br/>(MinIO+FFmpeg / Cloudflare / Bunny)"]
  ELMS --> MAIL["SMTP / Email Service"]
  ELMS -- "daily journal export" --> ACC["Accounting System<br/>(e.g. ICT BMC ERP)"]
```

### O.modules — Module dependency map

```mermaid
flowchart TB
  IAM["M14 IAM & RBAC"] --> ADM["M15 Academy Settings"]
  ADM --> CAT["M02 Catalog & Categories"]
  CAT --> CUR["M03 Curriculum Builder"]
  VID["M04 Video Streaming"] --> CUR
  CUR --> QIZ["M05 Quizzes"]
  CAT --> ORD["M06 Orders & KHQR"]
  ORD --> ENR["M07 Enrollments"]
  CUR --> LRN["M08 Learning & Streaks"]
  QIZ --> LRN
  ENR --> LRN
  LRN --> CRT["M09 Certificates & QR"]
  CRT --> TGB["M10 Telegram Bot & Mini App"]
  ENR --> TGB
  INS["M11 Instructors & Payouts"] -.-> CAT
  INS -.-> ORD
  COM["M12 Engagement & Tickets"] -.-> ENR
  ORD --> RPT["M13 Reports"]
  ENR --> RPT
  LRN --> RPT
  CRT --> RPT
  RPT --> DSH["M01 Dashboard"]
  NTF["M16 Notifications & Files"] -.-> ORD
  NTF -.-> CRT
  NTF -.-> TGB
```

### O.erd_core — Conceptual ERD of core entities

```mermaid
erDiagram
    categories ||--o{ courses : ""
    users ||--o{ courses : ""
    courses ||--o{ modules : ""
    modules ||--o{ lessons : ""
    media_assets |o--o{ lessons : ""
    courses |o--o{ media_assets : ""
    lessons ||--o{ quizzes : ""
    quizzes ||--o{ quiz_questions : ""
    users ||--o{ quiz_attempts : ""
    quizzes ||--o{ quiz_attempts : ""
    users ||--o{ orders : ""
    courses ||--o{ orders : ""
    orders ||--o{ khqr_transactions : ""
    users ||--o{ enrollments : ""
    courses ||--o{ enrollments : ""
    orders |o--o{ enrollments : ""
    users ||--o{ lesson_progress : ""
    lessons ||--o{ lesson_progress : ""
    users ||--o{ certificates : ""
    courses ||--o{ certificates : ""
    users ||--o{ telegram_links : ""
```

### O.erd_02 — ERD — Identity, access and administration

```mermaid
erDiagram
    roles ||--o{ role_permissions : ""
    permissions ||--o{ role_permissions : ""
    users ||--o{ user_roles : ""
    roles ||--o{ user_roles : ""
    users ||--o{ user_sessions : ""
    user_sessions ||--o{ refresh_tokens : ""
    users |o--o{ audit_logs : ""
    currencies ||--o{ academy_settings : ""
    currencies ||--o{ academy_settings : ""
    currencies ||--o{ exchange_rates : ""
    currencies ||--o{ exchange_rates : ""
```

### O.erd_03 — ERD — Catalog, curriculum and reviews

```mermaid
erDiagram
    categories ||--o{ courses : ""
    users ||--o{ courses : ""
    courses ||--o{ course_tag_links : ""
    course_tags ||--o{ course_tag_links : ""
    courses ||--o{ course_prerequisites : ""
    courses ||--o{ course_prerequisites : ""
    courses ||--o{ course_reviews : ""
    users ||--o{ course_reviews : ""
    courses ||--o{ modules : ""
    modules ||--o{ lessons : ""
    lessons ||--o{ lesson_resources : ""
    courses ||--o{ course_versions : ""
    users ||--o{ course_versions : ""
```

### O.erd_04 — ERD — Video streaming and quizzes

```mermaid
erDiagram
    media_assets |o--o{ lessons : ""
    media_assets ||--o{ video_transcode_jobs : ""
    users |o--o{ video_playback_tokens : ""
    lessons ||--o{ video_playback_tokens : ""
    users ||--o{ video_watch_events : ""
    lessons ||--o{ video_watch_events : ""
    lessons ||--o{ quizzes : ""
    quizzes ||--o{ quiz_questions : ""
    users ||--o{ quiz_attempts : ""
    quizzes ||--o{ quiz_attempts : ""
    quiz_attempts ||--o{ quiz_attempt_answers : ""
    quiz_questions ||--o{ quiz_attempt_answers : ""
```

### O.erd_05 — ERD — Orders, pricing and Bakong KHQR payments

```mermaid
erDiagram
    users ||--o{ courses : ""
    tax_codes |o--o{ courses : ""
    users ||--o{ orders : ""
    courses ||--o{ orders : ""
    coupons |o--o{ orders : ""
    courses ||--o{ order_items : ""
    tax_codes |o--o{ order_items : ""
    orders ||--|{ order_items : "has lines"
    courses |o--o{ coupons : ""
    coupons ||--o{ coupon_redemptions : ""
    orders ||--o{ coupon_redemptions : ""
    users ||--o{ coupon_redemptions : ""
    orders ||--o{ khqr_transactions : ""
    orders ||--o{ bank_transfer_proofs : ""
    users ||--o{ bank_transfer_proofs : ""
    users |o--o{ bank_transfer_proofs : ""
    orders ||--o{ refunds : ""
    users |o--o{ refunds : ""
```

### O.erd_06 — ERD — Enrollments, learning player and streaks

```mermaid
erDiagram
    users ||--o{ courses : ""
    users ||--o{ orders : ""
    courses ||--o{ orders : ""
    users ||--o{ enrollments : ""
    courses ||--o{ enrollments : ""
    orders |o--o{ enrollments : ""
    users ||--o{ student_profiles : ""
    enrollments ||--o{ enrollment_events : ""
    users |o--o{ enrollment_events : ""
    courses ||--o{ cohort_groups : ""
    cohort_groups ||--o{ cohort_members : ""
    users ||--o{ cohort_members : ""
    users ||--o{ lesson_progress : ""
    lessons ||--o{ lesson_progress : ""
    users ||--o{ study_streak_logs : ""
    users ||--o{ lesson_notes : ""
    lessons ||--o{ lesson_notes : ""
    users ||--o{ lesson_bookmarks : ""
    lessons ||--o{ lesson_bookmarks : ""
    lessons ||--o{ lesson_discussions : ""
    users ||--o{ lesson_discussions : ""
```

### O.erd_07 — ERD — Certificates and Telegram integration

```mermaid
erDiagram
    users ||--o{ courses : ""
    users ||--o{ certificates : ""
    courses ||--o{ certificates : ""
    certificate_templates |o--o{ certificates : ""
    certificates ||--o{ certificate_verifications : ""
    certificates ||--o{ certificate_revocations : ""
    users ||--o{ certificate_revocations : ""
    users ||--o{ telegram_links : ""
    users ||--o{ study_reminder_schedules : ""
```

### O.erd_08 — ERD — Instructors, engagement and reporting

```mermaid
erDiagram
    users ||--o{ courses : ""
    users ||--o{ orders : ""
    courses ||--o{ orders : ""
    users ||--o{ instructor_profiles : ""
    courses ||--o{ course_instructors : ""
    users ||--o{ course_instructors : ""
    users ||--o{ instructor_payouts : ""
    orders ||--o{ instructor_payout_items : ""
    courses ||--o{ instructor_payout_items : ""
    instructor_payouts ||--|{ instructor_payout_items : "has lines"
    courses |o--o{ announcements : ""
    announcements ||--o{ announcement_reads : ""
    users ||--o{ announcement_reads : ""
    courses ||--o{ course_faqs : ""
    users ||--o{ support_tickets : ""
    users |o--o{ support_tickets : ""
    support_tickets ||--o{ support_ticket_messages : ""
    users ||--o{ support_ticket_messages : ""
    users ||--o{ report_runs : ""
    users ||--o{ saved_report_filters : ""
```

### O.erd_09 — ERD — Notifications, templates and files

```mermaid
erDiagram
    users ||--o{ notifications : ""
    users |o--o{ notification_deliveries : ""
```

### O.three_tier — Three-tier architecture with modular monolith backend

```mermaid
flowchart TB
  subgraph T1["Presentation tier (Next.js App Router)"]
    ADM["frontend-admin/<br/>Admin & Instructor Console<br/>EN/KH · shadcn/ui · Recharts"]
    WEB["frontend-web/<br/>Student Portal & Telegram Mini App<br/>Mobile-first · HLS.js · Noto Sans Khmer"]
  end
  subgraph T2["Application tier (backend/)"]
    NG["Nginx Reverse Proxy & TLS"]
    API["FastAPI REST API (/api/v1)<br/>JWT · RBAC · Pydantic v2"]
    SVC["Domain Services<br/>payment · video · progress · certificate · telegram"]
    ARQ["ARQ Background Worker & Cron<br/>PDF certs · FFmpeg HLS · daily nudges"]
  end
  subgraph T3["Data & Storage tier"]
    PG[("PostgreSQL 16+")]
    RD[("Redis 7 (Cache, Rate Limit, ARQ Queue)")]
    S3[("MinIO / S3 (Videos, HLS, PDFs, Slips)")]
  end
  ADM --> NG
  WEB --> NG
  NG --> API
  API --> SVC
  SVC --> PG
  SVC --> RD
  SVC --> S3
  ARQ --> PG
  ARQ --> RD
  ARQ --> S3
```

### O.deploy — Docker deployment architecture

```mermaid
flowchart LR
  subgraph Host["Docker Host (Single Server or Cloud VM)"]
    NG["nginx :80/:443"]
    FA["frontend-admin :3001"]
    FW["frontend-web :3000"]
    API["backend (FastAPI) :8000"]
    WK["arq-worker"]
    PG[("postgres :5432")]
    RD[("redis :6379")]
    MN[("minio :9000/:9001")]
  end
  Internet(("Users / Telegram / Bakong")) --> NG
  NG --> FA
  NG --> FW
  NG --> API
  API --> PG
  API --> RD
  API --> MN
  WK --> PG
  WK --> RD
  WK --> MN
  PG --> OFF[("Off-site Encrypted Backups")]
```

### O.auth — Authentication and token sequence

```mermaid
sequenceDiagram
  autonumber
  participant C as Client (Admin / Web / Mini App)
  participant A as FastAPI /api/v1/auth
  participant D as PostgreSQL
  alt Email & Password
    C->>A: POST /auth/login (email, password)
    A->>D: Check lockout, verify Argon2id hash
    opt Privileged role MFA enabled
      A-->>C: 200 mfa_required + challenge
      C->>A: POST /auth/mfa-verify (TOTP)
    end
  else Telegram Mini App
    C->>A: POST /auth/telegram-login (initData)
    A->>A: Verify HMAC-SHA256 & auth_date <= 300 s
    A->>D: Find or provision student user by telegram_user_id
  end
  A->>D: Insert user_sessions, hashed refresh_token, audit_logs
  A-->>C: Access JWT (15 min) + HttpOnly refresh cookie
  Note over C,A: Rotating refresh token reuse revokes the whole family
```

### O.posting — Bakong KHQR Atomic Unlock Transaction Sequence

```mermaid
sequenceDiagram
  autonumber
  participant S as Student (frontend-web)
  participant API as FastAPI Payment Router
  participant PS as payment_service.py
  participant DB as PostgreSQL
  participant TG as ARQ / telegram_service.py
  S->>API: POST /orders/checkout (course_id, coupon)
  API->>PS: create_order() — Decimal USD/KHR calculation
  PS->>DB: INSERT orders (pending) & khqr_transactions
  API-->>S: 201 order + EMVCo KHQR payload
  Note over S,API: Student pays via Bakong app or clicks Simulate Paid (sandbox)
  API->>PS: handle_khqr_webhook(khqr_ref, amount, signature)
  PS->>DB: BEGIN, SELECT orders FOR UPDATE
  PS->>PS: Verify signature, exact amount & currency
  PS->>DB: UPDATE orders SET status='paid', paid_at=now()
  PS->>DB: INSERT enrollments (source='khqr') & enrollment_events
  PS->>DB: UPDATE coupons.used_count & courses.enrolled_count
  PS->>DB: INSERT audit_logs (hash-chained) & notification outbox
  PS->>DB: COMMIT
  PS->>TG: Enqueue welcome_enrollment Telegram alert
  API-->>S: 200 OK (course unlocked immediately)
```

### O.wf_e2e — End-to-End Student Learning & Certification Lifecycle

```mermaid
flowchart TB
  A["1 Discover published bilingual course"] --> B["2 Preview free lesson & apply coupon"]
  B --> C{"3 Free or Paid?"}
  C -- "Free" --> E["4 Instant free enrollment"]
  C -- "Paid (KHQR)" --> D["Bakong KHQR checkout & atomic unlock"]
  D --> E
  E --> F["5 Stream protected HLS lessons & save notes"]
  F --> G["6 Track progress_pct & Asia/Phnom_Penh streak"]
  G --> H{"7 Required quiz passed?"}
  H -- "No" --> F
  H -- "Yes & 100%" --> I["8 ARQ renders bilingual PDF + QR certificate"]
  I --> J["9 Telegram delivers certificate download link"]
  J --> K["10 Employer scans QR at /[locale]/verify/[code]"]
```

### O.wf_khqr_wf — Bakong KHQR Checkout & Atomic Unlock Flow

```mermaid
flowchart TB
  A["Student selects paid course"] --> B["Backend computes USD/KHR + rounding"]
  B --> C["Create pending order + EMVCo KHQR payload"]
  C --> D["Student scans QR (or Sandbox Confirm)"]
  D --> E{"Webhook signature & amount valid?"}
  E -- "No" --> F["Mark webhook_status=mismatch, alert Finance"]
  E -- "Yes" --> G["BEGIN TX: lock order, mark paid, unlock enrollment"]
  G --> H["Increment counters + audit_logs + COMMIT"]
  H --> I["ARQ sends Telegram welcome alert"]
```

### O.wf_hls_wf — Media Upload & Protected HLS Transcode Flow

```mermaid
flowchart TB
  A["Instructor uploads MP4 to MinIO"] --> B["Verify magic-byte MIME & size"]
  B --> C["Queue ARQ video_transcode_job"]
  C --> D["Adapter: FFmpeg / Cloudflare Stream / Bunny.net"]
  D --> E{"Transcode success?"}
  E -- "No" --> F["Status failed, allow admin retry"]
  E -- "Yes" --> G["Store .m3u8 manifest & ready_for_playback=TRUE"]
  G --> H["video_service.py issues 900 s signed playback URL"]
```

### O.hls_flow — Protected HLS Playback Authorization Sequence

```mermaid
sequenceDiagram
  autonumber
  participant P as HLS.js Player (frontend-web)
  participant A as FastAPI /videos
  participant VS as video_service.py
  participant DB as PostgreSQL
  participant S3 as MinIO / CDN
  P->>A: GET /videos/{lesson_id}/playback-url
  A->>VS: authorize_playback(user, lesson_id)
  VS->>DB: Load lesson & check enrollment OR is_free_preview
  alt Authorized
    VS->>VS: Sign short-lived HLS URL (TTL 900 s)
    VS->>DB: INSERT video_playback_tokens (hashed token, IP, expiry)
    VS-->>P: 200 signed .m3u8 URL + expires_at
    P->>S3: Stream adaptive 360p/720p/1080p segments
  else Not enrolled
    VS-->>P: 403 NOT_ENROLLED
  end
```

### O.wf_cert_wf — ARQ Bilingual QR Certificate Generation Flow

```mermaid
flowchart TB
  A["progress_pct = 100% & quizzes passed"] --> B["Insert certificates (queued) + unique code"]
  B --> C["Enqueue ARQ job: certificate_pdf"]
  C --> D["Load template + frozen student/course snapshots"]
  D --> E["Generate QR -> /[locale]/verify/[code]"]
  E --> F["Render A4 PDF (Noto Sans Khmer embedded)"]
  F --> G["Upload PDF to MinIO, set status=issued"]
  G --> H["Send Telegram & email download link"]
```

### O.wf_tg_wf — Telegram Mini App & /mycourses Sequence

```mermaid
sequenceDiagram
  autonumber
  participant U as Student (Telegram App)
  participant TB as Telegram Bot API
  participant API as FastAPI /telegram/webhook
  participant DB as PostgreSQL
  U->>TB: Sends /mycourses
  TB->>API: POST /telegram/webhook (X-Telegram-Bot-Api-Secret-Token)
  API->>API: Validate secret header
  API->>DB: INSERT telegram_webhook_events (update_id idempotency)
  API->>DB: Query active enrollments & progress_pct
  API-->>TB: Reply bilingual list + Mini App deep links
  TB-->>U: Displays courses with Learn Now buttons
```

### O.nav — Application navigation map (top-level sidebar groups)

```mermaid
flowchart LR
  APP["ELMS"]
  APP --> N1["Register"]
  APP --> N3["Admin"]
  APP --> N4["Web"]
```

### O.st_course — Course Status Transitions

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> published: publish (complete)
  published --> archived: archive
  published --> draft: unpublish
  archived --> draft: restore
```

### O.st_order — Order Status Transitions

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> paid: KHQR webhook / bank approve / free
  pending --> failed: expired / failed
  failed --> pending: retry payment
  paid --> refunded: refund processed
```

### O.st_certificate — Certificate Status Transitions

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> issued: ARQ PDF uploaded
  issued --> revoked: admin revoke with reason
```

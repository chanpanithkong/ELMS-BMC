"""Project configuration for the SRS builder: identity, cover page, module list and generator settings.
ICT BMC Single-Brand E-Learning Management System (ELMS)."""

# ---------------- identity and cover
SYSTEM_NAME = 'E-Learning Management System'
ACRONYM = 'ELMS'
ORG = 'ICT BMC'
DOC_ID = 'ICTBMC-ELMS-SRS-2026-001'
DOC_DATE = '31 December 2026'
AUTHOR = 'ICT BMC Enterprise Software Engineering Division'
KEYWORDS = 'ELMS, E-Learning Management System, SRS, ISO/IEC/IEEE 29148, Cambodia, Bakong KHQR, HLS, Telegram Mini App'
HEADER_TEXT = 'ICT BMC | E-Learning Management System (ELMS) — Software Requirements Specification'
FOOTER_PREFIX = 'Confidential — Property of ICT BMC (Cambodia) | Doc ID: ICTBMC-ELMS-SRS-2026-001 | Page '
COVER_BANNER = 'ICT BMC — ENTERPRISE SOFTWARE ENGINEERING DIVISION'
COVER_TITLE = 'E-Learning Management System (ELMS)'
COVER_SUBTITLE_LOCAL = 'ប្រព័ន្ធគ្រប់គ្រងការសិក្សាតាមអ៊ីនធឺណិត (អេឡិចត្រូនិក)'
COVER_TAGLINE = ('Comprehensive Single-Brand E-Learning Platform with Bilingual EN/KH Catalog, HLS Adaptive Video Streaming, '
                 'Interactive Quizzes, Bakong KHQR Instant Unlock, Study Streaks, Verifiable QR Certificates and Telegram Mini App '
                 'for Digital Academies and Training Institutions in the Kingdom of Cambodia.')
COVER_META = [
    ('Document Identifier', DOC_ID),
    ('Project Name', SYSTEM_NAME),
    ('Acronym', ACRONYM),
    ('Developing Organization', 'ICT BMC'),
    ('Division', 'Enterprise Software Engineering Division'),
    ('Target Market', 'Single-brand digital academies, corporate training institutes and skill-development centres in Cambodia'),
    ('Target Users', 'Super administrators, academy admins, finance officers, instructors, content moderators, support specialists and students'),
    ('System Type', 'Web Application & Telegram Mini App (4-Folder Monorepo)'),
    ('Document Version', 'Version 1.0'),
    ('Document Status', 'Draft for Stakeholder Review'),
    ('Document Date', DOC_DATE),
    ('Standard', 'ISO/IEC/IEEE 29148:2018'),
    ('Languages', 'English (en) and Khmer (km) via next-intl & Noto Sans Khmer'),
    ('Currencies', 'USD and KHR with configurable exchange rates'),
    ('Time Zone', 'Asia/Phnom_Penh'),
    ('Deployment', 'Docker Compose (Single-Server / Cloud VM)'),
    ('Approval', 'Pending Approval (see Section 2.2)'),
    ('Classification', 'CONFIDENTIAL — For Authorized Engineering, Executive and Client Stakeholders Only'),
]
COVER_NOTE = ('This document is a draft for stakeholder review prepared by the ICT BMC Enterprise Software Engineering Division. '
              'No stakeholder interviews, approvals, compliance reviews or historical revisions are claimed. Regulatory values '
              '(including VAT treatment for educational services and personal-data protection obligations) are configuration examples '
              'and require confirmation by a licensed Cambodian tax or legal adviser (Section 9.2, Appendix M). '
              'The Khmer subtitle is a proposed translation for native-speaker review.')

# ---------------- modules: (id, code, name, capabilities, depends on, phase 1-5, optional?)
MODULES = [
    ('M01', 'DSH', 'Dashboard & Analytics Overview', 'Executive KPIs (students, enrollments, USD/KHR revenue, completion rates), charts, top courses, recent orders and alerts', 'CAT, ORD, ENR, LRN, CRT', 2, False),
    ('M02', 'CAT', 'Course Catalog & Categories', 'Categories, tags, bilingual course master, prerequisites, ratings/reviews, public catalog filtering and search', 'ADM, INS', 1, False),
    ('M03', 'CUR', 'Curriculum & Course Builder', 'Modules, lessons (video, article, quiz, download), drag-and-drop ordering, free previews, bilingual notes, versioning', 'CAT, VID', 1, False),
    ('M04', 'VID', 'Video Streaming & Media Management', 'MinIO/S3 uploads, HLS (.m3u8) adapter (Cloudflare Stream, Bunny.net, local FFmpeg), signed expiring playback URLs, watch telemetry', 'CUR, ADM', 1, False),
    ('M05', 'QIZ', 'Quizzes & Assessments', 'Quiz definitions, bilingual MCQ editor, answer explanations, timer, max attempts, server-side auto-grading', 'CUR, ENR', 2, False),
    ('M06', 'ORD', 'Orders, Pricing & Bakong KHQR Payments', 'USD/KHR orders, coupons, Bakong KHQR generation & webhook/sandbox confirmation, manual bank transfer proofs, refunds', 'CAT, ADM, NTF', 2, False),
    ('M07', 'ENR', 'Enrollments & Student Management', 'Atomic enrollment unlock, manual enrollment, student profiles, cohorts, revocation, enrollment event history', 'ORD, IAM', 2, False),
    ('M08', 'LRN', 'Learning Player, Progress & Study Streaks', 'Mobile-first lesson player, resume position, completion tracking, progress_pct calculation, daily Asia/Phnom_Penh streaks, notes/bookmarks/Q&A', 'CUR, VID, QIZ, ENR', 2, False),
    ('M09', 'CRT', 'Certificates & Public QR Verification', 'ARQ async bilingual PDF certificate generation with QR code, unique code verification page, template management, revocation', 'LRN, QIZ, NTF', 3, False),
    ('M10', 'TGB', 'Telegram Bot & Mini App Integration', 'Account linking, Mini App initData HMAC auth, webhook handler, /mycourses command, enrollment/quiz/certificate alerts, daily streak nudges', 'IAM, ENR, LRN, CRT', 3, False),
    ('M11', 'INS', 'Instructor Management & Payouts', 'Instructor profiles, multi-instructor course assignments, revenue share calculation, payout batches and statements', 'CAT, ORD, IAM', 3, True),
    ('M12', 'COM', 'Student Engagement & Announcements', 'Course announcements, read tracking, FAQs, student support tickets and threaded replies', 'ENR, NTF', 4, True),
    ('M13', 'RPT', 'Reports & Learning Analytics', 'Operational, revenue, KHQR settlement, completion, quiz, streak, video, certificate and payout reports with XLSX/PDF export', 'All transactional modules', 3, False),
    ('M14', 'IAM', 'Identity, Users & RBAC', 'Email/password and Telegram Mini App auth, JWT + rotating refresh tokens, MFA, users, configurable roles, permissions, sessions, audit log', 'ADM', 1, False),
    ('M15', 'ADM', 'Academy Settings & Platform Administration', 'Academy profile, currencies, exchange rates, tax codes, numbering sequences, payment methods, integration adapters, ARQ jobs, imports, backups', 'IAM', 1, False),
    ('M16', 'NTF', 'Notifications, Templates & Files', 'In-app, email, Telegram and SMS notifications, bilingual templates, delivery logs and private/signed file attachments', 'IAM, ADM', 1, False),
]

# ---------------- database: document line tables -> header table; status transitions per document table (Appendix H)
LINE_PARENT = {
    'order_items': 'orders',
    'instructor_payout_items': 'instructor_payouts',
}
STATUS = {
    'courses': 'draft → published → archived; published → draft (unpublish for revision); archived → draft (restore)',
    'orders': 'pending → paid → refunded; pending → failed; failed → pending (retry payment)',
    'bank_transfer_proofs': 'pending → approved; pending → rejected',
    'refunds': 'draft → approved → processed; draft → rejected; draft/approved → cancelled',
    'video_transcode_jobs': 'queued → processing → ready; processing → failed; failed → queued (retry)',
    'certificates': 'queued → issued → revoked',
    'instructor_payouts': 'draft → approved → paid; draft → cancelled',
    'support_tickets': 'open → in_progress → resolved → closed; resolved → in_progress (reopen)',
    'announcements': 'draft → scheduled → published → archived; draft → published; scheduled → draft (unschedule)',
    'import_jobs': 'uploaded → validated → committed; uploaded/validated → failed; uploaded/validated → cancelled',
}
# state diagrams drawn in Appendix H: (diagrams.D key, document table); every state used must appear in STATUS
STATE_DIAGRAMS = [('st_course', 'courses'), ('st_order', 'orders'), ('st_certificate', 'certificates')]

STDCOLS = {
    'global': 'id (UUID PK), created_at, updated_at',
    'tenant': 'id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version',
    'master': 'id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version',
    'config': 'id (UUID PK), created_at, created_by (FK→users), updated_at, updated_by (FK→users), row_version',
    'doc': 'id (UUID PK), doc_no (UQ when assigned), doc_date, status (CHECK per Appendix H), currency_code, exchange_rate NUMERIC(18,8), notes, created_at/by, updated_at/by, row_version; IDX(status, doc_date)',
    'line': 'id (UUID PK), parent_id (FK→{parent} ON DELETE CASCADE while draft), line_no; UQ(parent_id, line_no), created_at/by, updated_at/by, row_version',
    'ledger': 'id (UUID PK), created_at, created_by — append-only, no update columns',
    'link': 'id (UUID PK), created_at, created_by',
}
DATA_DICT_NOTE = ('Single-brand academy schema (no tenant_id required). All tables are in third normal form except deliberate, documented '
                  'projections (`enrollments.progress_pct`, `users.streak_days`, `courses.avg_rating`) which are maintained transactionally '
                  'from their source records and checked by nightly reconciliation jobs.')

# ---------------- ERDs: (area title, space-separated tables); every table must appear in at least one group
ERD_GROUPS = [
    ('Identity, access and administration', 'users roles permissions role_permissions user_roles user_sessions refresh_tokens login_attempts audit_logs academy_settings currencies exchange_rates tax_codes numbering_sequences payment_methods integration_configs arq_jobs import_jobs backup_runs'),
    ('Catalog, curriculum and reviews', 'categories courses course_tags course_tag_links course_prerequisites course_reviews modules lessons lesson_resources course_versions users'),
    ('Video streaming and quizzes', 'media_assets video_transcode_jobs video_playback_tokens video_watch_events lessons quizzes quiz_questions quiz_attempts quiz_attempt_answers users'),
    ('Orders, pricing and Bakong KHQR payments', 'orders order_items coupons coupon_redemptions khqr_transactions bank_transfer_proofs refunds courses users payment_methods tax_codes'),
    ('Enrollments, learning player and streaks', 'enrollments student_profiles enrollment_events cohort_groups cohort_members lesson_progress study_streak_logs lesson_notes lesson_bookmarks lesson_discussions orders courses lessons users'),
    ('Certificates and Telegram integration', 'certificates certificate_templates certificate_verifications certificate_revocations telegram_links telegram_webhook_events telegram_bot_commands study_reminder_schedules courses users'),
    ('Instructors, engagement and reporting', 'instructor_profiles course_instructors instructor_payouts instructor_payout_items announcements announcement_reads course_faqs support_tickets support_ticket_messages report_runs saved_report_filters courses orders users'),
    ('Notifications, templates and files', 'notifications notification_templates notification_deliveries attachments users'),
]
CORE = 'users categories courses modules lessons quizzes quiz_questions quiz_attempts orders enrollments lesson_progress certificates khqr_transactions telegram_links media_assets'

# ---------------- API generation settings (keys are module.resource.action, lower-case module code)
PUBLIC = {
    'iam.auth.login': '',
    'iam.auth.register': '',
    'iam.auth.refresh': '',
    'iam.auth.password_forgot': '',
    'iam.auth.password_reset': '',
    'iam.auth.mfa_verify': 'MFA challenge token',
    'iam.auth.telegram_login': 'Telegram Mini App HMAC initData',
    'cat.catalog.list': 'Public catalog',
    'cat.catalog.get': 'Public course detail by slug',
    'cat.categories.list': 'Public category list',
    'crt.verify.lookup': 'Public QR certificate verification',
    'ord.khqr.webhook': 'HMAC/Bakong signature verified',
    'tgb.webhook.receive': 'Telegram secret token verified',
    'adm.health.live': '',
    'adm.health.ready': '',
}
AUTHONLY = [
    'iam.auth.me', 'iam.auth.logout', 'iam.mfa.enrol', 'iam.mfa.verify',
    'ntf.notifications.list', 'ntf.notifications.read', 'ntf.notifications.readall',
    'lrn.my_learning.list', 'tgb.links.me', 'tgb.links.create', 'tgb.links.delete',
]
IDEM_ACTIONS = ['create', 'confirm', 'approve', 'process', 'enroll', 'generate', 'issue', 'pay', 'submit', 'webhook', 'receive', 'commit', 'unlock']
REASON_ACTIONS = ['cancel', 'reject', 'revoke', 'refund', 'archive', 'deactivate', 'delete', 'suspend']
JOB_ACTIONS = ['transcode', 'generate', 'run', 'import', 'commit', 'validate', 'send_nudges', 'backup']
EXTRA_ACTION_ERRORS = {
    'MAX_ATTEMPTS_EXCEEDED': ['start', 'submit'],
    'QUIZ_TIME_EXPIRED': ['submit'],
    'PAYMENT_NOT_CONFIRMED': ['enroll', 'confirm'],
    'PREREQUISITES_NOT_MET': ['create', 'issue'],
    'NOT_ENROLLED': ['playback_url', 'record_progress'],
}
PERM_EXAMPLES = ['cur.courses:P', 'ord.orders:A', 'ord.proofs:A', 'enr.enrollments:C', 'crt.certificates:R', 'iam.roles:U']
PERMISSION_INTRO = (
    'Permissions are granted per module resource using the letters V View, C Create, U Update, D Delete permitted draft records, '
    'A Approve, J Reject, P Process (publish, confirm, submit, issue, pay, transcode), R Reverse/Revoke, X Cancel or refund, '
    'E Export or download PDF, M Manage (configure, reorder, assign, import, retry). The `users.role` column holds the coarse '
    'portal role (`admin`, `instructor`, `student`) while fine-grained admin staff permissions are assigned through `roles` and '
    '`role_permissions` subject to record scope (16.3), field restrictions (16.4) and segregation of duties (16.5).'
)

# ---------------- narrative hooks
TXN_NOTE = '**Bakong KHQR atomic unlock flow.** Confirming a KHQR payment (via Bakong webhook or sandbox confirm endpoint) executes order status transition, enrollment unlock, audit logging and Telegram welcome outbox queueing inside one database transaction (Section 10.4).'
WF_IMPACT_LABEL = 'Financial and learning impact'
EXTRA_WF_FIGS = {'WF-06': ['hls_flow']}
UI_INTRO = ('The platform provides two Next.js (App Router, TypeScript) web applications built with Tailwind CSS, shadcn/ui, Lucide icons, '
            'React Hook Form with Zod, TanStack Query/Table, Recharts and `next-intl` with `Noto Sans Khmer`: '
            '`frontend-admin/` (desktop-first console for Admins and Instructors) and `frontend-web/` (mobile-first student portal and Telegram Mini App).')
WIRES = [
    ('login', 'Login (UI-AUT-01)'),
    ('admin_dash', 'Admin Dashboard (UI-DSH-01)'),
    ('course_builder', 'Course Builder (UI-CUR-01)'),
    ('quiz_editor', 'Quiz Editor (UI-QIZ-01)'),
    ('orders_khqr', 'Orders & Bakong KHQR Management (UI-ORD-01)'),
    ('students', 'Students & Enrollments (UI-ENR-01)'),
    ('web_catalog', 'Web Catalog & Landing Page (UI-CAT-01)'),
    ('course_detail', 'Course Detail & KHQR Checkout Modal (UI-CAT-02)'),
    ('player', 'Mobile-First HLS Learning Player (UI-LRN-01)'),
    ('quiz_runner', 'Interactive Quiz Runner (UI-QIZ-02)'),
    ('my_learning', 'My Learning & Telegram Mini App (UI-LRN-02)'),
    ('verify_cert', 'Public QR Certificate Verification (UI-CRT-02)'),
    ('reports', 'Reports & Analytics (UI-RPT-01)'),
    ('rbac_settings', 'Roles, Permissions & Settings (UI-IAM-02)'),
]

# ---------------- Appendix F (posting.py examples)
POSTING_LABEL = 'accounting export examples'
APPF_TITLE = 'Accounting Export Mapping and Debit/Credit Examples'
APPF_INTRO = ('The ELMS is an operational e-learning platform and does not keep a general ledger. It exports a daily, balanced journal '
              'summary (CSV/XLSX or API, Section 21) for import into the academy accounting system (e.g. ICT BMC ERP). '
              'The mapping below uses a sample chart of accounts (to be replaced by the academy approved accounts in Settings) '
              'and illustrative amounts in USD; every example balances and is verified programmatically. Each event runs in one database transaction (Section 10.4).')
APPF_COA_LABEL = 'Sample account mapping'
APPF_CONTROLS = ('**Export controls.** Each exported line carries source type, source ID and event key so the accounting system rejects duplicates; '
                 'an export batch is generated only when debits equal credits; exported days are locked unless a Super Admin re-opens the batch with a mandatory reason; '
                 'refunds and corrections are exported as reversing/contra lines on the transaction date.')

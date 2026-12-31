"""Resource registry: drives API inventory, permission catalogue, screen API mapping and traceability (ELMS)."""

ACTION_LETTER = {
    'list': 'V', 'get': 'V', 'create': 'C', 'update': 'U', 'delete': 'D',
    'publish': 'P', 'archive': 'M', 'unpublish': 'M', 'reorder': 'M', 'duplicate': 'C',
    'upload': 'C', 'transcode': 'P', 'retry': 'M', 'playback_url': 'V', 'telemetry': 'C', 'download': 'V',
    'start': 'C', 'submit': 'P', 'grade': 'P', 'result': 'V', 'summary': 'V', 'preview': 'V',
    'khqr_payload': 'C', 'webhook': 'P', 'sandbox_confirm': 'P', 'confirm': 'P', 'cancel': 'X',
    'approve': 'A', 'reject': 'J', 'process': 'P', 'refund': 'X', 'validate_coupon': 'V', 'checkout': 'C',
    'enroll': 'C', 'revoke': 'R', 'complete': 'P', 'record_progress': 'U', 'progress': 'V', 'streak': 'V',
    'generate': 'C', 'issue': 'P', 'lookup': 'V', 'pdf': 'E', 'export': 'E', 'import': 'M',
    'receive': 'P', 'send_nudges': 'P', 'test': 'M', 'set_default': 'M', 'schedule': 'P', 'resolve': 'P', 'close': 'M', 'reopen': 'M',
    'login': 'V', 'register': 'V', 'telegram_login': 'V', 'refresh': 'V', 'logout': 'V', 'mfa_verify': 'V',
    'password_forgot': 'V', 'password_reset': 'V', 'me': 'V', 'enrol': 'U', 'verify': 'V', 'disable': 'M',
    'activate': 'M', 'deactivate': 'M', 'unlock': 'M', 'reset': 'M', 'read': 'V', 'readall': 'V',
    'run': 'M', 'catalogue': 'V', 'backup': 'M', 'restore': 'M', 'commit': 'M', 'validate': 'M',
    'kpis': 'V', 'charts': 'V', 'top_courses': 'V', 'recent': 'V', 'alerts': 'V', 'calculate': 'C', 'pay': 'P',
    'live': 'V', 'ready': 'V', 'assign': 'M', 'my_learning': 'V', 'reply': 'C', 'moderate': 'M', 'convert': 'V',
}

ACTION_DESC = {
    'publish': 'Validate completeness (at least 1 module & 1 lesson, bilingual titles) and transition course to published.',
    'unpublish': 'Move a published course back to draft for major curriculum edits.',
    'archive': 'Archive the record so it is hidden from public views while retaining enrolled learner history.',
    'reorder': 'Atomically update sort_order values across modules, lessons or categories.',
    'duplicate': 'Clone a course structure (modules, lessons, quizzes) as a new draft.',
    'transcode': 'Queue an ARQ + FFmpeg (or external adapter) HLS adaptive transcode job.',
    'playback_url': 'Validate enrollment or is_free_preview and return a short-lived signed HLS (.m3u8) URL.',
    'telemetry': 'Record video player heartbeat/play/pause/complete events.',
    'start': 'Open a timed quiz attempt; enforces max_attempts and returns questions without correct_option_index.',
    'submit': 'Grade submitted answers server-side, store score_pct/passed, update lesson progress and check certificate eligibility.',
    'khqr_payload': 'Generate an EMVCo Bakong KHQR payload and MD5 reference for a pending order.',
    'webhook': 'Receive verified Bakong KHQR callback and atomically mark order paid, create enrollment and queue Telegram alert.',
    'sandbox_confirm': 'Sandbox/mock endpoint simulating a confirmed Bakong KHQR payment for local testing and demos.',
    'confirm': 'Confirm payment and execute atomic enrollment unlock inside one database transaction.',
    'approve': 'Approve a bank transfer proof, refund or instructor payout with audit trail.',
    'reject': 'Reject a bank transfer proof or refund with mandatory reason.',
    'process': 'Finalize an approved refund and optionally revoke course enrollment.',
    'enroll': 'Manually enroll a student into a course (admin override or free enrollment).',
    'revoke': 'Revoke course enrollment or certificate with mandatory reason.',
    'record_progress': 'Upsert watched_secs, evaluate completion threshold, recalculate progress_pct, update streak_days and queue ARQ certificate if 100%.',
    'generate': 'Queue an ARQ background job to render the bilingual PDF certificate with QR code.',
    'lookup': 'Public unauthenticated lookup confirming certificate authenticity by unique certificate_code.',
    'receive': 'Telegram Bot webhook receiver verifying X-Telegram-Bot-Api-Secret-Token and handling /mycourses, /start, /streak.',
    'send_nudges': 'Trigger the daily ARQ study-streak reminder job for students with unfinished courses.',
    'calculate': 'Compute instructor payout batch lines from paid orders less refunds for a date range.',
    'pay': 'Mark an approved instructor payout batch as paid with bank transfer reference.',
    'telegram_login': 'Authenticate a Telegram Mini App user by validating WebApp initData HMAC-SHA256 signature.',
    'pdf': 'Render or download the bilingual PDF document (certificate, receipt or report).',
    'export': 'Export filtered dataset to XLSX/CSV (asynchronous ARQ job above 5,000 rows).',
    'run': 'Execute an analytical report with validated parameters.',
}

R = []
def res(mod, key, path, table, crud='LCRUD', acts=(), cacts=(), gets=(), igets=(), name=None, idem=False):
    R.append(dict(mod=mod, key=key, path=path, table=table, crud=crud, acts=list(acts), cacts=list(cacts),
                  gets=list(gets), igets=list(igets), name=name or key.replace('_', ' '), idem=idem))

# ---------------- M01 DSH ----------------
res('DSH', 'dashboard', 'dashboard', 'courses', '', gets=['kpis', 'charts', 'top_courses', 'recent', 'alerts'], name='admin dashboard')
# ---------------- M02 CAT ----------------
res('CAT', 'categories', 'categories', 'categories', 'LCRUD', cacts=['reorder'], name='categories')
res('CAT', 'catalog', 'catalog', 'courses', '', gets=['list'], igets=['get'], name='public course catalog')
res('CAT', 'tags', 'catalog/tags', 'course_tags', 'LCRUD', name='course tags')
res('CAT', 'reviews', 'courses/reviews', 'course_reviews', 'LCRUD', acts=['moderate'], name='course reviews')
# ---------------- M03 CUR ----------------
res('CUR', 'courses', 'courses', 'courses', 'LCRUD', acts=['publish', 'unpublish', 'archive', 'duplicate'], igets=['preview'], cacts=['export'], name='courses', idem=True)
res('CUR', 'modules', 'modules', 'modules', 'LCUD', cacts=['reorder'], name='course modules')
res('CUR', 'lessons', 'lessons', 'lessons', 'LCRUD', cacts=['reorder'], name='lessons')
res('CUR', 'resources', 'lessons/resources', 'lesson_resources', 'LCUD', name='lesson resources')
res('CUR', 'versions', 'courses/versions', 'course_versions', 'LR', name='course versions')
# ---------------- M04 VID ----------------
res('VID', 'assets', 'media/assets', 'media_assets', 'LCRD', cacts=['upload'], acts=['transcode'], name='media assets', idem=True)
res('VID', 'transcode_jobs', 'media/transcode-jobs', 'video_transcode_jobs', 'LR', acts=['retry'], name='video transcode jobs')
res('VID', 'stream', 'videos', 'lessons', '', igets=['playback_url', 'download'], cacts=['telemetry'], name='protected video streaming')
# ---------------- M05 QIZ ----------------
res('QIZ', 'quizzes', 'quizzes', 'quizzes', 'LCRUD', acts=['start', 'submit'], igets=['summary'], name='quizzes', idem=True)
res('QIZ', 'questions', 'quizzes/questions', 'quiz_questions', 'LCRUD', cacts=['reorder', 'import'], name='quiz questions')
res('QIZ', 'attempts', 'quizzes/attempts', 'quiz_attempts', 'LR', igets=['result'], name='quiz attempts')
# ---------------- M06 ORD ----------------
res('ORD', 'orders', 'orders', 'orders', 'LR', cacts=['checkout', 'export'], acts=['cancel', 'confirm'], igets=['pdf'], name='orders', idem=True)
res('ORD', 'khqr', 'payments/khqr', 'khqr_transactions', 'L', cacts=['webhook'], igets=['khqr_payload', 'sandbox_confirm'], name='Bakong KHQR transactions', idem=True)
res('ORD', 'proofs', 'payments/bank-proofs', 'bank_transfer_proofs', 'LCR', acts=['approve', 'reject'], name='manual bank transfer proofs', idem=True)
res('ORD', 'refunds', 'payments/refunds', 'refunds', 'LCR', acts=['approve', 'reject', 'process', 'cancel'], name='refunds', idem=True)
res('ORD', 'coupons', 'coupons', 'coupons', 'LCRUD', cacts=['validate_coupon'], acts=['deactivate'], name='coupons')
# ---------------- M07 ENR ----------------
res('ENR', 'enrollments', 'enrollments', 'enrollments', 'LR', cacts=['enroll', 'export'], acts=['revoke', 'complete'], name='enrollments', idem=True)
res('ENR', 'students', 'students', 'student_profiles', 'LRU', igets=['progress'], cacts=['export'], name='students')
res('ENR', 'cohorts', 'cohorts', 'cohort_groups', 'LCRUD', acts=['assign'], name='cohort groups')
# ---------------- M08 LRN ----------------
res('LRN', 'my_learning', 'learning', 'enrollments', '', gets=['list'], igets=['progress'], name='my learning portal')
res('LRN', 'progress', 'learning/progress', 'lesson_progress', 'L', cacts=['record_progress'], gets=['streak'], name='lesson progress and streaks')
res('LRN', 'notes', 'learning/notes', 'lesson_notes', 'LCRUD', name='lesson notes')
res('LRN', 'bookmarks', 'learning/bookmarks', 'lesson_bookmarks', 'LCD', name='lesson bookmarks')
res('LRN', 'discussions', 'learning/discussions', 'lesson_discussions', 'LCRUD', acts=['reply'], name='lesson Q&A discussions')
# ---------------- M09 CRT ----------------
res('CRT', 'certificates', 'certificates', 'certificates', 'LR', cacts=['generate', 'export'], acts=['issue', 'revoke'], igets=['pdf'], name='certificates', idem=True)
res('CRT', 'verify', 'public/verify', 'certificates', '', igets=['lookup'], name='public certificate verification')
res('CRT', 'templates', 'certificates/templates', 'certificate_templates', 'LCRUD', acts=['preview', 'set_default'], name='certificate templates')
# ---------------- M10 TGB ----------------
res('TGB', 'webhook', 'telegram/webhook', 'telegram_webhook_events', 'L', cacts=['receive'], name='Telegram Bot webhook', idem=True)
res('TGB', 'links', 'telegram/links', 'telegram_links', 'LCD', gets=['me'], name='Telegram account links')
res('TGB', 'commands', 'telegram/commands', 'telegram_bot_commands', 'LRU', name='Telegram bot commands')
res('TGB', 'reminders', 'telegram/reminders', 'study_reminder_schedules', 'L', cacts=['send_nudges'], name='daily study-streak reminders')
# ---------------- M11 INS ----------------
res('INS', 'profiles', 'instructors', 'instructor_profiles', 'LCRUD', name='instructor profiles')
res('INS', 'assignments', 'instructors/courses', 'course_instructors', 'LCUD', name='course instructor assignments')
res('INS', 'payouts', 'instructors/payouts', 'instructor_payouts', 'LR', cacts=['calculate', 'export'], acts=['approve', 'pay', 'cancel'], igets=['pdf'], name='instructor payouts', idem=True)
# ---------------- M12 COM ----------------
res('COM', 'announcements', 'announcements', 'announcements', 'LCRUD', acts=['schedule', 'publish', 'archive'], name='announcements')
res('COM', 'faqs', 'courses/faqs', 'course_faqs', 'LCRUD', name='course FAQs')
res('COM', 'tickets', 'support/tickets', 'support_tickets', 'LCRU', acts=['reply', 'resolve', 'close', 'reopen'], name='support tickets')
# ---------------- M13 RPT ----------------
res('RPT', 'reports', 'reports', 'report_runs', 'L', cacts=['run'], gets=['catalogue'], igets=['download'], name='reports and analytics')
res('RPT', 'filters', 'reports/filters', 'saved_report_filters', 'LCRUD', name='saved report filters')
# ---------------- M14 IAM ----------------
res('IAM', 'auth', 'auth', 'user_sessions', '', cacts=['login', 'register', 'telegram_login', 'refresh', 'logout', 'mfa_verify', 'password_forgot', 'password_reset'], gets=['me'], name='authentication')
res('IAM', 'users', 'users', 'users', 'LCRU', acts=['activate', 'deactivate', 'unlock', 'reset', 'revoke'], name='users')
res('IAM', 'roles', 'users/roles', 'roles', 'LCRUD', name='roles')
res('IAM', 'permissions', 'users/permissions', 'permissions', 'L', name='permission catalogue')
res('IAM', 'user_roles', 'users/role-assignments', 'user_roles', 'LCUD', name='role assignments')
res('IAM', 'sessions', 'users/sessions', 'user_sessions', 'L', acts=['revoke'], name='sessions')
res('IAM', 'mfa', 'users/mfa', 'users', '', cacts=['enrol', 'verify', 'disable'], name='MFA enrolment')
res('IAM', 'audit_logs', 'users/audit-logs', 'audit_logs', 'LR', cacts=['export', 'verify'], name='audit logs')
# ---------------- M15 ADM ----------------
res('ADM', 'settings', 'settings', 'academy_settings', 'LU', name='academy settings')
res('ADM', 'currencies', 'settings/currencies', 'currencies', 'LRU', name='currencies')
res('ADM', 'exchange_rates', 'settings/exchange-rates', 'exchange_rates', 'LCRUD', gets=['convert'], name='exchange rates')
res('ADM', 'tax_codes', 'settings/tax-codes', 'tax_codes', 'LCRU', acts=['deactivate'], name='tax codes')
res('ADM', 'numbering', 'settings/numbering', 'numbering_sequences', 'LCU', igets=['preview'], name='numbering sequences')
res('ADM', 'payment_methods', 'settings/payment-methods', 'payment_methods', 'LCRU', acts=['deactivate'], name='payment methods')
res('ADM', 'integrations', 'settings/integrations', 'integration_configs', 'LCRU', acts=['test', 'activate', 'deactivate'], name='integration adapters')
res('ADM', 'jobs', 'settings/jobs', 'arq_jobs', 'LR', acts=['retry', 'cancel'], name='ARQ background jobs')
res('ADM', 'imports', 'settings/imports', 'import_jobs', 'LCR', acts=['validate', 'commit', 'cancel'], name='import jobs', idem=True)
res('ADM', 'backups', 'settings/backups', 'backup_runs', 'LR', cacts=['backup'], acts=['restore'], name='backups')
res('ADM', 'health', 'health', 'arq_jobs', '', gets=['live', 'ready'], name='health checks')
# ---------------- M16 NTF ----------------
res('NTF', 'notifications', 'notifications', 'notifications', 'L', acts=['read'], cacts=['readall'], name='notifications')
res('NTF', 'templates', 'notifications/templates', 'notification_templates', 'LCRU', acts=['preview'], name='notification templates')
res('NTF', 'deliveries', 'notifications/deliveries', 'notification_deliveries', 'L', acts=['retry'], name='delivery log')
res('NTF', 'attachments', 'attachments', 'attachments', 'LCD', igets=['download'], name='file attachments')

# ---------------- roles ----------------
ROLES = [
    ('SA', 'Super Administrator', 'Platform owner with full technical, security, integration, backup, RBAC and emergency override authority across the single-brand academy.'),
    ('AD', 'Academy Administrator', 'Academy operations manager (users.role=admin): manages catalog, courses, instructors, enrollments, certificates, announcements, Telegram nudges and reports.'),
    ('FN', 'Finance & Orders Officer', 'Finance specialist (users.role=admin): reviews Bakong KHQR orders, approves/rejects manual bank proofs, processes refunds, manages coupons, exchange rates and instructor payouts.'),
    ('IN', 'Instructor', 'Assigned educator (users.role=instructor): builds modules/lessons/quizzes for assigned courses, uploads videos, answers student Q&A and views course progress/payout statements.'),
    ('CM', 'Content Moderator', 'Quality specialist (users.role=admin): reviews bilingual EN/KH copy, course reviews, discussions, FAQs and approves course publication.'),
    ('SP', 'Student Support Specialist', 'Learner care agent (users.role=admin): handles support tickets, views student enrollments/orders, assists manual enrollment requests and resends certificates.'),
    ('ST', 'Student / Learner', 'End learner (users.role=student): browses public catalog, checks out via Bakong KHQR/free/bank transfer, streams enrolled HLS videos, takes quizzes, tracks streaks and downloads certificates.'),
]

MATRIX = {
    'SA': {
        'DSH': 'V', 'CAT': 'VCUDM', 'CUR': 'VCUDPEM', 'VID': 'VCUDPM', 'QIZ': 'VCUDPM',
        'ORD': 'VCUDAPXREM', 'ENR': 'VCUDPREM', 'LRN': 'V', 'CRT': 'VCUDPREM',
        'TGB': 'VCUPM', 'INS': 'VCUDAPXEM', 'COM': 'VCUDPM', 'RPT': 'VCUDEM',
        'IAM': 'VCUDREM', 'ADM': 'VCUDXPEM', 'NTF': 'VCUDPM',
    },
    'AD': {
        'DSH': 'V', 'CAT': 'VCUDM', 'CUR': 'VCUDPEM', 'VID': 'VCUDPM', 'QIZ': 'VCUDPM',
        'ORD': 'VCEM', 'ENR': 'VCUPREM', 'LRN': 'V', 'CRT': 'VCUDPREM',
        'TGB': 'VCUPM', 'INS': 'VCUDM', 'COM': 'VCUDPM', 'RPT': 'VCUDEM',
        'IAM': 'VCUREM', 'ADM': 'VUM', 'NTF': 'VCUPM',
    },
    'FN': {
        'DSH': 'V', 'CAT': 'V', 'CUR': 'VE', 'ORD': 'VCUDAJPXREM', 'ENR': 'VE',
        'CRT': 'V', 'INS': 'VCAJPXEM', 'RPT': 'VCUDEM', 'ADM': 'VCU', 'NTF': 'VC',
    },
    'IN': {
        'DSH': 'V', 'CAT': 'V', 'CUR': 'VCUDPM', 'VID': 'VCP', 'QIZ': 'VCUDPM',
        'ENR': 'V', 'LRN': 'VCU', 'CRT': 'V', 'INS': 'VE', 'COM': 'VCUP', 'RPT': 'V', 'NTF': 'VC',
    },
    'CM': {
        'DSH': 'V', 'CAT': 'VCUM', 'CUR': 'VUPM', 'VID': 'V', 'QIZ': 'V',
        'LRN': 'VUD', 'COM': 'VCUDPM', 'NTF': 'V',
    },
    'SP': {
        'DSH': 'V', 'CAT': 'V', 'CUR': 'V', 'ORD': 'V', 'ENR': 'VCU',
        'LRN': 'V', 'CRT': 'VE', 'TGB': 'V', 'COM': 'VCUPM', 'NTF': 'VC',
    },
    'ST': {
        'CAT': 'VCUD', 'VID': 'VC', 'QIZ': 'VCP', 'ORD': 'VCX', 'ENR': 'V',
        'LRN': 'VCUD', 'CRT': 'VE', 'TGB': 'VCD', 'COM': 'VCU', 'NTF': 'VC',
    },
}

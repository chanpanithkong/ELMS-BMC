"""14 low-fidelity wireframes for ELMS covering both frontend-admin/ and frontend-web/.
Helpers shell/tbl/filters/field are provided by scripts/wire.py."""
MENU = ['Dashboard', 'Categories', 'Course Builder', 'Media Library', 'Quizzes', 'Orders & KHQR', 'Bank Proofs', 'Students', 'Certificates', 'Telegram Bot', 'Instructors', 'Reports', 'Users & Roles', 'Settings']
BRAND = 'ICT BMC · ELMS'
TOPBAR = '<span class="pill">Admin Console</span><span class="search">Search courses, students, orders, cert codes… (Ctrl+K)</span><span class="pill">EN | ខ្មែរ</span><span class="pill">🔔 4</span><span class="pill">V. Keo ▾</span>'
W = {}

W['login'] = """<div style="width:1200px;height:740px;background:#0F172A;display:flex;align-items:center;justify-content:center"><div class="card" style="width:400px;padding:24px">
<div style="font-weight:700;font-size:20px;color:#0F172A">🎓 ICT BMC Digital Academy</div><div class="k" style="margin-bottom:14px">Sign in to ELMS · ចូលប្រើប្រាស់ប្រព័ន្ធសិក្សា</div>
<div class="lbl">Email</div><div class="f" style="margin-bottom:8px">sreypov.pich@example.com</div><div class="lbl">Password</div><div class="f" style="margin-bottom:8px">•••••••••••• 👁</div>
<div style="display:flex;justify-content:flex-end;font-size:12px;margin-bottom:10px"><span style="color:#0284C7">Forgot password?</span></div>
<div class="btn" style="display:block;text-align:center;margin:0">Sign in</div>
<div class="btn2" style="display:block;text-align:center;margin:8px 0 0">✈ Continue with Telegram</div>
<div style="text-align:center;margin-top:12px" class="k">Language: English | ខ្មែរ</div>
<hr style="margin:12px 0;border:none;border-top:1px solid #E2E8F0"><div class="lbl">MFA Code (Admins &amp; Finance only)</div><div class="f">_ _ _ _ _ _</div></div></div>"""

kp = ''.join(f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div><div class="k" style="color:{c}">{d}</div></div>' for k, v, c, d in [
    ('Total Students', '4,280', '#15803D', '▲ 312 this month'),
    ('Active Enrollments', '6,145', '#15803D', '▲ 485 new'),
    ('Monthly Revenue (USD)', '$14,820', '#15803D', '៛60.76M @ 4,100'),
    ('Completion Rate', '64.2%', '#0284C7', 'Avg across paid'),
    ('Issued Certificates', '1,092', '#15803D', '▲ 148 this month'),
    ('Pending Bank Proofs', '7', '#B45309', 'Needs Finance review')])
W['admin_dash'] = shell('Dashboard', 'Admin › Dashboard', 'Academy Overview', ['Export Report'],
    filters('Today', 'Last 7 days', '<b>This month</b>', 'This year', 'Custom range ▾') +
    f'<div class="grid" style="grid-template-columns:repeat(6,1fr)">{kp}</div>' +
    '<div class="grid" style="grid-template-columns:2fr 1fr;margin-top:10px"><div class="card ph" style="height:210px">Recharts Area Chart: Daily Revenue (USD / KHR)</div><div class="card"><b>Operational Alerts</b><br><span class="badge">7</span> pending ABA/ACLEDA proofs<br><span class="badge">2</span> failed HLS transcode jobs<br><span class="badge">1</span> failed ARQ certificate PDF<br><span class="badge">4</span> open urgent tickets</div></div>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:10px"><div class="card"><b>Top Courses</b>' + tbl(['Course', 'Enrolled', 'Revenue', 'Completion'], [['CRS-001 Full-Stack Python', '412', '$19,556', '68%'], ['CRS-003 Data Analytics SQL', '289', '$10,115', '61%'], ['CRS-002 Khmer Digital Lit.', '1,840', 'Free', '74%']]) + '</div>' +
    '<div class="card"><b>Recent Bakong KHQR Orders</b>' + tbl(['Order', 'Student', 'Amount', 'Status'], [['ORD-2026-000105', 'Sreypov Pich', '$41.65 (៛170,800)', '<span class="badge">Paid</span>'], ['ORD-2026-000104', 'Rithy Nhem', '$49.00 (៛200,900)', '<span class="badge">Paid</span>'], ['ORD-2026-000103', 'Bopha Chea', '$35.00 (៛143,500)', '<span class="badge">Pending</span>']]) + '</div></div>')

W['course_builder'] = shell('Course Builder', 'Admin › Course Builder › CRS-001', 'Full-Stack Web Dev with Python &amp; Next.js <span class="badge">Published</span>', ['Publish Version', 'Preview', 'Save Draft'],
    '<div class="tabs"><span class="on">Curriculum</span><span>Details (EN/KH)</span><span>Pricing &amp; Tax</span><span>Versions</span><span>FAQs</span></div>' +
    '<div class="grid" style="grid-template-columns:1.2fr 1.8fr;margin-top:8px"><div class="card"><b>Modules &amp; Lessons (Drag to reorder)</b>' +
    tbl(['Order', 'Module / Lesson', 'Type', 'Preview'], [
        ['M1', '<b>1. Python &amp; FastAPI Basics</b>', 'Module', '—'],
        ['L1.1', 'Welcome &amp; Setup / ការណែនាំ', 'Video 08:20', '☑ Free'],
        ['L1.2', 'Async SQLAlchemy 2.0', 'Video 12:40', '☐ Paid'],
        ['L1.3', 'Architecture Guide (PDF)', 'Download', '☐ Paid'],
        ['M2', '<b>2. Next.js &amp; Localization</b>', 'Module', '—'],
        ['L2.1', 'App Router &amp; next-intl', 'Video 10:00', '☑ Free'],
        ['L2.2', 'Final Assessment Quiz', 'Quiz (80%)', 'Locked'],
    ]) + '<div class="btn2" style="margin:8px 0 0">+ Add Module</div><div class="btn2" style="margin:8px 0 0 6px">+ Add Lesson</div></div>' +
    '<div class="card"><b>Lesson Editor — L1.2 Async SQLAlchemy 2.0</b>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:6px">' + field('Title (English)', 'Async SQLAlchemy 2.0') + field('Title (Khmer)', 'ការប្រើប្រាស់ SQLAlchemy 2.0') + field('Lesson Type', 'video ▾') + field('Duration (secs)', '760') + '</div>' +
    '<div class="ph" style="height:105px;margin:8px 0">MinIO Upload Dropzone · MP4 → ARQ FFmpeg HLS (360p/720p/1080p) · Status: Ready ✓</div>' +
    '<div class="lbl">Bilingual Notes (EN / KH)</div><div class="f" style="height:68px">Connect FastAPI to PostgreSQL 16 using asyncpg... / ភ្ជាប់ FastAPI ទៅ PostgreSQL...</div>' +
    '<div style="margin-top:8px" class="k">☑ Required for completion · ☐ Free Preview · Adapter: local_minio (switchable to Cloudflare / Bunny)</div></div></div>')

W['quiz_editor'] = shell('Quizzes', 'Admin › Quizzes › CRS-001 Final Quiz', 'Final Assessment Quiz Editor', ['+ Add Question', 'Import XLSX', 'Save Config'],
    '<div class="grid" style="grid-template-columns:repeat(4,1fr);margin-bottom:8px">' + field('Passing Score (%)', '80.00') + field('Time Limit (mins)', '15') + field('Max Attempts', '3') + field('Required for Cert', 'Yes (TRUE)') + '</div>' +
    '<div class="card"><b>Question 1 of 10</b> <span class="badge">EN + KH complete</span>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:6px">' + field('Question (EN)', 'Which PostgreSQL type guarantees exact monetary precision?') + field('Question (KH)', 'តើប្រភេទទិន្នន័យ PostgreSQL ណាដែលធានាភាពត្រឹមត្រូវនៃប្រាក់?') + '</div>' +
    '<div style="margin-top:8px">' + tbl(['Correct', 'Option (English)', 'Option (Khmer)'], [
        ['○ A', 'FLOAT', 'FLOAT'],
        ['● B', 'NUMERIC(18,4)', 'NUMERIC(18,4)'],
        ['○ C', 'DOUBLE PRECISION', 'DOUBLE PRECISION'],
        ['○ D', 'REAL', 'REAL'],
    ]) + '</div>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:8px">' + field('Explanation (EN)', 'NUMERIC stores exact base-10 decimals without binary rounding drift.') + field('Explanation (KH)', 'NUMERIC រក្សាទុកចំនួនទសភាគយ៉ាងត្រឹមត្រូវដោយគ្មានកំហុសបង្គត់។') + '</div></div>')

W['orders_khqr'] = shell('Orders & KHQR', 'Admin › Orders &amp; Payments', 'Orders &amp; Bakong KHQR Monitor', ['Export XLSX', 'Filter'],
    filters('Status: All ▾', 'Method: KHQR ▾', 'Date: Dec 2026 ▾', 'Search order no. / khqr_ref…') +
    tbl(['Order No.', 'Student', 'Course', 'Method', 'Coupon', 'USD', 'KHR (Rounded)', 'Status', 'Actions'], [
        ['ORD-2026-000105', 'Sreypov Pich', 'CRS-001', 'khqr', 'KHMER15', '$41.65', '៛170,800 (+35)', '<span class="badge">paid</span>', 'Receipt PDF'],
        ['ORD-2026-000104', 'Rithy Nhem', 'CRS-001', 'khqr', '—', '$49.00', '៛200,900', '<span class="badge">paid</span>', 'Receipt PDF'],
        ['ORD-2026-000103', 'Bopha Chea', 'CRS-003', 'khqr', '—', '$35.00', '៛143,500', '<span class="badge">pending</span>', 'Sandbox Confirm'],
        ['ORD-2026-000102', 'Sokha Lim', 'CRS-003', 'manual_bank', '—', '$35.00', '៛143,500', '<span class="badge">pending</span>', 'Review Slip'],
        ['ORD-2026-000101', 'Davin Heng', 'CRS-001', 'khqr', '—', '$49.00', '៛200,900', '<span class="badge">refunded</span>', 'View Refund'],
    ]) +
    '<div class="card" style="margin-top:10px"><b>Summary (Dec 2026):</b> Paid USD $14,820.00 · Equivalent KHR ៛60,762,000 · Rate 1 USD = 4,100 KHR · Refunds $98.00 · Mismatch Alerts: 0</div>')

W['students'] = shell('Students', 'Admin › Students &amp; Enrollments', 'Students &amp; Enrollments', ['+ Manual Enroll', 'Export CSV'],
    filters('Course: All ▾', 'Source: All ▾', 'Status: Active ▾', 'Search name / phone / email…') +
    tbl(['Student', 'Phone', 'Locale', 'Course', 'Source', 'Progress', 'Streak', 'Certificate'], [
        ['Sreypov Pich / ពេជ្រ ស្រីពៅ', '+85512889900', 'km', 'CRS-001', 'khqr', '75.00%', '🔥 5d', 'In Progress'],
        ['Rithy Nhem / ញ៉ែម រិទ្ធី', '+85516778899', 'en', 'CRS-001', 'khqr', '100.00%', '🔥 12d', 'ELMS-2026-000142'],
        ['Bopha Chea / ជា បុប្ផា', '+85577445566', 'km', 'CRS-002', 'free', '50.00%', '🔥 1d', 'In Progress'],
        ['Vuthy Sok', '+85598112233', 'km', 'CRS-003', 'admin_grant', '25.00%', '—', 'In Progress'],
    ]) +
    '<div class="card" style="margin-top:10px"><b>Telegram Connected:</b> 78% of active students opted into daily 19:00 Asia/Phnom_Penh study-streak nudges.</div>')

# ---------------- frontend-web mockups (compact clean chrome)
def web_frame(active, body):
    nav = ''.join(f'<span style="margin-right:16px;font-weight:{"700" if n == active else "400"};color:{"#0284C7" if n == active else "#334155"}">{n}</span>' for n in ['Catalog', 'My Learning', 'Verify Cert'])
    return f'''<div style="width:1200px;height:740px;border:1px solid #94A3B8;display:flex;flex-direction:column;background:#F8FAFC">
    <div style="height:52px;background:#fff;border-bottom:1px solid #CBD5E1;display:flex;align-items:center;justify-content:space-between;padding:0 24px">
      <div style="font-weight:700;font-size:16px;color:#0F172A">🎓 ICT BMC Academy &nbsp;&nbsp; {nav}</div>
      <div><span class="pill">EN | ខ្មែរ</span> <span class="pill">$ USD | ៛ KHR</span> <span class="pill">Sreypov ▾</span></div>
    </div><div style="padding:18px 24px;flex:1;overflow:hidden">{body}</div></div>'''

W['web_catalog'] = web_frame('Catalog',
    '<div class="card" style="background:#0F172A;color:#fff;padding:24px;margin-bottom:14px"><div style="font-size:26px;font-weight:700">Learn In-Demand Tech &amp; Business Skills in Khmer &amp; English</div><div style="color:#CBD5E1;margin:6px 0 12px">រៀនជំនាញបច្ចេកវិទ្យា និងអាជីវកម្មជាភាសាខ្មែរ និងអង់គ្លេស · Pay instantly with Bakong KHQR</div><span class="f" style="padding:8px 14px;display:inline-block;width:360px">🔍 Search courses / ស្វែងរកវគ្គសិក្សា…</span></div>' +
    '<div style="display:flex;gap:8px;margin-bottom:12px"><span class="badge">All Categories</span><span class="pill">Software Dev</span><span class="pill">Data Analytics</span><span class="pill">Digital Literacy</span><span class="pill">Level: All ▾</span><span class="pill">Free / Paid ▾</span></div>' +
    '<div class="grid" style="grid-template-columns:repeat(3,1fr);gap:14px">' +
    ''.join(f'<div class="card" style="padding:0;overflow:hidden"><div class="ph" style="height:140px">{img}</div><div style="padding:12px"><span class="badge">{lvl}</span> <b>{rating}</b><div style="font-weight:700;font-size:15px;margin:6px 0 2px">{en}</div><div class="k" style="margin-bottom:8px">{kh}</div><div style="display:flex;justify-content:space-between;align-items:center"><b>{price}</b><span class="btn" style="margin:0;padding:4px 8px">View Course</span></div></div></div>'
            for img, lvl, rating, en, kh, price in [
                ('Course Thumbnail (16:9)', 'Intermediate', '★ 4.8', 'Full-Stack Web Dev (Python & Next.js)', 'ការអភិវឌ្ឍន៍គេហទំព័រ Full-Stack', '$49.00 / ៛200,900'),
                ('Course Thumbnail (16:9)', 'Beginner', '★ 4.9', 'Khmer Business Digital Literacy', 'អក្ខរកម្មឌីជីថលសម្រាប់អាជីវកម្ម', 'FREE / ឥតគិតថ្លៃ'),
                ('Course Thumbnail (16:9)', 'Intermediate', '★ 4.7', 'Data Analytics with SQL & Power BI', 'ការវិភាគទិន្នន័យ SQL & Power BI', '$35.00 / ៛143,500'),
            ]) + '</div>')

W['course_detail'] = web_frame('Catalog',
    '<div class="grid" style="grid-template-columns:1.6fr 1fr;gap:18px">' +
    '<div><span class="badge">Software Dev · Intermediate</span><h1 style="margin:6px 0">Full-Stack Web Dev with Python &amp; Next.js</h1><div class="k" style="font-size:14px;margin-bottom:10px">វគ្គបណ្តុះបណ្តាល Full-Stack · Instructor: <b>Meas Channtha (មាស ចន្ទថា)</b> · ★ 4.8 (112 reviews)</div>' +
    '<div class="card"><b>Syllabus Preview (3 Modules · 12 Lessons)</b>' + tbl(['Lesson', 'Type', 'Duration', 'Access'], [
        ['1.1 Welcome &amp; Setup', 'Video', '08:20', '<span class="badge">Free Preview ▶</span>'],
        ['1.2 Async SQLAlchemy 2.0', 'Video', '12:40', 'Enrolled only 🔒'],
        ['1.3 Architecture Guide PDF', 'Download', '—', 'Enrolled only 🔒'],
        ['2.1 App Router &amp; next-intl', 'Video', '10:00', '<span class="badge">Free Preview ▶</span>'],
        ['3.1 Final Assessment Quiz', 'Quiz', '15 mins', 'Pass 80% for Cert'],
    ]) + '</div></div>' +
    '<div class="card" style="padding:16px;border:2px solid #0284C7"><div style="font-weight:700;font-size:16px;margin-bottom:8px">Instant Checkout — Bakong KHQR</div>' +
    '<div class="lbl">Coupon Code</div><div style="display:flex;gap:6px;margin-bottom:8px"><span class="f" style="flex:1">KHMER15</span><span class="btn2" style="margin:0">Apply</span></div>' +
    '<div class="k">Subtotal: $49.00 · Discount (15%): −$7.35</div><div style="font-size:20px;font-weight:700;margin:6px 0">Total: $41.65 / ៛170,800</div>' +
    '<div class="ph" style="height:175px;margin:8px 0">EMVCo Bakong KHQR Code<br/>Scan with ABA / ACLEDA / Bakong</div>' +
    '<div class="btn" style="display:block;text-align:center;margin:0">Simulate Paid (Sandbox Mode)</div>' +
    '<div class="btn2" style="display:block;text-align:center;margin:6px 0 0">Upload ABA / ACLEDA Bank Slip</div></div></div>')

W['player'] = web_frame('My Learning',
    '<div class="grid" style="grid-template-columns:2fr 1fr;gap:14px">' +
    '<div><div class="ph" style="height:360px;background:#0F172A;color:#fff;font-size:16px">▶ Adaptive HLS Video Player (.m3u8) · Signed TTL 15 min<br/>Quality: 720p (Auto) · Speed: 1.0x · Resume: 05:12 / 10:00</div>' +
    '<div class="card" style="margin-top:10px"><div class="tabs"><span class="on">Lesson Notes (EN/KH)</span><span>Downloads (2)</span><span>Q&amp;A (5)</span><span>My Notes</span></div>' +
    '<div style="padding:8px 0">Next.js App Router uses `[locale]` dynamic segments for seamless English and Khmer switching with `Noto Sans Khmer` loaded via `next/font/google`.</div></div></div>' +
    '<div class="card"><b>CRS-001 Progress: 75.00%</b><div style="height:8px;background:#E2E8F0;border-radius:4px;margin:6px 0 10px"><div style="width:75%;height:8px;background:#15803D;border-radius:4px"></div></div>' +
    tbl(['Lesson', 'Done'], [
        ['1.1 Welcome &amp; Setup', '✅'], ['1.2 Async SQLAlchemy', '✅'], ['1.3 Architecture PDF', '✅'],
        ['2.1 App Router &amp; i18n', '▶ Now'], ['3.1 Final Quiz (80%)', '○'],
    ]) + '<div class="btn2" style="display:block;text-align:center;margin:12px 0 0;opacity:0.6">🔒 Certificate unlocks at 100%</div></div></div>')

W['quiz_runner'] = web_frame('My Learning',
    '<div style="max-width:860px;margin:0 auto"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><b>Final Assessment Quiz (Attempt 1 of 3)</b><span class="badge">⏱ Remaining: 11:42</span></div>' +
    '<div class="card" style="padding:18px;margin-bottom:12px"><div class="k">Question 4 of 10 · Pass threshold: 80.00%</div><div style="font-size:16px;font-weight:700;margin:6px 0">When does ELMS trigger ARQ bilingual certificate generation?</div><div class="k" style="margin-bottom:10px">តើពេលណាដែលប្រព័ន្ធបង្កើតវិញ្ញាបនបត្រដោយស្វ័យប្រវត្តិ?</div>' +
    '<div class="f" style="margin:6px 0">○ Immediately after KHQR payment</div><div class="f" style="margin:6px 0;border-color:#0284C7;background:#E0F2FE">● When progress_pct reaches 100% and all required quizzes pass</div><div class="f" style="margin:6px 0">○ When the student completes 50% of video lessons</div><div class="f" style="margin:6px 0">○ Only on the first day of every month</div></div>' +
    '<div style="display:flex;justify-content:space-between"><span class="btn2" style="margin:0">← Previous</span><span class="btn" style="margin:0">Submit Quiz &amp; Grade</span></div>' +
    '<div class="card" style="margin-top:14px;background:#F0FDF4;border-color:#86EFAC"><b>Instant Result Preview:</b> Score: <b>80.00% (8/10) — PASSED ✓</b> · Explanations unlocked &amp; Telegram score alert sent!</div></div>')

W['my_learning'] = web_frame('My Learning',
    '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px"><div><h1 style="margin:0">My Learning · ការសិក្សារបស់ខ្ញុំ</h1><div class="k">Telegram Mini App Ready · Synced with @ICTBMCAcademyBot</div></div><div class="card" style="background:#FEF3C7;border-color:#F59E0B"><b>🔥 5-Day Study Streak!</b><div class="k">Last study: Today (Asia/Phnom_Penh)</div></div></div>' +
    '<div class="tabs"><span class="on">Active Courses (2)</span><span>Completed (1)</span><span>Certificates (1)</span><span>Orders</span></div>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr;gap:14px;margin-top:10px">' +
    '<div class="card"><b>Full-Stack Web Dev (Python &amp; Next.js)</b><div class="k">Progress: 75.00% · Next: L2.1 App Router</div><div style="height:8px;background:#E2E8F0;border-radius:4px;margin:8px 0"><div style="width:75%;height:8px;background:#0284C7;border-radius:4px"></div></div><span class="btn" style="margin:0">Resume Learning</span></div>' +
    '<div class="card"><b>Khmer Business Digital Literacy</b><div class="k">Progress: 100.00% · Completed 28 Dec 2026</div><div style="height:8px;background:#E2E8F0;border-radius:4px;margin:8px 0"><div style="width:100%;height:8px;background:#15803D;border-radius:4px"></div></div><span class="btn2" style="margin:0">⬇ Download PDF Certificate</span></div></div>' +
    '<div class="card" style="margin-top:14px"><b>Telegram Bot Reminders</b> · Status: <span class="badge">Linked ✓</span> · Daily streak nudge at 19:00 ICT · Try <code>/mycourses</code> in chat.</div>')

W['verify_cert'] = web_frame('Verify Cert',
    '<div style="max-width:680px;margin:20px auto" class="card">' +
    '<div style="text-align:center;padding:12px"><span class="badge" style="background:#DCFCE7;color:#15803D;font-size:14px;padding:4px 14px">✔ VERIFIED AUTHENTIC CERTIFICATE</span>' +
    '<h1 style="margin:12px 0 4px">Rithy Nhem / ញ៉ែម រិទ្ធី</h1><div class="k">has successfully completed</div>' +
    '<div style="font-size:20px;font-weight:700;color:#0F172A;margin:10px 0 2px">Full-Stack Web Development with Python &amp; Next.js</div>' +
    '<div class="k" style="margin-bottom:14px">ការអភិវឌ្ឍន៍គេហទំព័រ Full-Stack ជាមួយ Python និង Next.js</div>' +
    '<div class="grid" style="grid-template-columns:1fr 1fr 1fr;text-align:left;margin:12px 0">' + field('Certificate Code', 'ELMS-2026-000142') + field('Issue Date', '29 Dec 2026') + field('Status', 'Issued (Valid)') + '</div>' +
    '<div class="ph" style="height:100px;width:100px;margin:10px auto">QR Code</div>' +
    '<div class="btn2" style="margin:6px 0 0">Print Verification</div></div></div>')

W['reports'] = shell('Reports', 'Admin › Reports &amp; Analytics', 'Reports Catalogue (24 Reports)', ['Export XLSX', 'Export PDF', 'Run'],
    '<div class="grid" style="grid-template-columns:1fr 3fr;gap:10px"><div class="card"><b>Categories</b><br>• RPT-01 Daily Revenue<br>• RPT-04 KHQR Reconciliation<br>• RPT-06 Course Completion<br>• RPT-11 Streak Retention<br>• RPT-12 Quiz Performance<br>• RPT-15 Certificates Issued<br>• RPT-19 Instructor Payouts<br>• RPT-23 ARQ Jobs Health</div>' +
    '<div class="card"><b>RPT-04 — Bakong KHQR Settlement Reconciliation</b>' + filters('From: 01 Dec 2026', 'To: 31 Dec 2026', 'Status: All ▾') +
    tbl(['Order', 'KHQR Ref', 'Currency', 'Expected', 'Confirmed', 'Mismatch', 'Paid At'], [
        ['ORD-2026-000105', 'MD5-8F29A...', 'KHR', '៛170,800', '៛170,800', 'No', '29 Dec 14:22'],
        ['ORD-2026-000104', 'MD5-3C10B...', 'USD', '$49.00', '$49.00', 'No', '29 Dec 11:05'],
    ]) + '<div class="k" style="margin-top:8px">Exports &gt; 5,000 rows run asynchronously via ARQ worker.</div></div></div>')

W['rbac_settings'] = shell('Users & Roles', 'Admin › Roles &amp; Permissions', 'RBAC Matrix &amp; Integrations', ['+ New Role', 'Save Matrix'],
    '<div class="tabs"><span class="on">Role Matrix</span><span>Integration Adapters</span><span>Exchange Rates</span><span>Audit Logs</span></div>' +
    tbl(['Role', 'DSH', 'CAT', 'CUR', 'VID', 'QIZ', 'ORD', 'ENR', 'CRT', 'TGB'], [
        ['Super Admin (SA)', 'V', 'VCUDM', 'VCUDPM', 'VCUDPM', 'VCUDPM', 'VCUDAPXRE', 'VCUDPRE', 'VCUPREM', 'VCUPM'],
        ['Academy Admin (AD)', 'V', 'VCUDM', 'VCUDPM', 'VCUDPM', 'VCUDPM', 'VCE', 'VCUPRE', 'VCUPREM', 'VCUPM'],
        ['Finance Officer (FN)', 'V', 'V', 'V', '—', '—', 'VCUDAJPXRE', 'VE', 'V', '—'],
        ['Instructor (IN)', 'V', 'V', 'VCUDPM', 'VCP', 'VCUDPM', '—', 'V', 'V', '—'],
        ['Student (ST)', '—', 'VCUD', '—', 'VC', 'VCP', 'VCX', 'V', 'VE', 'VCD'],
    ]) +
    '<div class="card" style="margin-top:10px"><b>Active Adapters:</b> video_hls: <code>local_minio</code> (switchable: Cloudflare Stream / Bunny.net) · khqr: <code>sandbox_khqr</code> · telegram: <code>active</code> · Exchange Rate: <b>1 USD = 4,100 KHR</b></div>')

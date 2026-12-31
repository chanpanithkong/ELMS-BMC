import asyncio
import io
import random
import shutil
import subprocess
import tempfile
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.rbac import ACTION_LABELS, DEFAULT_RBAC_MATRIX, MODULES, ROLE_DEFINITIONS
from app.core.security import hash_password, today_local, utcnow
from app.models import (
    AcademySetting, Announcement, ArqJob, Category, Certificate, CertificateTemplate,
    Course, CourseFaq, CourseInstructor, CourseReview, CourseTag, Coupon, Currency,
    Enrollment, EnrollmentEvent, ExchangeRate, InstructorProfile, IntegrationConfig,
    KhqrTransaction, Lesson, LessonProgress, LessonResource, MediaAsset, Module,
    Notification, NotificationTemplate, NumberingSequence, Order, OrderItem,
    PaymentMethod, Permission, Quiz, QuizAttempt, QuizQuestion, Role, RolePermission,
    StudentProfile, StudyStreakLog, SupportTicket, SupportTicketMessage, TaxCode,
    TelegramBotCommand, User, UserRole,
)
from app.services.audit_service import write_audit_log
from app.services.certificate_service import render_certificate_pdf_bytes
from app.services.storage_service import get_object_bytes, put_object_bytes


def _ensure_sample_media_assets() -> None:
    """Idempotently generate a genuine playable 6s FFmpeg HLS stream + sample PDF worksheet."""
    if not get_object_bytes("hls/sample/seg_000.ts"):
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg:
            with tempfile.TemporaryDirectory() as tmp:
                out_dir = Path(tmp)
                manifest = out_dir / "master.m3u8"
                seg_pat = str(out_dir / "seg_%03d.ts")
                cmd = [
                    ffmpeg, "-y",
                    "-f", "lavfi", "-i", "testsrc2=duration=6:size=640x360:rate=25",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                    "-c:v", "libx264", "-preset", "ultrafast", "-profile:v", "baseline",
                    "-level", "3.0", "-pix_fmt", "yuv420p", "-g", "25", "-keyint_min", "25",
                    "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-ar", "44100",
                    "-shortest",
                    "-f", "hls", "-hls_time", "3", "-hls_list_size", "0",
                    "-hls_segment_filename", seg_pat,
                    str(manifest),
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if proc.returncode == 0 and manifest.exists():
                    put_object_bytes("hls/sample/master.m3u8", manifest.read_bytes(), content_type="application/vnd.apple.mpegurl")
                    for seg in sorted(out_dir.glob("seg_*.ts")):
                        put_object_bytes(f"hls/sample/{seg.name}", seg.read_bytes(), content_type="video/mp2t")
        if not get_object_bytes("hls/sample/master.m3u8"):
            put_object_bytes(
                "hls/sample/master.m3u8",
                b"#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:6\n#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-ENDLIST\n",
                content_type="application/vnd.apple.mpegurl",
            )

    if not get_object_bytes("resources/elms_architecture.pdf"):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.pdfgen import canvas

            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=A4)
            w, h = A4
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(0, h - 90, w, 90, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 20)
            c.drawString(48, h - 48, "ICT BMC ELMS - Architecture Reference Sheet")
            c.setFont("Helvetica", 11)
            c.drawString(48, h - 70, "4-Folder Monorepo | FastAPI + SQLAlchemy 2.0 + PostgreSQL + Redis ARQ + Next.js")

            y = h - 135
            sections = [
                ("1. Monorepo Layout", [
                    "docs/            - SRS, ERD, API_CONTRACT, DEPLOYMENT documentation",
                    "backend/         - FastAPI async REST API, Alembic migrations, ARQ worker",
                    "frontend-web/    - Student learning portal & Telegram Mini App (EN/KH)",
                    "frontend-admin/  - Admin & Instructor console with RBAC Matrix (EN/KH)",
                ]),
                ("2. Money & Localization Rules", [
                    "Store base prices & USD amounts using NUMERIC(18,4) and Python Decimal.",
                    "Convert KHR using active exchange_rate and round to nearest 100 Riel.",
                    "Never use FLOAT for currency, tax, discount, or exchange rate values.",
                ]),
                ("3. Key Integrations", [
                    "Video Streaming  - Protected HLS (.m3u8 + .ts) with signed expiring tokens.",
                    "Bakong KHQR      - Atomic SELECT FOR UPDATE order confirm + enrollment unlock.",
                    "Telegram Bot     - /mycourses, /streak, daily 19:00 ICT nudges & Mini App login.",
                ]),
                ("4. Certificates & Audit", [
                    "100% progress + passed quizzes auto-queue ARQ PDF generation with QR verify.",
                    "Audit trail uses SHA-256 hash chaining verifiable from Settings -> Audit Trail.",
                ]),
            ]
            for heading, bullets in sections:
                c.setFillColor(colors.HexColor("#0284c7"))
                c.setFont("Helvetica-Bold", 13)
                c.drawString(48, y, heading)
                y -= 20
                c.setFillColor(colors.HexColor("#1e293b"))
                c.setFont("Helvetica", 10.5)
                for b in bullets:
                    c.drawString(60, y, f"- {b}")
                    y -= 16
                y -= 14

            c.setFillColor(colors.HexColor("#64748b"))
            c.setFont("Helvetica", 9)
            c.drawString(48, 40, "Generated by ICT BMC Digital Academy | https://elms.ictbmc.kh")
            c.showPage()
            c.save()
            put_object_bytes("resources/elms_architecture.pdf", buf.getvalue(), content_type="application/pdf")
        except Exception:
            pass


async def seed_database(db: AsyncSession) -> None:
    # 1. Currencies
    for code, name, sym, dp, unit in [
        ("USD", "United States Dollar", "$", 2, Decimal("0.0100")),
        ("KHR", "Cambodian Riel", "៛", 0, Decimal("100.0000")),
    ]:
        if not (await db.execute(select(Currency).where(Currency.code == code))).scalar_one_or_none():
            db.add(Currency(code=code, name=name, symbol=sym, decimal_places=dp, rounding_unit=unit))
    await db.flush()

    # 2. Academy Settings
    if not (await db.execute(select(AcademySetting))).scalar_one_or_none():
        db.add(
            AcademySetting(
                academy_name_en="ICT BMC Digital Academy",
                academy_name_kh="បណ្ឌិត្យសភាឌីជីថល ICT BMC",
                tax_id="K000-000000000",
                vat_registered=False,
                base_currency="USD",
                display_secondary_currency="KHR",
                default_exchange_rate=Decimal("4100.00000000"),
                time_zone="Asia/Phnom_Penh",
                video_complete_threshold_pct=Decimal("90.00"),
                signed_url_ttl_secs=900,
                streak_reminder_hour_local=19,
                support_email="support@elms.ictbmc.kh",
                support_telegram="@ICTBMCAcademyBot",
            )
        )

    # 3. Exchange rate & Tax codes
    if not (await db.execute(select(ExchangeRate))).scalar_one_or_none():
        db.add(
            ExchangeRate(
                from_currency="USD",
                to_currency="KHR",
                rate=Decimal("4100.00000000"),
                effective_from=date(2026, 1, 1),
                source="manual",
            )
        )
    nt_tax = (await db.execute(select(TaxCode).where(TaxCode.code == "NT"))).scalar_one_or_none()
    if not nt_tax:
        nt_tax = TaxCode(code="NT", name_en="Educational Exempt (0%)", name_kh="លើកលែងពន្ធអប់រំ (0%)", rate_pct=Decimal("0.00"), is_inclusive=False, effective_from=date(2026, 1, 1))
        db.add(nt_tax)
    if not (await db.execute(select(TaxCode).where(TaxCode.code == "VAT10"))).scalar_one_or_none():
        db.add(TaxCode(code="VAT10", name_en="Standard VAT 10% (B2B)", name_kh="អាករលើតម្លៃបន្ថែម 10%", rate_pct=Decimal("10.00"), is_inclusive=False, effective_from=date(2026, 1, 1)))
    await db.flush()

    # 4. Payment methods & Integrations
    for code, en, kh, manual in [
        ("khqr", "Bakong KHQR", "បាគង KHQR", False),
        ("free", "Free Enrollment", "ចុះឈ្មោះឥតគិតថ្លៃ", False),
        ("manual_bank", "Manual Bank Transfer (ABA/ACLEDA)", "ផ្ទេរប្រាក់តាមធនាគារ", True),
    ]:
        if not (await db.execute(select(PaymentMethod).where(PaymentMethod.code == code))).scalar_one_or_none():
            db.add(PaymentMethod(code=code, name_en=en, name_kh=kh, requires_manual_approval=manual, bank_account_info={"bank": "ABA Bank", "account": "001 234 567"} if manual else None))

    for ptype, aname, mode, active, cfg in [
        ("video_hls", "local_minio", "sandbox", True, {"renditions": ["360p", "720p", "1080p"]}),
        ("video_hls", "cloudflare_stream", "production", False, {}),
        ("video_hls", "bunny_net", "production", False, {}),
        ("khqr", "sandbox_khqr", "sandbox", True, {"merchant": "ICTBMCDIGITAL"}),
        ("telegram", "telegram_bot", "sandbox", True, {"username": "ICTBMCAcademyBot"}),
        ("smtp", "smtp_default", "sandbox", False, {}),
    ]:
        if not (await db.execute(select(IntegrationConfig).where(IntegrationConfig.provider_type == ptype, IntegrationConfig.adapter_name == aname))).scalar_one_or_none():
            db.add(IntegrationConfig(provider_type=ptype, adapter_name=aname, mode=mode, is_active=active, config_json=cfg))

    # 5. Numbering sequences
    yr = str(today_local().year)
    for dt, pat, nxt in [
        ("ORD", "{DT}-{YYYY}-{SEQ:6}", 120),
        ("CRT", "ELMS-{YYYY}-{SEQ:6}", 145),
        ("RFD", "{DT}-{YYYY}-{SEQ:5}", 10),
        ("PAY", "{DT}-{YYYY}-{SEQ:5}", 5),
        ("TKT", "{DT}-{YYYY}-{SEQ:6}", 10),
        ("PRF", "{DT}-{YYYY}-{SEQ:5}", 10),
    ]:
        if not (await db.execute(select(NumberingSequence).where(NumberingSequence.doc_type == dt, NumberingSequence.period_key == yr))).scalar_one_or_none():
            db.add(NumberingSequence(doc_type=dt, period_key=yr, pattern=pat, next_value=nxt))

    # 6. Roles & Permissions
    role_map: dict[str, Role] = {}
    for code, name, desc in ROLE_DEFINITIONS:
        r = (await db.execute(select(Role).where(Role.code == code))).scalar_one_or_none()
        if not r:
            r = Role(code=code, name=name, description=desc, is_system=True)
            db.add(r)
            await db.flush()
        role_map[code] = r

    perm_map: dict[tuple[str, str], Permission] = {}
    for mod, _mname in MODULES:
        for act, alabel in ACTION_LABELS.items():
            pcode = f"{mod.lower()}:{act}"
            p = (await db.execute(select(Permission).where(Permission.code == pcode))).scalar_one_or_none()
            if not p:
                p = Permission(code=pcode, module_code=mod, action=act, description=f"{mod} {alabel}")
                db.add(p)
                await db.flush()
            perm_map[(mod, act)] = p

    for rcode, mods in DEFAULT_RBAC_MATRIX.items():
        role = role_map[rcode]
        for mod, letters in mods.items():
            for ch in letters:
                perm = perm_map.get((mod, ch))
                if perm:
                    exists = (
                        await db.execute(select(RolePermission).where(RolePermission.role_id == role.id, RolePermission.permission_id == perm.id))
                    ).scalar_one_or_none()
                    if not exists:
                        db.add(RolePermission(role_id=role.id, permission_id=perm.id))

    # 7. Notification templates & Telegram commands
    for code, ch, se, sk, be, bk in [
        ("welcome_enrollment", "telegram", "Welcome!", "សូមស្វាគមន៍!", "Welcome to {{course_title}}!", "សូមស្វាគមន៍មកកាន់ {{course_title}}!"),
        ("daily_streak_nudge", "telegram", "Keep your streak!", "រក្សា Streak របស់អ្នក!", "Study today to keep your {{streak_days}}-day streak!", "សិក្សាថ្ងៃនេះដើម្បីរក្សា Streak {{streak_days}} ថ្ងៃរបស់អ្នក!"),
        ("quiz_score_alert", "telegram", "Quiz score", "លទ្ធផលតេស្ត", "You scored {{score_pct}}%!", "អ្នកទទួលបាន {{score_pct}}%!"),
        ("cert_ready", "telegram", "Certificate ready", "វិញ្ញាបនបត្ររួចរាល់", "Download your certificate: {{certificate_code}}", "ទាញយកវិញ្ញាបនបត្ររបស់អ្នក: {{certificate_code}}"),
    ]:
        if not (await db.execute(select(NotificationTemplate).where(NotificationTemplate.code == code, NotificationTemplate.channel == ch))).scalar_one_or_none():
            db.add(NotificationTemplate(code=code, channel=ch, subject_en=se, subject_kh=sk, body_en=be, body_kh=bk))

    for cmd, en, kh in [
        ("start", "Start & link your ELMS account", "ចាប់ផ្តើម និងភ្ជាប់គណនី ELMS"),
        ("mycourses", "List active courses and progress %", "បង្ហាញវគ្គសិក្សា និងភាគរយវឌ្ឍនភាព"),
        ("streak", "Check your daily study streak", "ពិនិត្យ Streak ការសិក្សាប្រចាំថ្ងៃ"),
        ("help", "Show available bot commands", "បង្ហាញពាក្យបញ្ជាទាំងអស់"),
    ]:
        if not (await db.execute(select(TelegramBotCommand).where(TelegramBotCommand.command == cmd))).scalar_one_or_none():
            db.add(TelegramBotCommand(command=cmd, description_en=en, description_kh=kh))

    if not (await db.execute(select(CertificateTemplate).where(CertificateTemplate.code == "DEFAULT"))).scalar_one_or_none():
        db.add(CertificateTemplate(code="DEFAULT", name="ICT BMC Standard Bilingual A4", signatory_name="Dr. Vannak Keo", signatory_title="Academy Director", is_default=True))

    await db.flush()

    # 8. Users (1 admin, 1 finance, 1 instructor, 3 students)
    async def get_or_create_user(email: str, name: str, phone: str, pwd: str, portal: str, rbac: str, scope: str, locale: str = "km", streak: int = 0) -> User:
        u = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
        if not u:
            u = User(
                email=email,
                full_name=name,
                phone=phone,
                hashed_password=hash_password(pwd),
                role=portal,
                preferred_locale=locale,
                streak_days=streak,
                last_study_date=today_local() if streak > 0 else None,
                is_active=True,
            )
            db.add(u)
            await db.flush()
            db.add(UserRole(user_id=u.id, role_id=role_map[rbac].id, record_scope=scope))
            if portal == "student":
                db.add(StudentProfile(user_id=u.id, province="Phnom Penh", reminders_opt_in=True))
            if portal == "instructor":
                db.add(
                    InstructorProfile(
                        user_id=u.id,
                        headline_en="Senior Full-Stack Architect & Educator",
                        headline_kh="ស្ថាបត្យករកម្មវិធី Full-Stack និងគ្រូបណ្តុះបណ្តាល",
                        bio_en="10+ years building enterprise Python, PostgreSQL, and Next.js platforms across Cambodia.",
                        bio_kh="បទពិសោធន៍ជាង ១០ ឆ្នាំក្នុងការអភិវឌ្ឍន៍ប្រព័ន្ធ Python, PostgreSQL និង Next.js នៅកម្ពុជា។",
                        revenue_share_pct=Decimal("30.00"),
                    )
                )
        return u

    admin = await get_or_create_user("admin@elms.ictbmc.kh", "Vannak Keo", "+85512000001", "Admin@12345", "admin", "SA", "all", "en")
    await get_or_create_user("finance@elms.ictbmc.kh", "Chantha Sok", "+85512000002", "Finance@12345", "admin", "FN", "all", "en")
    instructor = await get_or_create_user("instructor@elms.ictbmc.kh", "Meas Channtha", "+85512000003", "Instructor@12345", "instructor", "IN", "assigned", "km")
    student1 = await get_or_create_user("student@elms.ictbmc.kh", "Sreypov Pich", "+85512889900", "Student@12345", "student", "ST", "own", "km", streak=5)
    student2 = await get_or_create_user("rithy.nhem@example.com", "Rithy Nhem", "+85516778899", "Student@12345", "student", "ST", "own", "en", streak=12)
    student3 = await get_or_create_user("bopha.chea@example.com", "Bopha Chea", "+85577445566", "Student@12345", "student", "ST", "own", "km", streak=1)
    await db.flush()

    # Ensure real playable FFmpeg HLS sample + sample PDF worksheet exist even on re-seed
    _ensure_sample_media_assets()

    # Check if catalog already seeded
    existing_course = (await db.execute(select(Course).where(Course.slug == "fullstack-python-nextjs"))).scalar_one_or_none()
    if existing_course:
        await db.commit()
        return

    # 9. Categories
    cat_dev = Category(slug="software-dev", name_en="Software Development", name_kh="ការអភិវឌ្ឍន៍កម្មវិធី", icon="Code2", sort_order=0)
    cat_dig = Category(slug="digital-literacy", name_en="Business & Digital Literacy", name_kh="អក្ខរកម្មឌីជីថល និងអាជីវកម្ម", icon="Briefcase", sort_order=1)
    cat_data = Category(slug="data-analytics", name_en="Data & Analytics", name_kh="ទិន្នន័យ និងការវិភាគ", icon="BarChart3", sort_order=2)
    db.add_all([cat_dev, cat_dig, cat_data])
    await db.flush()

    for slug, en, kh in [("python", "Python", "Python"), ("nextjs", "Next.js", "Next.js"), ("cambodia", "Cambodia Tech", "បច្ចេកវិទ្យាកម្ពុជា")]:
        db.add(CourseTag(slug=slug, name_en=en, name_kh=kh))

    # 10. Courses (2 core bilingual + 1 extra)
    c1 = Course(
        category_id=cat_dev.id,
        instructor_id=instructor.id,
        slug="fullstack-python-nextjs",
        title_en="Full-Stack Web Development with Python & Next.js",
        title_kh="ការអភិវឌ្ឍន៍គេហទំព័រ Full-Stack ជាមួយ Python និង Next.js",
        summary_en="Build production-ready bilingual web applications with FastAPI, SQLAlchemy 2.0, PostgreSQL, Redis, Bakong KHQR, and Next.js App Router.",
        summary_kh="បង្កើតគេហទំព័រកម្រិតផលិតកម្មពីរភាសាជាមួយ FastAPI, PostgreSQL, Redis, Bakong KHQR និង Next.js App Router។",
        description_en="Hands-on engineering curriculum tailored for Cambodian developers covering async APIs, HLS adaptive video streaming, Docker Compose, and Telegram Mini Apps.",
        description_kh="កម្មវិធីសិក្សាអនុវត្តផ្ទាល់សម្រាប់អ្នកអភិវឌ្ឍន៍កម្ពុជា រួមមាន Async API, HLS Video, Docker Compose និង Telegram Mini App។",
        level="intermediate",
        price_usd=Decimal("49.0000"),
        is_free=False,
        status="published",
        certificate_enabled=True,
        avg_rating=Decimal("4.85"),
        enrolled_count=42,
        total_duration_secs=3600,
        tax_code_id=nt_tax.id,
        published_at=utcnow(),
    )
    c2 = Course(
        category_id=cat_dig.id,
        instructor_id=instructor.id,
        slug="khmer-digital-literacy",
        title_en="Khmer Business Digital Literacy & Productivity",
        title_kh="អក្ខរកម្មឌីជីថល និងផលិតភាពសម្រាប់អាជីវកម្ម",
        summary_en="Essential free course mastering modern cloud docs, digital payments (Bakong KHQR), online safety, and Telegram business workflows.",
        summary_kh="វគ្គសិក្សាឥតគិតថ្លៃដើម្បីស្វែងយល់ពីឯកសារអនឡាញ ការទូទាត់ KHQR សុវត្ថិភាពអ៊ីនធឺណិត និង Telegram សម្រាប់អាជីវកម្ម។",
        level="beginner",
        price_usd=Decimal("0.0000"),
        is_free=True,
        status="published",
        certificate_enabled=True,
        avg_rating=Decimal("4.92"),
        enrolled_count=128,
        total_duration_secs=1800,
        tax_code_id=nt_tax.id,
        published_at=utcnow(),
    )
    c3 = Course(
        category_id=cat_data.id,
        instructor_id=instructor.id,
        slug="data-analytics-sql-powerbi",
        title_en="Data Analytics with SQL & Power BI",
        title_kh="ការវិភាគទិន្នន័យជាមួយ SQL និង Power BI",
        summary_en="Turn raw business data into executive KPIs, dual-currency dashboards, and cohort retention reports.",
        summary_kh="បំប្លែងទិន្នន័យអាជីវកម្មទៅជាផ្ទាំងគ្រប់គ្រង KPI និងរបាយការណ៍វិភាគកម្រិតប្រតិបត្តិ។",
        level="intermediate",
        price_usd=Decimal("35.0000"),
        is_free=False,
        status="published",
        certificate_enabled=True,
        avg_rating=Decimal("4.75"),
        enrolled_count=29,
        total_duration_secs=2400,
        tax_code_id=nt_tax.id,
        published_at=utcnow(),
    )
    db.add_all([c1, c2, c3])
    await db.flush()

    for c in (c1, c2, c3):
        db.add(CourseInstructor(course_id=c.id, user_id=instructor.id, role_label="lead", split_pct=Decimal("100.00")))
        db.add(CourseFaq(course_id=c.id, question_en="Do I receive a verifiable certificate?", question_kh="តើខ្ញុំទទួលបានវិញ្ញាបនបត្រដែលអាចផ្ទៀងផ្ទាត់បានទេ?", answer_en="Yes! Upon 100% completion and passing required quizzes, a bilingual PDF certificate with QR verification code is issued automatically.", answer_kh="បាទ/ចាស! ពេលបញ្ចប់ ១០០% និងប្រឡងជាប់ អ្នកនឹងទទួលបានវិញ្ញាបនបត្រ PDF ពីរភាសាមានកូដ QR។", sort_order=0))

    # 11. Modules & Lessons for CRS-001
    m1 = Module(course_id=c1.id, title_en="Module 1: FastAPI & Async PostgreSQL", title_kh="មេរៀនទី ១៖ FastAPI និង Async PostgreSQL", sort_order=0)
    m2 = Module(course_id=c1.id, title_en="Module 2: Next.js Bilingual Frontend & Assessment", title_kh="មេរៀនទី ២៖ Next.js ពីរភាសា និងការវាយតម្លៃ", sort_order=1)
    db.add_all([m1, m2])
    await db.flush()

    # Sample HLS key (generated idempotently above by _ensure_sample_media_assets)
    sample_hls_key = "hls/sample/master.m3u8"
    media1 = MediaAsset(
        course_id=c1.id, asset_type="video", provider="local_minio",
        raw_object_key="raw/intro_fastapi.mp4", hls_manifest_key=sample_hls_key,
        mime_type="video/mp4", size_bytes=24_500_000, duration_secs=600, resolution_max="1080p", ready_for_playback=True,
    )
    db.add(media1)
    await db.flush()

    l1 = Lesson(module_id=m1.id, title_en="Welcome & 4-Folder Monorepo Overview", title_kh="ការណែនាំ និងរចនាសម្ព័ន្ធ Monorepo", type="video", video_url_or_key=sample_hls_key, media_asset_id=media1.id, duration_secs=600, content_en="Overview of docs, backend, frontend-admin, and frontend-web architecture.", content_kh="ទិដ្ឋភាពទូទៅនៃ docs, backend, frontend-admin និង frontend-web។", is_free_preview=True, sort_order=0)
    l2 = Lesson(module_id=m1.id, title_en="SQLAlchemy 2.0 Async Models & Exact Money", title_kh="គំរូទិន្នន័យ SQLAlchemy 2.0 និង NUMERIC", type="article", duration_secs=300, content_en="Always store USD and KHR values using **NUMERIC(18,4)** and Python `Decimal`. Never use FLOAT for money.", content_kh="ត្រូវប្រើប្រាស់ប្រភេទទិន្នន័យ **NUMERIC(18,4)** និង `Decimal` សម្រាប់ប្រាក់។ កុំប្រើ FLOAT ជាដាច់ខាត។", is_free_preview=False, sort_order=1)
    l3 = Lesson(module_id=m1.id, title_en="Architecture Reference Sheet (PDF)", title_kh="ឯកសារយោងស្ថាបត្យកម្ម (PDF)", type="download", duration_secs=180, attachment_url="resources/elms_architecture.pdf", is_free_preview=False, sort_order=2)
    l4 = Lesson(module_id=m2.id, title_en="Bakong KHQR Atomic Unlock Pattern", title_kh="គំរូដោះសោវគ្គសិក្សា Bakong KHQR", type="video", video_url_or_key=sample_hls_key, media_asset_id=media1.id, duration_secs=600, content_en="Use SELECT ... FOR UPDATE to lock pending orders and unlock enrollments atomically.", content_kh="ប្រើ SELECT ... FOR UPDATE ដើម្បីធានាសុវត្ថិភាពក្នុងការដោះសោវគ្គសិក្សា។", is_free_preview=False, sort_order=0)
    l5 = Lesson(module_id=m2.id, title_en="Final Assessment Quiz", title_kh="តេស្តវាយតម្លៃបញ្ចប់វគ្គ", type="quiz", duration_secs=900, is_free_preview=False, sort_order=1)
    db.add_all([l1, l2, l3, l4, l5])
    await db.flush()

    db.add(LessonResource(lesson_id=l3.id, title_en="ELMS Schema Cheat Sheet", title_kh="សន្លឹកកិច្ចការ Schema ELMS", resource_type="file", url_or_key="resources/elms_architecture.pdf", sort_order=0))

    # Modules & Lessons for CRS-002 (Free)
    m2_1 = Module(course_id=c2.id, title_en="Module 1: Digital Tools for Cambodia SMEs", title_kh="មេរៀនទី ១៖ ឧបករណ៍ឌីជីថលសម្រាប់អាជីវកម្ម", sort_order=0)
    db.add(m2_1)
    await db.flush()
    l2_1 = Lesson(module_id=m2_1.id, title_en="Getting Started with KHQR Payments", title_kh="ការចាប់ផ្តើមប្រើប្រាស់ KHQR", type="video", video_url_or_key=sample_hls_key, duration_secs=300, is_free_preview=True, sort_order=0)
    l2_2 = Lesson(module_id=m2_1.id, title_en="Online Security Essentials", title_kh="មូលដ្ឋានគ្រឹះសុវត្ថិភាពអ៊ីនធឺណិត", type="article", duration_secs=240, content_en="Enable 2FA, verify QR codes before paying, and never share OTPs.", content_kh="បើក 2FA ផ្ទៀងផ្ទាត់កូដ QR មុនពេលទូទាត់ និងកុំចែករំលែកលេខ OTP។", is_free_preview=True, sort_order=1)
    db.add_all([l2_1, l2_2])

    # Modules & Lessons for CRS-003
    m3_1 = Module(course_id=c3.id, title_en="Module 1: SQL Foundations", title_kh="មេរៀនទី ១៖ មូលដ្ឋានគ្រឹះ SQL", sort_order=0)
    db.add(m3_1)
    await db.flush()
    db.add(Lesson(module_id=m3_1.id, title_en="SQL Aggregations & Window Functions", title_kh="SQL Aggregations និង Window Functions", type="video", video_url_or_key=sample_hls_key, duration_secs=600, is_free_preview=True, sort_order=0))

    # 12. Quiz + 5 rich bilingual MCQ questions
    quiz = Quiz(lesson_id=l5.id, passing_score_pct=Decimal("80.00"), time_limit_mins=15, max_attempts=3, shuffle_questions=False, is_required_for_cert=True)
    db.add(quiz)
    await db.flush()

    sample_qs = [
        ("Which PostgreSQL type guarantees exact monetary precision?", "តើប្រភេទទិន្នន័យ PostgreSQL ណាដែលធានាភាពត្រឹមត្រូវនៃប្រាក់?", [{"en": "FLOAT", "kh": "FLOAT"}, {"en": "NUMERIC(18,4)", "kh": "NUMERIC(18,4)"}, {"en": "DOUBLE", "kh": "DOUBLE"}, {"en": "REAL", "kh": "REAL"}], 1, "NUMERIC avoids binary floating-point rounding drift.", "NUMERIC ការពារកំហុសបង្គត់ទសភាគ។"),
        ("How long should signed HLS playback URLs remain valid by default?", "តើតំណភ្ជាប់ HLS ដែលបានចុះហត្ថលេខាគួរមានសុពលភាពប៉ុន្មានវិនាទី?", [{"en": "900 seconds (15 min)", "kh": "900 វិនាទី (15 នាទី)"}, {"en": "30 days", "kh": "30 ថ្ងៃ"}, {"en": "Never expire", "kh": "មិនផុតកំណត់"}, {"en": "1 year", "kh": "1 ឆ្នាំ"}], 0, "Short-lived URLs deter unauthorized video sharing.", "តំណភ្ជាប់រយៈពេលខ្លីជួយការពារការចែករំលែកវីដេអូដោយគ្មានការអនុញ្ញាត។"),
        ("Which timezone evaluates ELMS daily study streaks?", "តើតំបន់ពេលវេលាណាត្រូវបានប្រើដើម្បីគណនា Study Streak?", [{"en": "UTC", "kh": "UTC"}, {"en": "Asia/Phnom_Penh", "kh": "Asia/Phnom_Penh"}, {"en": "America/New_York", "kh": "America/New_York"}, {"en": "Europe/London", "kh": "Europe/London"}], 1, "Cambodia operates in Asia/Phnom_Penh (UTC+7).", "ប្រទេសកម្ពុជាប្រើតំបន់ពេលវេលា Asia/Phnom_Penh (UTC+7)។"),
        ("What happens when Bakong KHQR confirms a pending order?", "តើមានអ្វីកើតឡើងនៅពេល Bakong KHQR បញ្ជាក់ការទូទាត់?", [{"en": "Manual email only", "kh": "ផ្ញើអ៊ីមែលដោយដៃ"}, {"en": "Atomic paid + unlock enrollment + Telegram alert", "kh": "ដោះសោវគ្គសិក្សា និងផ្ញើ Telegram ភ្លាមៗ"}, {"en": "Wait 7 days", "kh": "រង់ចាំ 7 ថ្ងៃ"}, {"en": "Delete order", "kh": "លុបការបញ្ជាទិញ"}], 1, "Confirmed payments atomically unlock enrollments.", "ការទូទាត់ដែលបានបញ្ជាក់នឹងដោះសោវគ្គសិក្សាដោយស្វ័យប្រវត្តិ។"),
        ("What is the default video watch completion threshold?", "តើភាគរយមើលវីដេអូប៉ុន្មានដើម្បីចាត់ទុកថាបានបញ្ចប់មេរៀន?", [{"en": "25%", "kh": "25%"}, {"en": "50%", "kh": "50%"}, {"en": "90%", "kh": "90%"}, {"en": "10%", "kh": "10%"}], 2, "Watching >= 90% auto-completes the video lesson.", "ការមើល >= 90% នឹងបញ្ចប់មេរៀនវីដេអូដោយស្វ័យប្រវត្តិ។"),
    ]
    for idx, (qe, qk, opts, corr, ee, ek) in enumerate(sample_qs):
        db.add(QuizQuestion(quiz_id=quiz.id, question_en=qe, question_kh=qk, options_json=opts, correct_option_index=corr, explanation_en=ee, explanation_kh=ek, sort_order=idx))

    # 13. Coupons
    db.add(
        Coupon(
            code="KHMER15",
            discount_type="percent",
            discount_value=Decimal("15.0000"),
            max_uses=500,
            used_count=12,
            valid_from=utcnow() - timedelta(days=30),
            valid_until=utcnow() + timedelta(days=365),
            is_active=True,
        )
    )

    # 14. Seed 12 months of sample orders, enrollments & streaks so Dashboard & Reports look live immediately
    today = today_local()
    for i in range(1, 13):
        m_date = today - timedelta(days=(12 - i) * 28)
        ord_no = f"ORD-{m_date.year}-{str(i).zfill(6)}"
        course_pick = c1 if i % 3 != 0 else c3
        amt_usd = Decimal(course_pick.price_usd)
        disc_usd = Decimal("7.3500") if (i % 4 == 0 and course_pick.id == c1.id) else Decimal("0.0000")
        net_usd = amt_usd - disc_usd
        amt_khr = (net_usd * Decimal("4100") / Decimal("100")).quantize(Decimal("1")) * Decimal("100")
        o = Order(
            doc_no=ord_no,
            doc_date=m_date,
            status="paid",
            currency_code="USD" if i % 2 == 0 else "KHR",
            exchange_rate=Decimal("4100.00000000"),
            user_id=student2.id if i % 2 == 0 else student1.id,
            course_id=course_pick.id,
            subtotal_usd=amt_usd,
            discount_usd=disc_usd,
            tax_usd=Decimal("0.0000"),
            amount_usd=net_usd,
            amount_khr=amt_khr,
            rounding_diff_khr=Decimal("0.0000"),
            payment_method="khqr" if i % 5 != 0 else "manual_bank",
            khqr_ref=f"SEED-MD5-{i:04d}-{uuid.uuid4().hex[:8]}",
            paid_at=datetime.combine(m_date, datetime.min.time(), tzinfo=timezone.utc),
        )
        db.add(o)
        await db.flush()
        db.add(OrderItem(parent_id=o.id, line_no=1, course_id=course_pick.id, qty=1, unit_price_usd=amt_usd, discount_usd=disc_usd, tax_usd=Decimal("0.0000"), line_total_usd=net_usd))
        db.add(KhqrTransaction(order_id=o.id, khqr_md5=f"{i:032x}", qr_payload="00020101021229...6304SEED", currency=o.currency_code, amount=amt_khr if o.currency_code == "KHR" else net_usd, bakong_hash=f"BK-SEED-{i:05d}", webhook_status="confirmed", confirmed_at=o.paid_at))

    # Active & Completed enrollments for demo students
    enr1 = Enrollment(user_id=student1.id, course_id=c1.id, source="khqr", status="active", enrolled_at=utcnow() - timedelta(days=10), progress_pct=Decimal("60.00"))
    enr2 = Enrollment(user_id=student2.id, course_id=c1.id, source="khqr", status="completed", enrolled_at=utcnow() - timedelta(days=25), completed_at=utcnow() - timedelta(days=2), progress_pct=Decimal("100.00"))
    enr3 = Enrollment(user_id=student3.id, course_id=c2.id, source="free", status="active", enrolled_at=utcnow() - timedelta(days=3), progress_pct=Decimal("50.00"))
    db.add_all([enr1, enr2, enr3])
    await db.flush()
    db.add_all([
        EnrollmentEvent(enrollment_id=enr1.id, event_type="granted", actor_user_id=student1.id, note="Bakong KHQR demo unlock"),
        EnrollmentEvent(enrollment_id=enr2.id, event_type="completed", actor_user_id=student2.id, note="100% progress + quiz passed"),
        LessonProgress(user_id=student1.id, lesson_id=l1.id, watched_secs=600, is_completed=True, completed_at=utcnow() - timedelta(days=5)),
        LessonProgress(user_id=student1.id, lesson_id=l2.id, watched_secs=300, is_completed=True, completed_at=utcnow() - timedelta(days=4)),
        LessonProgress(user_id=student1.id, lesson_id=l3.id, watched_secs=180, is_completed=True, completed_at=utcnow() - timedelta(days=3)),
        StudyStreakLog(user_id=student1.id, study_date=today, lessons_touched=2, minutes_studied=25, streak_value=5),
        StudyStreakLog(user_id=student2.id, study_date=today, lessons_touched=3, minutes_studied=40, streak_value=12),
    ])

    # Reviews
    db.add(CourseReview(course_id=c1.id, user_id=student2.id, rating=5, comment="Best Python & Next.js academy course in Cambodia!"))
    db.add(CourseReview(course_id=c1.id, user_id=student1.id, rating=5, comment="មេរៀនងាយយល់ និងមានឧទាហរណ៍ Bakong KHQR ពិតៗ!"))

    # Issued Certificate sample ELMS-2026-000142
    cert = Certificate(
        doc_no="ELMS-2026-000142",
        status="issued",
        user_id=student2.id,
        course_id=c1.id,
        certificate_code="ELMS-2026-000142",
        qr_verify_url="http://localhost:8080/en/verify/ELMS-2026-000142",
        student_name_snapshot="Rithy Nhem",
        course_title_en_snapshot=c1.title_en,
        course_title_kh_snapshot=c1.title_kh,
        issued_at=utcnow() - timedelta(days=2),
    )
    db.add(cert)
    await db.flush()
    cert_bytes = render_certificate_pdf_bytes(cert)
    put_object_bytes(f"certificates/{cert.certificate_code}.pdf", cert_bytes, content_type="application/pdf")
    cert.pdf_url = f"certificates/{cert.certificate_code}.pdf"

    # Sample quiz attempt, announcement, ticket & audit entry
    db.add(QuizAttempt(user_id=student2.id, quiz_id=quiz.id, attempt_no=1, answers_json={}, correct_count=5, total_questions=5, score_pct=Decimal("100.00"), passed=True, started_at=utcnow() - timedelta(days=2), attempted_at=utcnow() - timedelta(days=2)))
    db.add(Announcement(doc_no="ANN-0001", status="published", course_id=c1.id, title_en="Welcome to Cohort 2026!", title_kh="សូមស្វាគមន៍មកកាន់វគ្គឆ្នាំ ២០២៦!", body_en="Use coupon KHMER15 for 15% off any paid course.", body_kh="ប្រើកូដ KHMER15 ដើម្បីទទួលបានការបញ្ចុះតម្លៃ 15%។", send_telegram=False))
    tkt = SupportTicket(doc_no="TKT-2026-000001", status="open", user_id=student1.id, category="general", priority="normal", subject="How do I link my Telegram bot?")
    db.add(tkt)
    await db.flush()
    db.add(SupportTicketMessage(ticket_id=tkt.id, sender_id=student1.id, body="I want to receive daily streak reminders on Telegram.", is_internal_note=False))
    db.add(ArqJob(job_key="cert_pdf:seed-142", job_type="certificate_pdf", status="succeeded", payload_json={"certificate_code": "ELMS-2026-000142"}, attempts=1, finished_at=utcnow()))

    await write_audit_log(db, "system.seeded", user_id=admin.id, entity_type="academy_settings", after_json={"courses": 3, "demo_cert": "ELMS-2026-000142"})
    await db.commit()


async def main() -> None:
    async with AsyncSessionLocal() as db:
        await seed_database(db)
    print("ELMS database seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())

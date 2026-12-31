"""End-to-end SRS Acceptance & Smoke Tests for ICT BMC ELMS.
Uses isolated in-memory SQLite (aiosqlite) so tests run fast in CI or inside Docker."""
import hashlib
import hmac
import json
import os
import time
import urllib.parse
from datetime import date, timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Configure test env BEFORE importing app modules
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["KHQR_MODE"] = "sandbox"
os.environ["TELEGRAM_BOT_TOKEN"] = "123456:TEST_BOT_TOKEN"
os.environ["TELEGRAM_WEBHOOK_SECRET"] = "test-webhook-secret"
os.environ["BAKONG_WEBHOOK_SECRET"] = "test-khqr-secret"
os.environ["LOCAL_STORAGE_DIR"] = "/tmp/elms_test_storage"

from app.core.database import Base
from app.core.deps import Principal
from app.core.exceptions import AppError
from app.core.security import verify_hls_token, verify_telegram_init_data
from app.models import (
    AuditLog, Certificate, Course, Enrollment, Lesson, Module, Order, Quiz, QuizQuestion, User,
)
from app.services.audit_service import verify_audit_chain
from app.services.certificate_service import generate_and_store_certificate, lookup_public_certificate, revoke_certificate
from app.services.payment_service import (
    approve_bank_proof, compute_order_totals, confirm_order_payment_atomic,
    create_and_process_refund, create_checkout_order, round_khr_100, submit_bank_proof,
)
from app.services.progress_service import mark_lesson_complete_and_recalculate, update_user_streak_values
from app.services.quiz_service import start_quiz_attempt, submit_quiz_attempt
from app.services.report_service import build_accounting_journal
from app.services.seed import seed_database
from app.services.storage_service import validate_upload
from app.services.telegram_service import handle_telegram_update, verify_webhook_secret
from app.services.video_service import issue_signed_playback_url


@pytest_asyncio.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        await seed_database(session)
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_dual_currency_coupon_and_b2b_vat_calculations(db: AsyncSession):
    from app.models.commerce import Coupon

    coupon = (await db.execute(select(Coupon).where(Coupon.code == "KHMER15"))).scalar_one()
    t = compute_order_totals(Decimal("49.00"), Decimal("4100"), coupon=coupon)
    assert t["discount_usd"] == Decimal("7.3500")
    assert t["amount_usd"] == Decimal("41.6500")
    assert t["amount_khr"] == Decimal("170800.0000")
    assert t["rounding_diff_khr"] == Decimal("35.0000")

    b2b = compute_order_totals(Decimal("120.00"), Decimal("4100"), tax_rate_pct=Decimal("10.00"))
    assert b2b["tax_usd"] == Decimal("12.0000")
    assert b2b["amount_usd"] == Decimal("132.0000")
    assert b2b["amount_khr"] == Decimal("541200.0000")

    khr, diff = round_khr_100(Decimal("200900"))
    assert khr == Decimal("200900.0000") and diff == Decimal("0.0000")


@pytest.mark.asyncio
async def test_khqr_atomic_unlock_idempotent_replay_and_mismatch(db: AsyncSession):
    student = (await db.execute(select(User).where(User.email == "bopha.chea@example.com"))).scalar_one()
    course = (await db.execute(select(Course).where(Course.slug == "fullstack-python-nextjs"))).scalar_one()

    order, khqr_tx, enr = await create_checkout_order(db, student.id, course.id, payment_method="khqr", coupon_code="KHMER15", currency="KHR")
    assert order.status == "pending"
    assert enr is None
    assert khqr_tx is not None and khqr_tx.qr_payload.startswith("000201")
    assert order.amount_usd == Decimal("41.6500")

    # Amount mismatch MUST NOT unlock
    bad = await confirm_order_payment_atomic(db, khqr_ref=order.khqr_ref, reported_amount=Decimal("1000"), reported_currency="KHR")
    assert bad["status"] == "mismatch" and bad["unlocked"] is False

    # Valid confirm atomically unlocks enrollment
    ok = await confirm_order_payment_atomic(db, khqr_ref=order.khqr_ref, reported_amount=order.amount_khr, reported_currency="KHR")
    assert ok["status"] == "paid" and ok["unlocked"] is True

    # Replay MUST be idempotent
    replay = await confirm_order_payment_atomic(db, khqr_ref=order.khqr_ref)
    assert replay["status"] == "paid" and replay["idempotent_replay"] is True

    enrs = (await db.execute(select(Enrollment).where(Enrollment.user_id == student.id, Enrollment.course_id == course.id))).scalars().all()
    assert len(enrs) == 1


@pytest.mark.asyncio
async def test_free_enroll_bank_proof_and_refund_revocation(db: AsyncSession):
    admin = (await db.execute(select(User).where(User.email == "admin@elms.ictbmc.kh"))).scalar_one()
    student = (await db.execute(select(User).where(User.email == "bopha.chea@example.com"))).scalar_one()
    paid_c = (await db.execute(select(Course).where(Course.slug == "data-analytics-sql-powerbi"))).scalar_one()

    order, _, _ = await create_checkout_order(db, student.id, paid_c.id, payment_method="manual_bank")
    proof = await submit_bank_proof(db, student.id, order.id, "ABA Bank", "ABA-REF-9991", Decimal("35.00"), "USD")
    with pytest.raises(AppError) as dup_exc:
        await submit_bank_proof(db, student.id, order.id, "ABA Bank", "ABA-REF-9991", Decimal("35.00"), "USD")
    assert dup_exc.value.code == "DUPLICATE_REFERENCE"

    res = await approve_bank_proof(db, proof.id, admin.id)
    assert res["status"] == "paid"

    # Refund exceeding paid amount blocked
    with pytest.raises(AppError) as r_exc:
        await create_and_process_refund(db, order.id, Decimal("50.00"), "Too much", True, admin.id, auto_process=True)
    assert r_exc.value.code == "REFUND_EXCEEDS_PAID"

    # Valid full refund revokes enrollment
    refund = await create_and_process_refund(db, order.id, Decimal("35.00"), "Customer request", True, admin.id, auto_process=True)
    assert refund.status == "processed"
    enr = (await db.execute(select(Enrollment).where(Enrollment.user_id == student.id, Enrollment.course_id == paid_c.id))).scalar_one()
    assert enr.status == "revoked"


@pytest.mark.asyncio
async def test_hls_signed_url_enrollment_and_preview_rules(db: AsyncSession):
    course = (await db.execute(select(Course).where(Course.slug == "fullstack-python-nextjs"))).scalar_one()
    mods = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.sort_order.asc()))).scalars().all()
    lessons = (await db.execute(select(Lesson).where(Lesson.module_id == mods[0].id).order_by(Lesson.sort_order.asc()))).scalars().all()
    preview_lesson = lessons[0]
    paid_lesson = lessons[1]

    # Anonymous allowed for free preview
    prev = await issue_signed_playback_url(db, preview_lesson.id, principal=None)
    assert prev["is_preview"] is True
    assert "token=" in prev["hls_url"]
    tok = prev["hls_url"].split("token=")[-1].split("&")[0]
    assert verify_hls_token(tok, str(preview_lesson.id)) is not None

    # Unenrolled student denied on paid lesson
    bopha = (await db.execute(select(User).where(User.email == "bopha.chea@example.com"))).scalar_one()
    bp = Principal(user_id=bopha.id, email=bopha.email, full_name=bopha.full_name, portal_role="student")
    with pytest.raises(AppError) as exc:
        await issue_signed_playback_url(db, paid_lesson.id, principal=bp)
    assert exc.value.code == "NOT_ENROLLED"


@pytest.mark.asyncio
async def test_quiz_grading_answer_secrecy_progress_streak_and_certificate(db: AsyncSession):
    student = (await db.execute(select(User).where(User.email == "student@elms.ictbmc.kh"))).scalar_one()
    course = (await db.execute(select(Course).where(Course.slug == "fullstack-python-nextjs"))).scalar_one()
    mods = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.sort_order.asc()))).scalars().all()
    all_lessons = (await db.execute(select(Lesson).where(Lesson.module_id.in_([m.id for m in mods])))).scalars().all()
    vid_lesson = next(l for l in all_lessons if l.module_id == mods[1].id and l.type == "video")
    quiz = (await db.execute(select(Quiz))).scalar_one()
    questions = (await db.execute(select(QuizQuestion).where(QuizQuestion.quiz_id == quiz.id))).scalars().all()

    # Video below 90% stays incomplete; at 90% (540/600) marks completed
    p1 = await mark_lesson_complete_and_recalculate(db, student.id, vid_lesson.id, watched_secs=539)
    assert p1["is_completed"] is False
    p2 = await mark_lesson_complete_and_recalculate(db, student.id, vid_lesson.id, watched_secs=540)
    assert p2["is_completed"] is True

    # Midnight streak rollover test
    d1 = date(2026, 12, 30)
    student.last_study_date = d1
    student.streak_days = 5
    assert update_user_streak_values(student, d1 + timedelta(days=1)) == 6
    assert update_user_streak_values(student, d1 + timedelta(days=1)) == 6  # same day no double increment
    assert update_user_streak_values(student, d1 + timedelta(days=5)) == 1  # reset after gap

    # Start quiz strips correct_option_index
    started = await start_quiz_attempt(db, student.id, quiz.id)
    assert "correct_option_index" not in json.dumps(started)

    # Submit all correct -> 100%, completes course, queues certificate
    answers = {str(q.id): q.correct_option_index for q in questions}
    graded = await submit_quiz_attempt(db, student.id, quiz.id, __import__("uuid").UUID(started["attempt_id"]), answers)
    assert graded["passed"] is True
    assert graded["score_pct"] == "100.00"
    assert graded["certificate_queued"] is True and graded["certificate_code"] is not None

    # Render PDF & verify publicly
    cert = (await db.execute(select(Certificate).where(Certificate.certificate_code == graded["certificate_code"]))).scalar_one()
    issued = await generate_and_store_certificate(db, cert.id)
    assert issued.status == "issued"
    verified = await lookup_public_certificate(db, issued.certificate_code, locale="km", viewer_ip="127.0.0.1")
    assert verified["verified"] is True and verified["status"] == "issued"

    # Revoke reflects immediately
    admin = (await db.execute(select(User).where(User.email == "admin@elms.ictbmc.kh"))).scalar_one()
    await revoke_certificate(db, issued.id, admin.id, "Test revocation")
    rev = await lookup_public_certificate(db, issued.certificate_code)
    assert rev["verified"] is False and rev["status"] == "revoked"


@pytest.mark.asyncio
async def test_telegram_hmac_webhook_and_mycourses(db: AsyncSession):
    # Valid HMAC initData
    bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
    auth_date = str(int(time.time()))
    user_json = json.dumps({"id": 999888, "first_name": "Test"})
    data = {"auth_date": auth_date, "user": user_json}
    check_str = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    h = hmac.new(secret_key, check_str.encode(), hashlib.sha256).hexdigest()
    init_data = urllib.parse.urlencode({**data, "hash": h})
    assert verify_telegram_init_data(init_data, bot_token=bot_token) is not None
    assert verify_telegram_init_data(init_data.replace("999888", "111222"), bot_token=bot_token) is None

    # Webhook secret validation
    with pytest.raises(AppError):
        verify_webhook_secret("wrong-secret")
    verify_webhook_secret("test-webhook-secret")

    # Idempotent /mycourses update
    student = (await db.execute(select(User).where(User.email == "student@elms.ictbmc.kh"))).scalar_one()
    student.telegram_user_id = 777666
    await db.commit()
    upd = {"update_id": 50001, "message": {"text": "/mycourses", "from": {"id": 777666}, "chat": {"id": 777666}}}
    r1 = await handle_telegram_update(db, upd)
    assert r1["status"] == "ok" and "Full-Stack" in (r1["reply_preview"] or "")
    r2 = await handle_telegram_update(db, upd)
    assert r2["idempotent_replay"] is True


@pytest.mark.asyncio
async def test_security_upload_audit_chain_and_journal_balance(db: AsyncSession):
    # Spoofed MP4 magic bytes rejected
    with pytest.raises(AppError) as exc:
        validate_upload("lecture.mp4", b"MZ\x90\x00FAKE_EXE_HEADER")
    assert exc.value.code == "ERR_INVALID_FILE_SIGNATURE"

    # Valid PDF accepted
    safe, mime = validate_upload("notes.pdf", b"%PDF-1.7\nhello")
    assert mime == "application/pdf"

    # Balanced double-entry accounting journal
    journal = await build_accounting_journal(db)
    assert journal["balanced"] is True
    assert journal["total_debit"] == journal["total_credit"]

    # Audit chain verification detects tampering
    ok = await verify_audit_chain(db)
    assert ok["valid"] is True
    first = (await db.execute(select(AuditLog).limit(1))).scalar_one()
    first.event_type = "tampered.event"
    await db.commit()
    bad = await verify_audit_chain(db)
    assert bad["valid"] is False


@pytest.mark.asyncio
async def test_hls_manifest_rewrite_download_bookmarks_and_receipt_pdf(db: AsyncSession):
    from httpx import ASGITransport, AsyncClient
    from app.core.database import get_db
    from app.core.security import create_access_token
    from app.main import app
    from app.services.storage_service import put_object_bytes

    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        # Ensure deterministic HLS manifest + segment in test storage
        put_object_bytes(
            "hls/sample/master.m3u8",
            b"#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:3\n#EXTINF:3.0,\nseg_000.ts\n#EXT-X-ENDLIST\n",
            content_type="application/vnd.apple.mpegurl",
        )
        put_object_bytes("hls/sample/seg_000.ts", b"\x47\x40\x11\x10FAKE_TS_BYTES", content_type="video/mp2t")

        student = (await db.execute(select(User).where(User.email == "student@elms.ictbmc.kh"))).scalar_one()
        st_tok = create_access_token(str(student.id), student.role, student.email, rbac_roles=["ST"])
        st_hdr = {"Authorization": f"Bearer {st_tok}"}

        course = (await db.execute(select(Course).where(Course.slug == "fullstack-python-nextjs"))).scalar_one()
        mod = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.sort_order.asc()))).scalars().first()
        lessons = (await db.execute(select(Lesson).where(Lesson.module_id == mod.id).order_by(Lesson.sort_order.asc()))).scalars().all()
        vid_lesson = lessons[0]
        dl_lesson = next(l for l in lessons if l.type == "download")
        order = (await db.execute(select(Order).where(Order.user_id == student.id))).scalars().first()

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # 1. Signed HLS manifest rewrites .ts lines with ?token=... and serves .ts bytes
            pb = await client.get(f"/api/v1/videos/{vid_lesson.id}/playback-url", headers=st_hdr)
            assert pb.status_code == 200
            m3u8 = await client.get(pb.json()["hls_url"])
            assert m3u8.status_code == 200
            assert "seg_000.ts?token=" in m3u8.text
            seg_line = next(line.strip() for line in m3u8.text.splitlines() if "seg_000.ts?token=" in line)
            seg_res = await client.get(f"/api/v1/videos/hls/{vid_lesson.id}/{seg_line}")
            assert seg_res.status_code == 200 and seg_res.headers["content-type"].startswith("video/mp2t")

            # 2. Signed lesson PDF download
            dl_res = await client.get(f"/api/v1/videos/{dl_lesson.id}/download", headers=st_hdr)
            assert dl_res.status_code == 200 and dl_res.content.startswith(b"%PDF")

            # 3. Bookmark toggle + list
            bm1 = await client.post("/api/v1/learning/bookmarks", json={"lesson_id": str(vid_lesson.id)}, headers=st_hdr)
            assert bm1.status_code == 200 and bm1.json()["bookmarked"] is True
            bms = await client.get("/api/v1/learning/bookmarks", headers=st_hdr)
            assert bms.status_code == 200 and len(bms.json()) == 1
            bm2 = await client.post("/api/v1/learning/bookmarks", json={"lesson_id": str(vid_lesson.id)}, headers=st_hdr)
            assert bm2.json()["bookmarked"] is False

            # 4. Q&A discussion creation
            disc = await client.post("/api/v1/learning/discussions", json={"lesson_id": str(vid_lesson.id), "body": "Great lesson!"}, headers=st_hdr)
            assert disc.status_code == 201

            # 5. Order receipt PDF
            rec = await client.get(f"/api/v1/orders/{order.id}/pdf", headers=st_hdr)
            assert rec.status_code == 200 and rec.content.startswith(b"%PDF")
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_admin_quiz_payouts_tickets_isolation_users_and_notifications(db: AsyncSession):
    from httpx import ASGITransport, AsyncClient
    from app.core.database import get_db
    from app.core.security import create_access_token
    from app.main import app
    from app.models.comms_rpt import Notification

    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        admin = (await db.execute(select(User).where(User.email == "admin@elms.ictbmc.kh"))).scalar_one()
        student = (await db.execute(select(User).where(User.email == "student@elms.ictbmc.kh"))).scalar_one()
        ad_hdr = {"Authorization": f"Bearer {create_access_token(str(admin.id), admin.role, admin.email, rbac_roles=['SA'])}"}
        st_hdr = {"Authorization": f"Bearer {create_access_token(str(student.id), student.role, student.email, rbac_roles=['ST'])}"}
        quiz = (await db.execute(select(Quiz))).scalar_one()

        db.add(Notification(user_id=admin.id, type="test", title_en="Alert", body_en="Test body"))
        await db.commit()

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # Quiz PATCH & attempts list
            qp = await client.patch(f"/api/v1/quizzes/{quiz.id}", json={"passing_score_pct": 75, "max_attempts": 5}, headers=ad_hdr)
            assert qp.status_code == 200 and qp.json()["passing_score_pct"] == "75.00"
            qa = await client.get("/api/v1/quizzes/attempts", headers=ad_hdr)
            assert qa.status_code == 200 and len(qa.json()) >= 1

            # Instructor payouts calculate -> approve -> pay
            ym = date.today().strftime("%Y-%m")
            pc = await client.post("/api/v1/instructors/payouts/calculate", json={"period_ym": ym}, headers=ad_hdr)
            assert pc.status_code == 201 and len(pc.json()["payouts"]) >= 1
            pid = pc.json()["payouts"][0]["id"]
            assert (await client.post(f"/api/v1/instructors/payouts/{pid}/approve", headers=ad_hdr)).json()["status"] == "approved"
            assert (await client.post(f"/api/v1/instructors/payouts/{pid}/pay", json={"payment_ref": "ABA-PAY-001"}, headers=ad_hdr)).json()["status"] == "paid"

            # Support ticket internal note isolation
            tk = await client.post("/api/v1/support/tickets", json={"subject": "Video buffering", "category": "video", "body": "Need help"}, headers=st_hdr)
            assert tk.status_code == 201
            tid = tk.json()["id"]
            await client.post(f"/api/v1/support/tickets/{tid}/reply", json={"body": "Internal staff check", "is_internal_note": True}, headers=ad_hdr)
            await client.post(f"/api/v1/support/tickets/{tid}/reply", json={"body": "Public reply", "is_internal_note": False}, headers=ad_hdr)
            st_view = (await client.get(f"/api/v1/support/tickets/{tid}", headers=st_hdr)).json()
            ad_view = (await client.get(f"/api/v1/support/tickets/{tid}", headers=ad_hdr)).json()
            assert all(not m["is_internal_note"] for m in st_view["messages"])
            assert any(m["is_internal_note"] for m in ad_view["messages"])
            st_res = await client.post(f"/api/v1/support/tickets/{tid}/status", json={"status": "resolved"}, headers=ad_hdr)
            assert st_res.json()["status"] == "resolved"

            # User create & unlock & notifications read-all
            nu = await client.post("/api/v1/users", json={"full_name": "New Learner", "email": "new.learner@example.com", "password": "Password123!", "role": "student"}, headers=ad_hdr)
            assert nu.status_code == 201
            ul = await client.post(f"/api/v1/users/{nu.json()['id']}/unlock", headers=ad_hdr)
            assert ul.status_code == 200 and ul.json()["locked"] is False
            nr = await client.post("/api/v1/notifications/read-all", headers=ad_hdr)
            assert nr.status_code == 200 and nr.json()["marked_read"] >= 1
    finally:
        app.dependency_overrides.clear()

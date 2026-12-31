import io
from datetime import date, timedelta
from decimal import Decimal

import openpyxl
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import today_local
from app.models.adm import ArqJob
from app.models.catalog import Category, Course, CourseReview
from app.models.commerce import BankTransferProof, Coupon, KhqrTransaction, Order, Refund
from app.models.comms_rpt import SupportTicket, StudyReminderSchedule
from app.models.iam import AuditLog, User
from app.models.learning import Certificate, CertificateVerification, Enrollment, StudyStreakLog
from app.models.media_quiz import MediaAsset, Quiz, QuizAttempt

REPORT_CATALOG = [
    ("RPT-01", "Daily Revenue & Orders", "Financial"),
    ("RPT-02", "Monthly Revenue Summary", "Financial"),
    ("RPT-03", "Revenue by Course", "Financial"),
    ("RPT-04", "Bakong KHQR Settlement Reconciliation", "Financial"),
    ("RPT-05", "Active Enrollments & Funnel", "Operational"),
    ("RPT-06", "Course Completion Rates", "Learning"),
    ("RPT-07", "Manual Bank Transfer Audit", "Financial"),
    ("RPT-08", "Coupon ROI & Redemptions", "Financial"),
    ("RPT-09", "Refunds Register", "Financial"),
    ("RPT-10", "Student Directory & Activity", "Operational"),
    ("RPT-11", "Daily Study-Streak Retention", "Learning"),
    ("RPT-12", "Quiz Performance Summary", "Learning"),
    ("RPT-13", "Quiz Question Item Analysis", "Learning"),
    ("RPT-14", "Video Watch Engagement & Drop-Off", "Learning"),
    ("RPT-15", "Issued Certificates Register", "Operational"),
    ("RPT-16", "Public Certificate Verification Traffic", "Operational"),
    ("RPT-17", "Telegram Bot & Reminder Effectiveness", "Engagement"),
    ("RPT-18", "Course Reviews & Ratings Breakdown", "Operational"),
    ("RPT-19", "Instructor Payout Summary", "Financial"),
    ("RPT-20", "Tax Summary (NT vs VAT10)", "Financial"),
    ("RPT-21", "Support Ticket SLA Report", "Engagement"),
    ("RPT-22", "Media Storage & HLS Transcode Health", "Technical"),
    ("RPT-23", "ARQ Background Jobs Health", "Technical"),
    ("RPT-24", "Security & Audit Events Digest", "Technical"),
]


async def run_report(db: AsyncSession, code: str, date_from: date | None = None, date_to: date | None = None) -> dict:
    code = code.upper()
    today = today_local()
    df = date_from or (today - timedelta(days=365))
    dt = date_to or today

    columns: list[str] = []
    rows: list[list] = []
    title = dict((c, t) for c, t, _ in REPORT_CATALOG).get(code, code)

    if code in ("RPT-01", "RPT-02", "RPT-20"):
        columns = ["Date", "Order No.", "Method", "Status", "Subtotal USD", "Discount USD", "Tax USD", "Total USD", "Total KHR"]
        res = await db.execute(
            select(Order).where(Order.doc_date >= df, Order.doc_date <= dt).order_by(Order.doc_date.desc()).limit(200)
        )
        for o in res.scalars().all():
            rows.append([str(o.doc_date), o.doc_no, o.payment_method, o.status, f"{o.subtotal_usd:.2f}", f"{o.discount_usd:.2f}", f"{o.tax_usd:.2f}", f"{o.amount_usd:.2f}", f"{int(o.amount_khr)}"])
    elif code == "RPT-03":
        columns = ["Course", "Level", "Price USD", "Enrolled", "Avg Rating", "Status"]
        res = await db.execute(select(Course).order_by(Course.enrolled_count.desc()))
        for c in res.scalars().all():
            rows.append([c.title_en, c.level, f"{c.price_usd:.2f}", c.enrolled_count, f"{c.avg_rating:.2f}", c.status])
    elif code == "RPT-04":
        columns = ["Order ID", "KHQR MD5", "Currency", "Amount", "Webhook Status", "Bakong Hash"]
        res = await db.execute(select(KhqrTransaction).order_by(KhqrTransaction.created_at.desc()).limit(200))
        for t in res.scalars().all():
            rows.append([str(t.order_id)[:8], t.khqr_md5, t.currency, f"{t.amount:.2f}", t.webhook_status, t.bakong_hash or "—"])
    elif code in ("RPT-05", "RPT-06"):
        columns = ["Course", "Enrolled", "Completed", "Completion %", "Avg Progress %"]
        courses = (await db.execute(select(Course))).scalars().all()
        for c in courses:
            enrs = (await db.execute(select(Enrollment).where(Enrollment.course_id == c.id))).scalars().all()
            tot = len(enrs)
            comp = sum(1 for e in enrs if e.status == "completed")
            avg_p = (sum(float(e.progress_pct) for e in enrs) / tot) if tot else 0.0
            rate = (comp / tot * 100.0) if tot else 0.0
            rows.append([c.title_en, tot, comp, f"{rate:.1f}%", f"{avg_p:.1f}%"])
    elif code == "RPT-07":
        columns = ["Proof No.", "Bank", "Reference", "Amount", "Currency", "Status"]
        for p in (await db.execute(select(BankTransferProof).limit(200))).scalars().all():
            rows.append([p.doc_no, p.bank_name, p.transfer_ref, f"{p.transfer_amount:.2f}", p.transfer_currency, p.status])
    elif code == "RPT-08":
        columns = ["Code", "Type", "Value", "Used", "Max Uses", "Active"]
        for cp in (await db.execute(select(Coupon))).scalars().all():
            rows.append([cp.code, cp.discount_type, f"{cp.discount_value:.2f}", cp.used_count, cp.max_uses or "Unlimited", "Yes" if cp.is_active else "No"])
    elif code == "RPT-09":
        columns = ["Refund No.", "Amount USD", "Amount KHR", "Revoke Access", "Status", "Reason"]
        for r in (await db.execute(select(Refund).limit(200))).scalars().all():
            rows.append([r.doc_no, f"{r.amount_usd:.2f}", f"{int(r.amount_khr)}", "Yes" if r.revoke_enrollment else "No", r.status, r.reason[:50]])
    elif code == "RPT-10":
        columns = ["Student", "Email", "Phone", "Locale", "Streak Days", "Last Study"]
        for u in (await db.execute(select(User).where(User.role == "student").limit(200))).scalars().all():
            rows.append([u.full_name, u.email, u.phone or "—", u.preferred_locale, u.streak_days, str(u.last_study_date or "—")])
    elif code == "RPT-11":
        columns = ["Study Date", "Active Learners", "Avg Streak", "Max Streak"]
        res = await db.execute(
            select(StudyStreakLog.study_date, func.count(StudyStreakLog.id), func.avg(StudyStreakLog.streak_value), func.max(StudyStreakLog.streak_value))
            .group_by(StudyStreakLog.study_date)
            .order_by(StudyStreakLog.study_date.desc())
            .limit(60)
        )
        for sd, cnt, avg_s, max_s in res.all():
            rows.append([str(sd), cnt, f"{float(avg_s or 0):.1f}", max_s or 0])
    elif code in ("RPT-12", "RPT-13"):
        columns = ["Attempt", "Correct", "Total", "Score %", "Passed"]
        for a in (await db.execute(select(QuizAttempt).order_by(QuizAttempt.started_at.desc()).limit(200))).scalars().all():
            rows.append([a.attempt_no, a.correct_count, a.total_questions, f"{a.score_pct:.2f}%", "Yes" if a.passed else "No"])
    elif code in ("RPT-15", "RPT-16"):
        columns = ["Code", "Student", "Course", "Status", "Issued At"]
        for c in (await db.execute(select(Certificate).order_by(Certificate.created_at.desc()).limit(200))).scalars().all():
            rows.append([c.certificate_code, c.student_name_snapshot, c.course_title_en_snapshot, c.status, str(c.issued_at or "—")[:19]])
    elif code == "RPT-23":
        columns = ["Job Key", "Type", "Status", "Attempts", "Error"]
        for j in (await db.execute(select(ArqJob).order_by(ArqJob.created_at.desc()).limit(200))).scalars().all():
            rows.append([j.job_key[:32], j.job_type, j.status, j.attempts, (j.error_message or "—")[:40]])
    elif code == "RPT-24":
        columns = ["Event Type", "Entity", "Time", "Row Hash"]
        for a in (await db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(200))).scalars().all():
            rows.append([a.event_type, a.entity_type or "—", str(a.created_at)[:19], a.row_hash[:16]])
    else:
        columns = ["Metric", "Count"]
        rows = [
            ["Total Users", (await db.execute(select(func.count(User.id)))).scalar_one()],
            ["Courses", (await db.execute(select(func.count(Course.id)))).scalar_one()],
            ["Enrollments", (await db.execute(select(func.count(Enrollment.id)))).scalar_one()],
            ["Paid Orders", (await db.execute(select(func.count(Order.id)).where(Order.status == "paid"))).scalar_one()],
            ["Issued Certificates", (await db.execute(select(func.count(Certificate.id)).where(Certificate.status == "issued"))).scalar_one()],
            ["Support Tickets", (await db.execute(select(func.count(SupportTicket.id)))).scalar_one()],
            ["Media Assets", (await db.execute(select(func.count(MediaAsset.id)))).scalar_one()],
            ["Reminders Sent", (await db.execute(select(func.count(StudyReminderSchedule.id)))).scalar_one()],
        ]

    return {"code": code, "title": title, "date_from": str(df), "date_to": str(dt), "columns": columns, "rows": rows, "total_rows": len(rows)}


def build_xlsx_bytes(report: dict) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = report["code"][:31]
    ws.append([f"ICT BMC Digital Academy — {report['code']}: {report['title']}"])
    ws.append([f"Period: {report['date_from']} to {report['date_to']}"])
    ws.append([])
    ws.append(report["columns"])
    for r in report["rows"]:
        ws.append([str(x) for x in r])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_pdf_bytes(report: dict) -> bytes:
    buf = io.BytesIO()
    w, h = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(w, h))
    c.setFont("Helvetica-Bold", 15)
    c.drawString(40, h - 45, f"ICT BMC Digital Academy — {report['code']}: {report['title']}")
    c.setFont("Helvetica", 10)
    c.drawString(40, h - 62, f"Period: {report['date_from']} to {report['date_to']} | Rows: {report['total_rows']}")
    y = h - 90
    c.setFont("Helvetica-Bold", 8)
    col_w = (w - 80) / max(1, len(report["columns"]))
    for i, col in enumerate(report["columns"]):
        c.drawString(40 + i * col_w, y, str(col)[:22])
    y -= 14
    c.setFont("Helvetica", 8)
    for row in report["rows"][:35]:
        if y < 40:
            c.showPage()
            y = h - 45
        for i, val in enumerate(row):
            c.drawString(40 + i * col_w, y, str(val)[:24])
        y -= 12
    c.showPage()
    c.save()
    return buf.getvalue()


async def build_accounting_journal(db: AsyncSession) -> dict:
    """Balanced double-entry accounting export summary matching SRS Appendix F."""
    paid_orders = (await db.execute(select(Order).where(Order.status.in_(["paid", "refunded"])))).scalars().all()
    refunds = (await db.execute(select(Refund).where(Refund.status == "processed"))).scalars().all()

    lines = []
    total_dr = Decimal("0.00")
    total_cr = Decimal("0.00")

    for o in paid_orders:
        sub = Decimal(o.subtotal_usd).quantize(Decimal("0.01"))
        disc = Decimal(o.discount_usd).quantize(Decimal("0.01"))
        net = (sub - disc)
        tax = Decimal(o.tax_usd).quantize(Decimal("0.01"))
        paid_amt = (net + tax)
        if paid_amt <= 0:
            continue
        asset_acc = "1130 Bakong KHQR Clearing" if o.payment_method == "khqr" else "1120 Bank - USD"
        lines.append({"date": str(o.doc_date), "ref": o.doc_no, "account": asset_acc, "debit": f"{paid_amt:.2f}", "credit": "0.00", "memo": "Course tuition collected"})
        total_dr += paid_amt
        if disc > 0:
            lines.append({"date": str(o.doc_date), "ref": o.doc_no, "account": "4800 Promotional Coupon Discounts", "debit": f"{disc:.2f}", "credit": "0.00", "memo": "Coupon discount granted"})
            total_dr += disc
        lines.append({"date": str(o.doc_date), "ref": o.doc_no, "account": "4100 Course Tuition Revenue (NT)", "debit": "0.00", "credit": f"{sub:.2f}", "memo": "Gross course tuition"})
        total_cr += sub
        if tax > 0:
            lines.append({"date": str(o.doc_date), "ref": o.doc_no, "account": "2200 VAT Output Payable", "debit": "0.00", "credit": f"{tax:.2f}", "memo": "Configured VAT"})
            total_cr += tax

    for r in refunds:
        amt = Decimal(r.amount_usd).quantize(Decimal("0.01"))
        lines.append({"date": str(r.doc_date), "ref": r.doc_no, "account": "4900 Tuition Refunds & Returns", "debit": f"{amt:.2f}", "credit": "0.00", "memo": r.reason[:40]})
        lines.append({"date": str(r.doc_date), "ref": r.doc_no, "account": "1120 Bank - USD", "debit": "0.00", "credit": f"{amt:.2f}", "memo": "Refund settled"})
        total_dr += amt
        total_cr += amt

    return {
        "lines": lines,
        "total_debit": f"{total_dr:.2f}",
        "total_credit": f"{total_cr:.2f}",
        "balanced": total_dr == total_cr,
    }

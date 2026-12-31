import io
import os
import uuid
from pathlib import Path

import qrcode
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import not_found, unprocessable
from app.core.security import sha256_hex, utcnow
from app.models.comms_rpt import Notification, NotificationDelivery
from app.models.iam import User
from app.models.learning import Certificate, CertificateRevocation, CertificateVerification
from app.services.audit_service import write_audit_log
from app.services.storage_service import get_object_bytes, put_object_bytes


def _register_khmer_font() -> str:
    candidates = [
        "/usr/share/fonts/truetype/khmeros/KhmerOS.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansKhmer-Regular.ttf",
        "/usr/share/fonts/truetype/khmeros/KhmerOSsys.ttf",
        r"C:\Windows\Fonts\KhmerOS.ttf",
        r"C:\Windows\Fonts\KhmerUI.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                if "KhmerCertFont" not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont("KhmerCertFont", path))
                return "KhmerCertFont"
            except Exception:
                continue
    return "Helvetica"


def render_certificate_pdf_bytes(cert: Certificate) -> bytes:
    buf = io.BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(width, height))
    kh_font = _register_khmer_font()

    # Outer & inner decorative border
    c.setFillColor(HexColor("#F8FAFC"))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setStrokeColor(HexColor("#0F172A"))
    c.setLineWidth(6)
    c.rect(24, 24, width - 48, height - 48)

    c.setStrokeColor(HexColor("#0284C7"))
    c.setLineWidth(2)
    c.rect(36, 36, width - 72, height - 72)

    # Top Academy Header Banner
    c.setFillColor(HexColor("#0F172A"))
    c.rect(36, height - 110, width - 72, 74, fill=1, stroke=0)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 72, "ICT BMC DIGITAL ACADEMY")
    c.setFillColor(HexColor("#38BDF8"))
    c.setFont("Helvetica", 11)
    c.drawCentredString(width / 2, height - 92, "KINGDOM OF CAMBODIA  •  SINGLE-BRAND E-LEARNING PLATFORM")

    # Title
    c.setFillColor(HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(width / 2, height - 165, "CERTIFICATE OF COMPLETION")
    c.setFont(kh_font, 16)
    c.setFillColor(HexColor("#1E3A8A"))
    c.drawCentredString(width / 2, height - 195, "វិញ្ញាបនបត្របញ្ជាក់ការបញ្ចប់ការសិក្សា")

    c.setFillColor(HexColor("#475569"))
    c.setFont("Helvetica", 13)
    c.drawCentredString(width / 2, height - 235, "This certifies that")

    # Student Name
    c.setFillColor(HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 275, cert.student_name_snapshot)
    c.setStrokeColor(HexColor("#0284C7"))
    c.setLineWidth(1.5)
    c.line(width / 2 - 190, height - 286, width / 2 + 190, height - 286)

    c.setFillColor(HexColor("#475569"))
    c.setFont("Helvetica", 13)
    c.drawCentredString(width / 2, height - 318, "has successfully completed the online course")

    # Course Titles EN + KH
    c.setFillColor(HexColor("#1E3A8A"))
    c.setFont("Helvetica-Bold", 19)
    c.drawCentredString(width / 2, height - 352, cert.course_title_en_snapshot)
    c.setFillColor(HexColor("#334155"))
    c.setFont(kh_font, 14)
    c.drawCentredString(width / 2, height - 380, cert.course_title_kh_snapshot)

    # Issued Date & Code
    issued_str = (cert.issued_at or utcnow()).strftime("%d %B %Y")
    c.setFillColor(HexColor("#334155"))
    c.setFont("Helvetica", 11)
    c.drawString(72, 92, f"Issue Date: {issued_str}")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(72, 74, f"Certificate Code: {cert.certificate_code}")
    c.setFont("Helvetica", 9)
    c.setFillColor(HexColor("#64748B"))
    c.drawString(72, 58, f"Verify at: {cert.qr_verify_url}")

    # Signatory line
    c.setStrokeColor(HexColor("#475569"))
    c.setLineWidth(1)
    c.line(width / 2 - 90, 92, width / 2 + 90, 92)
    c.setFillColor(HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(width / 2, 76, "Academy Director")
    c.setFont("Helvetica", 9)
    c.setFillColor(HexColor("#64748B"))
    c.drawCentredString(width / 2, 62, "ICT BMC Digital Academy")

    # QR Code
    qr = qrcode.QRCode(version=1, box_size=5, border=1)
    qr.add_data(cert.qr_verify_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF")
    qr_buf = io.BytesIO()
    qr_img.save(qr_buf, format="PNG")
    qr_buf.seek(0)
    c.drawImage(ImageReader(qr_buf), width - 165, 55, width=96, height=96)
    c.setFont("Helvetica", 8)
    c.setFillColor(HexColor("#64748B"))
    c.drawCentredString(width - 117, 46, "Scan to Verify")

    c.showPage()
    c.save()
    return buf.getvalue()


async def generate_and_store_certificate(db: AsyncSession, certificate_id: uuid.UUID) -> Certificate:
    res = await db.execute(select(Certificate).where(Certificate.id == certificate_id))
    cert = res.scalar_one_or_none()
    if not cert:
        raise not_found("CERTIFICATE_NOT_FOUND", "Certificate not found")

    if not cert.issued_at:
        cert.issued_at = utcnow()
    pdf_bytes = render_certificate_pdf_bytes(cert)
    object_key = f"certificates/{cert.certificate_code}.pdf"
    put_object_bytes(object_key, pdf_bytes, content_type="application/pdf")

    cert.pdf_url = object_key
    cert.status = "issued"

    db.add(
        Notification(
            user_id=cert.user_id,
            type="certificate",
            title_en=f"Certificate Ready: {cert.certificate_code}",
            title_kh=f"វិញ្ញាបនបត្ររួចរាល់: {cert.certificate_code}",
            body_en=f"Congratulations! Your certificate for {cert.course_title_en_snapshot} is ready to download.",
            body_kh=f"សូមអបអរសាទរ! វិញ្ញាបនបត្ររបស់អ្នកសម្រាប់ {cert.course_title_kh_snapshot} អាចទាញយកបានហើយ។",
            link_url=f"/verify/{cert.certificate_code}",
        )
    )
    u_res = await db.execute(select(User).where(User.id == cert.user_id))
    user = u_res.scalar_one_or_none()
    if user and user.telegram_user_id:
        db.add(
            NotificationDelivery(
                template_code="cert_ready",
                user_id=user.id,
                channel="telegram",
                recipient_addr=str(user.telegram_user_id),
                status="queued",
            )
        )

    await write_audit_log(db, "certificate.issued", entity_type="certificates", entity_id=cert.id, after_json={"certificate_code": cert.certificate_code})
    await db.commit()
    await db.refresh(cert)
    return cert


def read_certificate_pdf_bytes(cert: Certificate) -> bytes:
    if cert.pdf_url:
        data = get_object_bytes(cert.pdf_url)
        if data:
            return data
    return render_certificate_pdf_bytes(cert)


async def lookup_public_certificate(
    db: AsyncSession,
    certificate_code: str,
    locale: str = "en",
    viewer_ip: str | None = None,
    user_agent: str | None = None,
) -> dict:
    res = await db.execute(select(Certificate).where(Certificate.certificate_code == certificate_code.strip()))
    cert = res.scalar_one_or_none()
    if not cert:
        raise not_found("CERTIFICATE_NOT_FOUND", f"No certificate found for code {certificate_code}")

    rev_res = await db.execute(select(CertificateRevocation).where(CertificateRevocation.certificate_id == cert.id))
    revocation = rev_res.scalar_one_or_none()

    db.add(
        CertificateVerification(
            certificate_id=cert.id,
            locale=locale if locale in ("en", "km") else "en",
            ip_hash=sha256_hex(viewer_ip) if viewer_ip else None,
            user_agent=(user_agent or "")[:300],
        )
    )
    await db.commit()

    return {
        "verified": cert.status == "issued",
        "status": cert.status,
        "certificate_code": cert.certificate_code,
        "student_name": cert.student_name_snapshot,
        "course_title_en": cert.course_title_en_snapshot,
        "course_title_kh": cert.course_title_kh_snapshot,
        "issued_at": cert.issued_at.isoformat() if cert.issued_at else None,
        "qr_verify_url": cert.qr_verify_url,
        "issuer": "ICT BMC Digital Academy",
        "revoked_reason": revocation.reason if revocation else None,
    }


async def revoke_certificate(db: AsyncSession, certificate_id: uuid.UUID, actor_id: uuid.UUID, reason: str) -> Certificate:
    if not reason or not reason.strip():
        raise unprocessable("REASON_REQUIRED", "Revocation reason is mandatory")
    res = await db.execute(select(Certificate).where(Certificate.id == certificate_id))
    cert = res.scalar_one_or_none()
    if not cert:
        raise not_found("CERTIFICATE_NOT_FOUND", "Certificate not found")
    cert.status = "revoked"
    db.add(CertificateRevocation(certificate_id=cert.id, revoked_by=actor_id, reason=reason.strip()))
    await write_audit_log(db, "certificate.revoked", user_id=actor_id, entity_type="certificates", entity_id=cert.id, after_json={"certificate_code": cert.certificate_code, "reason": reason.strip()})
    await db.commit()
    await db.refresh(cert)
    return cert

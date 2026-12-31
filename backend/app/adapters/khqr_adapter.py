import hashlib
import uuid
from decimal import Decimal
from app.core.config import settings


def _emv_tlv(tag: str, value: str) -> str:
    return f"{tag}{len(value):02d}{value}"


def _crc16_ccitt(data: str) -> str:
    crc = 0xFFFF
    for ch in data.encode("utf-8"):
        crc ^= ch << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def generate_bakong_khqr_payload(
    order_no: str,
    amount: Decimal,
    currency: str = "USD",
) -> tuple[str, str]:
    """Builds an EMVCo-formatted Bakong KHQR payload string and unique MD5 hash."""
    curr_code = "116" if currency.upper() == "KHR" else "840"
    amt_str = f"{int(amount)}" if currency.upper() == "KHR" else f"{amount:.2f}"
    merchant_info = _emv_tlv("00", f"{settings.BAKONG_MERCHANT_ID}@bkrt") + _emv_tlv("01", settings.BAKONG_MERCHANT_ID)
    additional = _emv_tlv("01", order_no[:25]) + _emv_tlv("07", uuid.uuid4().hex[:8].upper())

    body = (
        _emv_tlv("00", "01")
        + _emv_tlv("01", "12")
        + _emv_tlv("29", merchant_info)
        + _emv_tlv("52", "8299")  # Educational Services MCC
        + _emv_tlv("53", curr_code)
        + _emv_tlv("54", amt_str)
        + _emv_tlv("58", "KH")
        + _emv_tlv("59", settings.BAKONG_MERCHANT_NAME[:25])
        + _emv_tlv("60", settings.BAKONG_MERCHANT_CITY[:15])
        + _emv_tlv("62", additional)
        + "6304"
    )
    crc = _crc16_ccitt(body)
    payload = body + crc
    md5_hash = hashlib.md5(f"{payload}:{order_no}".encode("utf-8")).hexdigest()
    return payload, md5_hash

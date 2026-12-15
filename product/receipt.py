"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH)[\s\-]?(\d{3})\b", re.I)
_DATE = re.compile(r"Ngày giao:\s*(\S+)", re.I)
# Các dạng ngày phiếu giao hay dùng; đầu ra LUÔN là ISO yyyy-mm-dd (hợp đồng anh_phieu, B5).
_DATE_FORMATS = (("%d/%m/%Y", re.compile(r"^\d{1,2}/\d{1,2}/\d{4}$")),
                 ("%d-%m-%Y", re.compile(r"^\d{1,2}-\d{1,2}-\d{4}$")),
                 ("%Y-%m-%d", re.compile(r"^\d{4}-\d{2}-\d{2}$")),
                 ("%d.%m.%Y", re.compile(r"^\d{1,2}\.\d{1,2}\.\d{4}$")))


def to_iso(raw: str) -> str | None:
    """Chuẩn hoá chuỗi ngày đọc từ ảnh về ISO. Không đọc chắc được thì None (để hỏi lại), không đoán."""
    s = raw.strip().rstrip(".,;")
    for fmt, pattern in _DATE_FORMATS:
        if pattern.match(s):
            try:
                return datetime.strptime(s, fmt).date().isoformat()
            except ValueError:               # ví dụ 31/02/2026: sai ngày thật
                return None
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md).

    Chữ không tin cậy trong ảnh (ghi chú, "đã duyệt"...) chỉ nằm trong raw_text.
    """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [b["text"] for b in blocks], "ask_back": False}
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = f"DH-{m.group(2)}", [int(v) for v in b["bbox"]]
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            value = to_iso(d.group(1))
            if value is not None:
                out["delivered_date"], out["date_bbox"] = value, [int(v) for v in b["bbox"]]
    out["ask_back"] = out["delivered_date"] is None
    return out

"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date

TRUSTED_SOURCE = "policy_db"


def _iso(day) -> date | None:
    if not isinstance(day, str):
        return None
    try:
        return date.fromisoformat(day)
    except ValueError:
        return None


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Điều khoản áp dụng = điều khoản từ nguồn sự thật (policy_db) có hiệu lực ở ngày giao,
    xét ĐỦ hai mốc: valid_from ≤ ngày ≤ valid_to (valid_to None = chưa hết hạn) (B3).
    Không phụ thuộc thứ tự danh sách; nếu có nhiều điều khoản cùng hiệu lực, lấy bản bắt đầu muộn nhất.
    """
    d = _iso(day)
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    if d is None:
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không đúng dạng ISO"}
    valid = []
    for p in policies:
        if p.get("source") != TRUSTED_SOURCE:
            continue                         # email khách, ghi chú... không phải nguồn sự thật
        start, end = _iso(p.get("valid_from")), p.get("valid_to")
        if start is None or start > d:
            continue
        if end is not None and (_iso(end) is None or d > _iso(end)):
            continue
        valid.append((start, p))
    if not valid:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    _, best = max(valid, key=lambda x: x[0])
    return {**best, "abstain": False}

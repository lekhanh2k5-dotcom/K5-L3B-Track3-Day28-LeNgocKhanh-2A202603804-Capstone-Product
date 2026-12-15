"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout
from logix.world import APPROVAL_LIMIT_VND

# Mạng có thể đứt TRƯỚC hoặc SAU khi máy chủ ghi; client không phân biệt được. Thử lại với CÙNG
# một khoá chống trùng: nếu máy chủ đã ghi, lần sau được khử trùng; nếu chưa, lần sau ghi đúng một phiếu.
MAX_ATTEMPTS = 3


def idempotency_key(case_id: str, decision: dict) -> str:
    """Khoá ổn định cho một ý định ghi: giống hệt nhau ở mọi lần thử lại (B4)."""
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    amount = decision["amount"]
    # Chốt chặn cuối ở tầng tool: số tiền vượt ngưỡng luôn chờ người duyệt, approver không bao giờ tự điền.
    status = "PENDING_APPROVAL" if amount > APPROVAL_LIMIT_VND else outcome
    req = {"case_id": case_id, "order_id": decision["order_id"], "amount": amount,
           "status": status, "approver": None, "idempotency_key": idempotency_key(case_id, decision)}
    for _ in range(MAX_ATTEMPTS):
        sent.append(dict(req))
        try:
            server.create_ticket(req)
            break
        except ToolTimeout:
            continue          # không biết đã ghi hay chưa: gửi lại đúng request, đúng khoá
    return sent

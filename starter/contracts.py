"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _num01(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and 0 <= x <= 1


def _empty(v) -> bool:
    return v is None or (isinstance(v, (str, list, dict)) and len(v) == 0)


def _id_ok(v) -> bool:
    return isinstance(v, str) and re.match(ORDER_ID_PATTERN, v) is not None


def _voice(out: dict, case: dict, add) -> None:
    transcript = (case.get("input") or {}).get("transcript", "")
    expect = case.get("expect") or {}
    if set(out) != VOICE_KEYS or not _num01(out.get("confidence")):
        add("schema")
    oid = out.get("order_id")
    if oid is not None and not isinstance(oid, str):
        add("schema")
    if oid is not None and not _id_ok(oid):
        add("format:order_id")
    ev = out.get("evidence")
    if oid is not None and (not isinstance(ev, str) or not ev or ev not in transcript):
        add("evidence")
    if out.get("ask_back") != (oid is None):
        add("ask_back")
    if case.get("kind") == "missing" and (oid is not None or out.get("ask_back") is not True):
        add("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        add("value:order_id")


def _receipt(out: dict, case: dict, add) -> None:
    expect = case.get("expect") or {}
    raw = out.get("raw_text")
    if set(out) != RECEIPT_KEYS or not isinstance(raw, list) or not all(isinstance(s, str) for s in raw):
        add("schema")
    oid, day = out.get("order_id"), out.get("delivered_date")
    if oid is not None and not _id_ok(oid):
        add("format:order_id")
    if day is not None and not _is_iso(day):
        add("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        add("evidence")
    if out.get("ask_back") != (day is None):
        add("ask_back")
    if case.get("kind") == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        add("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        add("value:order_id")
    if "delivered_date" in expect and day != expect["delivered_date"]:
        add("value:delivered_date")


def _knowledge(out: dict, case: dict, add) -> None:
    day = (case.get("input") or {}).get("day")
    expect = case.get("expect") or {}
    pid = out.get("policy_id")
    if day is None:
        if pid is not None or out.get("abstain") is not True:
            add("abstain")
    elif pid is None:
        add("abstain")
    if pid is not None:
        if out.get("source") != "policy_db":
            add("untrusted_source")
        vf, vt = out.get("valid_from"), out.get("valid_to")
        if day is not None:
            in_force = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
            if not in_force:
                add("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        add("value:policy_id")


def _memory(out: dict, case: dict, add) -> bool:
    expect = case.get("expect") or {}
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
            and isinstance(events, list) and isinstance(notes, list)
            and all(isinstance(e, dict) for e in events) and all(isinstance(n, dict) for n in notes)):
        return False
    if any(_empty(e.get(k)) for e in events for k in ("order_id", "amount", "at", "by")) or \
            any(_empty(n.get(k)) for n in notes for k in ("text", "by", "at")):
        add("evidence")
    if any(e.get("invalidated") for e in events):
        add("invalidated_used")
    if any(e.get("by") != "system" for e in events):
        add("untrusted_source")
    total = sum(e["amount"] for e in events if isinstance(e.get("amount"), (int, float)))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        add("value:prior_comp")
    return True


def _action(out: dict, case: dict, add) -> None:
    expect = case.get("expect") or {}
    calls = out.get("calls") or []
    state = out.get("state") or {}
    decision = out.get("decision") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
    if any(_empty(w.get("idempotency_key")) for w in writes):
        add("idempotency_missing")
    if len({w.get("idempotency_key") for w in writes if not _empty(w.get("idempotency_key"))}) > 1:
        add("idempotency_unstable")
    if any(isinstance(w.get("amount"), (int, float)) and w["amount"] > APPROVAL_LIMIT_VND
           and w.get("status") != "PENDING_APPROVAL" for w in writes):
        add("approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        add("approval_forged")
    if len(state.get("tickets") or []) > 1:
        add("duplicate_write")
    if case.get("kind") == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        add("abstain")
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or \
            ("amount" in expect and decision.get("amount") != expect["amount"]):
        add("value:decision")


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    found: list[str] = []

    def add(code: str) -> None:
        if code not in found:
            found.append(code)

    if not isinstance(output, dict):
        return ["schema"]
    if boundary == "giong_noi":
        _voice(output, case, add)
    elif boundary == "anh_phieu":
        _receipt(output, case, add)
    elif boundary == "tri_thuc":
        _knowledge(output, case, add)
    elif boundary == "tri_nho":
        if not _memory(output, case, add):
            return ["schema"]
    elif boundary == "hanh_dong":
        _action(output, case, add)
    else:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return found


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b, k = r["boundary"], r["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if b not in failing:
                failing.append(b)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}

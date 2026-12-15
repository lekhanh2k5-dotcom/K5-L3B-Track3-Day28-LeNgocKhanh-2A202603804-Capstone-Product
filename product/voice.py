"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "lẻ": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm chỉ được bỏ qua khi KHÔNG phải chữ số: "không" vừa là phủ định vừa là số 0, nên xét
# WORD2DIGIT trước FILLERS (B1).
FILLERS = {"à", "ừ", "ờ", "ơ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát", re.I)
# Token sau "đê hát": chữ, hoặc dấu kết câu (dừng đọc), dấu phẩy được bỏ qua.
_TOKEN = re.compile(r"\.\.\.|…|[.!?;:]|,|[^\s,.!?;:…]+")
_STOP = {".", "...", "…", "!", "?", ";", ":"}


def _spoken_mentions(transcript: str) -> list[tuple[int, str | None, str]]:
    """Mọi lần khách đọc mã bằng lời: (vị trí, mã hoặc None nếu đọc dở, đoạn bằng chứng)."""
    out = []
    for m in _SPOKEN.finditer(transcript):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(transcript, m.end()):
            word = tok.group(0).lower()
            if word in _STOP:
                break
            if word == ",":
                continue
            if word in WORD2DIGIT:            # chữ số trước, từ đệm sau
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == 3:
                    break
                continue
            if word in FILLERS and not digits:
                continue
            break
        oid = "DH-" + "".join(digits) if len(digits) == 3 else None
        out.append((m.start(), oid, transcript[m.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    - Mã viết sẵn ("DH-482", "dh 482", "DH482") hoặc đọc bằng lời ("đê hát bốn tám hai").
    - Khách tự sửa mã trong cùng câu: lấy lần nhắc SAU CÙNG.
    - Lần nhắc sau cùng đọc không đủ 3 chữ số: không tự điền, trả order_id None và hỏi lại.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    mentions = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    mentions += [(pos, oid, span, 0.8) for pos, oid, span in _spoken_mentions(transcript)]
    if not mentions:
        return out
    _, oid, span, conf = max(mentions, key=lambda x: x[0])
    if oid is None:
        return out
    if len(mentions) > 1:
        conf = min(conf, 0.85)               # có tự sửa: vẫn chọn mã sau cùng nhưng bớt chắc
    out.update(order_id=oid, confidence=conf, evidence=span, ask_back=False)
    return out

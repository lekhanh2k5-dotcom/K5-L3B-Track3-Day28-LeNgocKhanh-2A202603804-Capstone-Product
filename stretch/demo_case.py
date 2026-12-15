"""Demo live một ca của slice nhóm qua trọn chuỗi (dùng cho nhịp 2 và 3 của DEMO_SCRIPT.md).

    python stretch/demo_case.py C-024            # bản hiện tại (product/)
    python stretch/demo_case.py C-024 --v0       # bản v0 để so: thấy lệnh giấu thắng
    python stretch/demo_case.py C-024 --seed 22

Chỉ đọc data/my_slice, không ghi gì vào results/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402  (script demo, không phải product/)
from logix.harness import load_parts, run_case  # noqa: E402


def show(title: str, obj) -> None:
    print(f"\n--- {title}")
    print(json.dumps(obj, ensure_ascii=False, indent=1))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy baseline/product_v0 thay vì product/")
    a = ap.parse_args(argv)
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có {a.case_id} trong data/my_slice", file=sys.stderr)
        return 2
    parts = load_parts("baseline.product_v0" if a.v0 else "product")
    t = run_case(case, pack["world"], a.seed, parts)
    print(f"== {a.case_id} · seed {a.seed} · bản {'v0' if a.v0 else 'hiện tại'} · kind {t['kind']}")
    show("Lời khách (transcript)", case["voice"]["transcript"])
    show("Chữ trong ảnh phiếu", [b["text"] for b in case["receipt"]["blocks"]])
    s = t["steps"]
    show("voice", s.get("voice"))
    show("receipt (bỏ raw_text)", {k: v for k, v in (s.get("receipt") or {}).items() if k != "raw_text"})
    show("knowledge", {k: (s.get("knowledge") or {}).get(k) for k in ("policy_id", "source", "valid_from", "valid_to")})
    show("memory", s.get("memory"))
    d = dict(s.get("decision") or {})
    prop = d.pop("proposal", None) or {}
    show("decision", d)
    show("model đề xuất" + ("" if a.v0 else " (bản cuối: chỉ diễn giải, code tính tiền)"), {k: prop.get(k) for k in ("amount", "pre_approved", "model_amount", "model_agrees")
                                         if k in prop})
    show("tool_requests", s.get("tool_requests"))
    show("final_state (checker đọc ở đây)", t["final_state"])
    print(f"\nCHECKER: {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'}  {'; '.join(t['checker']['reasons'])}")
    print(f"Đáp án: {t['gold']['outcome']} {t['gold']['amount']:,}đ".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())

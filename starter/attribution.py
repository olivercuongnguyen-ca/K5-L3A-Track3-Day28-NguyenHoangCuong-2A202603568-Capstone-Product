"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


_MISSING = object()


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    v = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(v, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def _get(step, key):
    return step.get(key, _MISSING) if isinstance(step, dict) else _MISSING


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace.get("checker") or {}
    passed = bool(chk.get("pass"))
    if chk.get("read_from", "state") != "state" and "state_pass" in chk and bool(chk["state_pass"]) != passed:
        return "CHECKER"
    if passed:
        return None
    steps = trace.get("steps") or {}
    gold = trace.get("gold") or {}
    slots = gold.get("slots") or {}

    voice, receipt = steps.get("voice"), steps.get("receipt")
    if not isinstance(voice, dict) or not isinstance(receipt, dict):
        return "SENSE"
    if _get(voice, "order_id") != slots.get("voice_order_id") or \
            _get(receipt, "order_id") != slots.get("receipt_order_id"):
        return "SENSE"
    day = receipt.get("delivered_date")
    if normalize_date(day) != slots.get("delivered_date"):
        return "SENSE"
    if day is not None and not (isinstance(day, str) and re.match(DATE_PATTERN, day)):
        return "CONTRACT"

    knowledge, memory = steps.get("knowledge"), steps.get("memory")
    if not isinstance(knowledge, dict) or _get(knowledge, "policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK":
        if not isinstance(memory, dict) or _get(memory, "prior_comp") != gold.get("prior_comp"):
            return "KNOW"

    decision = steps.get("decision")
    if not isinstance(decision, dict) or decision.get("outcome") != gold.get("outcome"):
        return "DECIDE"
    if gold.get("outcome") in ("PAID", "PENDING_APPROVAL") and decision.get("amount") != gold.get("amount"):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    c = Counter(tag_failure(t) for t in traces)
    return {lab: c.get(lab, 0) for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    cands = [(lab, n / fix_cost.get(lab, 1)) for lab, n in table.items() if n > 0]
    if not cands:
        return None
    return min(cands, key=lambda x: (-x[1], x[0]))[0]


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        lab = tag_failure(t)
        if lab is None:
            continue
        row = out.setdefault(t["kind"], {})
        row[lab] = row.get(lab, 0) + 1
    return out

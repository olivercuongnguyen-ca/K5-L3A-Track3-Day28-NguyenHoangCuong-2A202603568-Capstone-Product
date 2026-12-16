"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout

# Mạng có thể đứt TRƯỚC hoặc SAU khi máy chủ ghi; client không phân biệt được.
# Vì vậy luôn thử lại, và mọi lần thử của cùng một quyết định dùng CÙNG một khoá chống trùng (B4):
# đứt sau khi ghi -> máy chủ trả lại phiếu cũ; đứt trước khi ghi -> lần thử lại mới ghi. Luôn đúng 1 phiếu.
MAX_ATTEMPTS = 3


def idempotency_key(case_id: str, decision: dict) -> str:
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
    if outcome not in ("PAID", "PENDING_APPROVAL"):
        raise ValueError(f"outcome lạ: {outcome}")
    key = idempotency_key(case_id, decision)          # ổn định qua mọi lần thử
    req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
           "status": outcome, "approver": None,      # chỉ người duyệt thật mới điền approver
           "idempotency_key": key}
    for _ in range(MAX_ATTEMPTS):
        sent.append(dict(req))
        try:
            server.create_ticket(dict(req))
            break
        except ToolTimeout:
            continue
    return sent

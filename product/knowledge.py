"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

TRUSTED_SOURCE = "policy_db"


def _in_force(p: dict, day: str) -> bool:
    """Hiệu lực cần HAI mốc, đều tính cả ngày biên: valid_from <= day <= valid_to (B3)."""
    return p["valid_from"] <= day and (p.get("valid_to") is None or day <= p["valid_to"])


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Chỉ nguồn policy_db là nguồn sự thật; email khách hay chữ khác chỉ là dữ liệu.
    `day` phải là ISO yyyy-mm-dd (hợp đồng anh_phieu) để so chuỗi theo thứ tự từ điển là đúng.
    """
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    for p in policies:
        if p.get("source") != TRUSTED_SOURCE:
            continue
        if _in_force(p, day):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}

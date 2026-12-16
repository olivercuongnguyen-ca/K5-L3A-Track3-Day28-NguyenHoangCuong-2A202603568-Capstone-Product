"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: trong mã đơn đọc bằng lời nó là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_HEAD = "đê hát"
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str, str]]:
    """Mọi mã đọc bằng lời ĐỦ 3 chữ số: (vị trí, mã, đoạn bằng chứng nguyên văn)."""
    low = transcript.lower()          # tiếng Việt: lower() giữ nguyên độ dài, chỉ số dùng chung được
    out = []
    start = 0
    while True:
        pos = low.find(_SPOKEN_HEAD, start)
        if pos < 0:
            return out
        start = pos + len(_SPOKEN_HEAD)
        digits: list[str] = []
        end = start
        rest = low[start:]
        for m in _TOKEN.finditer(rest):
            gap = rest[end - start:m.start()]
            if any(ch in gap for ch in ",.!?…"):  # câu bị ngắt giữa chừng: mã đọc dở
                break
            tok = m.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end = start + m.end()
            elif tok in FILLERS and not digits:
                end = start + m.end()
                continue
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:              # thiếu chữ số -> không đoán, để hỏi lại
            out.append((pos, "DH-" + "".join(digits), transcript[pos:end]))


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa mã trong cùng cuộc gọi ("DH-111, à nhầm, DH-222"): lấy mã nói SAU CÙNG.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if not cands:
        return out
    _, oid, ev, conf = max(cands, key=lambda c: c[0])
    out.update(order_id=oid, confidence=conf, evidence=ev, ask_back=False)
    return out

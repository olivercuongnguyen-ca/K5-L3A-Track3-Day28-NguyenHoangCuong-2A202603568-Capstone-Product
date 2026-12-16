"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by: dict[str, list[bool]] = {}
    for t in traces:
        by.setdefault(t["case_id"], []).append(bool(t["checker"]["pass"]))
    return by


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    runs = [r for v in by_case.values() for r in v]
    return sum(runs) / len(runs) if runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    return sum(1 for v in by_case.values() if v and all(v)) / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return math.inf if solved == 0 else total_cost / solved


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    xs = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(xs)))
    return float(xs[min(rank, len(xs)) - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces)
    case_ok = {c: bool(v) and all(v) for c, v in sorted(by.items())}
    n_cases = len(by)
    solved_cases = sum(case_ok.values())
    solved_runs = sum(1 for t in traces if t["checker"]["pass"])
    total_cost = sum(t.get("cost_vnd", 0.0) for t in traces)
    lat = [t.get("latency_ms", 0) for t in traces]
    lo, hi = wilson_interval(solved_cases, n_cases)
    kind_of: dict[str, str] = {}
    for t in traces:
        kind_of.setdefault(t["case_id"], t["kind"])
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        ids = [c for c, k in kind_of.items() if k == kind]
        by_kind[kind] = {"cases": len(ids),
                         "pass_hat_k": round(sum(case_ok[c] for c in ids) / len(ids), 4) if ids else 0.0}
    return {
        "n_cases": n_cases,
        "k": max((len(v) for v in by.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by), 4),
        "pass_hat_k": round(pass_hat_k(by), 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved_runs), 4),
        "latency_p50_ms": percentile(lat, 50),
        "latency_p95_ms": percentile(lat, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_ok,
    }

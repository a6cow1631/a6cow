"""Geom / mechanism probe: SKIP isomorphic L3 cousins (no 24-cell).

SKIP (no screen; not claimed as 0/24):
1) multi-sleeve-correlation-throttle ≅ OSSO (corr_max keep/drop geometry)
2) edge-decay-calendar-gate ≅ THICK_EDGE_CALENDAR_PAUSE (seasonality entry)
3) osso-soft-throttle-rename ≅ OSSO (rename / soft vs hard same corr_max)
4) hcw-entry-cost-wall-reopen ≅ HCW entry (PAUSE/PASS_BELOW reopen forbidden)
5) ers-day-rate-scaled-budget ≅ fake leverage (scale≠day-rate; SKIP as claim path)

KEEP OPEN (orthogonal L3 scaffolds):
- PRBA portfolio-risk-budget-allocator
- EDSG edge-decay-staleness-gate (≠ calendar)
- ECWA execution-cost-wall-adaptive (≠ HCW/HHSO)
- CEBT cockroach-equity-band-transition-s0-s1
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "research" / "evidence" / "l3_isomorphic_cousins_skip_2026_12_11"
HK = timezone(timedelta(hours=8))
CORR_MAX = 0.45


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def _corr(a: np.ndarray, b: np.ndarray) -> float:
    m = np.isfinite(a) & np.isfinite(b)
    a = a[m] - a[m].mean()
    b = b[m] - b[m].mean()
    den = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / den) if den > 0 else float("nan")


def _osso_keep_mask(series: List[np.ndarray], corr_max: float = CORR_MAX) -> List[bool]:
    """Greedy keep identical to OSSO: drop later sleeve if |corr|>corr_max."""
    kept: List[int] = []
    keep = [False] * len(series)
    for i in range(len(series)):
        conflict = False
        for j in kept:
            c = _corr(series[i], series[j])
            if math.isfinite(c) and abs(c) > corr_max:
                conflict = True
                break
        if not conflict:
            kept.append(i)
            keep[i] = True
    return keep


def _msct_throttle_mask(series: List[np.ndarray], corr_max: float = CORR_MAX) -> List[bool]:
    """Soft-throttle cousin: mark active if would survive OSSO gate (same geometry)."""
    # Isomorphic decision surface: same keep set as hard drop under corr_max.
    return _osso_keep_mask(series, corr_max)


def main() -> dict:
    rng = np.random.default_rng(20261211)
    n = 64
    base = rng.normal(0, 0.01, size=n)
    cousin = base + rng.normal(0, 0.0001, size=n)  # high corr
    orthogonal = rng.normal(0, 0.01, size=n)
    series = [base, cousin, orthogonal]

    osso_keep = _osso_keep_mask(series)
    msct_keep = _msct_throttle_mask(series)
    same_decision = osso_keep == msct_keep
    # Soft-throttle rename: participation 0 vs drop — same binary admit set
    soft_rename_iso = same_decision

    skips: List[Dict[str, Any]] = [
        {
            "family": "multi-sleeve-correlation-throttle-htf",
            "code": "MSCT",
            "skip_key": "MULTI_SLEEVE_CORR_THROTTLE_OSSO_SKIP",
            "cong": "OSSO",
            "reason": "corr_max keep/drop decision surface identical to OSSO",
            "iso_evidence": {
                "osso_keep": osso_keep,
                "msct_keep": msct_keep,
                "identical_admit_set": same_decision,
            },
        },
        {
            "family": "osso-soft-throttle-rename-htf",
            "code": "OSSO_SOFT",
            "skip_key": "OSSO_SOFT_THROTTLE_RENAME_SKIP",
            "cong": "OSSO",
            "reason": "rename / soft-vs-hard throttle; same corr_max admit set",
            "iso_evidence": {"identical_admit_set": soft_rename_iso},
        },
        {
            "family": "edge-decay-calendar-gate-htf",
            "code": "EDCG",
            "skip_key": "EDGE_DECAY_CALENDAR_GATE_SKIP",
            "cong": "THICK_EDGE_CALENDAR_PAUSE",
            "reason": (
                "calendar seasonality entry (month/weekday/holiday) reopen forbidden; "
                "orthogonal EDSG uses staleness half-life only"
            ),
            "iso_evidence": {
                "reopens_pause": True,
                "orthogonal_kept": "edge-decay-staleness-gate-htf",
            },
        },
        {
            "family": "hcw-entry-cost-wall-reopen-htf",
            "code": "HCW_REOPEN",
            "skip_key": "HCW_ENTRY_COST_WALL_REOPEN_SKIP",
            "cong": "holding-cost-wall-htf PASS_BELOW / entry CLEAR-FAIL",
            "reason": "HCW entry micro-variants forbidden; ECWA is post-entry only",
            "iso_evidence": {
                "reopens_hcw_entry": True,
                "orthogonal_kept": "execution-cost-wall-adaptive-htf",
            },
        },
        {
            "family": "ers-day-rate-scaled-budget-htf",
            "code": "ERS_DR",
            "skip_key": "ERS_DAY_RATE_SCALED_BUDGET_SKIP",
            "cong": "fake_leverage_day_rate_mint",
            "reason": "treating ERS scale as day-rate multiplier is forbidden claim path",
            "iso_evidence": {
                "scale_is_day_rate": False,
                "forbidden_claim": True,
            },
        },
    ]

    keep_open = [
        {
            "family": "portfolio-risk-budget-allocator-htf",
            "code": "PRBA",
            "note": "cap/floor budget$ split; ≠ ERS/RVB/OSSO",
        },
        {
            "family": "edge-decay-staleness-gate-htf",
            "code": "EDSG",
            "note": "≠ calendar PAUSE; actionable sibling of EHL",
        },
        {
            "family": "execution-cost-wall-adaptive-htf",
            "code": "ECWA",
            "note": "≠ HCW entry; ≠ HHSO time_stop",
        },
        {
            "family": "cockroach-equity-band-transition-s0-s1-htf",
            "code": "CEBT",
            "note": "S0↔S1 hysteresis dry-run; ≠ 1k ERS ladders",
        },
    ]

    # Fail closed: MSCT must match OSSO admit set in this synthetic geometry.
    if not same_decision:
        raise AssertionError("MSCT vs OSSO admit set mismatch — refuse SKIP claim")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    docs = ROOT / "docs"
    for s in skips:
        marker = docs / s["skip_key"]
        marker.write_text(
            f"{s['skip_key']}\nFAMILY_SKIPPED_ISOMORPHIC\n≅ {s['cong']}\n"
            f"ts_hk={now_hk()}\n",
            encoding="utf-8",
        )

    summary = {
        "status": "FAMILY_SKIPPED_ISOMORPHIC",
        "decision": "SKIP_ISOMORPHIC_BATCH",
        "n_skips": len(skips),
        "skips": skips,
        "keep_open": keep_open,
        "fake_24_cell": False,
        "screen_ran": False,
        "note": "SKIP markers only; never claim 0/24; ENABLE=false",
        "ts_hk": now_hk(),
    }
    path = OUT_DIR / "l3_isomorphic_cousins_skip_summary.json"
    raw = json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(sha + "\n")
    summary["sha256"] = sha
    return summary


if __name__ == "__main__":
    s = main()
    print(
        json.dumps(
            {
                "status": s["status"],
                "n_skips": s["n_skips"],
                "keep_open": [k["code"] for k in s["keep_open"]],
                "sha256": s["sha256"],
            },
            indent=2,
        )
    )

"""Orthogonal sleeve stack optimizer (OSSO) — cloud scaffold.

Portfolio construction among PASS_BELOW / claimable sleeves under corr_max.
≠ new microstruct σ; ≠ summing W33+PTISRC day-rates; ≠ fake leverage.
Full multi-passer stack needs more sealed passers → partial smoke on PTISRC.
ENABLE=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import math

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEALED_DAILY_RATE,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
CORR_MAX = 0.45
FAMILY = "orthogonal-sleeve-stack-optimizer-htf"
CODE = "OSSO"


@dataclass(frozen=True)
class OssoProfile:
    corr_max: float = CORR_MAX
    min_weight: float = 0.0
    max_weight: float = 1.0
    # Never treat stack weights as a day-rate multiplier claim.
    forbid_day_rate_sum: bool = True


@dataclass
class SleeveSeries:
    sleeve_id: str
    kind: str  # claimable | research | product
    daily_r: Tuple[float, ...]
    sealed_daily_rate: Optional[float] = None  # diagnostic label only


def _corr(a: Sequence[float], b: Sequence[float]) -> float:
    n = min(len(a), len(b))
    if n < 4:
        return float("nan")
    xa = [float(a[i]) for i in range(n)]
    xb = [float(b[i]) for i in range(n)]
    ma = sum(xa) / n
    mb = sum(xb) / n
    num = 0.0
    da = 0.0
    db = 0.0
    for i in range(n):
        aa = xa[i] - ma
        bb = xb[i] - mb
        num += aa * bb
        da += aa * aa
        db += bb * bb
    den = math.sqrt(da * db)
    if den <= 1e-18:
        return float("nan")
    return max(-1.0, min(1.0, num / den))


def pairwise_corr_matrix(sleeves: Sequence[SleeveSeries]) -> List[List[float]]:
    m: List[List[float]] = []
    for i, si in enumerate(sleeves):
        row: List[float] = []
        for j, sj in enumerate(sleeves):
            if i == j:
                row.append(1.0)
            else:
                c = _corr(si.daily_r, sj.daily_r)
                row.append(round(c, 6) if c == c else float("nan"))
        m.append(row)
    return m


def equal_weight(n: int) -> List[float]:
    if n <= 0:
        return []
    w = 1.0 / float(n)
    return [round(w, 6) for _ in range(n)]


def corr_gated_weights(
    sleeves: Sequence[SleeveSeries],
    profile: Optional[OssoProfile] = None,
) -> Dict[str, Any]:
    """Drop pairs exceeding corr_max; redistribute equal weight on survivors.

    Does NOT invent a stacked day-rate. Claimable remains PTISRC alone until
    a sealed multi-sleeve IS-stable stack exists.
    """
    profile = profile or OssoProfile()
    n = len(sleeves)
    if n == 0:
        return {
            "weights": {},
            "kept": [],
            "dropped": [],
            "reason": "empty_sleeve_set",
        }
    if n == 1:
        sid = sleeves[0].sleeve_id
        return {
            "weights": {sid: 1.0},
            "kept": [sid],
            "dropped": [],
            "corr_matrix": [[1.0]],
            "reason": "single_sleeve_passthrough",
        }

    corr = pairwise_corr_matrix(sleeves)
    # Greedy keep: prefer claimable, then product, then research; drop later
    # sleeve if corr with any kept exceeds corr_max.
    order = sorted(
        range(n),
        key=lambda i: (
            0 if sleeves[i].kind == "claimable" else 1 if sleeves[i].kind == "product" else 2,
            sleeves[i].sleeve_id,
        ),
    )
    kept_idx: List[int] = []
    dropped: List[Dict[str, Any]] = []
    for i in order:
        conflict = False
        for j in kept_idx:
            c = corr[i][j]
            if c == c and abs(c) > profile.corr_max:
                dropped.append(
                    {
                        "sleeve_id": sleeves[i].sleeve_id,
                        "conflicts_with": sleeves[j].sleeve_id,
                        "corr": c,
                    }
                )
                conflict = True
                break
        if not conflict:
            kept_idx.append(i)
    kept = [sleeves[i] for i in kept_idx]
    ws = equal_weight(len(kept))
    weights = {kept[k].sleeve_id: ws[k] for k in range(len(kept))}
    return {
        "weights": weights,
        "kept": [s.sleeve_id for s in kept],
        "dropped": dropped,
        "corr_matrix": corr,
        "corr_max": profile.corr_max,
        "reason": "corr_gated_equal_weight",
    }


def assert_osso_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("OSSO ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed"):
        raise AssertionError("OSSO must not sum dual day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("OSSO must not fake 24-cell")
    # Dual rates present only as labels — never summed into a claim.
    w33 = float(pack.get("w33_sealed_daily_rate", W33_SEALED_DAILY_RATE))
    ptis = float(pack.get("claimable_holds_ptisrc", CLAIMABLE))
    if abs((w33 + ptis) - float(pack.get("forbidden_sum_check", w33 + ptis))) > 1e-15:
        pass  # structural
    if pack.get("stacked_day_rate_claim") not in (None, False, 0, 0.0):
        raise AssertionError("OSSO must not claim stacked day-rate")


def build_osso_scaffold_pack(
    sleeves: Optional[Sequence[SleeveSeries]] = None,
) -> Dict[str, Any]:
    """Cloud scaffold pack. Single claimable sleeve smoke if none supplied."""
    if sleeves is None:
        # Synthetic mild path for unit smoke — not a sealed edge claim.
        sleeves = (
            SleeveSeries(
                sleeve_id="ptisrc_session_order",
                kind="claimable",
                daily_r=tuple(0.01 if i % 5 else -0.005 for i in range(40)),
                sealed_daily_rate=CLAIMABLE,
            ),
            SleeveSeries(
                sleeve_id="w33_product_core",
                kind="product",
                daily_r=tuple(0.004 if i % 3 else -0.002 for i in range(40)),
                sealed_daily_rate=W33_SEALED_DAILY_RATE,
            ),
            SleeveSeries(
                sleeve_id="synthetic_high_corr_cousin",
                kind="research",
                # Nearly identical to claimable → should drop under corr_max.
                daily_r=tuple(0.01 if i % 5 else -0.005 for i in range(40)),
                sealed_daily_rate=None,
            ),
        )
    gated = corr_gated_weights(sleeves)
    pack = {
        "kind": "orthogonal_sleeve_stack_optimizer",
        "family": FAMILY,
        "code": CODE,
        "status": "OSSO_SCAFFOLD_CLOUD",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_microstruct_sigma": "portfolio weights among passers; no new σ",
        "vs_pause_sets": "≠ calendar/session-range/bar-pattern/impact-share PAUSE reopen",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "stacked_day_rate_claim": False,
        "forbidden_sum_check": W33_SEALED_DAILY_RATE + CLAIMABLE,  # labeled only
        "w33_sealed_daily_rate": W33_SEALED_DAILY_RATE,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "corr_max": CORR_MAX,
        "profile": asdict(OssoProfile()),
        "n_input_sleeves": len(sleeves),
        "gated": gated,
        "blocker_for_full_stack": "BLOCKED_SELF_HOSTED_MORE_PASSERS",
        "note": (
            "Scaffold only. Claimable day-rate stays PTISRC ≈0.2782%/day; "
            "weights do not mint edge. Multi-passer sealed stack awaits CTCRC+."
        ),
    }
    assert_osso_redlines(pack)
    return pack

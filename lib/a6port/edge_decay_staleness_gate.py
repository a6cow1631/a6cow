"""Edge-decay staleness gate (EDSG) — L3 cloud scaffold.

Suppresses BrainTick / claimable emission when rolling edge half-life
(staleness) exceeds a priori threshold. Diagnostic+gate layer; ≠ new σ.

Orthogonal / careful naming:
  - ≠ THICK_EDGE_CALENDAR_PAUSE reopen (month/weekday/holiday entry features)
  - ≠ EHL lock-name-only: EDSG is the actionable gate sibling of EHL
  - Calendar-seasonality cousins → FAMILY_SKIPPED_ISOMORPHIC (see skip probe)

Cloud: synthetic half-life smoke; sealed OOS path → BLOCKED_SELF_HOSTED.
ENABLE=false. Never mints day-rate.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "edge-decay-staleness-gate-htf"
CODE = "EDSG"

# Calendar-seasonality entry cousins are SKIP'd — do not implement here.
SKIP_CALENDAR_COUSIN = "edge-decay-calendar-gate-htf"


@dataclass(frozen=True)
class EdsgProfile:
    half_life_warn_days: float = 21.0
    half_life_suppress_days: float = 42.0
    min_obs: int = 8
    forbid_calendar_seasonality_entry: bool = True
    forbid_day_rate_mint: bool = True


def estimate_edge_half_life_days(
    rolling_edge: Sequence[float],
    *,
    floor: float = 1e-6,
) -> Dict[str, Any]:
    """Estimate half-life from exponential decay of |edge| envelope.

    Synthetic / paper path only. Not a sealed edge claim.
    """
    xs = [abs(float(x)) for x in rolling_edge if math.isfinite(float(x))]
    if len(xs) < 4:
        return {
            "ok": False,
            "reason": "too_few_obs",
            "half_life_days": float("nan"),
            "n": len(xs),
        }
    # Peak-to-tail envelope: find first peak then measure decay to half.
    peak_i = max(range(len(xs)), key=lambda i: xs[i])
    peak = max(xs[peak_i], floor)
    half = peak * 0.5
    hl = float("nan")
    for j in range(peak_i + 1, len(xs)):
        if xs[j] <= half:
            hl = float(j - peak_i)
            break
    if not math.isfinite(hl):
        # Fallback: log-slope on post-peak segment
        seg = xs[peak_i:]
        if len(seg) >= 3 and seg[0] > floor and seg[-1] > floor:
            # e^{-λt} ; hl = ln2/λ
            lam = -math.log(max(seg[-1], floor) / seg[0]) / max(len(seg) - 1, 1)
            hl = (math.log(2.0) / lam) if lam > 1e-12 else float("inf")
        else:
            hl = float("inf")
    return {
        "ok": True,
        "half_life_days": round(float(hl), 4) if math.isfinite(hl) else None,
        "half_life_infinite": not math.isfinite(hl),
        "peak": round(peak, 8),
        "peak_index": peak_i,
        "n": len(xs),
    }


def decide_staleness_gate(
    half_life_days: Optional[float],
    profile: Optional[EdsgProfile] = None,
) -> Dict[str, Any]:
    profile = profile or EdsgProfile()
    if half_life_days is None or not math.isfinite(float(half_life_days)):
        return {
            "action": "PASS_THROUGH",
            "emit_claimable": True,
            "reason": "half_life_unavailable_fail_open_diagnostic",
            "profile": asdict(profile),
        }
    hl = float(half_life_days)
    if hl >= profile.half_life_suppress_days:
        return {
            "action": "SUPPRESS_EMIT",
            "emit_claimable": False,
            "reason": "edge_stale_beyond_suppress",
            "half_life_days": hl,
            "profile": asdict(profile),
        }
    if hl >= profile.half_life_warn_days:
        return {
            "action": "WARN",
            "emit_claimable": True,
            "reason": "edge_aging_warn",
            "half_life_days": hl,
            "profile": asdict(profile),
        }
    return {
        "action": "PASS_THROUGH",
        "emit_claimable": True,
        "reason": "edge_fresh",
        "half_life_days": hl,
        "profile": asdict(profile),
    }


def assert_edsg_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("EDSG ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("EDSG must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("EDSG must not fake 24-cell")
    if pack.get("calendar_seasonality_entry"):
        raise AssertionError("EDSG must not reopen calendar seasonality entry")
    if pack.get("reopens_thick_edge_calendar_pause"):
        raise AssertionError("EDSG must not reopen THICK_EDGE_CALENDAR_PAUSE")


def build_edsg_scaffold_pack(
    rolling_edge: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Cloud scaffold with synthetic decaying edge path."""
    if rolling_edge is None:
        # Synthetic decay: peak then ~half by day 30.
        rolling_edge = [
            0.01 * math.exp(-math.log(2.0) * i / 30.0) for i in range(60)
        ]
    est = estimate_edge_half_life_days(rolling_edge)
    gate = decide_staleness_gate(
        est.get("half_life_days") if est.get("ok") else None
    )
    pack = {
        "kind": "edge_decay_staleness_gate",
        "family": FAMILY,
        "code": CODE,
        "status": "EDSG_SCAFFOLD_CLOUD",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_ehl": "EHL=diagnostic lock-name; EDSG=actionable suppress/warn gate",
        "vs_thick_edge_calendar_pause": (
            "≠ month/weekday/holiday entry features; calendar cousin SKIP'd"
        ),
        "skipped_calendar_cousin": SKIP_CALENDAR_COUSIN,
        "calendar_seasonality_entry": False,
        "reopens_thick_edge_calendar_pause": False,
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "estimate": est,
        "gate": gate,
        "blocker_for_sealed_oos": "BLOCKED_SELF_HOSTED",
        "note": (
            "Scaffold only. Suppresses emission on stale edge — does not invent "
            "edge or lift PTISRC ≈0.2782%/day."
        ),
    }
    assert_edsg_redlines(pack)
    return pack

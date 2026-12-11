"""Execution-cost wall adaptive (ECWA) — L3 cloud scaffold.

Post-entry execution participation adapts to realized slippage vs expected
cost wall. ≠ HCW entry reopen; ≠ HHSO holding-horizon/time_stop stack.

Orthogonal to:
  - HCW: CLEAR/FAIL entry filter on cost wall
  - HHSO: Tight/Base/Wide time_stop overlay on already-passed sleeve
  - ECWA: fill participation / clip size adapts after entry intent

Cloud: synthetic fill smoke; sealed path → BLOCKED_SELF_HOSTED.
ENABLE=false. Never mints day-rate.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "execution-cost-wall-adaptive-htf"
CODE = "ECWA"


@dataclass(frozen=True)
class EcwaProfile:
    wall_atr_floor: float = 0.15
    cost_mult: float = 1.5  # locked research cost×1.5 — never relax
    slip_widen_ratio: float = 1.25  # realized/expected → shrink participation
    slip_tighten_ratio: float = 0.75  # cheap fills → allow up to max_part
    min_participation: float = 0.25
    max_participation: float = 1.0
    forbid_hcw_entry_reopen: bool = True
    forbid_hhso_time_stop_reopen: bool = True


@dataclass(frozen=True)
class FillObs:
    expected_cost_atr: float
    realized_slip_atr: float
    intended_size: float = 1.0


def expected_wall_atr(
    rtc_over_atr: float,
    profile: Optional[EcwaProfile] = None,
) -> float:
    """Mirror HHSO wall_atr formula for reference only — not an entry signal."""
    profile = profile or EcwaProfile()
    return max(float(rtc_over_atr) * profile.cost_mult, profile.wall_atr_floor)


def adapt_participation(
    fills: Sequence[FillObs],
    profile: Optional[EcwaProfile] = None,
) -> Dict[str, Any]:
    """Map realized/expected slip ratio → participation ∈ [min, max]."""
    profile = profile or EcwaProfile()
    if not fills:
        return {
            "ok": False,
            "reason": "empty_fills",
            "participation": profile.min_participation,
            "steps": [],
        }
    steps: List[Dict[str, Any]] = []
    part = 1.0
    for i, f in enumerate(fills):
        exp = max(float(f.expected_cost_atr), 1e-9)
        ratio = float(f.realized_slip_atr) / exp
        if ratio >= profile.slip_widen_ratio:
            part = max(profile.min_participation, part * 0.75)
            action = "SHRINK"
        elif ratio <= profile.slip_tighten_ratio:
            part = min(profile.max_participation, part * 1.10)
            action = "WIDEN"
        else:
            action = "HOLD"
        part = max(profile.min_participation, min(profile.max_participation, part))
        steps.append(
            {
                "i": i,
                "slip_ratio": round(ratio, 6),
                "action": action,
                "participation": round(part, 6),
                "clip": round(float(f.intended_size) * part, 6),
            }
        )
    return {
        "ok": True,
        "participation": round(part, 6),
        "n_fills": len(fills),
        "steps": steps,
        "profile": asdict(profile),
        "day_rate_minted": False,
    }


def assert_ecwa_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("ECWA ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("ECWA must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("ECWA must not fake 24-cell")
    if pack.get("gate_relaxed"):
        raise AssertionError("ECWA must not relax gates (cost×1.5 holds)")
    if pack.get("reopens_hcw_entry"):
        raise AssertionError("ECWA must not reopen HCW entry")
    if float(pack.get("cost_mult", 1.5)) < 1.5 - 1e-12:
        raise AssertionError("ECWA cost_mult must stay ≥1.5")


def build_ecwa_scaffold_pack(
    fills: Optional[Sequence[FillObs]] = None,
) -> Dict[str, Any]:
    if fills is None:
        # Synthetic: first expensive, then cheap, then mid — exercises adapt path.
        wall = expected_wall_atr(0.12)
        fills = (
            FillObs(expected_cost_atr=wall, realized_slip_atr=wall * 1.5),
            FillObs(expected_cost_atr=wall, realized_slip_atr=wall * 0.5),
            FillObs(expected_cost_atr=wall, realized_slip_atr=wall * 1.0),
        )
    profile = EcwaProfile()
    adapted = adapt_participation(fills, profile)
    pack = {
        "kind": "execution_cost_wall_adaptive",
        "family": FAMILY,
        "code": CODE,
        "status": "ECWA_SCAFFOLD_CLOUD",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_hcw": "HCW=entry CLEAR/FAIL; ECWA=post-entry participation adapt",
        "vs_hhso": "HHSO=time_stop Tight/Base/Wide; ECWA≠ holding-horizon reopen",
        "reopens_hcw_entry": False,
        "reopens_hhso_time_stop": False,
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "cost_mult": profile.cost_mult,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "adapted": adapted,
        "blocker_for_sealed_fills": "BLOCKED_SELF_HOSTED",
        "note": (
            "Scaffold only. Adapts clip size under cost×1.5 — does not lift "
            "claimable PTISRC ≈0.2782%/day or reopen HCW entry."
        ),
    }
    assert_ecwa_redlines(pack)
    return pack

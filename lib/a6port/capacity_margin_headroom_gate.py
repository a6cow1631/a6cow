"""Capacity / margin headroom gate (CMHG) — L4b cloud scaffold.

Gates risk↑ by free-margin + notional capacity headroom.
Emits FREEZE_NEW / THROTTLE / ALLOW intents. Does NOT mint day-rate.
Never ENABLE / AllowSend / OrderSend.

Orthogonal to:
  - hub A/B upgrade headroom: claimable→0.61% gap accounting (≠ capacity gate)
  - hub-headroom-gap-as-day-rate: SKIP'd fake leverage cousin
  - ERS / equity_risk_scale: risk_budget$ from equity DD (≠ free-margin gate)
  - SORS: intra-day session risk$ order (≠ margin capacity)
  - MSER: cross-feed $ reconcile freeze (≠ margin ratio)

Cloud: synthetic margin/capacity smoke. ENABLE=false.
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
FAMILY = "capacity-margin-headroom-gate-htf"
CODE = "CMHG"

# Treating hub headroom gap_x as day-rate is SKIP'd isomorphic cousin.
SKIP_HEADROOM_DAY_RATE_COUSIN = "hub-headroom-gap-as-day-rate-htf"


@dataclass(frozen=True)
class CmhgProfile:
    min_free_margin_ratio: float = 0.35  # free_margin / equity
    min_capacity_headroom: float = 0.20  # 1 - used_notional/max_notional
    throttle_free_margin_ratio: float = 0.50
    throttle_capacity_headroom: float = 0.35
    throttle_scale: float = 0.50  # cut risk↑ ask to 50% when throttling
    forbid_enable: bool = True
    forbid_day_rate_mint: bool = True
    forbid_gap_x_as_day_rate: bool = True


@dataclass(frozen=True)
class MarginSnapshot:
    equity: float
    free_margin: float
    used_notional: float
    max_notional: float
    asked_risk_up_share: float = 0.0  # fraction of risk_budget asking to increase


def _ratios(equity: float, free_margin: float, used: float, cap: float) -> Dict[str, float]:
    eq = max(float(equity), 1e-9)
    mx = max(float(cap), 1e-9)
    free_ratio = max(0.0, float(free_margin)) / eq
    used_frac = max(0.0, min(1.0, float(used) / mx))
    capacity_headroom = max(0.0, 1.0 - used_frac)
    return {
        "free_margin_ratio": round(free_ratio, 8),
        "used_notional_frac": round(used_frac, 8),
        "capacity_headroom": round(capacity_headroom, 8),
    }


def gate_capacity_margin(
    snap: MarginSnapshot,
    profile: Optional[CmhgProfile] = None,
) -> Dict[str, Any]:
    """Evaluate margin/capacity; emit ALLOW / THROTTLE / FREEZE_NEW."""
    profile = profile or CmhgProfile()
    ratios = _ratios(
        snap.equity, snap.free_margin, snap.used_notional, snap.max_notional
    )
    free_r = ratios["free_margin_ratio"]
    cap_h = ratios["capacity_headroom"]
    ask = max(0.0, float(snap.asked_risk_up_share))

    freeze = (
        free_r + 1e-12 < profile.min_free_margin_ratio
        or cap_h + 1e-12 < profile.min_capacity_headroom
    )
    throttle = (not freeze) and (
        free_r + 1e-12 < profile.throttle_free_margin_ratio
        or cap_h + 1e-12 < profile.throttle_capacity_headroom
    )

    if freeze:
        intent = "FREEZE_NEW"
        allowed_share = 0.0
        scale = 0.0
    elif throttle:
        intent = "THROTTLE"
        scale = profile.throttle_scale
        allowed_share = ask * scale
    else:
        intent = "ALLOW"
        scale = 1.0
        allowed_share = ask

    return {
        "ok": True,
        "equity": round(float(snap.equity), 4),
        "free_margin": round(float(snap.free_margin), 4),
        "used_notional": round(float(snap.used_notional), 4),
        "max_notional": round(float(snap.max_notional), 4),
        "asked_risk_up_share": round(ask, 6),
        "allowed_risk_up_share": round(allowed_share, 6),
        "scale": round(scale, 6),
        "intent": intent,
        "freeze_new": freeze,
        "throttle": throttle,
        "ratios": ratios,
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "affects": "risk_up_gate",
        "affects_day_rate": False,
        "day_rate_minted": False,
        "gap_x_as_day_rate": False,
        "is_hub_ab_headroom_accounting": False,
    }


def run_margin_path(
    snaps: Sequence[MarginSnapshot],
    *,
    profile: Optional[CmhgProfile] = None,
) -> Dict[str, Any]:
    profile = profile or CmhgProfile()
    steps: List[Dict[str, Any]] = [
        gate_capacity_margin(s, profile=profile) for s in snaps
    ]
    intents = [s["intent"] for s in steps]
    return {
        "ok": True,
        "n_steps": len(steps),
        "intents": intents,
        "steps": steps,
        "any_freeze": any(s["freeze_new"] for s in steps),
        "any_throttle": any(s["throttle"] for s in steps),
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "day_rate_minted": False,
        "gap_x_as_day_rate": False,
        "is_hub_ab_headroom_accounting": False,
    }


def assert_cmhg_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("CMHG ENABLE/AllowSend must be false")
    if pack.get("order_send"):
        raise AssertionError("CMHG must not OrderSend")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("CMHG must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("CMHG must not fake 24-cell")
    if pack.get("gap_x_as_day_rate"):
        raise AssertionError("CMHG must not treat gap_x as day-rate")
    if pack.get("is_hub_ab_headroom_accounting"):
        raise AssertionError("CMHG must not collapse into hub A/B headroom accounting")
    path = pack.get("path") or {}
    for step in path.get("steps") or []:
        if step.get("day_rate_minted") or step.get("gap_x_as_day_rate"):
            raise AssertionError("CMHG step minted/faked day-rate")
        if step.get("ENABLE") or step.get("AllowSend"):
            raise AssertionError("CMHG step flipped live flags")


def build_cmhg_scaffold_pack(
    snaps: Optional[Sequence[MarginSnapshot]] = None,
) -> Dict[str, Any]:
    """Synthetic: allow → throttle → freeze on tightening margin/capacity."""
    if snaps is None:
        snaps = (
            MarginSnapshot(10_000.0, 6_000.0, 2_000.0, 20_000.0, asked_risk_up_share=0.20),
            MarginSnapshot(10_000.0, 4_200.0, 14_000.0, 20_000.0, asked_risk_up_share=0.20),
            MarginSnapshot(10_000.0, 2_500.0, 17_500.0, 20_000.0, asked_risk_up_share=0.20),
        )
    path = run_margin_path(snaps)
    pack = {
        "kind": "capacity_margin_headroom_gate",
        "family": FAMILY,
        "code": CODE,
        "status": "CMHG_SMOKE_OK" if path.get("ok") else "CMHG_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_hub_ab_headroom": (
            "hub A/B = claimable→0.61% edge gap accounting; "
            "CMHG = free-margin/capacity gate before risk↑"
        ),
        "vs_ers": "ERS=equity DD risk_budget$ scale; CMHG=margin/capacity throttle/freeze",
        "vs_sors": "SORS=session risk$ order; CMHG=margin headroom gate",
        "vs_mser": "MSER=cross-feed reconcile freeze; CMHG=margin ratio gate",
        "is_hub_ab_headroom_accounting": False,
        "gap_x_as_day_rate": False,
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "path": path,
        "blocker_for_live_account": "BLOCKED_SELF_HOSTED",
        "note": (
            "Smoke only. Freeze/throttle on margin/capacity — does not mint day-rate; "
            "claimable stays PTISRC ≈0.2782%/day. gap_x ≠ day-rate."
        ),
    }
    assert_cmhg_redlines(pack)
    return pack

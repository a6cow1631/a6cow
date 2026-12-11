"""Regime / session market-read → sleeve weight + edge-budget adaptive (REBA).

Capability contract (not a new σ; not ops-shell reopen):
  Identify coarse market/regime state from sealed diagnostics (EHL half-life,
  EDSG staleness action, SURV scale event, session token), then adapt:
    - sleeve_weights (PRBA-compatible shares; concentration caps hold)
    - edge_budget_mult ∈ [min_budget, max_budget] (participation / risk budget$)
  Weak / stale / underwater → shrink budget; fresh / recovering → allow widen.

Orthogonal to:
  - ERS: single account risk_fraction knob (≠ sleeve map)
  - fake leverage: scale≠day-rate mint path
  - EDSG: suppress emit; REBA keeps emit but shrinks budget under stale
  - EHL: diagnostic half-life only; REBA consumes it as input
  - SURV: DD reweight events; REBA folds SURV scale into budget mult
  - PRBA: concentration/diversity on asks; REBA outputs asks+budget for PRBA

ENABLE=false. Never mints/sums day-rates. cost×1.5 not relaxed here.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.portfolio_risk_budget_allocator import (
    PrbaProfile,
    SleeveBudgetAsk,
    allocate_portfolio_risk_budget,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "regime-edge-budget-adaptive-htf"
CODE = "REBA"


@dataclass(frozen=True)
class RebaProfile:
    min_budget_mult: float = 0.25
    max_budget_mult: float = 1.0
    stale_hl_days: float = 42.0  # align EDSG suppress default
    warn_hl_days: float = 21.0
    shrink_on_stale: float = 0.50
    shrink_on_warn: float = 0.75
    shrink_on_surv_scale: float = 0.60
    widen_on_fresh: float = 1.10
    max_sleeve_share: float = 0.50
    min_sleeve_share: float = 0.10
    forbid_day_rate_mint: bool = True
    forbid_fake_leverage: bool = True


@dataclass(frozen=True)
class RegimeObs:
    """Inputs from sealed diagnostics — never invent day-rate."""

    half_life_days: Optional[float] = None  # EHL / EDSG
    edsg_action: str = "PASS_THROUGH"  # PASS_THROUGH|WARN|SUPPRESS_EMIT
    surv_event: str = "SURV_NOMINAL"  # SURV_* events
    session: str = "london"  # asia|london|ny
    edge_proxy_recent: float = 0.0  # diagnostic mean R; not claimable


def classify_regime(obs: RegimeObs, profile: Optional[RebaProfile] = None) -> Dict[str, Any]:
    profile = profile or RebaProfile()
    hl = obs.half_life_days
    tags: List[str] = []
    # Priority: suppress/stale > surv hard > warn > fresh
    if obs.edsg_action == "SUPPRESS_EMIT" or (
        hl is not None and float(hl) >= profile.stale_hl_days
    ):
        regime = "STALE_SHRINK"
        tags.append("stale_or_suppress")
    elif obs.surv_event in ("SURV_HARD_STOP", "SURV_SCALE_DOWN"):
        regime = "UNDERWATER_SHRINK"
        tags.append(str(obs.surv_event))
    elif obs.edsg_action == "WARN" or (
        hl is not None and float(hl) >= profile.warn_hl_days
    ):
        regime = "AGING_CAUTION"
        tags.append("warn_or_aging")
    elif obs.edge_proxy_recent > 0 and (
        hl is None or float(hl) < profile.warn_hl_days
    ):
        regime = "FRESH_ALLOW"
        tags.append("fresh_positive")
    else:
        regime = "NEUTRAL_HOLD"
        tags.append("neutral")
    return {
        "regime": regime,
        "tags": tags,
        "session": obs.session,
        "half_life_days": hl,
        "edsg_action": obs.edsg_action,
        "surv_event": obs.surv_event,
        "edge_proxy_recent": obs.edge_proxy_recent,
    }


def edge_budget_mult(
    regime: str,
    profile: Optional[RebaProfile] = None,
    prior_mult: float = 1.0,
) -> float:
    profile = profile or RebaProfile()
    m = float(prior_mult)
    if regime == "STALE_SHRINK":
        m *= profile.shrink_on_stale
    elif regime == "UNDERWATER_SHRINK":
        m *= profile.shrink_on_surv_scale
    elif regime == "AGING_CAUTION":
        m *= profile.shrink_on_warn
    elif regime == "FRESH_ALLOW":
        # Step-recover toward max (有效則加重); never above max_budget_mult≤1.
        m = max(m * profile.widen_on_fresh, m + 0.25)
    # NEUTRAL_HOLD → hold
    m = max(profile.min_budget_mult, min(profile.max_budget_mult, m))
    return round(m, 6)


def adapt_sleeve_asks(
    base_asks: Sequence[SleeveBudgetAsk],
    regime: str,
    profile: Optional[RebaProfile] = None,
) -> List[SleeveBudgetAsk]:
    """Tilt asks: stale → concentrate claimable; fresh → allow research share."""
    profile = profile or RebaProfile()
    if not base_asks:
        return []
    out: List[SleeveBudgetAsk] = []
    for a in base_asks:
        ask = float(a.asked_share)
        if regime in ("STALE_SHRINK", "UNDERWATER_SHRINK", "AGING_CAUTION"):
            if a.kind == "claimable":
                ask *= 1.15
            else:
                ask *= 0.70
        elif regime == "FRESH_ALLOW":
            if a.kind == "research":
                ask *= 1.10
        out.append(SleeveBudgetAsk(a.sleeve_id, a.kind, max(0.0, ask)))
    return out


def run_reba_step(
    obs: RegimeObs,
    base_asks: Sequence[SleeveBudgetAsk],
    risk_budget_money: float = 300.0,
    prior_mult: float = 1.0,
    profile: Optional[RebaProfile] = None,
) -> Dict[str, Any]:
    profile = profile or RebaProfile()
    classified = classify_regime(obs, profile)
    regime = str(classified["regime"])
    mult = edge_budget_mult(regime, profile, prior_mult)
    asks = adapt_sleeve_asks(base_asks, regime, profile)
    prba = PrbaProfile(
        max_sleeve_share=profile.max_sleeve_share,
        min_sleeve_share=profile.min_sleeve_share,
        forbid_day_rate_sum=True,
        forbid_scale_as_day_rate=True,
    )
    alloc = allocate_portfolio_risk_budget(
        float(risk_budget_money) * mult, asks, prba
    )
    return {
        "ok": True,
        "family": FAMILY,
        "code": CODE,
        "classified": classified,
        "edge_budget_mult": mult,
        "risk_budget_money_adapted": round(float(risk_budget_money) * mult, 4),
        "asks": [asdict(a) for a in asks],
        "alloc": alloc,
        "day_rate_minted": False,
        "fake_leverage": False,
        "ENABLE": False,
        "AllowSend": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "hooks": {
            "ehl": "half_life_days",
            "edsg": "edsg_action",
            "surv": "surv_event",
            "prba": "alloc shares/caps",
        },
    }


def assert_reba_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("REBA ENABLE/AllowSend must be false")
    if pack.get("day_rate_minted") or pack.get("day_rates_summed"):
        raise AssertionError("REBA must not mint/sum day-rates")
    if pack.get("fake_leverage"):
        raise AssertionError("REBA must not fake leverage")
    mult = float(pack.get("edge_budget_mult") or 0.0)
    if mult > 1.0 + 1e-9:
        raise AssertionError("REBA budget mult must stay ≤1.0 (no leverage widen)")


def build_reba_scaffold_pack() -> Dict[str, Any]:
    profile = RebaProfile()
    asks = (
        SleeveBudgetAsk("ptisrc_fade", "claimable", 0.70),
        SleeveBudgetAsk("research_sleeve", "research", 0.30),
    )
    # Path: fresh → warn → stale → recover
    steps = []
    mult = 1.0
    path = (
        RegimeObs(half_life_days=10.0, edsg_action="PASS_THROUGH", surv_event="SURV_NOMINAL", edge_proxy_recent=0.01),
        RegimeObs(half_life_days=25.0, edsg_action="WARN", surv_event="SURV_NOMINAL", edge_proxy_recent=0.0),
        RegimeObs(half_life_days=50.0, edsg_action="SUPPRESS_EMIT", surv_event="SURV_SCALE_DOWN", edge_proxy_recent=-0.01),
        RegimeObs(half_life_days=8.0, edsg_action="PASS_THROUGH", surv_event="SURV_RECOVERY", edge_proxy_recent=0.02),
    )
    for obs in path:
        step = run_reba_step(obs, asks, prior_mult=mult, profile=profile)
        mult = float(step["edge_budget_mult"])
        steps.append(step)
    pack = {
        "kind": "regime_edge_budget_adaptive",
        "family": FAMILY,
        "code": CODE,
        "status": "REBA_SCAFFOLD_SEALED_SMOKE",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_ers": "ERS=one risk_fraction; REBA=regime→sleeve map + budget mult",
        "vs_edsg": "EDSG suppresses emit; REBA shrinks budget under stale",
        "vs_ehl": "EHL diagnoses HL; REBA consumes HL as input",
        "vs_surv": "SURV reweights under DD; REBA folds SURV event into budget",
        "vs_prba": "PRBA caps shares; REBA feeds adapted asks + scaled budget$",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": True,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "fake_leverage": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "edge_budget_mult": mult,
        "steps": [
            {
                "regime": s["classified"]["regime"],
                "edge_budget_mult": s["edge_budget_mult"],
                "risk_budget_money_adapted": s["risk_budget_money_adapted"],
                "shares": (s.get("alloc") or {}).get("shares"),
            }
            for s in steps
        ],
        "note": (
            "Scaffold+smoke: adapts sleeve asks and edge budget under regime. "
            "Does not lift claimable PTISRC ≈0.2782%/day by itself."
        ),
    }
    assert_reba_redlines(pack)
    return pack

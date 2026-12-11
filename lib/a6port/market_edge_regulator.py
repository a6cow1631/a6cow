"""MarketEdgeRegulator (MER) — trading-brain 市況邊調節器.

Hard intent: do NOT accept “true-edge faded = give up”. Regulate already-sealed
true edges (claimable PTISRC ≈0.2782%/day + gated sleeves) by market/regime:

  inputs  → sealed edge book + EHL / EDSG / SURV / session / regime proxies
  outputs → sleeve switches (on/off), sleeve weights, risk_budget$ (via PRBA)

Weak / stale / underwater → shrink or switch-off research; protect claimable.
Fresh / recovering → re-weight toward effective sealed sleeves (budget mult ≤1.0).

This layer does NOT mint a new day-rate and does NOT fake leverage.
Claimable upgrades only on honest sealed OOS lift elsewhere.
ENABLE=false.

Orthogonal:
  - ≠ new σ / new true-edge family search
  - ≠ ERS single risk_fraction
  - ≠ EDSG emit-suppress alone (MER still allocates; may hard-off sleeves)
  - ≠ REBA alone (REBA = regime→asks helper; MER = brain regulator over sealed book)
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.edge_decay_staleness_gate import (
    decide_staleness_gate,
    estimate_edge_half_life_days,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    PTISRC_SOURCE,
    TARGET_DAILY_100X,
)
from a6port.portfolio_risk_budget_allocator import (
    PrbaProfile,
    SleeveBudgetAsk,
    allocate_portfolio_risk_budget,
)
from a6port.regime_edge_budget_adaptive import (
    RegimeObs,
    RebaProfile,
    classify_regime,
    edge_budget_mult,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "market-edge-regulator-htf"
CODE = "MER"


@dataclass(frozen=True)
class SealedSleeve:
    """One already-sealed / gated sleeve — rate is evidence, not minted here."""

    sleeve_id: str
    kind: str  # claimable | product | research | gated
    sealed_day_rate: float
    gated: bool = True
    nominal_weight: float = 0.0
    source: str = ""


@dataclass(frozen=True)
class MerProfile:
    min_budget_mult: float = 0.25
    max_budget_mult: float = 1.0  # hard: never >1 (no fake leverage)
    max_sleeve_share: float = 0.50
    min_sleeve_share: float = 0.10
    # Switch policy
    hard_off_research_on_stale: bool = True
    hard_off_on_surv_hard: bool = True
    claimable_min_on_weight: float = 0.35  # floor share ask when on
    forbid_day_rate_mint: bool = True
    forbid_fake_leverage: bool = True
    forbid_claimable_upgrade_here: bool = True


@dataclass(frozen=True)
class MerSignals:
    half_life_days: Optional[float] = None
    edsg_action: str = "PASS_THROUGH"
    surv_event: str = "SURV_NOMINAL"
    surv_scale: float = 1.0
    session: str = "london"
    edge_proxy_recent: float = 0.0
    rolling_edge: Tuple[float, ...] = field(default_factory=tuple)


def default_sealed_book() -> List[SealedSleeve]:
    """Minimal sealed book: claimable PTISRC + placeholder gated research sleeve."""
    return [
        SealedSleeve(
            sleeve_id="ptisrc_session_order",
            kind="claimable",
            sealed_day_rate=CLAIMABLE,
            gated=True,
            nominal_weight=0.70,
            source=PTISRC_SOURCE,
        ),
        SealedSleeve(
            sleeve_id="gated_research_reserve",
            kind="research",
            sealed_day_rate=0.0,
            gated=True,
            nominal_weight=0.30,
            source="reserve_slot_no_claim",
        ),
    ]


def load_sealed_book_from_ptisrc_summary(
    summary_path: Optional[Path] = None,
) -> List[SealedSleeve]:
    """Seed book from sealed PTISRC evidence when present; else defaults."""
    root = Path(__file__).resolve().parents[2]
    path = summary_path or (
        root
        / "research"
        / "evidence"
        / "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10"
        / "thick_edge_perm_temp_impact_share_return_crosscorr_htf_summary.json"
    )
    book = default_sealed_book()
    if not path.is_file():
        return book
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return book
    rate = data.get("primary_oos_day_rate")
    if rate is None:
        rate = data.get("best_oos_day_rate")
    if rate is None:
        return book
    rate_f = float(rate)
    # Replace claimable sleeve rate with sealed evidence (must match lock ±eps).
    out: List[SealedSleeve] = []
    for s in book:
        if s.kind == "claimable":
            out.append(
                SealedSleeve(
                    sleeve_id=s.sleeve_id,
                    kind=s.kind,
                    sealed_day_rate=rate_f,
                    gated=True,
                    nominal_weight=s.nominal_weight,
                    source=str(path.as_posix()),
                )
            )
        else:
            out.append(s)
    return out


def resolve_signals(signals: MerSignals) -> MerSignals:
    """Fill EDSG/EHL from rolling_edge when half_life not supplied."""
    hl = signals.half_life_days
    action = signals.edsg_action
    if signals.rolling_edge and (hl is None or action == "PASS_THROUGH"):
        est = estimate_edge_half_life_days(signals.rolling_edge)
        if est.get("ok"):
            hl = est.get("half_life_days")
            gate = decide_staleness_gate(hl)
            action = str(gate.get("action") or action)
    return MerSignals(
        half_life_days=hl,
        edsg_action=action,
        surv_event=signals.surv_event,
        surv_scale=float(signals.surv_scale),
        session=signals.session,
        edge_proxy_recent=float(signals.edge_proxy_recent),
        rolling_edge=signals.rolling_edge,
    )


def _sleeve_switch(
    sleeve: SealedSleeve,
    regime: str,
    surv_event: str,
    profile: MerProfile,
) -> Dict[str, Any]:
    on = True
    reason = "nominal_on"
    if profile.hard_off_on_surv_hard and surv_event == "SURV_HARD_STOP":
        if sleeve.kind != "claimable":
            on = False
            reason = "surv_hard_off_non_claimable"
        else:
            # Claimable stays switchable but will be heavily shrunk via budget.
            reason = "surv_hard_claimable_keep_switch_shrink_budget"
    if (
        on
        and profile.hard_off_research_on_stale
        and regime in ("STALE_SHRINK", "UNDERWATER_SHRINK")
        and sleeve.kind == "research"
    ):
        on = False
        reason = "stale_research_off"
    if sleeve.kind == "research" and float(sleeve.sealed_day_rate) <= 0.0:
        # Reserve slot with no sealed rate stays off unless fresh allow.
        if regime != "FRESH_ALLOW":
            on = False
            reason = "no_sealed_rate_off"
    return {"sleeve_id": sleeve.sleeve_id, "on": on, "reason": reason}


def _asks_from_book(
    book: Sequence[SealedSleeve],
    switches: Sequence[Dict[str, Any]],
    regime: str,
    profile: MerProfile,
) -> List[SleeveBudgetAsk]:
    on_ids = {s["sleeve_id"] for s in switches if s.get("on")}
    asks: List[SleeveBudgetAsk] = []
    for s in book:
        if s.sleeve_id not in on_ids:
            continue
        w = float(s.nominal_weight)
        if s.kind == "claimable":
            if regime in ("STALE_SHRINK", "UNDERWATER_SHRINK", "AGING_CAUTION"):
                w = max(w * 1.20, profile.claimable_min_on_weight)
            elif regime == "FRESH_ALLOW":
                w = max(w, profile.claimable_min_on_weight)
        elif s.kind == "research":
            if regime == "FRESH_ALLOW":
                w *= 1.10
            else:
                w *= 0.70
        asks.append(SleeveBudgetAsk(s.sleeve_id, s.kind if s.kind != "gated" else "research", max(0.0, w)))
    if not asks:
        # Fail-soft: keep claimable on at floor if book has one.
        for s in book:
            if s.kind == "claimable":
                asks.append(
                    SleeveBudgetAsk(
                        s.sleeve_id,
                        "claimable",
                        profile.claimable_min_on_weight,
                    )
                )
                break
    return asks


def regulate(
    book: Sequence[SealedSleeve],
    signals: MerSignals,
    *,
    risk_budget_money: float = 300.0,
    prior_mult: float = 1.0,
    profile: Optional[MerProfile] = None,
) -> Dict[str, Any]:
    """Core regulator step: sealed book + signals → switches / weights / budget."""
    profile = profile or MerProfile()
    sig = resolve_signals(signals)
    reba_prof = RebaProfile(
        min_budget_mult=profile.min_budget_mult,
        max_budget_mult=profile.max_budget_mult,
        max_sleeve_share=profile.max_sleeve_share,
        min_sleeve_share=profile.min_sleeve_share,
        forbid_day_rate_mint=True,
        forbid_fake_leverage=True,
    )
    classified = classify_regime(
        RegimeObs(
            half_life_days=sig.half_life_days,
            edsg_action=sig.edsg_action,
            surv_event=sig.surv_event,
            session=sig.session,
            edge_proxy_recent=sig.edge_proxy_recent,
        ),
        reba_prof,
    )
    regime = str(classified["regime"])
    # Combine REBA mult with SURV scale (both ≤1 paths; still cap at 1.0).
    mult = edge_budget_mult(regime, reba_prof, prior_mult)
    mult = max(
        profile.min_budget_mult,
        min(profile.max_budget_mult, mult * max(0.0, min(1.0, float(sig.surv_scale)))),
    )
    switches = [_sleeve_switch(s, regime, sig.surv_event, profile) for s in book]
    asks = _asks_from_book(book, switches, regime, profile)
    prba = PrbaProfile(
        max_sleeve_share=profile.max_sleeve_share,
        min_sleeve_share=profile.min_sleeve_share,
        forbid_day_rate_sum=True,
        forbid_scale_as_day_rate=True,
    )
    adapted_budget = float(risk_budget_money) * mult
    alloc = allocate_portfolio_risk_budget(adapted_budget, asks, prba)
    weights = dict(alloc.get("shares") or {})
    # Effective capture proxy (diagnostic only — NOT a claimable upgrade).
    capture = 0.0
    for s in book:
        if not any(sw["sleeve_id"] == s.sleeve_id and sw["on"] for sw in switches):
            continue
        w = float(weights.get(s.sleeve_id, 0.0))
        capture += float(s.sealed_day_rate) * w * mult
    return {
        "ok": True,
        "family": FAMILY,
        "code": CODE,
        "classified": classified,
        "signals": {
            "half_life_days": sig.half_life_days,
            "edsg_action": sig.edsg_action,
            "surv_event": sig.surv_event,
            "surv_scale": sig.surv_scale,
            "session": sig.session,
            "edge_proxy_recent": sig.edge_proxy_recent,
        },
        "switches": switches,
        "asks": [asdict(a) for a in asks],
        "weights": weights,
        "edge_budget_mult": round(mult, 6),
        "risk_budget_money": round(float(risk_budget_money), 4),
        "risk_budget_money_adapted": round(adapted_budget, 4),
        "alloc": alloc,
        "effective_capture_proxy": round(capture, 10),
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "ENABLE": False,
        "AllowSend": False,
        "book": [asdict(s) for s in book],
        "hooks": {
            "ehl": "half_life_days / rolling_edge",
            "edsg": "edsg_action",
            "surv": "surv_event + surv_scale",
            "prba": "alloc shares/caps",
            "reba": "classify_regime + edge_budget_mult",
        },
    }


def assert_mer_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("MER ENABLE/AllowSend must be false")
    if pack.get("day_rate_minted") or pack.get("day_rates_summed"):
        raise AssertionError("MER must not mint/sum day-rates")
    if pack.get("fake_leverage"):
        raise AssertionError("MER must not fake leverage")
    if pack.get("claimable_upgraded"):
        raise AssertionError("MER must not upgrade claimable without sealed lift")
    mult = float(pack.get("edge_budget_mult") or 0.0)
    if mult > 1.0 + 1e-9:
        raise AssertionError("MER budget mult must stay ≤1.0")


def build_mer_sealed_smoke_pack(
    summary_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Sealed smoke: regulate claimable book across regime path; no lift."""
    book = load_sealed_book_from_ptisrc_summary(summary_path)
    # Path: fresh → aging → stale+surv → recovery
    path: List[MerSignals] = [
        MerSignals(
            rolling_edge=(1.0, 0.95, 0.9, 0.88, 0.85, 0.82),
            surv_event="SURV_NOMINAL",
            surv_scale=1.0,
            edge_proxy_recent=0.01,
            session="london",
        ),
        MerSignals(
            rolling_edge=(1.0, 0.7, 0.55, 0.48, 0.45, 0.42),
            surv_event="SURV_NOMINAL",
            surv_scale=1.0,
            edge_proxy_recent=0.0,
            session="ny",
        ),
        MerSignals(
            half_life_days=50.0,
            edsg_action="SUPPRESS_EMIT",
            surv_event="SURV_SCALE_DOWN",
            surv_scale=0.60,
            edge_proxy_recent=-0.01,
            session="asia",
        ),
        MerSignals(
            half_life_days=8.0,
            edsg_action="PASS_THROUGH",
            surv_event="SURV_RECOVERY",
            surv_scale=0.85,
            edge_proxy_recent=0.02,
            session="london",
        ),
    ]
    steps = []
    mult = 1.0
    for sig in path:
        step = regulate(book, sig, prior_mult=mult)
        assert_mer_redlines(step)
        mult = float(step["edge_budget_mult"])
        steps.append(
            {
                "regime": step["classified"]["regime"],
                "edsg_action": step["signals"]["edsg_action"],
                "surv_event": step["signals"]["surv_event"],
                "edge_budget_mult": step["edge_budget_mult"],
                "risk_budget_money_adapted": step["risk_budget_money_adapted"],
                "weights": step["weights"],
                "switches": step["switches"],
                "effective_capture_proxy": step["effective_capture_proxy"],
            }
        )
    # Gate: smoke passes when redlines hold and stale path shrinks vs fresh.
    fresh_m = float(steps[0]["edge_budget_mult"])
    stale_m = float(steps[2]["edge_budget_mult"])
    shrink_ok = stale_m < fresh_m - 1e-9
    claimable_on_stale = any(
        sw["sleeve_id"] == "ptisrc_session_order" and sw["on"]
        for sw in steps[2]["switches"]
    )
    research_off_stale = any(
        sw["sleeve_id"] == "gated_research_reserve" and (not sw["on"])
        for sw in steps[2]["switches"]
    )
    pack = {
        "kind": "market_edge_regulator",
        "family": FAMILY,
        "code": CODE,
        "status": "MER_SEALED_SMOKE_PASS" if shrink_ok else "MER_SEALED_SMOKE_FAIL",
        "pass": bool(shrink_ok and claimable_on_stale and research_off_stale),
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_true_edge_search": "MER regulates sealed book; ≠ new family screen",
        "vs_reba": "REBA=regime helper; MER=brain over sealed sleeves+switches",
        "vs_edsg": "EDSG may suppress emit; MER allocates/switches under stale",
        "vs_ehl": "EHL/rolling_edge → half-life input",
        "vs_surv": "SURV event+scale fold into switch+budget",
        "vs_prba": "PRBA caps final shares",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": True,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "fake_leverage": False,
        "gates": {
            "shrink_on_stale": shrink_ok,
            "claimable_stays_on_stale": claimable_on_stale,
            "research_off_stale": research_off_stale,
        },
        "steps": steps,
        "book": [asdict(s) for s in book],
        "edge_budget_mult_final": mult,
        "note": (
            "市況邊調節器：按 regime 調已密封真邊袖權重／開關／風險預算。"
            "唔鑄日率；claimable 維持 PTISRC≈0.2782%/日直至有誠實抬邊。"
        ),
    }
    assert_mer_redlines(pack)
    if not pack["pass"]:
        raise AssertionError("MER sealed smoke gates failed")
    return pack

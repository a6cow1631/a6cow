"""MarketEdgeRegulator (MER) v2 — accuracy-first 市況邊調節器.

Upgrade bar (user hard req):
  - Accurate: every weight / switch / budget decision is a replayable
    DecisionRecord (inputs → features → formula terms → outputs + content hash).
    No opaque ad-hoc rule piles.
  - Flexible: multi-sleeve book, multi risk_budget$, calibratable MerPolicy,
    session is a feature not a hard lock.
  - High-grade: sealed contrast measures preserve / optimize vs no-MER, plus
    false_shrink and false_widen rates.

Redlines: ENABLE=false; budget mult ≤1.0 (no fake leverage); never mint
day-rate as claimable lift.
"""
from __future__ import annotations

import hashlib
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

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "market-edge-regulator-htf"
CODE = "MER"
POLICY_SCHEMA = "mer_policy_v2"


@dataclass(frozen=True)
class SealedSleeve:
    sleeve_id: str
    kind: str  # claimable | product | research | gated
    sealed_day_rate: float
    gated: bool = True
    nominal_weight: float = 0.0
    source: str = ""
    sessions: Tuple[str, ...] = ("asia", "london", "ny")  # flexible; not locked


@dataclass(frozen=True)
class MerPolicy:
    """Calibratable continuous policy — all decisions derive from these knobs."""

    policy_id: str = "mer_policy_v2_default"
    # Half-life response (EHL / EDSG-aligned)
    hl_warn_days: float = 21.0
    hl_suppress_days: float = 42.0
    # When EDSG suppresses, hl_score becomes this floor (calibratable; 0=hard cut).
    hl_suppress_score_floor: float = 0.55
    # Budget response
    min_budget_mult: float = 0.35
    max_budget_mult: float = 1.0
    recover_step: float = 0.20
    # SURV blend
    surv_hard_floor: float = 0.0
    # Edge-proxy tilt on research ask
    edge_positive_research_tilt: float = 1.08
    edge_negative_research_tilt: float = 0.75
    claimable_stress_boost: float = 1.12
    claimable_min_ask: float = 0.30
    # Switches
    research_off_when_hl_suppress: bool = True
    research_off_when_surv_hard: bool = True
    research_off_when_no_sealed_rate: bool = True
    # PRBA
    max_sleeve_share: float = 0.50
    min_sleeve_share: float = 0.05  # flexible for multi-sleeve (n>2)
    # Redlines
    forbid_day_rate_mint: bool = True
    forbid_fake_leverage: bool = True
    forbid_claimable_upgrade_here: bool = True

    def __post_init__(self) -> None:
        if self.max_budget_mult > 1.0 + 1e-12:
            raise ValueError("MerPolicy.max_budget_mult must be ≤1.0")
        if self.min_budget_mult < 0.0 or self.min_budget_mult > self.max_budget_mult:
            raise ValueError("MerPolicy min/max budget mult invalid")


# Backward-compat alias used by older smoke/tests
MerProfile = MerPolicy


@dataclass(frozen=True)
class MerSignals:
    half_life_days: Optional[float] = None
    edsg_action: str = "PASS_THROUGH"
    surv_event: str = "SURV_NOMINAL"
    surv_scale: float = 1.0
    session: str = "london"
    edge_proxy_recent: float = 0.0
    rolling_edge: Tuple[float, ...] = field(default_factory=tuple)
    # Optional exogenous regime label for contrast / calibration (not required)
    regime_hint: Optional[str] = None


def default_sealed_book() -> List[SealedSleeve]:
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
                    sessions=s.sessions,
                )
            )
        else:
            out.append(s)
    return out


def resolve_signals(signals: MerSignals) -> MerSignals:
    hl = signals.half_life_days
    action = signals.edsg_action
    if signals.rolling_edge and hl is None:
        est = estimate_edge_half_life_days(signals.rolling_edge)
        if est.get("ok"):
            hl = est.get("half_life_days")
            gate = decide_staleness_gate(hl)
            action = str(gate.get("action") or action)
    elif signals.rolling_edge and action == "PASS_THROUGH" and hl is not None:
        gate = decide_staleness_gate(hl)
        # Prefer stricter of supplied vs computed
        order = {"PASS_THROUGH": 0, "WARN": 1, "SUPPRESS_EMIT": 2}
        computed = str(gate.get("action") or "PASS_THROUGH")
        if order.get(computed, 0) > order.get(action, 0):
            action = computed
    return MerSignals(
        half_life_days=hl,
        edsg_action=action,
        surv_event=signals.surv_event,
        surv_scale=float(signals.surv_scale),
        session=signals.session,
        edge_proxy_recent=float(signals.edge_proxy_recent),
        rolling_edge=signals.rolling_edge,
        regime_hint=signals.regime_hint,
    )


def _clip(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def compute_features(sig: MerSignals, policy: MerPolicy) -> Dict[str, Any]:
    """Deterministic feature map — evidence for every decision."""
    hl = sig.half_life_days
    # hl_score ∈ [0,1]: 1=fresh, 0=fully stale
    if hl is None:
        hl_score = 1.0
        hl_term = "hl_unavailable_fail_open_score_1"
    else:
        hl = float(hl)
        if hl <= policy.hl_warn_days:
            hl_score = 1.0
            hl_term = "hl_below_warn"
        elif hl >= policy.hl_suppress_days:
            hl_score = 0.0
            hl_term = "hl_at_or_above_suppress"
        else:
            span = max(policy.hl_suppress_days - policy.hl_warn_days, 1e-9)
            hl_score = 1.0 - (hl - policy.hl_warn_days) / span
            hl_term = "hl_linear_between_warn_suppress"
    # EDSG discrete override (stricter but calibratable — not a hard zero pile)
    edsg = sig.edsg_action
    if edsg == "SUPPRESS_EMIT":
        hl_score = float(policy.hl_suppress_score_floor)
        edsg_term = f"edsg_suppress_hl_score_floor_{policy.hl_suppress_score_floor}"
    elif edsg == "WARN":
        hl_score = min(hl_score, 0.70)
        edsg_term = "edsg_warn_caps_hl_score_0_70"
    else:
        edsg_term = "edsg_pass_through"

    surv = _clip(float(sig.surv_scale), 0.0, 1.0)
    if sig.surv_event == "SURV_HARD_STOP":
        surv = policy.surv_hard_floor
        surv_term = "surv_hard_floor"
    elif sig.surv_event == "SURV_SCALE_DOWN":
        surv_term = "surv_scale_down"
    elif sig.surv_event == "SURV_RECOVERY":
        surv_term = "surv_recovery"
    else:
        surv_term = "surv_nominal"

    edge = float(sig.edge_proxy_recent)
    if edge > 0:
        edge_score = 1.0
        edge_term = "edge_proxy_positive"
    elif edge < 0:
        edge_score = 0.0
        edge_term = "edge_proxy_negative"
    else:
        edge_score = 0.5
        edge_term = "edge_proxy_neutral"

    # Regime label for ledger (derived, not a secret rule pile)
    if edsg == "SUPPRESS_EMIT" or (
        hl is not None
        and float(hl) >= policy.hl_suppress_days
    ):
        regime = "STALE_SHRINK"
    elif sig.surv_event in ("SURV_HARD_STOP", "SURV_SCALE_DOWN") and surv < 0.85:
        regime = "UNDERWATER_SHRINK"
    elif hl_score < 0.75 or edsg == "WARN":
        regime = "AGING_CAUTION"
    elif edge_score >= 1.0 and hl_score >= 0.9:
        regime = "FRESH_ALLOW"
    else:
        regime = "NEUTRAL_HOLD"
    if sig.regime_hint:
        # Hint only recorded; features still drive math (accuracy: no silent override)
        pass

    return {
        "hl_score": round(hl_score, 6),
        "hl_term": hl_term,
        "edsg_term": edsg_term,
        "surv_score": round(surv, 6),
        "surv_term": surv_term,
        "edge_score": round(edge_score, 6),
        "edge_term": edge_term,
        "regime": regime,
        "regime_hint": sig.regime_hint,
        "session": sig.session,
        "half_life_days": hl,
        "edsg_action": edsg,
        "surv_event": sig.surv_event,
    }


def budget_mult_from_features(
    features: Dict[str, Any],
    prior_mult: float,
    policy: MerPolicy,
) -> Dict[str, Any]:
    """Explicit formula — replayable terms, no hidden branches beyond features."""
    prior = _clip(float(prior_mult), policy.min_budget_mult, policy.max_budget_mult)
    hl_s = float(features["hl_score"])
    surv_s = float(features["surv_score"])
    # Core: mult_raw = prior * hl_score * surv_score
    raw = prior * hl_s * surv_s
    regime = str(features["regime"])
    recover = 0.0
    if regime == "FRESH_ALLOW":
        recover = float(policy.recover_step)
    mult = _clip(raw + recover, policy.min_budget_mult, policy.max_budget_mult)
    return {
        "formula": "clip(prior_mult * hl_score * surv_score + recover_step_if_fresh, min, max)",
        "prior_mult": round(prior, 6),
        "hl_score": round(hl_s, 6),
        "surv_score": round(surv_s, 6),
        "recover_step_applied": round(recover, 6),
        "raw_before_clip": round(raw + recover, 6),
        "edge_budget_mult": round(mult, 6),
        "min_budget_mult": policy.min_budget_mult,
        "max_budget_mult": policy.max_budget_mult,
    }


def _sleeve_switch(
    sleeve: SealedSleeve,
    features: Dict[str, Any],
    policy: MerPolicy,
) -> Dict[str, Any]:
    on = True
    reasons: List[str] = ["default_on"]
    regime = str(features["regime"])
    if policy.research_off_when_surv_hard and features["surv_event"] == "SURV_HARD_STOP":
        if sleeve.kind != "claimable":
            on = False
            reasons = ["research_off_surv_hard"]
    if (
        on
        and policy.research_off_when_hl_suppress
        and regime in ("STALE_SHRINK", "UNDERWATER_SHRINK")
        and sleeve.kind == "research"
    ):
        on = False
        reasons = ["research_off_stale_or_underwater"]
    if (
        on
        and policy.research_off_when_no_sealed_rate
        and sleeve.kind == "research"
        and float(sleeve.sealed_day_rate) <= 0.0
        and regime != "FRESH_ALLOW"
    ):
        on = False
        reasons = ["research_off_no_sealed_rate"]
    # Session flexibility: sleeve.sessions filters; empty means all
    if on and sleeve.sessions and features.get("session") not in sleeve.sessions:
        # Soft: keep claimable; off research outside listed sessions
        if sleeve.kind == "research":
            on = False
            reasons = ["research_off_session_not_in_sleeve_sessions"]
    return {
        "sleeve_id": sleeve.sleeve_id,
        "on": on,
        "reasons": reasons,
        "kind": sleeve.kind,
    }


def _asks_from_book(
    book: Sequence[SealedSleeve],
    switches: Sequence[Dict[str, Any]],
    features: Dict[str, Any],
    policy: MerPolicy,
) -> List[SleeveBudgetAsk]:
    on_ids = {s["sleeve_id"] for s in switches if s.get("on")}
    regime = str(features["regime"])
    edge_score = float(features["edge_score"])
    asks: List[SleeveBudgetAsk] = []
    for s in book:
        if s.sleeve_id not in on_ids:
            continue
        w = float(s.nominal_weight)
        if s.kind == "claimable":
            if regime in ("STALE_SHRINK", "UNDERWATER_SHRINK", "AGING_CAUTION"):
                w = max(w * policy.claimable_stress_boost, policy.claimable_min_ask)
            else:
                w = max(w, policy.claimable_min_ask)
        elif s.kind in ("research", "gated"):
            if edge_score >= 1.0 and regime == "FRESH_ALLOW":
                w *= policy.edge_positive_research_tilt
            else:
                w *= policy.edge_negative_research_tilt
        kind = "research" if s.kind == "gated" else s.kind
        asks.append(SleeveBudgetAsk(s.sleeve_id, kind, max(0.0, w)))
    if not asks:
        for s in book:
            if s.kind == "claimable":
                asks.append(
                    SleeveBudgetAsk(s.sleeve_id, "claimable", policy.claimable_min_ask)
                )
                break
    return asks


def _decision_hash(payload: Dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def decision_evidence_core(decision: Dict[str, Any]) -> Dict[str, Any]:
    """Canonical DecisionRecord core used for decision_id (replay-stable)."""
    outputs = decision.get("outputs") or {}
    return {
        "inputs": decision["inputs"],
        "features": decision["features"],
        "formula_terms": decision["formula_terms"],
        "outputs": {
            "edge_budget_mult": outputs["edge_budget_mult"],
            "risk_budget_money_adapted": outputs["risk_budget_money_adapted"],
            "switches": outputs["switches"],
            "asks": outputs["asks"],
            "weights": outputs["weights"],
        },
    }


def recompute_decision_id(decision: Dict[str, Any]) -> str:
    """Independent hash of a stored DecisionRecord. Tamper → mismatch."""
    return _decision_hash(decision_evidence_core(decision))


def book_from_decision_inputs(decision: Dict[str, Any]) -> List[SealedSleeve]:
    """Rebuild sealed book from a DecisionRecord (JSON lists → tuples)."""
    rows = (decision.get("inputs") or {}).get("book") or []
    out: List[SealedSleeve] = []
    for row in rows:
        sessions = row.get("sessions") or ("asia", "london", "ny")
        out.append(
            SealedSleeve(
                sleeve_id=str(row["sleeve_id"]),
                kind=str(row["kind"]),
                sealed_day_rate=float(row["sealed_day_rate"]),
                gated=bool(row.get("gated", True)),
                nominal_weight=float(row.get("nominal_weight") or 0.0),
                source=str(row.get("source") or ""),
                sessions=tuple(sessions),
            )
        )
    return out


def signals_from_decision_inputs(decision: Dict[str, Any]) -> MerSignals:
    """Rebuild MerSignals from a DecisionRecord.

    Contrast / trades-replay paths stamp half_life_days explicitly, so
    rolling_edge need not be rehydrated for those records.
    """
    sig = (decision.get("inputs") or {}).get("signals") or {}
    n_roll = int(sig.get("n_rolling_edge") or 0)
    if n_roll and sig.get("half_life_days") is None:
        raise ValueError(
            "DecisionRecord omitted rolling_edge values; cannot replay hl estimate"
        )
    return MerSignals(
        half_life_days=sig.get("half_life_days"),
        edsg_action=str(sig.get("edsg_action") or "PASS_THROUGH"),
        surv_event=str(sig.get("surv_event") or "SURV_NOMINAL"),
        surv_scale=float(sig.get("surv_scale") if sig.get("surv_scale") is not None else 1.0),
        session=str(sig.get("session") or "london"),
        edge_proxy_recent=float(sig.get("edge_proxy_recent") or 0.0),
        rolling_edge=tuple(),
        regime_hint=sig.get("regime_hint"),
    )


def replay_decision_record(
    decision: Dict[str, Any],
    *,
    policy: Optional[MerPolicy] = None,
) -> Dict[str, Any]:
    """Re-run regulate() from a stored DecisionRecord and require the same id."""
    stored_id = str(decision.get("decision_id") or "")
    recomputed = recompute_decision_id(decision)
    if stored_id and recomputed != stored_id:
        raise AssertionError("stored decision_id does not match DecisionRecord hash")
    pol = policy
    if pol is None and isinstance(decision.get("policy"), dict):
        raw = dict(decision["policy"])
        allowed = {k: raw[k] for k in MerPolicy.__dataclass_fields__ if k in raw}
        pol = MerPolicy(**allowed)
    inputs = decision.get("inputs") or {}
    step = regulate(
        book_from_decision_inputs(decision),
        signals_from_decision_inputs(decision),
        risk_budget_money=float(inputs.get("risk_budget_money") or 300.0),
        prior_mult=float(inputs.get("prior_mult") or 1.0),
        policy=pol,
        step_index=int(inputs.get("step_index") or 0),
    )
    if step["decision_id"] != recomputed:
        raise AssertionError("replayed regulate() decision_id drifted")
    return step


def regulate(
    book: Sequence[SealedSleeve],
    signals: MerSignals,
    *,
    risk_budget_money: float = 300.0,
    prior_mult: float = 1.0,
    profile: Optional[MerPolicy] = None,
    policy: Optional[MerPolicy] = None,
    step_index: int = 0,
) -> Dict[str, Any]:
    """Core step with full DecisionRecord evidence."""
    pol = policy or profile or MerPolicy()
    sig = resolve_signals(signals)
    features = compute_features(sig, pol)
    terms = budget_mult_from_features(features, prior_mult, pol)
    mult = float(terms["edge_budget_mult"])
    switches = [_sleeve_switch(s, features, pol) for s in book]
    asks = _asks_from_book(book, switches, features, pol)
    prba = PrbaProfile(
        max_sleeve_share=pol.max_sleeve_share,
        min_sleeve_share=min(pol.min_sleeve_share, 1.0 / max(len(asks), 1)),
        forbid_day_rate_sum=True,
        forbid_scale_as_day_rate=True,
    )
    adapted_budget = float(risk_budget_money) * mult
    alloc = allocate_portfolio_risk_budget(adapted_budget, asks, prba)
    weights = dict(alloc.get("shares") or {})
    capture = 0.0
    for s in book:
        if not any(sw["sleeve_id"] == s.sleeve_id and sw["on"] for sw in switches):
            continue
        w = float(weights.get(s.sleeve_id, 0.0))
        capture += float(s.sealed_day_rate) * w * mult

    inputs = {
        "step_index": step_index,
        "signals": {
            "half_life_days": sig.half_life_days,
            "edsg_action": sig.edsg_action,
            "surv_event": sig.surv_event,
            "surv_scale": sig.surv_scale,
            "session": sig.session,
            "edge_proxy_recent": sig.edge_proxy_recent,
            "regime_hint": sig.regime_hint,
            "n_rolling_edge": len(sig.rolling_edge),
        },
        "prior_mult": round(float(prior_mult), 6),
        "risk_budget_money": round(float(risk_budget_money), 4),
        "book": [asdict(s) for s in book],
        "policy_id": pol.policy_id,
        "policy_schema": POLICY_SCHEMA,
    }
    outputs = {
        "edge_budget_mult": mult,
        "risk_budget_money_adapted": round(adapted_budget, 4),
        "switches": switches,
        "asks": [asdict(a) for a in asks],
        "weights": weights,
        "alloc": alloc,
        "effective_capture_proxy": round(capture, 10),
    }
    evidence_core = {
        "inputs": inputs,
        "features": features,
        "formula_terms": terms,
        "outputs": {
            "edge_budget_mult": outputs["edge_budget_mult"],
            "risk_budget_money_adapted": outputs["risk_budget_money_adapted"],
            "switches": outputs["switches"],
            "asks": outputs["asks"],
            "weights": outputs["weights"],
        },
    }
    decision_id = _decision_hash(evidence_core)
    decision = {
        **evidence_core,
        "decision_id": decision_id,
        "policy": asdict(pol),
    }
    return {
        "ok": True,
        "family": FAMILY,
        "code": CODE,
        "classified": {"regime": features["regime"], "tags": [features["hl_term"], features["surv_term"]]},
        "signals": inputs["signals"],
        "features": features,
        "formula_terms": terms,
        "decision": decision,
        "decision_id": decision_id,
        "switches": switches,
        "asks": outputs["asks"],
        "weights": weights,
        "edge_budget_mult": mult,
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
        "book": inputs["book"],
        "hooks": {
            "ehl": "half_life_days / rolling_edge → hl_score",
            "edsg": "edsg_action caps hl_score",
            "surv": "surv_scale / event → surv_score",
            "prba": "alloc shares/caps",
            "policy": pol.policy_id,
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
    policy: Optional[MerPolicy] = None,
) -> Dict[str, Any]:
    book = load_sealed_book_from_ptisrc_summary(summary_path)
    pol = policy or MerPolicy()
    path = (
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
            surv_scale=0.90,
            edge_proxy_recent=0.02,
            session="london",
        ),
    )
    steps = []
    decision_ids = []
    mult = 1.0
    for i, sig in enumerate(path):
        step = regulate(book, sig, prior_mult=mult, policy=pol, step_index=i)
        assert_mer_redlines(step)
        if not step.get("decision_id"):
            raise AssertionError("missing decision_id")
        # Replay check: same inputs → same decision_id
        step2 = regulate(book, sig, prior_mult=mult, policy=pol, step_index=i)
        if step2["decision_id"] != step["decision_id"]:
            raise AssertionError("decision_id not deterministic")
        mult = float(step["edge_budget_mult"])
        decision_ids.append(step["decision_id"])
        steps.append(
            {
                "regime": step["features"]["regime"],
                "features": step["features"],
                "formula_terms": step["formula_terms"],
                "edge_budget_mult": step["edge_budget_mult"],
                "risk_budget_money_adapted": step["risk_budget_money_adapted"],
                "weights": step["weights"],
                "switches": step["switches"],
                "decision_id": step["decision_id"],
                "effective_capture_proxy": step["effective_capture_proxy"],
            }
        )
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
        "policy_schema": POLICY_SCHEMA,
        "policy_id": pol.policy_id,
        "status": "MER_SEALED_SMOKE_PASS" if shrink_ok else "MER_SEALED_SMOKE_FAIL",
        "pass": bool(shrink_ok and claimable_on_stale and research_off_stale),
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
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
            "decision_ids_deterministic": True,
        },
        "steps": steps,
        "decision_ids": decision_ids,
        "book": [asdict(s) for s in book],
        "edge_budget_mult_final": mult,
        "note": (
            "MER v2 accuracy-first: DecisionRecord per step; calibratable MerPolicy; "
            "claimable holds PTISRC≈0.2782%/day."
        ),
    }
    assert_mer_redlines(pack)
    if not pack["pass"]:
        raise AssertionError("MER sealed smoke gates failed")
    return pack

"""TradingBrain — minimal hub for unique success: small→large + large stable output.

North star (only success criteria; expectation ≠ guarantee):
  1) small capital can become large capital
  2) large capital stably outputs cash (S4≈$500/day, S5≈$1000/day needles)

Wires: product-core freeze + equal-weight alloc + EquityRiskScale + gap KPI.
Under EDGE_LIFT_PAUSE: regime=CORE_ONLY, session=SESSION_PAUSED (shell only).
Does NOT invent sleeves, inflate day-rate, or ENABLE live send.

ENABLE=false. success_claim_capital_scale=false until both sentences measured true.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
)
from a6port.equity_risk_scale import (
    PROD_PROFILE,
    EquityRiskScale,
    RiskScaleProfile,
    RiskScaleSnapshot,
)
from a6port.product_core_freeze import (
    REQUIRED_SYMBOLS,
    freeze_summary,
    load_freeze,
    validate_freeze,
)
from a6port.three_year_capability import (
    HORIZON_TRADING_DAYS,
    compound_multiple,
    daily_rate_for_multiple,
)

EDGE_LIFT_PAUSE = True
BRAIN_VERSION = "v1.3_upgrade_headroom_2026_12_11"

SUCCESS_NORTH_STAR = (
    "small_to_large",  # 細本→大本
    "large_stable_output",  # 大本穩出金
)

# Sentence-1 complete band floor / sentence-2 cash needles (W33 sealed rate).
S3_LARGE_BAND_FLOOR = 350_000.0
S4_STABLE_500_EQUITY = 591_017.0
S5_STABLE_1000_EQUITY = 1_182_033.0

# Capability needles — single source: three_year_capability (expectation ≠ guarantee).
TRADING_DAYS_3Y = HORIZON_TRADING_DAYS
DAILY_RATE_FOR_100X_3Y = daily_rate_for_multiple(100.0)
DAILY_RATE_FOR_200X_3Y = daily_rate_for_multiple(200.0)


@dataclass(frozen=True)
class CapitalStage:
    stage_id: str
    name: str
    target_equity: float
    serves: str  # compounding | stable_output
    note: str


CAPITAL_STAGES: Sequence[CapitalStage] = (
    CapitalStage("S0", "seed_paper", 10_000.0, "compounding", "sentence1 start; ~$8.46/day"),
    CapitalStage("S1", "small_compound", 50_000.0, "compounding", "sentence1 climb; ~$42/day"),
    CapitalStage("S2", "hundred_k", 100_000.0, "compounding", "sentence1 mid; ~$85/day"),
    CapitalStage(
        "S3",
        "feasible_band_floor",
        S3_LARGE_BAND_FLOOR,
        "compounding",
        "sentence1 enters large-band floor",
    ),
    CapitalStage(
        "S4",
        "daily_500_boundary",
        S4_STABLE_500_EQUITY,
        "stable_output",
        "sentence2 needle ~$500/day",
    ),
    CapitalStage(
        "S5",
        "daily_1000_boundary",
        S5_STABLE_1000_EQUITY,
        "stable_output",
        "sentence2 needle ~$1000/day",
    ),
)


def classify_stage(equity: float, stages: Sequence[CapitalStage] = CAPITAL_STAGES) -> CapitalStage:
    """Locked CAPITAL_STAGES classifier. Equity below S0 still maps to S0 row
    for table continuity; use stage_band_label() for pre-S0 paper band.
    """
    if equity <= 0:
        return stages[0]
    current = stages[0]
    for st in stages:
        if equity + 1e-9 >= st.target_equity:
            current = st
        else:
            break
    return current


def stage_band_label(
    equity: float, stages: Sequence[CapitalStage] = CAPITAL_STAGES
) -> str:
    """Paper band label. Below locked S0=$10k → pre_S0_seed (table unchanged)."""
    s0 = stages[0].target_equity
    if float(equity) + 1e-9 < float(s0):
        return "pre_S0_seed"
    return classify_stage(equity, stages).stage_id


def serving_mode(stage: CapitalStage, hard_stop: bool, *, sync_ok: bool = True) -> str:
    if hard_stop or not sync_ok:
        return "neither"
    if stage.serves == "stable_output":
        return "stable_output"
    return "compounding"


def sentence1_progress(equity: float) -> float:
    """0..1 progress from seed to S3 large-band floor (sentence 1)."""
    span = S3_LARGE_BAND_FLOOR - W33_SEED
    if span <= 0:
        return 0.0
    return round(max(0.0, min(1.0, (float(equity) - W33_SEED) / span)), 6)


def sentence2_ready(equity: float, expected_daily: float, core_ok: bool, hard_stop: bool) -> bool:
    """Design flag only — not a success claim."""
    return (
        core_ok
        and not hard_stop
        and float(equity) + 1e-9 >= S4_STABLE_500_EQUITY
        and float(expected_daily) + 1e-9 >= 500.0
    )


def implied_3y_multiple(daily_rate: float = W33_SEALED_DAILY_RATE) -> float:
    """Compound multiple over ≈756 trading days at sealed (or given) day-rate."""
    return round(compound_multiple(float(daily_rate), TRADING_DAYS_3Y), 6)


def gap_daily_rate_to_target(target_rate: float, daily_rate: float = W33_SEALED_DAILY_RATE) -> float:
    return round(float(target_rate) - float(daily_rate), 8)


def equal_weight_alloc(
    risk_budget_money: float,
    symbols: Sequence[str] = REQUIRED_SYMBOLS,
) -> List[Dict[str, Any]]:
    n = max(len(symbols), 1)
    w = 1.0 / n
    line = float(risk_budget_money) / n
    return [
        {
            "symbol": sym,
            "weight": round(w, 6),
            "line_risk_money": round(line, 4),
        }
        for sym in symbols
    ]


@dataclass
class BrainTick:
    success_north_star: List[str]
    stage_id: str
    stage_name: str
    serving: str
    equity: float
    peak_equity: float
    mdd_pct: float
    core_ok: bool
    core_symbols: List[str]
    regime_mode: str
    session_mode: str
    edge_lift_pause: bool
    alloc: List[Dict[str, Any]]
    risk: Dict[str, Any]
    exec: Dict[str, Any]
    kpi: Dict[str, Any]
    ENABLE: bool = False
    AllowSend: bool = False
    success_claim: bool = False
    success_claim_capital_scale: bool = False
    brain_version: str = BRAIN_VERSION
    detail: str = ""
    core_errors: List[str] = field(default_factory=list)
    hub_ops: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def build_brain_tick(
    equity: float,
    peak_equity: Optional[float] = None,
    *,
    profile: RiskScaleProfile = PROD_PROFILE,
    drift_alert: bool = False,
    freeze_doc: Optional[Dict[str, Any]] = None,
    seed_path: Optional[str] = None,
    annotate_hub: bool = True,
) -> BrainTick:
    """One orchestration tick. Always DryRun; ENABLE forced false."""
    peak = float(peak_equity if peak_equity is not None else max(equity, W33_SEED))
    peak = max(peak, float(equity), 1e-9)

    doc = freeze_doc if freeze_doc is not None else load_freeze()
    core_ok, core_errors = validate_freeze(doc)
    summary = freeze_summary(doc)
    symbols = list(summary.get("symbols") or list(REQUIRED_SYMBOLS))

    engine = EquityRiskScale(profile)
    snap: RiskScaleSnapshot = engine.evaluate(
        equity=float(equity),
        peak_equity=peak,
        drift_alert=drift_alert,
    )

    stage = classify_stage(float(equity))
    band = stage_band_label(float(equity))
    expected = absolute_daily_profit(float(equity), W33_SEALED_DAILY_RATE)
    gap_500 = round(500.0 - expected, 4)
    gap_1000 = round(1000.0 - expected, 4)
    serving = serving_mode(stage, snap.hard_stop)
    s1 = sentence1_progress(float(equity))
    s2 = sentence2_ready(float(equity), expected, core_ok, snap.hard_stop)

    # Infer seed_path when omitted
    if seed_path is None:
        if abs(float(profile.seed_equity) - 1000.0) < 1e-6:
            seed_path = "cockroach_1k"
        else:
            seed_path = "w33_10k"

    regime_mode = "CORE_ONLY"
    session_mode = "SESSION_PAUSED"
    alloc = equal_weight_alloc(snap.risk_budget_money, symbols)

    tick = BrainTick(
        success_north_star=list(SUCCESS_NORTH_STAR),
        stage_id=stage.stage_id,
        stage_name=stage.name,
        serving=serving,
        equity=round(float(equity), 4),
        peak_equity=round(peak, 4),
        mdd_pct=round(snap.mdd_pct, 6),
        core_ok=core_ok,
        core_symbols=symbols,
        regime_mode=regime_mode,
        session_mode=session_mode,
        edge_lift_pause=EDGE_LIFT_PAUSE,
        alloc=alloc,
        risk=snap.to_dict(),
        exec={
            "dry_run": True,
            "allow_send": False,
            "order_send": False,
            "last_reconcile": "paper_intent_only",
            "block_new_entries": snap.block_new_entries,
        },
        kpi={
            "sealed_daily_rate": W33_SEALED_DAILY_RATE,
            "expected_daily_pnl": round(expected, 4),
            "gap_to_500": gap_500,
            "gap_to_1000": gap_1000,
            "hits_500": expected >= 500.0 - 1e-9,
            "hits_1000": expected >= 1000.0 - 1e-9,
            "sentence1_progress": s1,
            "sentence1_large_band": float(equity) + 1e-9 >= S3_LARGE_BAND_FLOOR,
            "sentence2_ready": s2,
            "implied_3y_multiple": implied_3y_multiple(),
            "gap_daily_rate_to_100x": gap_daily_rate_to_target(DAILY_RATE_FOR_100X_3Y),
            "gap_daily_rate_to_200x": gap_daily_rate_to_target(DAILY_RATE_FOR_200X_3Y),
            "capability_claim_100x_3y": False,
            "fake_leverage_used": False,
            "stage_band": band,
            "seed_band_pre_s0": band == "pre_S0_seed",
            "seed_path": seed_path,
            "product_sealed_daily_rate": W33_SEALED_DAILY_RATE,
        },
        ENABLE=False,
        AllowSend=False,
        success_claim=False,
        success_claim_capital_scale=False,
        detail=(
            f"{band}/{stage.stage_id}/{serving}; s1={s1:.3f}; s2_ready={s2}; "
            f"core_ok={core_ok}; seed_path={seed_path}"
        ),
        core_errors=list(core_errors),
    )

    if annotate_hub:
        from a6port.brain_hub_ops import annotate_hub_ops

        annotated = annotate_hub_ops(tick.to_dict(), profile=profile)
        sync_ok = bool(
            (annotated.get("hub_ops") or {})
            .get("multi_source_sync", {})
            .get("synced", True)
        )
        if not sync_ok:
            annotated["serving"] = "neither"
        tick.serving = annotated["serving"]
        tick.kpi = annotated["kpi"]
        tick.hub_ops = annotated.get("hub_ops")
        tick.exec = {
            **dict(tick.exec),
            "hub_dd_rung": annotated["kpi"].get("hub_dd_rung"),
            "hub_sync_ok": annotated["kpi"].get("hub_sync_ok"),
        }

    return tick


def stage_ladder_ticks(
    equities: Optional[Sequence[float]] = None,
    *,
    profile: RiskScaleProfile = PROD_PROFILE,
) -> List[Dict[str, Any]]:
    if equities is None:
        equities = [st.target_equity for st in CAPITAL_STAGES]
    return [
        build_brain_tick(float(eq), peak_equity=float(eq), profile=profile).to_dict()
        for eq in equities
    ]


def brain_design_pack(profile: RiskScaleProfile = PROD_PROFILE) -> Dict[str, Any]:
    ladder = stage_ladder_ticks(profile=profile)
    seed = build_brain_tick(W33_SEED, profile=profile)
    return {
        "brain_version": BRAIN_VERSION,
        "status": "CAPITAL_SCALE_DESIGN_COMPLETE",
        "success_north_star": list(SUCCESS_NORTH_STAR),
        "success_north_star_zh": [
            "細本可變成大本",
            "大本要穩定輸出資金",
        ],
        "recommendation": "YES_MINIMAL_ORCHESTRATOR",
        "recommendation_reason": (
            "Sentences 1+2 need one control plane for stage, risk budget, "
            "frozen core, and dry-run reconcile; not a strategy marketplace."
        ),
        "EDGE_LIFT_PAUSE": EDGE_LIFT_PAUSE,
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "success_claim_daily_profit": False,
        "capability_claim_100x_3y": False,
        "fake_leverage_used": False,
        "sealed_daily_rate": W33_SEALED_DAILY_RATE,
        "stages": [asdict(s) for s in CAPITAL_STAGES],
        "seed_tick": seed.to_dict(),
        "stage_ladder": ladder,
        "service_map": {
            "product_core_freeze": "compound engine for sentence1; edge source for sentence2",
            "equity_risk_scale": "risk_budget follows equity (s1); MDD brake (s2)",
            "stage_table": "measure s1 climb / s2 needles",
            "trading_brain": "single truth source for both sentences",
        },
        "red_lines": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard_sim_only": 0.40,
            "oil_mass": 0,
            "no_new_edge_families": True,
            "regime_shell_only": True,
            "session_shell_paused": True,
        },
        "aligned_layers": {
            "research": "consume frozen core only; reject new-sleeve proposals while paused",
            "portfolio": "equal-weight 3 symbols; session token reserved/paused",
            "risk": "EquityRiskScale prod 8% / research 40% sim",
            "execution": "DryRun only; AllowSend=false",
        },
        "expectation_not_guarantee": True,
    }

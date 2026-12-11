"""Equity curve → daily-$ gap accounting (seal A geometry; no fake leverage).

Primary numbers use the W33 sealed smooth daily equity rate (cost×1.5, oil_mass=0).
EquityRiskScale is reported as risk-budget path only — it does NOT inflate the
sealed day-rate to cook capital requirements.

Expectation ≠ guarantee. ENABLE=false.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_risk_scale import (
    PROD_PROFILE,
    RESEARCH_40_PROFILE,
    EquityRiskScale,
    RiskScaleProfile,
)

# Locked W33 product-core sealed smooth day rate (final-form lock §0.1).
# Source narrative: best_c15_p50≈18946 over ~756 trading days from $10k
# → (18946/10000)^(1/756) - 1 ≈ 0.000846.
W33_SEALED_DAILY_RATE = 0.000846  # 0.0846%/day ≈ 1.78%/month
W33_SEED = 10_000.0
W33_P50_3Y = 18_946.0
TRADING_DAYS_PER_YEAR = 252
TRADING_DAYS_3Y = 756

# Claimable thick-edge sleeve stack (PTISRC PASS_BELOW; session_order OOS).
# Source: thick_edge_perm_temp_impact_share_return_crosscorr_htf summary
# primary_oos_day_rate ≈ 0.0027822595329573497. ≠ W33 product ENABLE.
PTISRC_CLAIMABLE_DAILY_RATE = 0.0027822595329573497  # ≈0.2782%/day
PTISRC_SOURCE = (
    "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10 "
    "primary_oos_day_rate; PASS_BELOW_0P61; ENABLE=false"
)

# 3y multiple targets (capability map; expectation≠guarantee).
TARGET_DAILY_100X = 100.0 ** (1.0 / TRADING_DAYS_3Y) - 1.0  # ≈0.611%/day
TARGET_DAILY_200X = 200.0 ** (1.0 / TRADING_DAYS_3Y) - 1.0  # ≈0.703%/day
# Published lock table uses rounded 0.61%/0.70%.
TARGET_DAILY_100X_PUBLISHED = 0.006110
TARGET_DAILY_200X_PUBLISHED = 0.007033

DAILY_PROFIT_TARGETS = (500.0, 1000.0)
EQUITY_CHECKPOINTS = (
    10_000.0,
    50_000.0,
    100_000.0,
    180_000.0,
    350_000.0,
    360_000.0,
    525_000.0,
    591_000.0,
    700_000.0,
    1_000_000.0,
    1_182_000.0,
)


@dataclass(frozen=True)
class RateBand:
    name: str
    monthly_pct: Optional[float]
    daily_rate: float
    source: str


RATE_BANDS: Sequence[RateBand] = (
    # Lock-table day rates (final-evolution-form-lock §0.1); not broker leverage.
    RateBand("1pct_per_month_lock", 0.01, 0.000476, "final_form_lock_table"),
    RateBand("2pct_per_month_lock", 0.02, 0.000952, "final_form_lock_table"),
    RateBand("3pct_per_month_lock", 0.03, 0.001429, "final_form_lock_table"),
    RateBand(
        "w33_sealed_smooth",
        None,
        W33_SEALED_DAILY_RATE,
        "wave33_is_stable / product lock; cost×1.5 oil_mass=0",
    ),
    RateBand(
        "ptisrc_claimable_sleeve_stack",
        None,
        PTISRC_CLAIMABLE_DAILY_RATE,
        PTISRC_SOURCE,
    ),
)


def compound_multiple(daily_rate: float, days: int = TRADING_DAYS_3Y) -> float:
    if daily_rate <= -1.0:
        return 0.0
    return float((1.0 + daily_rate) ** days)


def gap_vs_target(daily_rate: float, target: float) -> Dict[str, Any]:
    return {
        "daily_rate": daily_rate,
        "daily_rate_pct": daily_rate * 100.0,
        "target_daily_rate": target,
        "target_daily_rate_pct": target * 100.0,
        "gap_x": None if daily_rate <= 0 else target / daily_rate,
        "edge_lift_pp": (target - daily_rate) * 100.0,
        "fake_leverage_used": False,
    }


def days_to_equity(start: float, target: float, daily_rate: float) -> Optional[float]:
    if start <= 0 or target <= 0 or daily_rate <= 0:
        return None
    if target <= start:
        return 0.0
    return math.log(target / start) / math.log(1.0 + daily_rate)


def equity_for_daily_profit(daily_profit: float, daily_rate: float) -> Optional[float]:
    if daily_rate <= 0:
        return None
    return daily_profit / daily_rate


def years_from_trading_days(days: Optional[float]) -> Optional[float]:
    if days is None:
        return None
    return days / TRADING_DAYS_PER_YEAR


def absolute_daily_profit(equity: float, daily_rate: float) -> float:
    return equity * daily_rate


def capital_requirement_table(
    daily_rate: float = W33_SEALED_DAILY_RATE,
    targets: Sequence[float] = DAILY_PROFIT_TARGETS,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for t in targets:
        eq = equity_for_daily_profit(t, daily_rate)
        rows.append(
            {
                "daily_profit_usd": t,
                "required_equity_usd": None if eq is None else round(eq, 2),
                "daily_rate": daily_rate,
                "daily_rate_pct": daily_rate * 100.0,
                "fake_leverage_used": False,
            }
        )
    return rows


def compound_path_table(
    start: float = W33_SEED,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    targets: Sequence[float] = DAILY_PROFIT_TARGETS,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for t in targets:
        need_eq = equity_for_daily_profit(t, daily_rate)
        days = days_to_equity(start, need_eq, daily_rate) if need_eq else None
        rows.append(
            {
                "daily_profit_usd": t,
                "start_equity_usd": start,
                "required_equity_usd": None if need_eq is None else round(need_eq, 2),
                "trading_days": None if days is None else round(days, 1),
                "calendar_years_approx_252td": years_from_trading_days(days),
                "assumes_constant_sealed_rate": True,
                "fake_leverage_used": False,
                "note": "Constant W33 sealed equity day-rate; scale does not inflate rate here.",
            }
        )
    return rows


def equity_checkpoint_daily_pnl(
    daily_rate: float = W33_SEALED_DAILY_RATE,
    checkpoints: Sequence[float] = EQUITY_CHECKPOINTS,
) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for eq in checkpoints:
        pnl = absolute_daily_profit(eq, daily_rate)
        out.append(
            {
                "equity_usd": eq,
                "expected_daily_pnl_usd": round(pnl, 2),
                "hits_daily_500": pnl >= 500.0 - 1e-9,
                "hits_daily_1000": pnl >= 1000.0 - 1e-9,
                "daily_rate": daily_rate,
            }
        )
    return out


def rate_band_capital_table(
    targets: Sequence[float] = DAILY_PROFIT_TARGETS,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for band in RATE_BANDS:
        for t in targets:
            eq = equity_for_daily_profit(t, band.daily_rate)
            rows.append(
                {
                    "band": band.name,
                    "monthly_pct": band.monthly_pct,
                    "daily_rate": band.daily_rate,
                    "daily_profit_usd": t,
                    "required_equity_usd": None if eq is None else round(eq, 2),
                    "source": band.source,
                    "fake_leverage_used": False,
                }
            )
    return rows


def risk_budget_ladder(
    equities: Sequence[float] = EQUITY_CHECKPOINTS,
    profile: RiskScaleProfile = PROD_PROFILE,
) -> List[Dict[str, Any]]:
    """Show absolute risk budget $ as equity grows (scale steps). Not a day-rate claim."""
    engine = EquityRiskScale(profile)
    rows: List[Dict[str, Any]] = []
    for eq in equities:
        snap = engine.evaluate(equity=eq, peak_equity=eq, mdd_pct=0.0, drift_alert=False)
        rows.append(
            {
                "equity_usd": eq,
                "profile": profile.name,
                "target_scale": round(snap.target_scale, 4),
                "scale_factor": round(snap.scale_factor, 4),
                "effective_risk": round(snap.effective_risk, 6),
                "risk_budget_money": round(snap.risk_budget_money, 2),
                "mdd_pct": 0.0,
                "note": "risk_budget = base_risk × scale × equity; NOT broker leverage",
            }
        )
    return rows


def mdd_degrade_demo(profile: RiskScaleProfile, equity: float = 20_000.0) -> List[Dict[str, Any]]:
    """Unit-demo: scale shrinks linearly in degrade band; floors at hard."""
    engine = EquityRiskScale(profile)
    engine.reset(profile.seed_equity)
    # Warm to equity growth target at zero MDD.
    base = engine.evaluate(equity=equity, peak_equity=equity, mdd_pct=0.0)
    rows = [
        {
            "phase": "flat_mdd0",
            "mdd_pct": 0.0,
            "scale": round(base.scale_factor, 6),
            "event": base.event.value,
            "detail": base.detail,
        }
    ]
    samples = [
        profile.mdd_degrade_start - 0.001,
        profile.mdd_degrade_start,
        (profile.mdd_degrade_start + profile.mdd_hard) / 2.0,
        profile.mdd_hard - 1e-6,
        profile.mdd_hard,
        profile.mdd_hard + 0.01,
    ]
    for mdd in samples:
        engine.reset(profile.seed_equity)
        engine.evaluate(equity=equity, peak_equity=equity, mdd_pct=0.0)
        snap = engine.evaluate(
            equity=equity * (1.0 - mdd),
            peak_equity=equity,
            mdd_pct=mdd,
        )
        rows.append(
            {
                "phase": "mdd_path",
                "mdd_pct": round(mdd, 6),
                "scale": round(snap.scale_factor, 6),
                "event": snap.event.value,
                "detail": snap.detail,
                "hard_stop": snap.hard_stop,
                "block_new_entries": snap.block_new_entries,
            }
        )
    return rows


def build_accounting_pack() -> Dict[str, Any]:
    """Full seal-A style pack for evidence JSON + doc tables."""
    w33 = W33_SEALED_DAILY_RATE
    return {
        "claim_id": "EQUITY_RISK_SCALE_PATH_2026_12_10",
        "ENABLE": False,
        "AllowSend": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
        "success_claim": False,
        "w33_sealed": {
            "daily_rate": w33,
            "daily_rate_pct": w33 * 100.0,
            "approx_monthly_pct": ((1.0 + w33) ** 21 - 1.0) * 100.0,
            "seed_usd": W33_SEED,
            "p50_3y_usd": W33_P50_3Y,
            "source": "final-evolution-form-lock / product lock; wave33 best_c15_p50≈18946",
        },
        "now_at_10k": {
            "equity_usd": W33_SEED,
            "expected_daily_pnl_usd": round(absolute_daily_profit(W33_SEED, w33), 2),
            "gap_to_daily_500_usd": round(500.0 - absolute_daily_profit(W33_SEED, w33), 2),
            "gap_to_daily_1000_usd": round(1000.0 - absolute_daily_profit(W33_SEED, w33), 2),
            "capital_multiple_to_daily_500": round(
                (equity_for_daily_profit(500.0, w33) or 0.0) / W33_SEED, 2
            ),
        },
        "capital_requirements_w33": capital_requirement_table(w33),
        "compound_path_from_10k_w33": compound_path_table(W33_SEED, w33),
        "equity_checkpoint_daily_pnl_w33": equity_checkpoint_daily_pnl(w33),
        "rate_band_capital_table": rate_band_capital_table(),
        "risk_budget_ladder_prod8": risk_budget_ladder(profile=PROD_PROFILE),
        "risk_budget_ladder_research40": risk_budget_ladder(profile=RESEARCH_40_PROFILE),
        "mdd_degrade_demo_prod8": mdd_degrade_demo(PROD_PROFILE),
        "mdd_degrade_demo_research40": mdd_degrade_demo(RESEARCH_40_PROFILE),
        "red_lines": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "research_does_not_rewrite_prod_events": True,
            "ultrashort_paused": True,
            "is_gates_unchanged": True,
        },
        "expectation_not_guarantee": True,
    }


def build_ptisrc_recalib_pack() -> Dict[str, Any]:
    """Recalibrate paper-equity path with claimable PTISRC vs frozen W33 core.

    W33 remains the only deliverable product core. PTISRC is research claimable
    sleeve-stack day-rate (PASS_BELOW 0.61%). Scale ≠ broker leverage; ENABLE=false.
    """
    w33 = W33_SEALED_DAILY_RATE
    pt = PTISRC_CLAIMABLE_DAILY_RATE
    t100 = TARGET_DAILY_100X_PUBLISHED
    t200 = TARGET_DAILY_200X_PUBLISHED
    pt_eq_500 = equity_for_daily_profit(500.0, pt) or 0.0
    pt_eq_1000 = equity_for_daily_profit(1000.0, pt) or 0.0
    w33_eq_500 = equity_for_daily_profit(500.0, w33) or 0.0
    w33_eq_1000 = equity_for_daily_profit(1000.0, w33) or 0.0
    pt_checkpoints = tuple(
        sorted(
            set(EQUITY_CHECKPOINTS)
            | {
                round(pt_eq_500, -3),  # nearest $1k
                round(pt_eq_1000, -3),
            }
        )
    )
    return {
        "claim_id": "EQUITY_RISK_SCALE_PTISRC_RECALIB_2026_12_11",
        "ENABLE": False,
        "AllowSend": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "success_claim_3y_200x": False,
        "expectation_not_guarantee": True,
        "product_core_frozen": {
            "name": "W33_M5_EUR_XAU_XAG",
            "daily_rate": w33,
            "daily_rate_pct": w33 * 100.0,
            "note": "Only deliverable product core; paper EquityRiskScale seed path.",
        },
        "claimable_sleeve_stack": {
            "name": "PTISRC_session_order",
            "daily_rate": pt,
            "daily_rate_pct": pt * 100.0,
            "approx_monthly_pct": ((1.0 + pt) ** 21 - 1.0) * 100.0,
            "source": PTISRC_SOURCE,
            "note": "Research claimable; PASS_BELOW 0.61%; ≠ product ENABLE.",
        },
        "now_at_10k": {
            "equity_usd": W33_SEED,
            "w33_expected_daily_pnl_usd": round(absolute_daily_profit(W33_SEED, w33), 2),
            "ptisrc_expected_daily_pnl_usd": round(absolute_daily_profit(W33_SEED, pt), 2),
            "ptisrc_gap_to_daily_500_usd": round(
                500.0 - absolute_daily_profit(W33_SEED, pt), 2
            ),
            "ptisrc_gap_to_daily_1000_usd": round(
                1000.0 - absolute_daily_profit(W33_SEED, pt), 2
            ),
            "ptisrc_capital_multiple_to_daily_500": round(pt_eq_500 / W33_SEED, 2),
            "ptisrc_capital_multiple_to_daily_1000": round(pt_eq_1000 / W33_SEED, 2),
        },
        "capital_requirements": {
            "w33": capital_requirement_table(w33),
            "ptisrc": capital_requirement_table(pt),
            "compare_equity_ratio_w33_over_ptisrc": {
                "daily_500": round(w33_eq_500 / pt_eq_500, 3) if pt_eq_500 else None,
                "daily_1000": round(w33_eq_1000 / pt_eq_1000, 3) if pt_eq_1000 else None,
                "note": "Same $ target; higher sealed day-rate → less equity needed.",
            },
        },
        "compound_path_from_10k": {
            "w33": compound_path_table(W33_SEED, w33),
            "ptisrc": [
                {
                    **row,
                    "note": (
                        "Constant PTISRC claimable equity day-rate; "
                        "EquityRiskScale does not inflate rate."
                    ),
                }
                for row in compound_path_table(W33_SEED, pt)
            ],
        },
        "equity_checkpoint_daily_pnl": {
            "w33": equity_checkpoint_daily_pnl(w33, pt_checkpoints),
            "ptisrc": equity_checkpoint_daily_pnl(pt, pt_checkpoints),
        },
        "three_year_capability": {
            "trading_days": TRADING_DAYS_3Y,
            "w33_multiple": round(compound_multiple(w33), 4),
            "ptisrc_multiple": round(compound_multiple(pt), 4),
            "target_100x_daily": t100,
            "target_200x_daily": t200,
            "target_100x_daily_exact": TARGET_DAILY_100X,
            "target_200x_daily_exact": TARGET_DAILY_200X,
            "gap_w33_vs_100x": gap_vs_target(w33, t100),
            "gap_w33_vs_200x": gap_vs_target(w33, t200),
            "gap_ptisrc_vs_100x": gap_vs_target(pt, t100),
            "gap_ptisrc_vs_200x": gap_vs_target(pt, t200),
            "note": (
                "Adding capital scales $ PnL, not 3y multiple. "
                "Multiple gap needs sealed edge lift; no fake leverage."
            ),
        },
        "rate_band_capital_table": rate_band_capital_table(),
        "risk_budget_ladder_prod8": risk_budget_ladder(
            equities=pt_checkpoints, profile=PROD_PROFILE
        ),
        "risk_budget_ladder_research40": risk_budget_ladder(
            equities=pt_checkpoints, profile=RESEARCH_40_PROFILE
        ),
        "local_next_layer_queue": [
            {
                "order": 1,
                "family": "close-to-close-return-crosscorr-htf",
                "status": "BLOCKED_SELF_HOSTED",
                "pr": "https://github.com/a6cow1631/a6cow/pull/336",
                "note": "CTC σ×r 24-cell; geom NOT_ISOMORPHIC; needs sealed Exness M5",
            },
            {
                "order": 2,
                "family": "close-to-close-abs-return-crosscorr-htf",
                "status": "QUEUED_AFTER_CTC",
                "note": "ctc σ × |r|; ≠ CTCRC; ≠ ABD/Parkinson/QRSRC; ≠ MEI/RS/YZ/GK",
            },
            {
                "order": 3,
                "family": "CLOSE_TO_CLOSE_RETURN_CROSSCORR_LATTICE_PAUSE_THEN_NEXT",
                "status": "AFTER_CTC_LATTICE",
                "note": (
                    "After ctc×{r,|r|} lattice: pick shortest non-paused non-isomorphic "
                    "layer by first principles (classical OHLC-vol×r lattice largely done; "
                    "HL/Parkinson/ABD skipped). Do not reopen paused families; no fake leverage."
                ),
            },
        ],
        "red_lines": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "research_does_not_rewrite_prod_events": True,
            "ctc_no_cloud_fake_screen": True,
            "is_gates_unchanged": True,
            "ultrashort_paused": True,
        },
    }


def pack_as_markdown_tables(pack: Dict[str, Any]) -> str:
    """Render compact markdown tables for the user-facing doc."""
    lines: List[str] = []
    now = pack["now_at_10k"]
    lines.append(
        f"@$10k W33 平滑期望日利 ≈ **${now['expected_daily_pnl_usd']:.2f}**"
        f"（距日賺 500 差 ≈${now['gap_to_daily_500_usd']:.0f}；本金倍數 ≈{now['capital_multiple_to_daily_500']}×）。"
    )
    lines.append("")
    lines.append("| 目標日利 | 需權益（W33 0.0846%/日） | @$10k 複利交易日 | 約年（÷252） |")
    lines.append("|---:|---:|---:|---:|")
    for row in pack["compound_path_from_10k_w33"]:
        years = row["calendar_years_approx_252td"]
        ytxt = "—" if years is None else f"{years:.1f}"
        lines.append(
            f"| ${row['daily_profit_usd']:.0f} | "
            f"${row['required_equity_usd']:,.0f} | "
            f"{row['trading_days']:,.0f} | {ytxt} |"
        )
    lines.append("")
    lines.append("| 權益 | 期望日利（W33） | ≥500 | ≥1000 |")
    lines.append("|---:|---:|:---:|:---:|")
    for row in pack["equity_checkpoint_daily_pnl_w33"]:
        lines.append(
            f"| ${row['equity_usd']:,.0f} | ${row['expected_daily_pnl_usd']:.2f} | "
            f"{'Y' if row['hits_daily_500'] else 'N'} | "
            f"{'Y' if row['hits_daily_1000'] else 'N'} |"
        )
    return "\n".join(lines)

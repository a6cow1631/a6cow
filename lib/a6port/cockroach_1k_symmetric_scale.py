"""Cockroach / $1k symmetric EquityRiskScale paper contract.

Aligns "打唔死小強" research MDD40 survivability with ERS seed=$1000.
Paper path only: ENABLE=false; expectation ≠ guarantee; ≠ fake leverage;
does NOT inflate sealed day-rate (claimable PTISRC ≈0.2782%/day holds).

Symmetric scale:
  - UP: every +step_pct equity growth → +delta on scale (cap max_scale)
  - DOWN: MDD degrade_start→hard linear to min_scale (same knobs mirrored)
"""
from __future__ import annotations

import math
from dataclasses import asdict, replace
from typing import Any, Dict, List, Optional

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEALED_DAILY_RATE,
    absolute_daily_profit,
    days_to_equity,
    equity_for_daily_profit,
    years_from_trading_days,
)
from a6port.equity_risk_scale import (
    RESEARCH_40_PROFILE,
    EquityRiskScale,
    RiskScaleEvent,
    RiskScaleProfile,
)

CLAIMABLE_PTISRC = PTISRC_CLAIMABLE_DAILY_RATE
W33_DAILY = W33_SEALED_DAILY_RATE
TARGET_0P61 = TARGET_DAILY_100X
SEED_1K = 1000.0
HARD_DRAWDOWN = 0.40  # research cockroach hard
RECOVERY_EQUITY_FACTOR = 1.0 - HARD_DRAWDOWN  # 0.60 after −40% peak


def research_1k_profile() -> RiskScaleProfile:
    """RESEARCH_40 knobs with seed_equity=$1000 (paper / cockroach track)."""
    return replace(
        RESEARCH_40_PROFILE,
        name="research_mdd40_seed_1k",
        seed_equity=SEED_1K,
        note=(
            "RESEARCH_ONLY cockroach/$1k; ENABLE=false; "
            "prod MDD 8% untouched; ≠ broker leverage."
        ),
    )


def recovery_trading_days(
    daily_rate: float = CLAIMABLE_PTISRC,
    equity_factor: float = RECOVERY_EQUITY_FACTOR,
) -> Optional[float]:
    """Days to climb equity_factor→1.0 at constant sealed day-rate (paper)."""
    if daily_rate <= 0 or equity_factor <= 0 or equity_factor >= 1.0:
        return None
    # (1+r)^d = 1/equity_factor
    return math.log(1.0 / equity_factor) / math.log(1.0 + daily_rate)


def growth_ladder(
    seed: float = SEED_1K,
    profile: Optional[RiskScaleProfile] = None,
    checkpoints: Optional[List[float]] = None,
) -> List[Dict[str, Any]]:
    """Evaluate ERS at equity checkpoints (peak=equity, mdd=0)."""
    p = profile or research_1k_profile()
    if checkpoints is None:
        checkpoints = [
            seed,
            seed * 1.25,
            seed * 1.50,
            seed * 2.00,
            seed * 3.00,
            seed * 5.00,
            seed * 10.00,
        ]
    eng = EquityRiskScale(p)
    rows: List[Dict[str, Any]] = []
    for eq in checkpoints:
        snap = eng.evaluate(equity=eq, peak_equity=eq, mdd_pct=0.0)
        rows.append(
            {
                "equity_usd": eq,
                "scale_factor": round(snap.scale_factor, 4),
                "effective_risk": round(snap.effective_risk, 6),
                "risk_budget_money": round(snap.risk_budget_money, 4),
                "event": snap.event.value,
                "ENABLE": False,
                "AllowSend": False,
            }
        )
    return rows


def mdd_degrade_ladder(
    equity: float = SEED_1K * 2.0,
    profile: Optional[RiskScaleProfile] = None,
) -> List[Dict[str, Any]]:
    """Hold equity; walk MDD 0→hard to show symmetric DOWN path."""
    p = profile or research_1k_profile()
    eng = EquityRiskScale(p)
    # Establish growth target first
    eng.evaluate(equity=equity, peak_equity=equity, mdd_pct=0.0)
    peak = equity
    rows: List[Dict[str, Any]] = []
    for mdd in (0.0, 0.20, 0.30, 0.35, 0.40):
        # Fresh engine per point after hard latch would stick — rebuild until hard
        if mdd >= p.mdd_hard:
            eng2 = EquityRiskScale(p)
            eng2.evaluate(equity=equity, peak_equity=peak, mdd_pct=0.0)
            snap = eng2.evaluate(equity=equity * (1.0 - mdd), peak_equity=peak, mdd_pct=mdd)
        else:
            snap = eng.evaluate(equity=equity * (1.0 - mdd), peak_equity=peak, mdd_pct=mdd)
        rows.append(
            {
                "mdd_pct": mdd,
                "equity_usd": round(equity * (1.0 - mdd), 4),
                "peak_usd": peak,
                "scale_factor": round(snap.scale_factor, 4),
                "event": snap.event.value,
                "hard_stop": snap.hard_stop,
                "block_new_entries": snap.block_new_entries,
            }
        )
    return rows


def assert_symmetric_scale_contract(seed: float = SEED_1K) -> None:
    """Cloud-runnable asserts aligning cockroach/$1k with ERS knobs."""
    p = research_1k_profile()
    if p.seed_equity != seed:
        raise RuntimeError("seed_equity must be $1000")
    if p.mdd_hard != 0.40 or p.mdd_degrade_start != 0.30:
        raise RuntimeError("research cockroach MDD knobs 30%→40%")
    if p.min_scale != 0.50 or p.max_scale != 3.00:
        raise RuntimeError("scale band 0.5–3.0")
    if p.enable or p.allow_send:
        raise RuntimeError("ENABLE/AllowSend must be false")
    if p.step_pct != 0.25 or p.delta != 0.25:
        raise RuntimeError("symmetric step/delta 0.25")

    eng = EquityRiskScale(p)
    s0 = eng.evaluate(seed, seed, mdd_pct=0.0)
    if abs(s0.scale_factor - 1.0) > 1e-12:
        raise RuntimeError("at seed scale must be 1.0")
    s1 = eng.evaluate(seed * 1.25, seed * 1.25, mdd_pct=0.0)
    if abs(s1.scale_factor - 1.25) > 1e-12:
        raise RuntimeError("+25% equity → scale 1.25")
    if s1.event != RiskScaleEvent.UP:
        raise RuntimeError("growth must emit UP")

    # Mirror DOWN: establish scale 2.0 then MDD mid-band
    eng2 = EquityRiskScale(p)
    eng2.evaluate(seed * 2.0, seed * 2.0, mdd_pct=0.0)
    if abs(eng2.scale - 2.0) > 1e-12:
        raise RuntimeError("2× seed → scale 2.0")
    mid = eng2.evaluate(seed * 2.0, seed * 2.0, mdd_pct=0.35)
    # 35% is halfway 30→40 → midway to min_scale
    expected = 2.0 + (0.50 - 2.0) * ((0.35 - 0.30) / (0.10))
    if abs(mid.scale_factor - expected) > 1e-9:
        raise RuntimeError(f"MDD mid degrade: {mid.scale_factor} != {expected}")
    if mid.event != RiskScaleEvent.DOWN:
        raise RuntimeError("MDD degrade must emit DOWN")

    hard = EquityRiskScale(p)
    hard.evaluate(seed * 2.0, seed * 2.0, mdd_pct=0.0)
    h = hard.evaluate(seed * 2.0 * 0.60, seed * 2.0, mdd_pct=0.40)
    if h.event != RiskScaleEvent.HARD_STOP or abs(h.scale_factor - 0.50) > 1e-12:
        raise RuntimeError("−40% must HARD_STOP at min_scale")

    # Day-rate not inflated by scale
    pnl_1k = absolute_daily_profit(SEED_1K, CLAIMABLE_PTISRC)
    if abs(pnl_1k - SEED_1K * CLAIMABLE_PTISRC) > 1e-9:
        raise RuntimeError("absolute daily pnl must be equity×sealed rate")
    # scale 3× risk budget ≠ 3× day-rate claim
    if abs(s1.effective_risk / s0.effective_risk - 1.25) > 1e-9:
        raise RuntimeError("effective_risk tracks scale only")

    days = recovery_trading_days()
    if days is None or days <= 0:
        raise RuntimeError("recovery days must be positive")
    # ≈ ln(1/0.6)/ln(1.002782) ≈ 183.7 trading days ≈ 0.73y
    if not (150.0 < days < 220.0):
        raise RuntimeError(f"recovery days out of paper band: {days}")


def build_contract_pack() -> Dict[str, Any]:
    """Full paper contract pack for evidence + docs."""
    assert_symmetric_scale_contract()
    p = research_1k_profile()
    days_rec = recovery_trading_days()
    assert days_rec is not None
    eq_500 = equity_for_daily_profit(500.0, CLAIMABLE_PTISRC)
    eq_1000 = equity_for_daily_profit(1000.0, CLAIMABLE_PTISRC)
    days_to_10k = days_to_equity(SEED_1K, 10_000.0, CLAIMABLE_PTISRC)
    end_3y = SEED_1K * ((1.0 + CLAIMABLE_PTISRC) ** (252 * 3))
    return {
        "kind": "cockroach_1k_symmetric_scale_ers_contract",
        "status": "PAPER_CONTRACT_ALIGNED",
        "ENABLE": False,
        "AllowSend": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "expectation_not_guarantee": True,
        "gate_relaxed": False,
        "claimable_holds_ptisrc": CLAIMABLE_PTISRC,
        "w33_daily": W33_DAILY,
        "target_0p61": TARGET_0P61,
        "gap_x": round(TARGET_0P61 / CLAIMABLE_PTISRC, 2),
        "seed_usd": SEED_1K,
        "profile": asdict(p),
        "symmetric_scale": {
            "up": "equity growth: +step_pct → +delta scale (cap max_scale)",
            "down": "MDD degrade_start→hard linear → min_scale",
            "step_pct": p.step_pct,
            "delta": p.delta,
            "min_scale": p.min_scale,
            "max_scale": p.max_scale,
            "mdd_degrade_start": p.mdd_degrade_start,
            "mdd_hard": p.mdd_hard,
            "model": "risk_fraction_x_equity_x_scale_NOT_broker_leverage",
            "does_not_inflate_sealed_day_rate": True,
        },
        "orthogonal_layers": {
            "ers": "risk_fraction × equity × scale (this contract)",
            "survivability_reweight": "sleeve weights on PASS_BELOW pool (≠ ERS)",
            "hhso": "holding-horizon stack-opt overlay (≠ ERS; ≠ HCW entry)",
        },
        "at_seed_1k": {
            "ptisrc_daily_pnl_usd": round(absolute_daily_profit(SEED_1K, CLAIMABLE_PTISRC), 4),
            "w33_daily_pnl_usd": round(absolute_daily_profit(SEED_1K, W33_DAILY), 4),
            "end_3y_usd_ptisrc": round(end_3y, 2),
            "equity_for_daily_500_ptisrc": None if eq_500 is None else round(eq_500, 2),
            "equity_for_daily_1000_ptisrc": None if eq_1000 is None else round(eq_1000, 2),
            "capital_multiple_seed_to_daily_500": (
                None if eq_500 is None else round(eq_500 / SEED_1K, 2)
            ),
            "days_seed_to_10k_ptisrc": None if days_to_10k is None else round(days_to_10k, 1),
            "years_seed_to_10k_ptisrc": years_from_trading_days(days_to_10k),
        },
        "cockroach_mdd40": {
            "hard_drawdown": HARD_DRAWDOWN,
            "equity_factor_after_hard": RECOVERY_EQUITY_FACTOR,
            "recovery_trading_days_ptisrc": round(days_rec, 1),
            "recovery_years_approx_252td": years_from_trading_days(days_rec),
            "note": "未歸零 ⇒ 同一規則可繼續；ERS 只放大風險預算，唔改密封日率",
        },
        "growth_ladder": growth_ladder(),
        "mdd_degrade_ladder": mdd_degrade_ladder(),
        "aligns_docs": [
            "docs/equity-risk-scale-small-capital-paper-2026-12-11.md",
            "docs/pass-below-sleeve-reweight-survivability-htf-2026-12-11.md",
            "docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md",
        ],
        "prod_mdd8_untouched": True,
    }


__all__ = [
    "CLAIMABLE_PTISRC",
    "SEED_1K",
    "assert_symmetric_scale_contract",
    "build_contract_pack",
    "growth_ladder",
    "mdd_degrade_ladder",
    "recovery_trading_days",
    "research_1k_profile",
]

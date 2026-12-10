"""Paper / simulated equity curve with EquityRiskScale (ENABLE=false).

Runs a W33 sealed-rate paper book from ~$10k and tracks:
  - expected daily $ vs targets 500 / 1000 (gap)
  - EquityRiskScale risk budget under prod 8% and research 40% MDD profiles

Does NOT inflate sealed day-rate via scale. Does NOT ENABLE live send.
Expectation ≠ guarantee.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    DAILY_PROFIT_TARGETS,
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
    equity_for_daily_profit,
)
from a6port.equity_risk_scale import (
    PROD_PROFILE,
    RESEARCH_40_PROFILE,
    EquityRiskScale,
    RiskScaleProfile,
)

# Default paper horizon: ~1 trading year of sealed-rate compounding (checkpoint dense).
DEFAULT_HORIZON_DAYS = 252
CHECKPOINT_DAYS = (0, 21, 63, 126, 252, 504, 756, 1260, 2520, 4824)


@dataclass
class DayPoint:
    day: int
    equity: float
    peak_equity: float
    mdd_pct: float
    expected_daily_pnl: float
    gap_to_500: float
    gap_to_1000: float
    hits_500: bool
    hits_1000: bool
    scale_factor: float
    effective_risk: float
    risk_budget_money: float
    hard_stop: bool
    block_new_entries: bool
    event: str
    detail: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _gap(expected: float, target: float) -> float:
    return round(target - expected, 4)


def simulate_smooth_paper(
    *,
    seed: float = W33_SEED,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
    profile: RiskScaleProfile = PROD_PROFILE,
    checkpoint_days: Sequence[int] = CHECKPOINT_DAYS,
) -> Dict[str, Any]:
    """Compound at sealed equity day-rate; overlay EquityRiskScale each day (MDD≈0)."""
    eng = EquityRiskScale(profile)
    eng.reset(seed)
    equity = float(seed)
    peak = float(seed)
    curve: List[DayPoint] = []
    checkpoints: List[Dict[str, Any]] = []
    want = set(int(d) for d in checkpoint_days if int(d) >= 0)

    for day in range(0, horizon_days + 1):
        if day > 0:
            equity *= 1.0 + daily_rate
        peak = max(peak, equity)
        mdd = 0.0 if peak <= 0 else max(0.0, (peak - equity) / peak)
        snap = eng.evaluate(equity=equity, peak_equity=peak, mdd_pct=mdd)
        exp = absolute_daily_profit(equity, daily_rate)
        pt = DayPoint(
            day=day,
            equity=round(equity, 4),
            peak_equity=round(peak, 4),
            mdd_pct=round(mdd, 8),
            expected_daily_pnl=round(exp, 4),
            gap_to_500=_gap(exp, 500.0),
            gap_to_1000=_gap(exp, 1000.0),
            hits_500=exp >= 500.0 - 1e-9,
            hits_1000=exp >= 1000.0 - 1e-9,
            scale_factor=round(snap.scale_factor, 6),
            effective_risk=round(snap.effective_risk, 8),
            risk_budget_money=round(snap.risk_budget_money, 4),
            hard_stop=snap.hard_stop,
            block_new_entries=snap.block_new_entries,
            event=snap.event.value,
            detail=snap.detail,
        )
        if day in want or day == horizon_days:
            checkpoints.append(pt.to_dict())
        # Keep sparse full curve: every 21d + ends (evidence size control).
        if day % 21 == 0 or day == horizon_days:
            curve.append(pt)

    need_500 = equity_for_daily_profit(500.0, daily_rate)
    need_1000 = equity_for_daily_profit(1000.0, daily_rate)
    final = checkpoints[-1] if checkpoints else curve[-1].to_dict()
    return {
        "mode": "smooth_sealed_rate",
        "profile": profile.name,
        "mdd_hard": profile.mdd_hard,
        "mdd_degrade_start": profile.mdd_degrade_start,
        "seed_usd": seed,
        "daily_rate": daily_rate,
        "horizon_days": horizon_days,
        "ENABLE": False,
        "AllowSend": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "note": "Scale changes risk_budget only; sealed day-rate NOT inflated.",
        "final": final,
        "required_equity_for_daily_500": None if need_500 is None else round(need_500, 2),
        "required_equity_for_daily_1000": None
        if need_1000 is None
        else round(need_1000, 2),
        "days_until_hit_500_at_constant_rate": _days_until_hit(
            seed, daily_rate, 500.0, max(horizon_days * 40, 10000)
        ),
        "checkpoints": checkpoints,
        "curve_sparse_every_21d": [p.to_dict() for p in curve],
        "scale_counts": eng.counts(),
        "always_block_new_while_enable_false": True,
    }


def simulate_stress_drawdown(
    *,
    seed: float = W33_SEED,
    grow_days: int = 63,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    drawdown_target: float = 0.10,
    profile: RiskScaleProfile = PROD_PROFILE,
) -> Dict[str, Any]:
    """Grow then step MDD to drawdown_target to prove profile hard/degrade binding.

    Used to show: prod 8% latches HARD_STOP before research 40% does.
    """
    eng = EquityRiskScale(profile)
    eng.reset(seed)
    equity = float(seed)
    peak = float(seed)
    path: List[Dict[str, Any]] = []

    for day in range(0, grow_days + 1):
        if day > 0:
            equity *= 1.0 + daily_rate
        peak = max(peak, equity)
        snap = eng.evaluate(equity=equity, peak_equity=peak, mdd_pct=0.0)
        path.append(
            {
                "phase": "grow",
                "day": day,
                "equity": round(equity, 4),
                "mdd_pct": 0.0,
                "scale": round(snap.scale_factor, 6),
                "event": snap.event.value,
                "hard_stop": snap.hard_stop,
                "block_new_entries": snap.block_new_entries,
            }
        )

    # Instantaneous mark-to-market drawdown from peak (paper stress).
    stressed = peak * (1.0 - float(drawdown_target))
    mdd = float(drawdown_target)
    snap = eng.evaluate(equity=stressed, peak_equity=peak, mdd_pct=mdd)
    path.append(
        {
            "phase": "stress",
            "day": grow_days + 1,
            "equity": round(stressed, 4),
            "peak_equity": round(peak, 4),
            "mdd_pct": round(mdd, 6),
            "scale": round(snap.scale_factor, 6),
            "event": snap.event.value,
            "detail": snap.detail,
            "hard_stop": snap.hard_stop,
            "block_new_entries": snap.block_new_entries,
            "risk_budget_money": round(snap.risk_budget_money, 4),
        }
    )
    return {
        "mode": "stress_drawdown",
        "profile": profile.name,
        "mdd_hard": profile.mdd_hard,
        "drawdown_target": drawdown_target,
        "ENABLE": False,
        "path": path,
        "latched_hard_stop": eng.hard_latched,
        "final_event": path[-1]["event"],
        "final_hard_stop": path[-1]["hard_stop"],
    }


def _days_until_hit(
    seed: float, daily_rate: float, target_daily: float, max_days: int
) -> Optional[int]:
    need = equity_for_daily_profit(target_daily, daily_rate)
    if need is None:
        return None
    eq = float(seed)
    if eq >= need:
        return 0
    for d in range(1, max_days + 1):
        eq *= 1.0 + daily_rate
        if eq >= need:
            return d
    return None


def build_paper_equity_pack(
    *,
    seed: float = W33_SEED,
    horizon_days: int = DEFAULT_HORIZON_DAYS,
) -> Dict[str, Any]:
    """Dual-track pack: prod 8% reserved + research 40% simulatable; gap tracking."""
    prod_smooth = simulate_smooth_paper(
        seed=seed, horizon_days=horizon_days, profile=PROD_PROFILE
    )
    # Longer horizon for capital path visibility (to ~daily-500 equity).
    prod_long = simulate_smooth_paper(
        seed=seed,
        horizon_days=5040,  # ~20y trading days; checkpoints only kept dense
        profile=PROD_PROFILE,
        checkpoint_days=(0, 252, 756, 1260, 2520, 3780, 4824, 5040),
    )
    research_smooth = simulate_smooth_paper(
        seed=seed, horizon_days=horizon_days, profile=RESEARCH_40_PROFILE
    )

    stress_prod_8 = simulate_stress_drawdown(
        seed=seed, drawdown_target=0.08, profile=PROD_PROFILE
    )
    stress_prod_10 = simulate_stress_drawdown(
        seed=seed, drawdown_target=0.10, profile=PROD_PROFILE
    )
    stress_r40_at_8 = simulate_stress_drawdown(
        seed=seed, drawdown_target=0.08, profile=RESEARCH_40_PROFILE
    )
    stress_r40_at_40 = simulate_stress_drawdown(
        seed=seed, drawdown_target=0.40, profile=RESEARCH_40_PROFILE
    )

    now_exp = absolute_daily_profit(seed, W33_SEALED_DAILY_RATE)
    return {
        "claim_id": "PRODUCT_CORE_FREEZE_PAPER_EQUITY_2026_12_10",
        "ENABLE": False,
        "AllowSend": False,
        "edge_lift_pause": True,
        "seal_c_paused": True,
        "success_claim": False,
        "success_claim_daily_profit": False,
        "fake_leverage_used": False,
        "seed_usd": seed,
        "w33_sealed_daily_rate": W33_SEALED_DAILY_RATE,
        "daily_profit_targets": list(DAILY_PROFIT_TARGETS),
        "now_at_seed": {
            "equity_usd": seed,
            "expected_daily_pnl_usd": round(now_exp, 4),
            "gap_to_daily_500_usd": round(500.0 - now_exp, 4),
            "gap_to_daily_1000_usd": round(1000.0 - now_exp, 4),
            "capital_multiple_to_daily_500": round(
                (equity_for_daily_profit(500.0, W33_SEALED_DAILY_RATE) or 0.0) / seed, 2
            ),
        },
        "prod_mdd8_smooth_1y": prod_smooth,
        "prod_mdd8_smooth_long": {
            "horizon_days": prod_long["horizon_days"],
            "checkpoints": prod_long["checkpoints"],
            "final": prod_long["final"],
            "days_until_hit_500_at_constant_rate": prod_long[
                "days_until_hit_500_at_constant_rate"
            ],
            "required_equity_for_daily_500": prod_long["required_equity_for_daily_500"],
            "required_equity_for_daily_1000": prod_long[
                "required_equity_for_daily_1000"
            ],
        },
        "research_mdd40_smooth_1y": research_smooth,
        "mdd_binding_proof": {
            "prod_at_8pct": stress_prod_8,
            "prod_at_10pct": stress_prod_10,
            "research40_at_8pct": stress_r40_at_8,
            "research40_at_40pct": stress_r40_at_40,
            "read": (
                "Prod 8% HARD_STOP at MDD≥8%; research 40% does NOT hard-stop at 8%, "
                "only at 40%. Research path does not rewrite production EVENTS."
            ),
        },
        "red_lines": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "research_does_not_rewrite_prod_events": True,
            "ENABLE": False,
            "AllowSend": False,
        },
        "expectation_not_guarantee": True,
    }


def gap_tracking_markdown(pack: Dict[str, Any]) -> str:
    lines: List[str] = []
    now = pack["now_at_seed"]
    lines.append(
        f"@$10k 紙倉期望日利 ≈ **${now['expected_daily_pnl_usd']:.2f}**"
        f"（缺口→500 ≈**${now['gap_to_daily_500_usd']:.0f}**；"
        f"→1000 ≈**${now['gap_to_daily_1000_usd']:.0f}**；"
        f"本金倍數 ≈**{now['capital_multiple_to_daily_500']}×**）。"
    )
    lines.append("")
    lines.append("### 產檔 8% 平滑紙倉檢查點（W33 日率；scale 唔抬日率）")
    lines.append("")
    lines.append(
        "| 日 | 權益 | 期望日利 | 缺口→500 | 缺口→1000 | scale | risk_budget$ |"
    )
    lines.append("|---:|---:|---:|---:|---:|---:|---:|")
    for row in pack["prod_mdd8_smooth_long"]["checkpoints"]:
        lines.append(
            f"| {row['day']} | ${row['equity']:,.0f} | ${row['expected_daily_pnl']:.2f} | "
            f"${row['gap_to_500']:,.0f} | ${row['gap_to_1000']:,.0f} | "
            f"{row['scale_factor']:.2f} | ${row['risk_budget_money']:,.0f} |"
        )
    lines.append("")
    lines.append("### MDD 綁定證明（紙面壓力）")
    lines.append("")
    lines.append("| 檔 | 壓力 MDD | HARD_STOP？ | event |")
    lines.append("|---|---:|:---:|---|")
    proof = pack["mdd_binding_proof"]
    for key, label in (
        ("prod_at_8pct", "prod 8%"),
        ("prod_at_10pct", "prod 8%"),
        ("research40_at_8pct", "research 40%"),
        ("research40_at_40pct", "research 40%"),
    ):
        s = proof[key]
        lines.append(
            f"| {label} | {s['drawdown_target']*100:.0f}% | "
            f"{'Y' if s['final_hard_stop'] else 'N'} | {s['final_event']} |"
        )
    return "\n".join(lines)

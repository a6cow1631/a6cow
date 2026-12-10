"""Three-year 100×–200× *capability* accounting (not a success claim).

Hard user goal (capability, not guarantee): regardless of capital size, the
system should have a chance to compound ~100×–200× over ~3 years.

Primary needle: W33 sealed smooth equity day-rate 0.0846%/day (cost×1.5,
oil_mass=0). Size-invariant means the *multiple* capability is the same for
small and large books — EquityRiskScale must NOT inflate the sealed day-rate,
and broker leverage must not cook the multiple.

ENABLE=false. Expectation ≠ guarantee. success_claim_3y_100x=false.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    TRADING_DAYS_PER_YEAR,
    W33_SEED,
    W33_SEALED_DAILY_RATE,
)

HORIZON_YEARS = 3
HORIZON_TRADING_DAYS = TRADING_DAYS_PER_YEAR * HORIZON_YEARS  # 756
MULTIPLIERS = (100.0, 200.0)


@dataclass(frozen=True)
class MultipleTarget:
    name: str
    multiple: float


TARGETS: Sequence[MultipleTarget] = (
    MultipleTarget("100x_3y", 100.0),
    MultipleTarget("200x_3y", 200.0),
)


def daily_rate_for_multiple(
    multiple: float, trading_days: int = HORIZON_TRADING_DAYS
) -> float:
    if multiple <= 0 or trading_days <= 0:
        raise ValueError("multiple and trading_days must be positive")
    return multiple ** (1.0 / trading_days) - 1.0


def cagr_for_multiple(multiple: float, years: float = HORIZON_YEARS) -> float:
    if multiple <= 0 or years <= 0:
        raise ValueError("multiple and years must be positive")
    return multiple ** (1.0 / years) - 1.0


def compound_multiple(daily_rate: float, trading_days: int = HORIZON_TRADING_DAYS) -> float:
    if trading_days < 0:
        raise ValueError("trading_days must be non-negative")
    return (1.0 + daily_rate) ** trading_days


def years_to_multiple(
    multiple: float, daily_rate: float = W33_SEALED_DAILY_RATE
) -> Optional[float]:
    if multiple <= 1.0:
        return 0.0
    if daily_rate <= 0:
        return None
    days = math.log(multiple) / math.log(1.0 + daily_rate)
    return days / TRADING_DAYS_PER_YEAR


def edge_lift_needed(
    target_daily: float, current_daily: float = W33_SEALED_DAILY_RATE
) -> Optional[float]:
    if current_daily <= 0:
        return None
    return target_daily / current_daily


def size_invariant_check(
    daily_rate: float,
    seed_a: float = 10_000.0,
    seed_b: float = 1_000_000.0,
    trading_days: int = HORIZON_TRADING_DAYS,
) -> Dict[str, Any]:
    """Same sealed day-rate → same multiple for any seed (absolute $ differs)."""
    mult_a = compound_multiple(daily_rate, trading_days)
    mult_b = compound_multiple(daily_rate, trading_days)
    end_a = seed_a * mult_a
    end_b = seed_b * mult_b
    return {
        "seed_a_usd": seed_a,
        "seed_b_usd": seed_b,
        "daily_rate": daily_rate,
        "trading_days": trading_days,
        "multiple_a": mult_a,
        "multiple_b": mult_b,
        "end_equity_a_usd": end_a,
        "end_equity_b_usd": end_b,
        "multiples_match": abs(mult_a - mult_b) < 1e-12,
        "absolute_dollars_differ": abs(end_a - end_b) > 1.0,
        "note": (
            "Size-invariant capability = same multiple under same sealed equity "
            "day-rate. Absolute $ PnL scales with book size; do NOT use broker "
            "leverage to fake the multiple on a small seed."
        ),
    }


def target_row(
    multiple: float,
    current_daily: float = W33_SEALED_DAILY_RATE,
    trading_days: int = HORIZON_TRADING_DAYS,
) -> Dict[str, Any]:
    need = daily_rate_for_multiple(multiple, trading_days)
    cagr = cagr_for_multiple(multiple, HORIZON_YEARS)
    have_mult = compound_multiple(current_daily, trading_days)
    lift = edge_lift_needed(need, current_daily)
    ytm = years_to_multiple(multiple, current_daily)
    return {
        "target_multiple": multiple,
        "horizon_trading_days": trading_days,
        "horizon_years": HORIZON_YEARS,
        "required_daily_rate": need,
        "required_daily_rate_pct": need * 100.0,
        "required_cagr": cagr,
        "required_cagr_pct": cagr * 100.0,
        "current_w33_daily_rate": current_daily,
        "current_w33_daily_rate_pct": current_daily * 100.0,
        "current_3y_multiple_at_w33": have_mult,
        "edge_lift_vs_w33": None if lift is None else round(lift, 4),
        "daily_rate_gap_pp": (need - current_daily) * 100.0,
        "years_at_w33_to_target": None if ytm is None else round(ytm, 2),
        "reachable_with_current_core_in_3y": have_mult + 1e-12 >= multiple,
        "fake_leverage_used": False,
    }


def capability_verdict(current_daily: float = W33_SEALED_DAILY_RATE) -> Dict[str, Any]:
    rows = [target_row(m.multiple, current_daily) for m in TARGETS]
    can_100 = rows[0]["reachable_with_current_core_in_3y"]
    can_200 = rows[1]["reachable_with_current_core_in_3y"]
    have = compound_multiple(current_daily)
    return {
        "one_liner_zh": (
            "否——以現凍核 W33 密封日率 0.0846%/日，三年（756 交易日）純複利約 "
            f"{have:.2f}×，遠低於 100×–200×；能力目標未達，唔係失敗敘事偷換成已成。"
            if not (can_100 or can_200)
            else "現核幾何上已覆蓋目標帶（仍須實測；期望≠保證）。"
        ),
        "reachable_100x_3y_with_current_core": can_100,
        "reachable_200x_3y_with_current_core": can_200,
        "current_3y_multiple_at_w33": have,
        "rows": rows,
    }


def required_modules() -> List[Dict[str, str]]:
    """Capability modules to add/keep — service the multiple goal, not a strategy mall."""
    return [
        {
            "id": "M1_sealed_edge_floor",
            "role": "凍核 W33 密封日率地板（唯一現針）；唔抬假日％",
            "status": "已凍；0.0846%/日遠低於 100× 所需 ~0.611%/日",
        },
        {
            "id": "M2_true_edge_lift",
            "role": "真邊抬（成本後淨邊↑）——解 EDGE_LIFT_PAUSE 嘅唯一正道",
            "status": "PAUSE；封印 B／慢袖／異質連續耗盡；禁超短／假槓桿湊倍數",
        },
        {
            "id": "M3_size_invariant_accounting",
            "role": "倍數能力會計：細大本同一日率→同一倍數；絕對$隨 size 變",
            "status": "本模組；BrainTick 可掛 capability_gap",
        },
        {
            "id": "M4_equity_risk_scale",
            "role": "權益↑→risk_budget$↑；跟住長大，唔製造日率",
            "status": "已建；禁把 scale 當日％抬升",
        },
        {
            "id": "M5_trading_brain_minimal",
            "role": "單一真相源：階段／缺口／紅線／能力 gap",
            "status": "已掛 3y gap KPI；針源對齊本模組",
        },
        {
            "id": "M6_hetero_sleeve_when_unpaused",
            "role": "異質第二袖（封印 C）——分散、唔係滿倉疊同質",
            "status": "暫停；無過閘第二袖；唔作本輪下一動",
        },
        {
            "id": "M7_drawdown_rails",
            "role": "產 8%／研 40% 分帳；HARD_STOP 斷流防護",
            "status": "已建；生產 8% 不改",
        },
    ]


def banned_fake_leverage() -> List[Dict[str, str]]:
    return [
        {
            "id": "X1",
            "ban": "經紀槓桿／滿倉／VS<1 把細本「算成」大本倍數",
            "why": "倍數能力必須來自權益日率，唔係名義曝險膨脹",
        },
        {
            "id": "X2",
            "ban": "EquityRiskScale 反推假日％",
            "why": "scale 只改 risk_budget$；會計主表用密封權益日率",
        },
        {
            "id": "X3",
            "ban": "超短／HFT／DOM 主邊湊三年百倍敘事",
            "why": "Wave39–46 成本牆後無穩邊；形態鎖黑名單",
        },
        {
            "id": "X4",
            "ban": "放寬 IS 閘／oil_mass>0／月 10%+ 當常態規格",
            "why": "偷換能力目標為已成；同 1–3%/月 可持續帶衝突",
        },
        {
            "id": "X5",
            "ban": "細本報日薪舞台 或 未達標報 success_claim_3y_100x",
            "why": "能力＝有機會；未實測＝false",
        },
    ]


def next_verifications() -> List[Dict[str, str]]:
    return [
        {
            "id": "V1",
            "do": "本能力會計單測＋evidence 刊出",
            "gate": "PASSED_THIS_ROUND；數字可重算；fake_leverage_used=false；ENABLE=false",
        },
        {
            "id": "V2",
            "do": "BrainTick 掛 3y gap KPI（implied_3y_multiple／gap_to_100x|200x）",
            "gate": "PASSED；設計旗 only；針源=three_year_capability；≠ success_claim",
        },
        {
            "id": "V3",
            "do": "紙倉複利路徑跟蹤（種子→倍數），對照密封日率；唔開新邊族",
            "gate": "AllowSend=false；產 8% 不改；禁假槓桿",
        },
        {
            "id": "V4",
            "do": "EDGE_LIFT_PAUSE 維持；解暫停先決＝預先宣告閘真邊過閘",
            "gate": "成本後淨邊≥現核 或 寫死一族；禁超短／放寬閘",
        },
    ]


def build_capability_pack(
    current_daily: float = W33_SEALED_DAILY_RATE,
) -> Dict[str, Any]:
    verdict = capability_verdict(current_daily)
    return {
        "claim_id": "THREE_YEAR_100X_200X_CAPABILITY_2026_12_10",
        "ENABLE": False,
        "AllowSend": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
        "success_claim_3y_100x": False,
        "success_claim_capital_scale": False,
        "expectation_not_guarantee": True,
        "nature": "capability_target_map",
        "horizon": {
            "years": HORIZON_YEARS,
            "trading_days": HORIZON_TRADING_DAYS,
            "trading_days_per_year": TRADING_DAYS_PER_YEAR,
        },
        "w33_needle": {
            "daily_rate": current_daily,
            "daily_rate_pct": current_daily * 100.0,
            "seed_usd": W33_SEED,
            "source": "final-evolution-form-lock / equity-risk-scale-path; cost×1.5 oil_mass=0",
        },
        "verdict": verdict,
        "size_invariant": size_invariant_check(current_daily),
        "required_modules": required_modules(),
        "banned_fake_leverage": banned_fake_leverage(),
        "next_verifications": next_verifications(),
        "alignment": {
            "serves_sentence1_small_to_large": True,
            "serves_sentence2_stable_output": (
                "indirect — higher sealed day-rate shortens path to S4/S5 equity bands"
            ),
            "does_not_replace_capital_scale_north_star": True,
            "note_zh": (
                "三年百倍係「倍數能力」硬目標；細本→大本／大本穩出仍係資本路徑成功口徑。"
                "兩者並行：冇真邊抬就兩句同百倍都慢／唔達。"
            ),
        },
    }


def pack_as_markdown_tables(pack: Dict[str, Any]) -> str:
    lines: List[str] = []
    v = pack["verdict"]
    lines.append(v["one_liner_zh"])
    lines.append("")
    lines.append(
        f"現核三年倍數（W33）：**{v['current_3y_multiple_at_w33']:.3f}×**"
        f"（reachable_100x={v['reachable_100x_3y_with_current_core']}；"
        f"reachable_200x={v['reachable_200x_3y_with_current_core']}）。"
    )
    lines.append("")
    lines.append("| 目標 | 需日複利 | 需年化 CAGR | 現核日率 | 邊抬倍數 | @$W33 要幾年 | 三年可達？ |")
    lines.append("|---|---:|---:|---:|---:|---:|:---:|")
    for row in v["rows"]:
        lines.append(
            f"| {row['target_multiple']:.0f}×／3y | "
            f"{row['required_daily_rate_pct']:.4f}%/日 | "
            f"{row['required_cagr_pct']:.1f}% | "
            f"{row['current_w33_daily_rate_pct']:.4f}%/日 | "
            f"{row['edge_lift_vs_w33']:.2f}× | "
            f"{row['years_at_w33_to_target']:.1f} | "
            f"{'Y' if row['reachable_with_current_core_in_3y'] else 'N'} |"
        )
    si = pack["size_invariant"]
    lines.append("")
    lines.append(
        f"Size-invariant 核對：種子 ${si['seed_a_usd']:,.0f} 同 ${si['seed_b_usd']:,.0f}"
        f" 喺同一日率下倍數 "
        f"{'一致' if si['multiples_match'] else '不一致'}"
        f"（{si['multiple_a']:.4f}×）；絕對終值當然唔同。"
    )
    return "\n".join(lines)

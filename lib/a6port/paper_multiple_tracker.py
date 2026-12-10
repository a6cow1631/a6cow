"""Paper compound path: seed → equity multiple vs W33 sealed day-rate.

Verification V3 from the three-year 100×–200× capability map:
  track paper book compounding from seed to multiple, compare against
  W33 sealed smooth equity day-rate 0.0846%/day. Accounting only —
  no new edge family, no fake leverage, ENABLE=false.

Expectation ≠ guarantee. success_claim_3y_100x=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence, Tuple

from a6port.equity_gap_accounting import (
    TRADING_DAYS_PER_YEAR,
    W33_SEED,
    W33_SEALED_DAILY_RATE,
)
from a6port.three_year_capability import (
    HORIZON_TRADING_DAYS,
    MULTIPLIERS,
    compound_multiple,
    daily_rate_for_multiple,
    edge_lift_needed,
)

# Dense checkpoints for seed→multiple path (trading days).
DEFAULT_CHECKPOINT_DAYS: Tuple[int, ...] = (
    0,
    21,
    63,
    126,
    252,
    504,
    756,
    1260,
    2520,
    5040,
    7560,
)

# Size-invariant seeds (same day-rate → same multiple).
DEFAULT_SEEDS: Tuple[float, ...] = (10_000.0, 100_000.0, 1_000_000.0)


@dataclass(frozen=True)
class MultiplePoint:
    day: int
    equity: float
    multiple: float
    implied_3y_multiple_at_rate: float
    gap_multiple_to_100x: float
    gap_multiple_to_200x: float
    gap_daily_rate_pp_to_100x: float
    gap_daily_rate_pp_to_200x: float
    hits_100x: bool
    hits_200x: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def track_seed_to_multiple(
    *,
    seed: float = W33_SEED,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    horizon_days: int = HORIZON_TRADING_DAYS,
    checkpoint_days: Sequence[int] = DEFAULT_CHECKPOINT_DAYS,
) -> Dict[str, Any]:
    """Compound equity at sealed day-rate; report multiple vs 100×/200× gaps."""
    if seed <= 0:
        raise ValueError("seed must be positive")
    if horizon_days < 0:
        raise ValueError("horizon_days must be non-negative")

    want = sorted({int(d) for d in checkpoint_days if 0 <= int(d) <= horizon_days})
    if horizon_days not in want:
        want.append(horizon_days)
        want.sort()

    need_100 = daily_rate_for_multiple(100.0, HORIZON_TRADING_DAYS)
    need_200 = daily_rate_for_multiple(200.0, HORIZON_TRADING_DAYS)
    implied_3y = compound_multiple(daily_rate, HORIZON_TRADING_DAYS)
    gap_pp_100 = (need_100 - daily_rate) * 100.0
    gap_pp_200 = (need_200 - daily_rate) * 100.0

    equity = float(seed)
    points: List[MultiplePoint] = []
    for day in range(0, horizon_days + 1):
        if day > 0:
            equity *= 1.0 + daily_rate
        if day not in want and day != horizon_days:
            continue
        mult = equity / seed
        pt = MultiplePoint(
            day=day,
            equity=round(equity, 6),
            multiple=round(mult, 8),
            implied_3y_multiple_at_rate=round(implied_3y, 8),
            gap_multiple_to_100x=round(100.0 - mult, 8),
            gap_multiple_to_200x=round(200.0 - mult, 8),
            gap_daily_rate_pp_to_100x=round(gap_pp_100, 6),
            gap_daily_rate_pp_to_200x=round(gap_pp_200, 6),
            hits_100x=mult + 1e-12 >= 100.0,
            hits_200x=mult + 1e-12 >= 200.0,
        )
        points.append(pt)

    final = points[-1]
    return {
        "mode": "paper_seed_to_multiple",
        "seed_usd": seed,
        "daily_rate": daily_rate,
        "daily_rate_pct": daily_rate * 100.0,
        "horizon_days": horizon_days,
        "final_equity_usd": final.equity,
        "final_multiple": final.multiple,
        "implied_3y_multiple_at_w33": round(implied_3y, 8),
        "hits_100x_within_horizon": final.hits_100x,
        "hits_200x_within_horizon": final.hits_200x,
        "checkpoints": [p.to_dict() for p in points],
        "ENABLE": False,
        "AllowSend": False,
        "fake_leverage_used": False,
        "edge_lift_pause": True,
        "success_claim_3y_100x": False,
        "note": (
            "Accounting path only: sealed equity day-rate compounds the book. "
            "EquityRiskScale / broker leverage must NOT inflate the day-rate."
        ),
    }


def size_invariant_paths(
    *,
    seeds: Sequence[float] = DEFAULT_SEEDS,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    horizon_days: int = HORIZON_TRADING_DAYS,
) -> Dict[str, Any]:
    """Same sealed day-rate → same multiple across seeds; absolute $ differ."""
    paths = [
        track_seed_to_multiple(
            seed=float(s), daily_rate=daily_rate, horizon_days=horizon_days
        )
        for s in seeds
    ]
    multiples = [p["final_multiple"] for p in paths]
    match = max(multiples) - min(multiples) < 1e-9
    dollars = [p["final_equity_usd"] for p in paths]
    return {
        "seeds_usd": [float(s) for s in seeds],
        "daily_rate": daily_rate,
        "horizon_days": horizon_days,
        "final_multiples": multiples,
        "final_equities_usd": dollars,
        "multiples_match": match,
        "absolute_dollars_differ": max(dollars) - min(dollars) > 1.0,
        "paths": paths,
    }


def days_to_target_multiple(
    target: float,
    *,
    daily_rate: float = W33_SEALED_DAILY_RATE,
    max_days: int = 50_000,
) -> Dict[str, Any]:
    """Trading days of sealed compounding to reach target multiple from 1×."""
    if target <= 1.0:
        return {
            "target_multiple": target,
            "daily_rate": daily_rate,
            "days": 0,
            "years_trading": 0.0,
            "reachable": True,
        }
    if daily_rate <= 0:
        return {
            "target_multiple": target,
            "daily_rate": daily_rate,
            "days": None,
            "years_trading": None,
            "reachable": False,
        }
    mult = 1.0
    for d in range(1, max_days + 1):
        mult *= 1.0 + daily_rate
        if mult + 1e-12 >= target:
            return {
                "target_multiple": target,
                "daily_rate": daily_rate,
                "days": d,
                "years_trading": round(d / TRADING_DAYS_PER_YEAR, 4),
                "reachable": True,
            }
    return {
        "target_multiple": target,
        "daily_rate": daily_rate,
        "days": None,
        "years_trading": None,
        "reachable": False,
        "max_days_searched": max_days,
    }


def build_paper_multiple_pack(
    *,
    seed: float = W33_SEED,
    daily_rate: float = W33_SEALED_DAILY_RATE,
) -> Dict[str, Any]:
    """Full V3 pack: 3y path + long path to 100×/200× + size-invariant check."""
    path_3y = track_seed_to_multiple(
        seed=seed,
        daily_rate=daily_rate,
        horizon_days=HORIZON_TRADING_DAYS,
        checkpoint_days=(0, 21, 63, 126, 252, 504, 756),
    )
    # Long enough to hit 200× @ W33 (~25 trading years ≈ 6300d; pad to 7560).
    path_long = track_seed_to_multiple(
        seed=seed,
        daily_rate=daily_rate,
        horizon_days=7560,
        checkpoint_days=DEFAULT_CHECKPOINT_DAYS,
    )
    si = size_invariant_paths(daily_rate=daily_rate, horizon_days=HORIZON_TRADING_DAYS)
    to_100 = days_to_target_multiple(100.0, daily_rate=daily_rate)
    to_200 = days_to_target_multiple(200.0, daily_rate=daily_rate)
    need_100 = daily_rate_for_multiple(100.0)
    need_200 = daily_rate_for_multiple(200.0)
    lift_100 = edge_lift_needed(need_100, daily_rate)
    lift_200 = edge_lift_needed(need_200, daily_rate)

    return {
        "claim_id": "PAPER_MULTIPLE_TRACKER_2026_12_10",
        "nature": "paper_seed_to_multiple_accounting",
        "ENABLE": False,
        "AllowSend": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
        "success_claim_3y_100x": False,
        "expectation_not_guarantee": True,
        "w33_needle": {
            "daily_rate": daily_rate,
            "daily_rate_pct": daily_rate * 100.0,
            "seed_usd": seed,
            "source": "W33 sealed smooth equity day-rate; cost×1.5; oil_mass=0",
        },
        "targets": {
            "multipliers": list(MULTIPLIERS),
            "required_daily_pct_100x": need_100 * 100.0,
            "required_daily_pct_200x": need_200 * 100.0,
            "edge_lift_vs_w33_100x": None if lift_100 is None else round(lift_100, 4),
            "edge_lift_vs_w33_200x": None if lift_200 is None else round(lift_200, 4),
        },
        "path_3y_756d": path_3y,
        "path_long_to_targets": path_long,
        "days_to_100x": to_100,
        "days_to_200x": to_200,
        "size_invariant": {
            "multiples_match": si["multiples_match"],
            "absolute_dollars_differ": si["absolute_dollars_differ"],
            "seeds_usd": si["seeds_usd"],
            "final_multiples": si["final_multiples"],
            "final_equities_usd": si["final_equities_usd"],
        },
        "size_invariant_paths": si["paths"],
        "verdict_zh": (
            f"@$W33 密封日率 {daily_rate * 100:.4f}%/日，種子 ${seed:,.0f} 三年"
            f"（756 交易日）紙倉倍數 ≈{path_3y['final_multiple']:.3f}×"
            f"（≠100×／200×）；到 100×／200× 約需 "
            f"{to_100.get('years_trading')}／{to_200.get('years_trading')} 交易年。"
            " Size-invariant 成立；禁假槓桿；唔攻邊；ENABLE=false。"
        ),
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "edge_lift_pause": True,
            "no_new_edge_families": True,
            "fake_leverage_used": False,
            "success_claim_3y_100x": False,
            "prod_mdd_hard_pct": 8.0,
        },
    }


def pack_as_markdown_tables(pack: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append(pack["verdict_zh"])
    lines.append("")
    w = pack["w33_needle"]
    lines.append(
        f"針：W33 **{w['daily_rate_pct']:.4f}%/日**；種子 **${w['seed_usd']:,.0f}**；"
        f"ENABLE={pack['ENABLE']}；AllowSend={pack['AllowSend']}；"
        f"fake_leverage={pack['fake_leverage_used']}；"
        f"success_claim_3y_100x={pack['success_claim_3y_100x']}。"
    )
    lines.append("")
    lines.append("### 三年路徑檢查點（種子→倍數）")
    lines.append("")
    lines.append("| 日 | 權益 | 倍數 | 距100× | 距200× | 到100×？ |")
    lines.append("|---:|---:|---:|---:|---:|:---:|")
    for row in pack["path_3y_756d"]["checkpoints"]:
        lines.append(
            f"| {row['day']} | ${row['equity']:,.2f} | {row['multiple']:.4f}× | "
            f"{row['gap_multiple_to_100x']:.2f}× | {row['gap_multiple_to_200x']:.2f}× | "
            f"{'Y' if row['hits_100x'] else 'N'} |"
        )
    lines.append("")
    lines.append("### Size-invariant（同日率、唔同種子）")
    lines.append("")
    si = pack["size_invariant"]
    lines.append("| 種子 | 三年終值 | 三年倍數 |")
    lines.append("|---:|---:|---:|")
    for seed, end, mult in zip(
        si["seeds_usd"], si["final_equities_usd"], si["final_multiples"]
    ):
        lines.append(f"| ${seed:,.0f} | ${end:,.2f} | {mult:.6f}× |")
    lines.append("")
    lines.append(
        f"multiples_match={si['multiples_match']}；"
        f"absolute_dollars_differ={si['absolute_dollars_differ']}。"
    )
    lines.append("")
    lines.append("### @$W33 到目標倍數")
    lines.append("")
    lines.append("| 目標 | 交易日 | 交易年 | reachable |")
    lines.append("|---:|---:|---:|:---:|")
    for key, label in (("days_to_100x", "100×"), ("days_to_200x", "200×")):
        r = pack[key]
        days = r.get("days")
        years = r.get("years_trading")
        lines.append(
            f"| {label} | {days if days is not None else '—'} | "
            f"{years if years is not None else '—'} | "
            f"{'Y' if r.get('reachable') else 'N'} |"
        )
    return "\n".join(lines)

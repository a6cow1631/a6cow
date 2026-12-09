"""
RESEARCH_ONLY — relaxed MDD 10k→100k / 3y theory scan (vectorized).

Uses locked G-11-14 five-line formal daily combo R (bootstrap) + disclosed
line E_R / trade counts / OOS corr. Scans MDD hard caps and risk/scale knobs.

Does NOT change production Portfolio MDD 8% gate.
Does NOT touch EA / LOCKFILE / EVENTS.
ENABLE stays false. Expectation ≠ guarantee.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Sequence, Tuple
from zoneinfo import ZoneInfo

import numpy as np

HK = ZoneInfo("Asia/Hong_Kong")
SEED_EQ = 10_000.0
TARGET = 100_000.0
TRADING_DAYS = 252 * 3
N_PATHS = 4000
MIN_SCALE = 0.50
STEP_PCT = 0.25
DELTA = 0.25

MDD_CAPS = (0.08, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40)
BASE_RISKS = (0.01, 0.015, 0.02, 0.03, 0.05)
MAX_SCALES = (3.0, 5.0, 8.0)
ER_MULTS = (1.0, 1.5, 2.0, 3.0, 5.0, 8.0)

SCENARIOS = (
    {"name": "optimistic", "mean_mult": 1.25, "vol_mult": 0.90, "shock_prob": 0.01, "shock_r": -1.2},
    {"name": "baseline", "mean_mult": 1.00, "vol_mult": 1.00, "shock_prob": 0.015, "shock_r": -1.5},
    {"name": "stress", "mean_mult": 0.55, "vol_mult": 1.35, "shock_prob": 0.035, "shock_r": -2.2},
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def derive_daily_r(equity_curve: Sequence[float], risk: float = 0.01) -> List[float]:
    out: List[float] = []
    for i in range(1, len(equity_curve)):
        prev = equity_curve[i - 1]
        if prev <= 0:
            continue
        out.append((equity_curve[i] / prev - 1.0) / risk)
    return out


def simulate_batch(
    daily_r: np.ndarray,
    *,
    scenario: Dict[str, float],
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
    n_paths: int,
    seed: int,
) -> Dict[str, float]:
    """Vectorized path loop over days; stop per-path on hard MDD."""
    rng = np.random.default_rng(seed)
    mdd_degrade = max(0.04, mdd_hard * 0.75)
    eq = np.full(n_paths, SEED_EQ, dtype=np.float64)
    peak = np.full(n_paths, SEED_EQ, dtype=np.float64)
    alive = np.ones(n_paths, dtype=bool)
    hit = np.zeros(n_paths, dtype=bool)
    max_mdd = np.zeros(n_paths, dtype=np.float64)
    hard = np.zeros(n_paths, dtype=bool)
    n_pool = len(daily_r)

    for _ in range(TRADING_DAYS):
        if not np.any(alive):
            break
        idx = rng.integers(0, n_pool, size=n_paths)
        r = daily_r[idx] * scenario["mean_mult"] * er_mult
        r += rng.normal(0.0, 0.15 * scenario["vol_mult"], size=n_paths)
        shock = rng.random(n_paths) < scenario["shock_prob"]
        r = r + shock * (scenario["shock_r"] * scenario["vol_mult"])

        mdd = np.where(peak > 0, np.maximum(0.0, (peak - eq) / peak), 0.0)
        max_mdd = np.maximum(max_mdd, mdd)
        stop_now = alive & (mdd >= mdd_hard)
        hard |= stop_now
        alive &= ~stop_now

        growth = np.maximum(0.0, eq / SEED_EQ - 1.0)
        steps = np.floor(growth / STEP_PCT + 1e-12).astype(np.int32)
        target = np.minimum(max_scale, np.maximum(MIN_SCALE, 1.0 + steps * DELTA))
        # MDD overlay
        scale = target.copy()
        in_band = (mdd >= mdd_degrade) & (mdd < mdd_hard)
        span = max(1e-9, mdd_hard - mdd_degrade)
        t = np.clip((mdd - mdd_degrade) / span, 0.0, 1.0)
        scale = np.where(in_band, target + (MIN_SCALE - target) * t, scale)
        scale = np.where(mdd >= mdd_hard, MIN_SCALE, scale)

        eff = base_risk * scale
        new_eq = eq * (1.0 + r * eff)
        bust = alive & (new_eq <= 0)
        new_eq = np.where(bust, 1.0, new_eq)
        hard |= bust
        alive &= ~bust

        eq = np.where(alive, new_eq, eq)
        peak = np.maximum(peak, eq)
        hit |= eq >= TARGET

    finals = eq
    return {
        "n_paths": float(n_paths),
        "p_hit_100k": float(np.mean(hit)),
        "p_hard_stop": float(np.mean(hard)),
        "final_p10": float(np.quantile(finals, 0.10)),
        "final_p50": float(np.quantile(finals, 0.50)),
        "final_p90": float(np.quantile(finals, 0.90)),
        "final_p95": float(np.quantile(finals, 0.95)),
        "final_mean": float(np.mean(finals)),
        "mdd_p50": float(np.quantile(max_mdd, 0.50)),
        "mdd_p90": float(np.quantile(max_mdd, 0.90)),
        "mdd_p95": float(np.quantile(max_mdd, 0.95)),
    }


def load_locked_proxy() -> Tuple[np.ndarray, Dict[str, object]]:
    root = Path(r"C:\workspace\a6cow\research\evidence")
    locked = root / "locked_champs_regate_2026_12_09"
    ledger_path = locked / "g_port" / "g_port_formal_ledger.json"
    combo_path = locked / "oos_combo" / "equal_weight_5line_locked_regate_combo.json"
    summary_path = locked / "locked_champs_regate_summary.json"

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))["ledger"]
    combo = json.loads(combo_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    daily_r = derive_daily_r(ledger["equity_curve_full"], 0.01)
    lines = []
    for row in summary["lines"]:
        line = json.loads(Path(row["path"]).read_text(encoding="utf-8"))
        n_is = line["result"]["n_is"]
        n_oos = row["n_oos"]
        lines.append(
            {
                "symbol": row["symbol_key"],
                "cell_id": row["cell_id"],
                "n_is": n_is,
                "n_oos": n_oos,
                "e_r_oos": row["e_r_net_stress_oos"],
                "e_r_is": line["result"]["e_r_is"],
                "trades_per_day_oos": n_oos / max(1, ledger["n_days_oos"]),
                "trades_per_day_is": n_is / max(1, ledger["n_days_is"]),
            }
        )

    meta = {
        "source": "locked_champs_regate_2026_12_09",
        "knobs_generation": summary["knobs_generation"],
        "ledger_path": str(ledger_path),
        "ledger_sha256": sha256_file(ledger_path),
        "combo_path": str(combo_path),
        "combo_sha256": sha256_file(combo_path),
        "summary_sha256": sha256_file(summary_path),
        "n_days": ledger["n_days"],
        "n_days_is": ledger["n_days_is"],
        "n_days_oos": ledger["n_days_oos"],
        "e_r_combo_daily_full": ledger["e_r_combo_daily_full"],
        "e_r_combo_daily_is": ledger["e_r_combo_daily_is"],
        "e_r_combo_daily_oos": ledger["e_r_combo_daily_oos"],
        "mdd_pct_formal_full": ledger["mdd_pct_formal_full"],
        "mdd_pct_formal_oos": ledger["mdd_pct_formal_oos"],
        "corr_oos": ledger["corr_oos"],
        "corr_max_abs_oos": ledger["corr_max_abs_oos"],
        "corr_max_pair_oos": ledger["corr_max_pair_oos"],
        "proxy_daily_r_n": len(daily_r),
        "proxy_daily_r_mean": statistics.fmean(daily_r),
        "proxy_daily_r_std": statistics.pstdev(daily_r),
        "lines": lines,
        "portfolio_trades_per_day_oos": sum(x["trades_per_day_oos"] for x in lines),
        "scheme": combo.get("scheme", "EQUAL_WEIGHT_1_OVER_5"),
        "note": "Bootstrap locked formal equity→R; RESEARCH_ONLY ≠ production MDD gate",
    }
    return np.asarray(daily_r, dtype=np.float64), meta


def first_principles(meta: Dict[str, object]) -> Dict[str, object]:
    need_total = TARGET / SEED_EQ
    need_daily_arith = need_total ** (1.0 / TRADING_DAYS) - 1.0
    e_r_oos = float(meta["e_r_combo_daily_oos"])
    e_r_full = float(meta["e_r_combo_daily_full"])
    return {
        "start": SEED_EQ,
        "target": TARGET,
        "multiple": need_total,
        "trading_days": TRADING_DAYS,
        "required_cagr_approx": need_total ** (1.0 / 3.0) - 1.0,
        "required_daily_arith_return": need_daily_arith,
        "locked_e_r_daily_oos": e_r_oos,
        "locked_e_r_daily_full": e_r_full,
        "required_base_risk_x_scale_at_oos_er": need_daily_arith / max(1e-9, e_r_oos),
        "required_base_risk_x_scale_at_full_er": need_daily_arith / max(1e-9, e_r_full),
        "required_daily_er_at_risk1_scale3": need_daily_arith / (0.01 * 3.0),
        "required_daily_er_at_risk2_scale5": need_daily_arith / (0.02 * 5.0),
        "interpretation": (
            "10×/3y needs ~0.305%/day. At locked OOS E_R≈0.040, need base_risk×scale≈0.076 "
            "with no hard-stop drag; or keep risk1%/scale3 and need durable daily E_R≈0.102."
        ),
    }


def run_cell(daily_r: np.ndarray, scenario: Dict, mdd_hard: float, base_risk: float,
             max_scale: float, er_mult: float, seed: int) -> Dict[str, object]:
    summary = simulate_batch(
        daily_r,
        scenario=scenario,
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_mult,
        n_paths=N_PATHS,
        seed=seed,
    )
    return {
        "scenario": scenario["name"],
        "mdd_hard": mdd_hard,
        "base_risk": base_risk,
        "max_scale": max_scale,
        "er_mult": er_mult,
        "summary": summary,
    }


def pick_milestones(rows: List[Dict[str, object]]) -> Dict[str, object]:
    bas = [r for r in rows if r["scenario"] == "baseline" and abs(r["er_mult"] - 1.0) < 1e-9]
    prod_like = [
        r for r in bas if abs(r["base_risk"] - 0.01) < 1e-9 and abs(r["max_scale"] - 3.0) < 1e-9
    ]

    def first_ge(subset, thr):
        for r in sorted(subset, key=lambda x: x["mdd_hard"]):
            if r["summary"]["p_hit_100k"] >= thr:
                return {
                    "mdd_hard": r["mdd_hard"],
                    "p_hit_100k": r["summary"]["p_hit_100k"],
                    "final_p50": r["summary"]["final_p50"],
                    "final_p90": r["summary"]["final_p90"],
                    "base_risk": r["base_risk"],
                    "max_scale": r["max_scale"],
                    "er_mult": r["er_mult"],
                }
        return None

    # Across all baseline er=1 (any risk/scale): first MDD with p>=thresholds
    best_by_mdd = {}
    for r in bas:
        m = r["mdd_hard"]
        if m not in best_by_mdd or r["summary"]["p_hit_100k"] > best_by_mdd[m]["summary"]["p_hit_100k"]:
            best_by_mdd[m] = r
    best_list = [best_by_mdd[m] for m in sorted(best_by_mdd)]

    er_need = {}
    for er in ER_MULTS:
        subset = [
            r
            for r in rows
            if r["scenario"] == "baseline"
            and abs(r["er_mult"] - er) < 1e-9
            and abs(r["base_risk"] - 0.01) < 1e-9
            and abs(r["max_scale"] - 3.0) < 1e-9
        ]
        er_need[f"er_mult_{er:g}"] = first_ge(subset, 0.10)

    # Also: at each er_mult, min conditions with ANY risk/scale for p>=0.1
    er_any = {}
    for er in ER_MULTS:
        subset = [r for r in rows if r["scenario"] == "baseline" and abs(r["er_mult"] - er) < 1e-9]
        # prefer lower MDD, then lower risk*scale
        ranked = sorted(
            subset,
            key=lambda x: (
                0 if x["summary"]["p_hit_100k"] >= 0.10 else 1,
                x["mdd_hard"],
                x["base_risk"] * x["max_scale"],
            ),
        )
        hit = None
        for r in ranked:
            if r["summary"]["p_hit_100k"] >= 0.10:
                hit = {
                    "mdd_hard": r["mdd_hard"],
                    "base_risk": r["base_risk"],
                    "max_scale": r["max_scale"],
                    "er_mult": r["er_mult"],
                    "p_hit_100k": r["summary"]["p_hit_100k"],
                    "final_p50": r["summary"]["final_p50"],
                    "final_p90": r["summary"]["final_p90"],
                }
                break
        er_any[f"er_mult_{er:g}"] = hit

    return {
        "prod_like_risk1pct_scale3_er1": {
            "first_mdd_p_ge_1pct": first_ge(prod_like, 0.01),
            "first_mdd_p_ge_10pct": first_ge(prod_like, 0.10),
            "first_mdd_p_ge_50pct": first_ge(prod_like, 0.50),
        },
        "any_risk_scale_er1": {
            "first_mdd_p_ge_1pct": first_ge(best_list, 0.01),
            "first_mdd_p_ge_10pct": first_ge(best_list, 0.10),
            "first_mdd_p_ge_50pct": first_ge(best_list, 0.50),
        },
        "min_mdd_for_p10_at_risk1_scale3_by_er_mult": er_need,
        "min_conditions_for_p10_any_risk_scale_by_er_mult": er_any,
    }


def main() -> Path:
    daily_r, meta = load_locked_proxy()
    oos_mean = float(meta["e_r_combo_daily_oos"])
    blended = np.concatenate([daily_r, np.full(max(1, len(daily_r) // 10), oos_mean)])

    out_dir = Path(r"C:\workspace\a6cow\research\evidence\relaxed_mdd_100k_theory_2026_12_09")
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, object]] = []
    seed = 20261209

    # Compact: all scenarios × MDD @ risk1/scale3/er1
    for sc in SCENARIOS:
        for mdd in MDD_CAPS:
            seed += 1
            rows.append(run_cell(blended, sc, mdd, 0.01, 3.0, 1.0, seed))

    # Primary: baseline × MDD × risk × scale @ er1
    for mdd in MDD_CAPS:
        for risk in BASE_RISKS:
            for mx in MAX_SCALES:
                seed += 1
                rows.append(run_cell(blended, SCENARIOS[1], mdd, risk, mx, 1.0, seed))

    # Theory: baseline × MDD × risk{1,2%} × scale{3,5} × er_mult
    for mdd in MDD_CAPS:
        for risk in (0.01, 0.02):
            for mx in (3.0, 5.0):
                for er in ER_MULTS:
                    seed += 1
                    rows.append(run_cell(blended, SCENARIOS[1], mdd, risk, mx, er, seed))

    milestones = pick_milestones(rows)
    fp = first_principles(meta)

    compact = []
    for r in rows:
        if (
            r["scenario"] == "baseline"
            and abs(r["er_mult"] - 1.0) < 1e-9
            and abs(r["base_risk"] - 0.01) < 1e-9
            and abs(r["max_scale"] - 3.0) < 1e-9
        ):
            s = r["summary"]
            compact.append(
                {
                    "mdd_hard": r["mdd_hard"],
                    "p_hit_100k": s["p_hit_100k"],
                    "final_p50": s["final_p50"],
                    "final_p90": s["final_p90"],
                    "p_hard_stop": s["p_hard_stop"],
                    "mdd_p90": s["mdd_p90"],
                }
            )
    # dedupe (compact+primary overlap)
    seen = set()
    compact_u = []
    for c in sorted(compact, key=lambda x: x["mdd_hard"]):
        k = c["mdd_hard"]
        if k in seen:
            continue
        seen.add(k)
        compact_u.append(c)

    aggressive = []
    for m in MDD_CAPS:
        cands = [
            r
            for r in rows
            if r["scenario"] == "baseline"
            and abs(r["mdd_hard"] - m) < 1e-12
            and abs(r["er_mult"] - 1.0) < 1e-9
        ]
        best = max(cands, key=lambda x: x["summary"]["p_hit_100k"])
        aggressive.append(
            {
                "mdd_hard": m,
                "base_risk": best["base_risk"],
                "max_scale": best["max_scale"],
                "p_hit_100k": best["summary"]["p_hit_100k"],
                "final_p50": best["summary"]["final_p50"],
                "final_p90": best["summary"]["final_p90"],
                "p_hard_stop": best["summary"]["p_hard_stop"],
            }
        )

    # Minimum condition pack for docs
    min_pack = {
        "goal": "10k→100k in ~3y (756 trading days)",
        "production_gate": "Portfolio MDD 8% HARD — UNCHANGED; this pack is RESEARCH_ONLY",
        "locked_e_r_daily_oos": meta["e_r_combo_daily_oos"],
        "locked_e_r_daily_full": meta["e_r_combo_daily_full"],
        "first_principles": fp,
        "monte_carlo_milestones": milestones,
        "verdict_lines": [],
    }

    ts = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "tag": "RELAXED_MDD_100K_THEORY",
        "ts_hk": ts,
        "tz": "Asia/Hong_Kong",
        "kind": "RESEARCH_ONLY_COARSE_MONTE_CARLO",
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_not_guarantee": True,
        "ENABLE": False,
        "AllowSend": False,
        "EA_LOCKFILE_EVENTS_untouched": True,
        "model": "risk_fraction_x_equity_NOT_broker_leverage",
        "seed_equity": SEED_EQ,
        "target_equity": TARGET,
        "trading_days": TRADING_DAYS,
        "n_paths_per_cell": N_PATHS,
        "min_scale": MIN_SCALE,
        "step_pct": STEP_PCT,
        "delta": DELTA,
        "mdd_caps_scanned": list(MDD_CAPS),
        "base_risks_scanned": list(BASE_RISKS),
        "max_scales_scanned": list(MAX_SCALES),
        "er_mults_scanned": list(ER_MULTS),
        "proxy": meta,
        "first_principles": fp,
        "compact_baseline_risk1_scale3": compact_u,
        "aggressive_best_per_mdd_baseline_er1": aggressive,
        "milestones": milestones,
        "minimum_conditions_pack": min_pack,
        "grid_n_rows": len(rows),
        "grid": rows,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8% 硬閘",
            "極粗 Monte Carlo；bootstrap 鎖定日 R ≠ 未來分佈",
            "放寬 MDD／抬 risk／抬 E_R 只係理論掃描；唔 ENABLE",
            "未建模成本漂移、流動性、跳空、強平、行為干預",
            "expectation ≠ guarantee",
            "理論成功先決定等完／延長 Demo；Demo 兩週繼續擺住",
        ],
    }

    # Fill verdict lines after we have numbers
    v = []
    pl = milestones["prod_like_risk1pct_scale3_er1"]
    anyr = milestones["any_risk_scale_er1"]
    if pl["first_mdd_p_ge_10pct"] is None and anyr["first_mdd_p_ge_10pct"] is None:
        v.append(
            "以鎖定日 E_R（er_mult=1）為準：即使放寬 MDD 至 40% 並抬 risk/scale，"
            "粗模擬仍難穩達 P(≥100k)≥10%——單靠放寬 MDD 唔夠，要更高持久 E_R。"
        )
    elif pl["first_mdd_p_ge_10pct"] is not None:
        x = pl["first_mdd_p_ge_10pct"]
        v.append(
            f"生產樣 knobs（risk1%/scale≤3、er=1）：要 P(≥100k)≥10% 至少 MDD≈{x['mdd_hard']:.0%} "
            f"（P={x['p_hit_100k']:.3f}；p50≈{x['final_p50']:.0f}；p90≈{x['final_p90']:.0f}）。"
        )
    else:
        x = anyr["first_mdd_p_ge_10pct"]
        v.append(
            f"er_mult=1：risk1%/scale3 仍唔夠；抬 risk/scale 後最早約 MDD≈{x['mdd_hard']:.0%} "
            f"先見 P≥10%（risk={x['base_risk']:.3f} scale≤{x['max_scale']:.0f}；P={x['p_hit_100k']:.3f}）。"
        )
    # E_R lever
    for er in (2.0, 3.0, 5.0):
        hit = milestones["min_mdd_for_p10_at_risk1_scale3_by_er_mult"].get(f"er_mult_{er:g}")
        if hit:
            v.append(
                f"若持久日 E_R ≈ 鎖定×{er:g}（~{float(meta['e_r_combo_daily_oos'])*er:.3f}）"
                f"＋risk1%/scale3：約 MDD≥{hit['mdd_hard']:.0%} 先有 P≥10%。"
            )
            break
    else:
        hit5 = milestones["min_conditions_for_p10_any_risk_scale_by_er_mult"].get("er_mult_5")
        if hit5:
            v.append(
                f"E_R×5 下最早可行格：MDD≥{hit5['mdd_hard']:.0%} risk={hit5['base_risk']} "
                f"scale≤{hit5['max_scale']} P={hit5['p_hit_100k']:.3f}。"
            )
        else:
            v.append("即使 E_R×5＋抬 risk/scale，掃描內仍未必達 P≥10%——要再檢路徑模型或更高槓桿／更長時間。")
    payload["minimum_conditions_pack"]["verdict_lines"] = v

    out_path = out_dir / "relaxed_mdd_100k_theory_scan.json"
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    out_path.write_text(text + "\n", encoding="utf-8")
    (out_dir / "relaxed_mdd_100k_theory_scan.json.sha256").write_text(
        hashlib.sha256(text.encode("utf-8")).hexdigest() + "\n", encoding="utf-8"
    )

    slim = {
        k: payload[k]
        for k in (
            "tag",
            "ts_hk",
            "RESEARCH_ONLY",
            "production_mdd_gate_unchanged",
            "ENABLE",
            "proxy",
            "first_principles",
            "compact_baseline_risk1_scale3",
            "aggressive_best_per_mdd_baseline_er1",
            "milestones",
            "minimum_conditions_pack",
            "honesty",
        )
    }
    slim_path = out_dir / "relaxed_mdd_100k_theory_summary.json"
    slim_text = json.dumps(slim, ensure_ascii=False, indent=2)
    slim_path.write_text(slim_text + "\n", encoding="utf-8")
    (out_dir / "relaxed_mdd_100k_theory_summary.json.sha256").write_text(
        hashlib.sha256(slim_text.encode("utf-8")).hexdigest() + "\n", encoding="utf-8"
    )

    print("RESEARCH_ONLY scan done")
    for row in compact_u:
        print(
            f"  MDD {row['mdd_hard']:.0%}  P100k={row['p_hit_100k']:.3f} "
            f"p50={row['final_p50']:.0f} p90={row['final_p90']:.0f}"
        )
    print("aggressive:")
    for row in aggressive:
        print(
            f"  MDD {row['mdd_hard']:.0%} risk={row['base_risk']} scale={row['max_scale']} "
            f"P={row['p_hit_100k']:.3f} p50={row['final_p50']:.0f} p90={row['final_p90']:.0f}"
        )
    print("milestones:", json.dumps(milestones, ensure_ascii=False)[:1200])
    print("verdict:", v)
    print("wrote", out_path)
    return out_path


if __name__ == "__main__":
    main()

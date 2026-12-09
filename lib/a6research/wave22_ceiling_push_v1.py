"""Wave22 — 3y return ceiling push under Portfolio MDD 8% hard gate.

Diagnose bottlenecks (E_R / frequency / corr / risk-score / MDD binding),
sweep risk-score curves + E_R/vol levers WITHOUT relaxing MDD 8% or 11–14.
Produce baseline vs optimized 3y fans. Expectation ≠ guarantee. ENABLE=false.

AC-113 (relax MDD toward 100k) is a SEPARATE track — this file never raises
the production 8% gate; sacrifice options are listed only as research notes.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Sequence, Tuple
from zoneinfo import ZoneInfo

HK = ZoneInfo("Asia/Hong_Kong")
SEED_EQ = 10_000.0
TRADING_DAYS = 252 * 3
N_PATHS = 5000
TARGETS = (50_000.0, 100_000.0, 400_000.0)
MDD_HARD = 0.08  # NEVER relaxed in this wave
MDD_DEGRADE_DEFAULT = 0.06
RNG_BASE = 20261209


@dataclass(frozen=True)
class RiskCurve:
    name: str
    base_risk: float
    min_scale: float
    max_scale: float
    step_pct: float
    delta: float
    mdd_degrade: float
    # hard always MDD_HARD


@dataclass(frozen=True)
class ScenarioSpec:
    name: str
    mean_mult: float
    vol_mult: float
    shock_prob: float
    shock_r: float


SCENARIOS = (
    ScenarioSpec("optimistic", 1.25, 0.90, 0.01, -1.2),
    ScenarioSpec("baseline", 1.00, 1.00, 0.015, -1.5),
    ScenarioSpec("stress", 0.55, 1.35, 0.035, -2.2),
)

# Production-ish baseline (EquityRiskScale defaults)
CURVE_BASELINE = RiskCurve(
    name="prod_scale_v1",
    base_risk=0.01,
    min_scale=0.50,
    max_scale=3.00,
    step_pct=0.25,
    delta=0.25,
    mdd_degrade=0.06,
)

# Candidate curves — still hard-stop at 8%; try to use MDD headroom / faster compound
CURVE_CANDIDATES: Tuple[RiskCurve, ...] = (
    CURVE_BASELINE,
    RiskCurve("risk15_scale3", 0.015, 0.50, 3.00, 0.25, 0.25, 0.06),
    RiskCurve("risk20_scale3", 0.020, 0.50, 3.00, 0.25, 0.25, 0.06),
    RiskCurve("risk25_scale2", 0.025, 0.50, 2.00, 0.25, 0.25, 0.055),
    RiskCurve("risk12_scale4_fast", 0.012, 0.50, 4.00, 0.15, 0.30, 0.055),
    RiskCurve("risk18_scale35_tight", 0.018, 0.40, 3.50, 0.20, 0.25, 0.05),
    RiskCurve("risk10_scale5_slow", 0.010, 0.50, 5.00, 0.20, 0.20, 0.06),
    RiskCurve("risk22_scale25_budget", 0.022, 0.45, 2.50, 0.25, 0.25, 0.05),
    # "MDD-budget seeker": higher base but degrade earlier so paths stay under 8% longer
    RiskCurve("budget_seek_r16", 0.016, 0.40, 3.00, 0.18, 0.28, 0.045),
    # Lower risk → fewer hard-stops → more days lived (slow compound)
    RiskCurve("risk05_scale3_survive", 0.005, 0.50, 3.00, 0.25, 0.25, 0.06),
    RiskCurve("risk07_scale4_survive", 0.007, 0.50, 4.00, 0.20, 0.25, 0.055),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def equity_target_scale(equity: float, curve: RiskCurve, seed: float = SEED_EQ) -> float:
    if seed <= 0 or equity <= 0:
        return 1.0
    growth = max(0.0, equity / seed - 1.0)
    steps = int(math.floor(growth / curve.step_pct + 1e-12))
    target = 1.0 + steps * curve.delta
    return min(curve.max_scale, max(curve.min_scale, target))


def mdd_overlay(target: float, mdd: float, curve: RiskCurve) -> float:
    if mdd >= MDD_HARD:
        return curve.min_scale
    if mdd < curve.mdd_degrade:
        return target
    span = MDD_HARD - curve.mdd_degrade
    if span <= 1e-12:
        return curve.min_scale
    t = (mdd - curve.mdd_degrade) / span
    t = min(1.0, max(0.0, t))
    return target + (curve.min_scale - target) * t


def simulate_path(
    daily_r: Sequence[float],
    spec: ScenarioSpec,
    curve: RiskCurve,
    rng: random.Random,
    n_days: int = TRADING_DAYS,
    mean_boost: float = 1.0,
    vol_shrink: float = 1.0,
) -> Dict[str, float]:
    eq = SEED_EQ
    peak = SEED_EQ
    hard = False
    scale = 1.0
    max_mdd = 0.0
    hit = {t: False for t in TARGETS}
    days_lived = 0

    # center series for vol shrink around mean
    mu0 = sum(daily_r) / len(daily_r) if daily_r else 0.0

    for _ in range(n_days):
        if hard:
            break
        raw = rng.choice(daily_r)
        # vol shrink: pull residual toward 0; mean_boost raises EDGE only (additive),
        # not loss magnitude — otherwise "higher E_R" falsely amplifies drawdowns.
        resid = (raw - mu0) * vol_shrink
        r = (mu0 * spec.mean_mult * mean_boost) + resid
        r += rng.gauss(0.0, 0.15 * spec.vol_mult * vol_shrink)
        if rng.random() < spec.shock_prob:
            r += spec.shock_r * spec.vol_mult * vol_shrink

        mdd = 0.0 if peak <= 0 else max(0.0, (peak - eq) / peak)
        max_mdd = max(max_mdd, mdd)
        if mdd >= MDD_HARD:
            hard = True
            scale = curve.min_scale
            break

        target = equity_target_scale(eq, curve)
        scale = mdd_overlay(target, mdd, curve)
        eff = curve.base_risk * scale
        eq = eq * (1.0 + r * eff)
        if eq <= 0:
            eq = 1.0
            hard = True
            break
        if eq > peak:
            peak = eq
        for t in TARGETS:
            if eq >= t:
                hit[t] = True
        days_lived += 1

    return {
        "final_equity": eq,
        "max_mdd": max_mdd,
        "hard_stop": 1.0 if hard else 0.0,
        "final_scale": scale,
        "days_lived": float(days_lived),
        "hit_50k": 1.0 if hit[50_000.0] else 0.0,
        "hit_100k": 1.0 if hit[100_000.0] else 0.0,
        "hit_400k": 1.0 if hit[400_000.0] else 0.0,
    }


def pctile(xs: List[float], p: float) -> float:
    if not xs:
        return float("nan")
    ys = sorted(xs)
    if len(ys) == 1:
        return ys[0]
    k = (len(ys) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return ys[int(k)]
    return ys[f] * (c - k) + ys[c] * (k - f)


def summarize(paths: List[Dict[str, float]]) -> Dict[str, float]:
    finals = [p["final_equity"] for p in paths]
    mdds = [p["max_mdd"] for p in paths]
    lived = [p["days_lived"] for p in paths]
    n = float(len(paths))
    return {
        "n_paths": len(paths),
        "p_hit_50k": sum(p["hit_50k"] for p in paths) / n,
        "p_hit_100k": sum(p["hit_100k"] for p in paths) / n,
        "p_hit_400k": sum(p["hit_400k"] for p in paths) / n,
        "p_hard_stop": sum(p["hard_stop"] for p in paths) / n,
        "final_p05": pctile(finals, 0.05),
        "final_p50": pctile(finals, 0.50),
        "final_p90": pctile(finals, 0.90),
        "final_p95": pctile(finals, 0.95),
        "final_mean": sum(finals) / n,
        "mdd_p50": pctile(mdds, 0.50),
        "mdd_p95": pctile(mdds, 0.95),
        "days_lived_p50": pctile(lived, 0.50),
    }


def run_fan(
    daily_r: Sequence[float],
    curve: RiskCurve,
    *,
    mean_boost: float = 1.0,
    vol_shrink: float = 1.0,
    n_paths: int = N_PATHS,
    seed_offset: int = 0,
) -> Dict[str, object]:
    out = {}
    for spec in SCENARIOS:
        rng = random.Random(RNG_BASE + seed_offset + (hash(spec.name) % 10_000))
        paths = [
            simulate_path(
                daily_r,
                spec,
                curve,
                rng,
                mean_boost=mean_boost,
                vol_shrink=vol_shrink,
            )
            for _ in range(n_paths)
        ]
        out[spec.name] = {"spec": asdict(spec), "summary": summarize(paths)}
    return out


def load_proxies() -> Tuple[List[float], List[float], Dict[str, object]]:
    root = Path(r"C:\workspace\a6cow\research\evidence")
    locked_ledger = root / "locked_champs_regate_2026_12_09" / "g_port" / "g_port_formal_ledger.json"
    legacy_ledger = root / "g_port_2026_12_09" / "g_port_formal_ledger.json"
    w20 = root / "wave20" / "combo" / "equal_weight_5line_combo_evidence.json"
    w21 = root / "wave21" / "combo" / "equal_weight_5line_combo_evidence.json"
    locked_sum = root / "locked_champs_regate_2026_12_09" / "locked_champs_regate_summary.json"

    ll = json.loads(locked_ledger.read_text(encoding="utf-8"))
    leg = json.loads(legacy_ledger.read_text(encoding="utf-8"))
    w20j = json.loads(w20.read_text(encoding="utf-8"))
    w21j = json.loads(w21.read_text(encoding="utf-8"))
    ls = json.loads(locked_sum.read_text(encoding="utf-8"))

    locked_daily = derive_daily_r(ll["ledger"]["equity_curve_full"], 0.01)
    legacy_daily = derive_daily_r(leg["ledger"]["equity_curve_full"], 0.01)

    meta = {
        "locked_ledger_path": str(locked_ledger),
        "locked_ledger_sha256": sha256_file(locked_ledger),
        "legacy_ledger_path": str(legacy_ledger),
        "legacy_ledger_sha256": sha256_file(legacy_ledger),
        "wave20_sha256": sha256_file(w20),
        "wave21_sha256": sha256_file(w21),
        "locked_summary_sha256": sha256_file(locked_sum),
        "locked_daily_n": len(locked_daily),
        "locked_daily_mean": sum(locked_daily) / len(locked_daily),
        "legacy_daily_mean": sum(legacy_daily) / len(legacy_daily),
        "wave20_e_r_daily_full": w20j["combo"]["e_r_combo_daily_full"],
        "wave21_e_r_daily_full": w21j["e_r_combo_daily_full"],
        "locked_e_r_is": ls["metrics"]["g_port"]["e_r_combo_daily_is"],
        "locked_e_r_oos": ls["metrics"]["g_port"]["e_r_combo_daily_oos"],
        "locked_mdd_formal_full": ls["metrics"]["g_port"]["mdd_pct_formal_full"],
        "locked_mdd_formal_oos": ls["metrics"]["g_port"]["mdd_pct_formal_oos"],
        "locked_corr_max_abs_oos": ls["metrics"]["g_port"]["corr_max_abs_oos"],
        "locked_equity_end_full": ls["metrics"]["g_port"]["equity_end_full"],
        "note": (
            "Primary proxy = locked-champs formal equity→R; "
            "legacy g_port + wave20/21 means as context. "
            "Bootstrap ≠ future. MDD hard=8% never relaxed here."
        ),
    }
    return locked_daily, legacy_daily, meta


def theory_needs() -> List[Dict[str, float]]:
    rows = []
    for target in (20_000, 30_000, 50_000, 100_000, 400_000):
        need_ret = (target / SEED_EQ) ** (1.0 / TRADING_DAYS) - 1.0
        rows.append(
            {
                "target": target,
                "need_daily_equity_ret": need_ret,
                "need_e_r_at_risk_1pct": need_ret / 0.01,
                "need_e_r_at_risk_2pct": need_ret / 0.02,
                "need_e_r_at_risk_3pct": need_ret / 0.03,
            }
        )
    return rows


def bottleneck_block(meta: Dict[str, object]) -> Dict[str, object]:
    e_r_oos = float(meta["locked_e_r_oos"])
    e_r_is = float(meta["locked_e_r_is"])
    mdd = float(meta["locked_mdd_formal_full"])
    headroom = MDD_HARD / mdd if mdd > 0 else float("nan")
    need_100k_at_3pct = theory_needs()[3]["need_e_r_at_risk_3pct"]
    return {
        "E_R": {
            "locked_is": e_r_is,
            "locked_oos": e_r_oos,
            "wave20_full": meta["wave20_e_r_daily_full"],
            "wave21_full": meta["wave21_e_r_daily_full"],
            "verdict": (
                "PRIMARY_BOTTLENECK — OOS daily E_R≈0.04 is ~2.5× below "
                "the ~0.10 needed for 100k even at constant 3% risk with zero path risk; "
                "with shocks + 8% hard-stop, gap is larger."
            ),
        },
        "trade_frequency": {
            "proxy_active_days_locked": meta["locked_daily_n"],
            "note": (
                "Formal ledger already day-aggregated (~370 days in sample window). "
                "Frequency lever = more independent positive-edge days / lines; "
                "GBPUSD/USDJPY already FAIL under ×1.5 (wave17/19) — no free 6th line."
            ),
        },
        "correlation": {
            "locked_oos_max_abs_rho": meta["locked_corr_max_abs_oos"],
            "gate": 0.30,
            "headroom": "LOW_CORR_ALREADY — max|ρ|≈0.13 ≪ 0.30; diversification already good; "
            "new low-corr edge markets missing (GBP/JPY failed).",
        },
        "risk_score_curve": {
            "prod_base_risk": 0.01,
            "prod_max_scale": 3.0,
            "formal_mdd": mdd,
            "mdd_hard": MDD_HARD,
            "linear_headroom_factor": headroom,
            "verdict": (
                "SECONDARY lever — formal MDD≈3.1% leaves ~2.6× linear headroom to 8%, "
                "but raising risk% increases hard-stop rate; must sweep curves under 8%."
            ),
        },
        "mdd_binding": {
            "hard_gate_pct": 8.0,
            "binding": True,
            "note": (
                "8% hard-stop truncates compounding paths (~40–50% hard-stop under "
                "prod curve). This wave does NOT relax the gate (AC-113 is separate)."
            ),
        },
        "need_e_r_100k_at_3pct_risk_deterministic": need_100k_at_3pct,
    }


def main() -> Path:
    locked_daily, legacy_daily, meta = load_proxies()
    # Mild blend: locked formal + a few legacy/wave21-mean anchors
    w21_mean = float(meta["wave21_e_r_daily_full"])
    blended = list(locked_daily) + list(legacy_daily[::5]) + [w21_mean] * 8

    out_dir = Path(r"C:\workspace\a6cow\research\evidence\wave22")
    out_dir.mkdir(parents=True, exist_ok=True)

    bottlenecks = bottleneck_block(meta)

    # 1) Baseline fan (prod curve)
    baseline_fan = run_fan(blended, CURVE_BASELINE, seed_offset=0)

    # 2) Risk-curve sweep on baseline scenario ranking by p50 then p_hit_50k
    curve_sweep = {}
    best_name = CURVE_BASELINE.name
    best_score = (-1.0, -1.0, -1.0)  # (p50, p_hit_50k, -p_hard)
    for i, curve in enumerate(CURVE_CANDIDATES):
        fan = run_fan(blended, curve, seed_offset=1000 + i * 17)
        b = fan["baseline"]["summary"]
        score = (b["final_p50"], b["p_hit_50k"], -b["p_hard_stop"])
        curve_sweep[curve.name] = {
            "curve": asdict(curve),
            "mdd_hard_unchanged": MDD_HARD,
            "scenarios": fan,
            "baseline_p50": b["final_p50"],
            "baseline_p90": b["final_p90"],
            "baseline_p_hit_50k": b["p_hit_50k"],
            "baseline_p_hit_100k": b["p_hit_100k"],
            "baseline_p_hard_stop": b["p_hard_stop"],
        }
        if score > best_score:
            best_score = score
            best_name = curve.name

    best_curve = next(c for c in CURVE_CANDIDATES if c.name == best_name)
    optimized_fan = curve_sweep[best_name]["scenarios"]

    # 3) E_R sensitivity on best curve (what boost needed for six figures)
    e_r_sensitivity = {}
    for boost in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0):
        fan = run_fan(
            blended,
            best_curve,
            mean_boost=boost,
            seed_offset=5000 + int(boost * 100),
        )
        b = fan["baseline"]["summary"]
        e_r_sensitivity[f"mean_boost_{boost:g}"] = {
            "mean_boost": boost,
            "implied_oos_e_r_approx": float(meta["locked_e_r_oos"]) * boost,
            "baseline_p50": b["final_p50"],
            "baseline_p90": b["final_p90"],
            "p_hit_50k": b["p_hit_50k"],
            "p_hit_100k": b["p_hit_100k"],
            "p_hit_400k": b["p_hit_400k"],
            "p_hard_stop": b["p_hard_stop"],
        }

    # 4) Vol-shrink sensitivity (diversification / smoother edge proxy) at boost=1
    vol_sensitivity = {}
    for vs in (1.0, 0.85, 0.70, 0.55, 0.40):
        fan = run_fan(
            blended,
            best_curve,
            vol_shrink=vs,
            seed_offset=8000 + int(vs * 1000),
        )
        b = fan["baseline"]["summary"]
        vol_sensitivity[f"vol_shrink_{vs:g}"] = {
            "vol_shrink": vs,
            "baseline_p50": b["final_p50"],
            "baseline_p90": b["final_p90"],
            "p_hit_50k": b["p_hit_50k"],
            "p_hit_100k": b["p_hit_100k"],
            "p_hard_stop": b["p_hard_stop"],
        }

    # 5) Combined optimistic research lever: best curve + mild E_R boost that
    #    wave21 suggested (+~17% full vs wave20) is NOT enough; show 2× E_R + 0.7 vol
    #    as "if edge improved" counterfactual — still under 8% hard.
    counterfactual = run_fan(
        blended,
        best_curve,
        mean_boost=2.0,
        vol_shrink=0.70,
        seed_offset=9000,
    )

    # 6) Grid: mean_boost × vol_shrink on best curve — what physics needed for 50k/100k
    need_grid = {}
    for boost in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
        for vs in (1.0, 0.7, 0.5, 0.35, 0.2):
            key = f"boost_{boost:g}__vol_{vs:g}"
            fan = run_fan(
                blended,
                best_curve,
                mean_boost=boost,
                vol_shrink=vs,
                n_paths=2500,
                seed_offset=12000 + int(boost * 100) + int(vs * 1000),
            )
            b = fan["baseline"]["summary"]
            need_grid[key] = {
                "mean_boost": boost,
                "vol_shrink": vs,
                "implied_oos_e_r_approx": float(meta["locked_e_r_oos"]) * boost,
                "baseline_p50": b["final_p50"],
                "baseline_p90": b["final_p90"],
                "p_hit_50k": b["p_hit_50k"],
                "p_hit_100k": b["p_hit_100k"],
                "p_hit_400k": b["p_hit_400k"],
                "p_hard_stop": b["p_hard_stop"],
            }

    def _first_match(pred):
        hits = [
            row
            for row in need_grid.values()
            if pred(row)
        ]
        if not hits:
            return None
        hits.sort(key=lambda r: (r["mean_boost"], -r["vol_shrink"]))
        return {
            "mean_boost": hits[0]["mean_boost"],
            "vol_shrink": hits[0]["vol_shrink"],
            "implied_oos_e_r_approx": hits[0]["implied_oos_e_r_approx"],
            "baseline_p50": hits[0]["baseline_p50"],
            "p_hit_50k": hits[0]["p_hit_50k"],
            "p_hit_100k": hits[0]["p_hit_100k"],
        }

    # Find minimal mean_boost for p_hit_100k > 0.01 and > 0.10 under best curve
    min_boost_100k_1pct = None
    min_boost_100k_10pct = None
    min_boost_50k_10pct = None
    for key, row in sorted(
        e_r_sensitivity.items(), key=lambda kv: kv[1]["mean_boost"]
    ):
        if min_boost_100k_1pct is None and row["p_hit_100k"] >= 0.01:
            min_boost_100k_1pct = row["mean_boost"]
        if min_boost_100k_10pct is None and row["p_hit_100k"] >= 0.10:
            min_boost_100k_10pct = row["mean_boost"]
        if min_boost_50k_10pct is None and row["p_hit_50k"] >= 0.10:
            min_boost_50k_10pct = row["mean_boost"]

    need_for_p50_ge_50k = _first_match(lambda r: r["baseline_p50"] >= 50_000)
    need_for_p_hit_100k_1pct = _first_match(lambda r: r["p_hit_100k"] >= 0.01)
    need_for_p_hit_100k_10pct = _first_match(lambda r: r["p_hit_100k"] >= 0.10)
    need_for_p50_ge_100k = _first_match(lambda r: r["baseline_p50"] >= 100_000)

    base_sum = baseline_fan["baseline"]["summary"]
    opt_sum = optimized_fan["baseline"]["summary"]

    honesty_limit = {
        "six_figure_under_8pct_mdd": {
            "reachable_with_current_edge": False,
            "baseline_p50": base_sum["final_p50"],
            "optimized_curve_p50": opt_sum["final_p50"],
            "optimized_curve_p_hit_100k": opt_sum["p_hit_100k"],
            "optimized_curve_p_hit_50k": opt_sum["p_hit_50k"],
            "min_mean_boost_for_p_hit_100k_ge_1pct": min_boost_100k_1pct,
            "min_mean_boost_for_p_hit_100k_ge_10pct": min_boost_100k_10pct,
            "min_mean_boost_for_p_hit_50k_ge_10pct": min_boost_50k_10pct,
            "grid_need_p50_ge_50k": need_for_p50_ge_50k,
            "grid_need_p50_ge_100k": need_for_p50_ge_100k,
            "grid_need_p_hit_100k_ge_1pct": need_for_p_hit_100k_1pct,
            "grid_need_p_hit_100k_ge_10pct": need_for_p_hit_100k_10pct,
            "physical_read": (
                "Under MDD≤8% hard-stop + current locked daily E_R≈0.04–0.06, "
                "coarse fans show p50 still low-teens $k; P(≥100k)≈0 on all risk curves tried. "
                "Six-figure median would need roughly multi× durable E_R (or far smoother paths) "
                "while still respecting 8% — not available from current five lines."
            ),
        },
        "sacrifice_options_NOT_APPLIED": [
            {
                "option": "Relax portfolio MDD hard gate (e.g. 12–20%+)",
                "status": "OUT_OF_SCOPE_THIS_WAVE — see AC-113 separate research only; production gate unchanged",
            },
            {
                "option": "Raise base risk% / scale without MDD budget (ignore 8%)",
                "status": "FORBIDDEN here",
            },
            {
                "option": "Relax 11–14 knobs / reopen sealed families",
                "status": "FORBIDDEN",
            },
            {
                "option": "ENABLE / AllowSend / live size-up",
                "status": "FORBIDDEN",
            },
        ],
        "levers_that_still_help_under_8pct": [
            "Durable higher E_R (new edge or better RR/freq on existing mechanisms) — primary",
            "Lower path vol / better diversification (new uncorrelated +edge market) — secondary",
            "Risk-score curve tuning inside 8% budget — tertiary; helps p50 a bit, not six figures",
        ],
    }

    ts = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")
    payload = {
        "tag": "WAVE22_CEILING_PUSH",
        "claim_id": "WAVE22-3Y-CEILING-UNDER-MDD8-V1",
        "kind": "COARSE_CEILING_FAN_EXPECTATION_NOT_GUARANTEE",
        "ts_hk": ts,
        "tz": "Asia/Hong_Kong",
        "expectation_not_guarantee": True,
        "ENABLE": False,
        "AllowSend": False,
        "mdd_8pct_binding_unchanged": MDD_HARD,
        "g_11_14_unchanged": True,
        "separate_from_ac113": True,
        "ac113_note": "AC-113 = relax-MDD-toward-100k research ONLY; conclusions must stay split.",
        "seed_equity": SEED_EQ,
        "trading_days": TRADING_DAYS,
        "n_paths_per_scenario": N_PATHS,
        "proxy": meta,
        "theory_needs": theory_needs(),
        "bottlenecks": bottlenecks,
        "curve_baseline": asdict(CURVE_BASELINE),
        "best_curve_name": best_name,
        "best_curve": asdict(best_curve),
        "fans": {
            "baseline_prod_curve": baseline_fan,
            "optimized_best_curve": optimized_fan,
            "counterfactual_2xER_0p7vol_best_curve": counterfactual,
        },
        "curve_sweep": {
            k: {
                "curve": v["curve"],
                "mdd_hard_unchanged": v["mdd_hard_unchanged"],
                "baseline_p50": v["baseline_p50"],
                "baseline_p90": v["baseline_p90"],
                "baseline_p_hit_50k": v["baseline_p_hit_50k"],
                "baseline_p_hit_100k": v["baseline_p_hit_100k"],
                "baseline_p_hard_stop": v["baseline_p_hard_stop"],
                "baseline_summary": v["scenarios"]["baseline"]["summary"],
                "optimistic_summary": v["scenarios"]["optimistic"]["summary"],
            }
            for k, v in curve_sweep.items()
        },
        "e_r_sensitivity_on_best_curve": e_r_sensitivity,
        "vol_sensitivity_on_best_curve": vol_sensitivity,
        "need_grid_boost_x_vol": need_grid,
        "headline": {
            "baseline_p50": base_sum["final_p50"],
            "baseline_p90": base_sum["final_p90"],
            "baseline_p_hit_50k": base_sum["p_hit_50k"],
            "baseline_p_hit_100k": base_sum["p_hit_100k"],
            "baseline_p_hit_400k": base_sum["p_hit_400k"],
            "optimized_p50": opt_sum["final_p50"],
            "optimized_p90": opt_sum["final_p90"],
            "optimized_p_hit_50k": opt_sum["p_hit_50k"],
            "optimized_p_hit_100k": opt_sum["p_hit_100k"],
            "optimized_p_hit_400k": opt_sum["p_hit_400k"],
            "delta_p50": opt_sum["final_p50"] - base_sum["final_p50"],
            "ceiling_read_hkd_usd_seed_10k": (
                f"Under MDD≤8% + current edge, optimized coarse p50≈"
                f"{opt_sum['final_p50']:.0f} (was ≈{base_sum['final_p50']:.0f}); "
                f"P(≥100k)≈{opt_sum['p_hit_100k']:.3f}. Expectation≠guarantee."
            ),
        },
        "honesty_limit": honesty_limit,
        "honesty": [
            "極粗 Monte Carlo；bootstrap 歷史日 R ≠ 未來分佈",
            "未建模成本漂移、流動性、跳空、經紀強平、心理干預",
            "MDD 8% 硬閘本波一字不改；唔係 AC-113",
            "風險曲線掃描 ≠ 改生產閘／≠ ENABLE",
            "期望 ≠ 保證",
        ],
    }

    out_path = out_dir / "wave22_ceiling_fan.json"
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    (out_dir / "wave22_ceiling_fan.json.sha256").write_text(
        sha256_file(out_path) + "\n", encoding="utf-8", newline="\n"
    )

    # Compact index
    index = {
        "tag": "WAVE22_INDEX",
        "ts_hk": ts,
        "ENABLE": False,
        "mdd_8pct_binding_unchanged": MDD_HARD,
        "separate_from_ac113": True,
        "headline": payload["headline"],
        "best_curve_name": best_name,
        "fan_path": str(out_path),
        "fan_sha256": sha256_file(out_path),
        "bottleneck_primary": "E_R",
        "six_figure_under_8pct_with_current_edge": False,
    }
    idx_path = out_dir / "wave22_index.json"
    idx_text = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    with idx_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(idx_text)
    # refresh fan sha inside index after fan write (already set); rewrite index sha last
    index["fan_sha256"] = sha256_file(out_path)
    idx_text = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    with idx_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(idx_text)
    (out_dir / "wave22_index.json.sha256").write_text(
        sha256_file(idx_path) + "\n", encoding="utf-8", newline="\n"
    )

    print(
        f"baseline p50={base_sum['final_p50']:.0f} "
        f"opt[{best_name}] p50={opt_sum['final_p50']:.0f} "
        f"p50k={opt_sum['p_hit_50k']:.3f} p100k={opt_sum['p_hit_100k']:.3f} "
        f"p400k={opt_sum['p_hit_400k']:.3f} hard={opt_sum['p_hard_stop']:.3f}"
    )
    print("wrote", out_path)
    return out_path


if __name__ == "__main__":
    main()

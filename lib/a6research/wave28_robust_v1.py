"""
RESEARCH_ONLY — Wave28 robust seal / stress pack on the W28 median needle.

Needle under test (Wave28 discovery + 5-seed):
  W7_OOS_TILT_TS96_MR × MICRO_DEG0p31_TAP0p30_FL0p30 × R0.05 / max_scale=0.75
  → discovery P≈73.0% / p50≈192.5k; 5-seed mean P≈72.7% / p50≈188.2k

Angles (honest; vol_shrink=1 only):
  1) Cost stress — extra haircut on combo E_R beyond WF cost×1.5 already baked in
  2) Parameter neighbourhood around deg/tap/floor/max_scale
  3) Oil-tilt remove / downweight (same-market USOIL concentration)
  4) Time chunks — IS vs OOS edge accounting + half-pool moment draws
  5) Correlation-collapse — oil slots collapse to one effective line

NOT sealed G-11-14 / G-PORT for the W28 book. Prod 8% untouched.
ENABLE=false. AllowSend=false. Expectation ≠ guarantee.

Six-digit claim under robust pack is NOT automatic from Wave28 discovery.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore
    moment_matched_daily_r,
)
from a6research.wave23_er_push_v1 import (  # type: ignore
    EXPLOSIVE,
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave25_er_push_v1 import (  # type: ignore
    run_mc_cell,
)
from a6research.wave26_compound_v1 import (  # type: ignore
    extract_measured_edges,
    pack_beats,
)
from a6research.wave27_ceiling_v1 import (  # type: ignore
    build_edge_schemes,
    weighted_combo,
)
from a6research.wave28_median_v1 import (  # type: ignore
    W27_PIN_P,
    W27_PIN_P50,
    annotate_concentration,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_2828

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave28_robust_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W28_SUMMARY = EVIDENCE_ROOT / "wave28_median_2026_12_09" / "wave28_median_summary.json"
W28_HANDOFF = EVIDENCE_ROOT / "wave28_median_2026_12_09" / "wave28_median_handoff.json"

# Wave28 published needle (discovery cell)
W28_ID = "W7_OOS_TILT_TS96_MR__MICRO_DEG0p31_TAP0p30_FL0p30__R0p05_S0p75"
W28_SCHEME = "W7_OOS_TILT_TS96_MR"
W28_DEG = 0.31
W28_TAP = 0.30
W28_FLOOR = 0.30
W28_RISK = 0.05
W28_SCALE = 0.75
W28_PIN_P = 0.7296666666666667
W28_PIN_P50 = 192459.92540741918
W28_PIN_HARD = 0.17583333333333334
W28_SEED_MEAN_P = 0.7269
W28_SEED_MEAN_P50 = 188213.75818003234

# Robust gates (honest). Six-digit requires ALL primary stress cells keep p50≥100k
# AND beat the published W27 needle. Neighbourhood must not be a knife-edge.
SIX_DIGIT = 100_000.0
NEIGH_BEAT_FRAC_MIN = 0.70  # ≥70% of neighbourhood cells beat W27
COST_PRIMARY = 1.5  # extra cost mult beyond WF×1.5
COST_SEVERE = 2.0


def mc_slim(cell: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "p_hit_100k": float(cell["p_hit_100k"]),
        "final_p50": float(cell["final_p50"]),
        "final_p10": float(cell["final_p10"]),
        "p_hard_stop": float(cell["p_hard_stop"]),
        "er_mult": float(cell["er_mult"]),
        "base_risk": float(cell["base_risk"]),
        "max_scale": float(cell["max_scale"]),
        "mdd_degrade_frac": float(cell["mdd_degrade_frac"]),
        "risk_taper_start_frac": float(cell["risk_taper_start_frac"]),
        "risk_taper_floor": float(cell["risk_taper_floor"]),
    }


def run_pack(
    daily_r: np.ndarray,
    *,
    combo_e_r: float,
    e5: float,
    mdd_hard: float,
    seed: int,
    deg: float = W28_DEG,
    tap: float = W28_TAP,
    floor: float = W28_FLOOR,
    base_risk: float = W28_RISK,
    max_scale: float = W28_SCALE,
) -> Dict[str, Any]:
    er_m = float(combo_e_r) / max(1e-12, e5)
    cell = run_mc_cell(
        daily_r,
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_m,
        seed=int(seed),
        mdd_degrade_frac=float(deg),
        vol_shrink=1.0,
        risk_taper_start_frac=float(tap),
        risk_taper_floor=float(floor),
    )
    slim = mc_slim(cell)
    slim["combo_e_r"] = float(combo_e_r)
    slim["beats_w27"] = bool(
        pack_beats(slim["p_hit_100k"], slim["final_p50"], W27_PIN_P, W27_PIN_P50)
    )
    slim["p50_ge_100k"] = bool(slim["final_p50"] >= SIX_DIGIT - 1e-9)
    return slim


def tilt_weights(e5: float, edges: Dict[str, Any]) -> Dict[str, float]:
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mr = float(edges["best_meanrev"]["e_r_oos"])
    return {
        "locked5_total": 5.0,
        "ts96": max(0.5, ts / max(1e-12, e5)),
        "meanrev": max(0.5, mr / max(1e-12, e5)),
    }


def scheme_combo(
    e5: float,
    edges: Dict[str, Any],
    *,
    oil_scale: float = 1.0,
    use_is: bool = False,
    collapse_oil: bool = False,
    drop_oil: bool = False,
    equal7: bool = False,
    half_tilt: bool = False,
) -> Tuple[float, Dict[str, Any]]:
    """Build combo E_R under tilt / IS / collapse variants. Measured edges only."""
    ts_oos = float(edges["usoil_ts96"]["e_r_oos"])
    mr_oos = float(edges["best_meanrev"]["e_r_oos"])
    ts_is = float(edges["usoil_ts96"].get("e_r_is") or ts_oos)
    mr_is = float(edges["best_meanrev"].get("e_r_is") or mr_oos)
    ts = ts_is if use_is else ts_oos
    mr = mr_is if use_is else mr_oos
    # locked5: proxy already has IS/OOS; use matching window mean when available
    # via e5 argument (caller passes e5_is or e5_oos).

    meta: Dict[str, Any] = {
        "use_is": use_is,
        "oil_scale": oil_scale,
        "collapse_oil": collapse_oil,
        "drop_oil": drop_oil,
        "equal7": equal7,
        "half_tilt": half_tilt,
        "ts": ts,
        "mr": mr,
    }

    if drop_oil:
        combo = float(e5)
        meta["kind"] = "locked5_only"
        meta["weights"] = {"locked5_total": 5.0}
        return combo, meta

    if equal7:
        combo = (5.0 * e5 + ts + mr) / 7.0
        meta["kind"] = "EQ7_TS96_PLUS_MEANREV"
        meta["weights"] = {"locked5_total": 5.0, "ts96": 1.0, "meanrev": 1.0}
        return combo, meta

    w = tilt_weights(e5, edges)
    w_ts = float(w["ts96"]) * float(oil_scale)
    w_mr = float(w["meanrev"]) * float(oil_scale)
    if half_tilt:
        w_ts *= 0.5
        w_mr *= 0.5
    if collapse_oil:
        # Same-market honesty: one oil slot, mass = max, e_r = mass-weighted avg
        # of the two measured lines (not double-counting USOIL).
        mass = max(w_ts, w_mr)
        e_oil = (ts * w_ts + mr * w_mr) / max(1e-12, w_ts + w_mr)
        combo = weighted_combo([(e5, 5.0), (e_oil, mass)])
        meta["kind"] = "oil_corr_collapse_one_slot"
        meta["weights"] = {"locked5_total": 5.0, "oil_collapsed": mass}
        meta["e_oil_collapsed"] = e_oil
        return combo, meta

    combo = weighted_combo([(e5, 5.0), (ts, w_ts), (mr, w_mr)])
    meta["kind"] = "W7_OOS_TILT_TS96_MR"
    meta["weights"] = {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr}
    meta["oil_mass"] = w_ts + w_mr
    return combo, meta


def haircut_combo(combo: float, cost_extra: float) -> float:
    """Extra cost beyond WF×1.5: proportional net-edge haircut (honest proxy)."""
    return float(combo) / max(1e-12, float(cost_extra))


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")
    if not W28_SUMMARY.is_file():
        raise SystemExit(f"missing Wave28 summary: {W28_SUMMARY}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    w28 = json.loads(W28_SUMMARY.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()
    schemes = [
        annotate_concentration(s) for s in build_edge_schemes(e5, edges)
    ]
    pin_scheme = next(s for s in schemes if s["id"] == W28_SCHEME)

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 1000 + n_seed

    # --- 0) Baseline reproduce ---
    baseline = run_pack(
        daily_r,
        combo_e_r=float(pin_scheme["combo_e_r_oos"]),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
    )
    repro_ok = (
        abs(baseline["p_hit_100k"] - W28_PIN_P) < 0.03
        and abs(baseline["final_p50"] - W28_PIN_P50) < 15_000.0
    )
    print(
        f"baseline P={baseline['p_hit_100k']:.4f} p50={baseline['final_p50']:.0f} "
        f"repro_ok={repro_ok}",
        flush=True,
    )

    # --- 1) Cost stress ---
    cost_rows: List[Dict[str, Any]] = []
    for mult in (1.0, 1.25, COST_PRIMARY, COST_SEVERE, 2.5):
        combo = haircut_combo(float(pin_scheme["combo_e_r_oos"]), mult)
        cell = run_pack(
            daily_r,
            combo_e_r=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
        )
        cost_rows.append(
            {
                "cost_extra_mult": mult,
                "note": (
                    "1.0 = WF cost×1.5 already in measured edges; "
                    ">1 = additional proportional haircut"
                ),
                "combo_e_r": combo,
                **cell,
            }
        )
    print(f"cost_stress n={len(cost_rows)}", flush=True)

    # --- 2) Parameter neighbourhood ---
    neigh_rows: List[Dict[str, Any]] = []
    degs = [0.29, 0.30, 0.31, 0.32, 0.33]
    taps = [0.26, 0.28, 0.30, 0.32, 0.34]
    floors = [0.25, 0.28, 0.30, 0.32, 0.35]
    scales = [0.60, 0.70, 0.75, 0.80, 0.90]
    # Full 5^4 = 625 is heavy; use axis + small cube around pin.
    seen_n = set()
    combo_pin = float(pin_scheme["combo_e_r_oos"])

    def add_neigh(deg: float, tap: float, floor: float, scale: float, tag: str) -> None:
        key = (
            round(deg, 4),
            round(tap, 4),
            round(floor, 4),
            round(scale, 4),
        )
        if key in seen_n:
            return
        seen_n.add(key)
        cell = run_pack(
            daily_r,
            combo_e_r=combo_pin,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
            deg=deg,
            tap=tap,
            floor=floor,
            max_scale=scale,
        )
        neigh_rows.append(
            {
                "tag": tag,
                "deg": deg,
                "taper": tap,
                "floor": floor,
                "max_scale": scale,
                **cell,
            }
        )

    add_neigh(W28_DEG, W28_TAP, W28_FLOOR, W28_SCALE, "pin")
    for deg in degs:
        add_neigh(deg, W28_TAP, W28_FLOOR, W28_SCALE, "axis_deg")
    for tap in taps:
        add_neigh(W28_DEG, tap, W28_FLOOR, W28_SCALE, "axis_tap")
    for floor in floors:
        add_neigh(W28_DEG, W28_TAP, floor, W28_SCALE, "axis_floor")
    for scale in scales:
        add_neigh(W28_DEG, W28_TAP, W28_FLOOR, scale, "axis_scale")
    # Small cube ±1 step
    for deg in (0.30, 0.31, 0.32):
        for tap in (0.28, 0.30, 0.32):
            for floor in (0.28, 0.30, 0.32):
                for scale in (0.70, 0.75, 0.80):
                    add_neigh(deg, tap, floor, scale, "cube")
    neigh_beat = sum(1 for r in neigh_rows if r["beats_w27"])
    neigh_six = sum(1 for r in neigh_rows if r["p50_ge_100k"])
    neigh_frac_beat = neigh_beat / max(1, len(neigh_rows))
    neigh_frac_six = neigh_six / max(1, len(neigh_rows))
    print(
        f"neighbourhood n={len(neigh_rows)} beat_w27={neigh_frac_beat:.1%} "
        f"p50_ge_100k={neigh_frac_six:.1%}",
        flush=True,
    )

    # --- 3) Oil tilt remove / downweight ---
    oil_specs = [
        ("full_tilt", {"oil_scale": 1.0}),
        ("half_tilt", {"half_tilt": True}),
        ("quarter_tilt", {"oil_scale": 0.25}),
        ("equal7_ts96_mr", {"equal7": True}),
        ("locked5_only", {"drop_oil": True}),
        ("collapse_oil_slot", {"collapse_oil": True}),
    ]
    oil_rows: List[Dict[str, Any]] = []
    for name, kw in oil_specs:
        combo, meta = scheme_combo(e5, edges, **kw)
        cell = run_pack(
            daily_r,
            combo_e_r=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
        )
        oil_rows.append({"variant": name, "meta": meta, "combo_e_r": combo, **cell})
    print(f"oil_tilt n={len(oil_rows)}", flush=True)

    # --- 4) Time chunks (IS/OOS edge accounting + half draws) ---
    # Sealed G-PORT for W28 book: ABSENT — only coarse IS/OOS edge swap + half pools.
    time_rows: List[Dict[str, Any]] = []
    # OOS edges (baseline accounting) vs IS edges
    for label, use_is, e5_use in (
        ("oos_edges_oos_locked5", False, e5),
        ("is_edges_is_locked5", True, e5_is),
        ("is_oil_oos_locked5", True, e5),  # optimistic oil IS + OOS locked5 mismatch probe
    ):
        combo, meta = scheme_combo(e5_use, edges, use_is=use_is)
        # When use_is, rebuild tilt from IS ratios vs e5_use
        if use_is:
            ts = float(edges["usoil_ts96"].get("e_r_is") or 0.0)
            mr = float(edges["best_meanrev"].get("e_r_is") or 0.0)
            w_ts = max(0.5, ts / max(1e-12, e5_use))
            w_mr = max(0.5, mr / max(1e-12, e5_use))
            combo = weighted_combo([(e5_use, 5.0), (ts, w_ts), (mr, w_mr)])
            meta = {
                "kind": "is_tilt_rebuild",
                "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
                "ts": ts,
                "mr": mr,
                "e5_use": e5_use,
            }
        cell = run_pack(
            daily_r,
            combo_e_r=combo,
            e5=e5,  # er_mult still vs OOS locked5 denominator for pack fairness
            mdd_hard=mdd_hard,
            seed=next_seed(),
        )
        time_rows.append(
            {
                "variant": label,
                "meta": meta,
                "combo_e_r": combo,
                "sealed_oos": False,
                **cell,
            }
        )

    # Half-pool moment draws (not calendar sealed OOS — disclose)
    for half_i, half_seed in enumerate((RNG_SEED + 501, RNG_SEED + 502)):
        daily_h = moment_matched_daily_r(proxy, seed=half_seed)
        # Use only first/second half of the synthetic pool as a path stress
        mid = len(daily_h) // 2
        pools = [("first_half", daily_h[:mid]), ("second_half", daily_h[mid:])]
        for pname, pool in pools:
            if len(pool) < 30:
                continue
            cell = run_pack(
                pool,
                combo_e_r=combo_pin,
                e5=e5,
                mdd_hard=mdd_hard,
                seed=next_seed(),
            )
            time_rows.append(
                {
                    "variant": f"moment_pool_{half_i}_{pname}",
                    "pool_n": int(len(pool)),
                    "daily_r_seed": half_seed,
                    "sealed_oos": False,
                    "combo_e_r": combo_pin,
                    **cell,
                }
            )
    print(f"time_chunks n={len(time_rows)} sealed_oos=false", flush=True)

    # --- 5) Correlation collapse scenarios ---
    corr_rows: List[Dict[str, Any]] = []
    # (a) oil slot collapse (already in oil_rows) — restate at cost stress
    for mult in (1.0, COST_PRIMARY, COST_SEVERE):
        combo, meta = scheme_combo(e5, edges, collapse_oil=True)
        combo_h = haircut_combo(combo, mult)
        cell = run_pack(
            daily_r,
            combo_e_r=combo_h,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
        )
        corr_rows.append(
            {
                "variant": f"oil_collapse_cost_x{mult}",
                "meta": meta,
                "cost_extra_mult": mult,
                "combo_e_r": combo_h,
                **cell,
            }
        )
    # (b) locked5 corr stress: haircut locked5 E_R toward oil (proxy for ρ↑)
    # When diversification fails, effective combo drifts toward concentrated mean.
    for rho_stress in (0.30, 0.45, 0.70, 0.90):
        # Blend locked5 e5 toward oil average as ρ rises (toy but disclosed)
        w = tilt_weights(e5, edges)
        e_oil = weighted_combo(
            [
                (float(edges["usoil_ts96"]["e_r_oos"]), w["ts96"]),
                (float(edges["best_meanrev"]["e_r_oos"]), w["meanrev"]),
            ]
        )
        e5_eff = (1.0 - rho_stress) * e5 + rho_stress * e_oil
        combo = weighted_combo(
            [(e5_eff, 5.0), (float(edges["usoil_ts96"]["e_r_oos"]), w["ts96"]),
             (float(edges["best_meanrev"]["e_r_oos"]), w["meanrev"])]
        )
        cell = run_pack(
            daily_r,
            combo_e_r=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
        )
        corr_rows.append(
            {
                "variant": f"locked5_blend_to_oil_rho{rho_stress}",
                "rho_stress": rho_stress,
                "e5_eff": e5_eff,
                "combo_e_r": combo,
                "note": (
                    "Disclosed blend: locked5 mean pulled toward oil as ρ↑; "
                    "not a measured corr matrix re-fit"
                ),
                **cell,
            }
        )
    print(f"corr_collapse n={len(corr_rows)}", flush=True)

    # --- Gate evaluation ---
    cost_primary = next(r for r in cost_rows if abs(r["cost_extra_mult"] - COST_PRIMARY) < 1e-12)
    cost_severe = next(r for r in cost_rows if abs(r["cost_extra_mult"] - COST_SEVERE) < 1e-12)
    half_tilt = next(r for r in oil_rows if r["variant"] == "half_tilt")
    equal7 = next(r for r in oil_rows if r["variant"] == "equal7_ts96_mr")
    locked5 = next(r for r in oil_rows if r["variant"] == "locked5_only")
    collapse = next(r for r in oil_rows if r["variant"] == "collapse_oil_slot")
    oil_collapse_cost = next(
        r for r in corr_rows if r["variant"] == f"oil_collapse_cost_x{COST_PRIMARY}"
    )

    # Primary packs (do NOT double-count collapse×cost as a single gate):
    #   beats-W27 pack: cost×1.5, half-tilt, oil-collapse(no extra cost), neighbourhood
    #   six-digit pack: same cells must also keep p50≥100k, plus equal7 beats W27
    # Combined collapse@cost×1.5 is a SEVERE stacked stress — informational only.
    primary_cells = {
        "cost_x1p5": cost_primary,
        "half_tilt": half_tilt,
        "oil_collapse": collapse,
    }
    severe_stacked = {
        "oil_collapse_cost_x1p5": oil_collapse_cost,
        "cost_x2p0": cost_severe,
    }
    primary_all_six = all(c["p50_ge_100k"] for c in primary_cells.values())
    primary_all_beat_w27 = all(c["beats_w27"] for c in primary_cells.values())
    neigh_ok = neigh_frac_beat >= NEIGH_BEAT_FRAC_MIN

    # Equal-weight / locked5 are honesty probes — failure → tilt-dependence risk,
    # not automatic kill of "beats W27 under disclosed tilt", but kills clean six-digit.
    equal7_six = bool(equal7["p50_ge_100k"])
    equal7_beat = bool(equal7["beats_w27"])
    collapse_six = bool(collapse["p50_ge_100k"])
    collapse_beat = bool(collapse["beats_w27"])

    # Time: require OOS accounting still beats W27; IS rebuild is diagnostic
    oos_time = next(r for r in time_rows if r["variant"] == "oos_edges_oos_locked5")
    is_time = next(r for r in time_rows if r["variant"] == "is_edges_is_locked5")
    half_pool_rows = [r for r in time_rows if str(r["variant"]).startswith("moment_pool_")]
    half_pool_beat_frac = (
        sum(1 for r in half_pool_rows if r["beats_w27"]) / max(1, len(half_pool_rows))
    )

    time_ok = bool(oos_time["beats_w27"]) and half_pool_beat_frac >= 0.5
    # IS edges are much weaker for oil lines — expected; record as overfitting risk
    is_edge_decay = float(is_time["combo_e_r"]) < 0.6 * float(oos_time["combo_e_r"])

    robust_beats_w27 = bool(
        primary_all_beat_w27 and neigh_ok and time_ok and collapse_beat
    )
    robust_six_digit = bool(
        repro_ok
        and primary_all_six
        and primary_all_beat_w27
        and neigh_ok
        and neigh_frac_six >= 0.60
        and collapse_six
        and equal7_beat  # at least equal-weight still beats W27
        and time_ok
    )
    # Severe / stacked stresses are informational; failure → confidence cut, not auto-kill
    severe_ok = bool(cost_severe["beats_w27"])
    stacked_collapse_cost_ok = bool(oil_collapse_cost["beats_w27"])

    # Needle disposition
    if robust_six_digit:
        needle_status = "ROBUST_PASS_SIX_DIGIT_CONDITIONAL"
        success_claim = True
        six_digit_claim = True  # only with full condition_pack; still ≠ sealed OOS
        downgrade = False
    elif robust_beats_w27:
        needle_status = "DOWNGRADE_SIX_DIGIT_KEEP_W27_BEAT"
        success_claim = True  # research lever vs W27 under disclosed tilt + stresses
        six_digit_claim = False
        downgrade = True
    elif primary_all_beat_w27 and neigh_ok:
        needle_status = "DOWNGRADE_SIX_DIGIT_TILT_DEPENDENT"
        success_claim = True
        six_digit_claim = False
        downgrade = True
    elif baseline["beats_w27"] and neigh_ok:
        needle_status = "DOWNGRADE_LEVER_FRAGILE"
        success_claim = False
        six_digit_claim = False
        downgrade = True
    else:
        needle_status = "FAIL_BASELINE"
        success_claim = False
        six_digit_claim = False
        downgrade = True

    stands = []
    risks = []
    if repro_ok:
        stands.append("Wave28 針喺本輪 daily_r 池可重現（組合層 MC）")
    else:
        risks.append("基線未能贴近 Wave28 已公布針")
    if primary_all_beat_w27:
        stands.append("成本×1.5 額外／半傾斜／油槽單槽崩潰 仍超 W27 針")
    else:
        risks.append("主壓力包未能穩定超 W27")
    if neigh_ok:
        stands.append(
            f"參數鄰域 {neigh_frac_beat:.0%} 格超 W27、"
            f"{neigh_frac_six:.0%} 格 p50≥100k（門檻 beat≥{NEIGH_BEAT_FRAC_MIN:.0%}）"
        )
    else:
        risks.append("參數鄰域刀锋／不穩")
    if collapse_beat:
        stands.append("油槽同市崩潰（單槽、無額外成本）仍超 W27")
    else:
        risks.append("油傾斜一旦崩潰即唔再超 W27")
    if half_tilt["p50_ge_100k"] and half_tilt["beats_w27"]:
        stands.append("半傾斜仍超 W27 且中位≥100k（傾斜有緩衝）")
    if equal7_beat:
        stands.append("等權 EQ7 TS96+MEANREV 仍超 W27（傾斜非唯一來源）")
    else:
        risks.append(
            f"去掉傾斜後 EQ7 P≈{equal7['p_hit_100k']:.1%}／p50≈{equal7['final_p50']:.0f} "
            "唔再 pack_beats 超 W27 → 結果依賴 OOS 傾斜"
        )
    if not equal7_six:
        risks.append("等權 EQ7 中位跌穿 100k → 六位數依賴油傾斜質量")
    if cost_primary["beats_w27"] and not cost_primary["p50_ge_100k"]:
        risks.append(
            f"成本×1.5 額外仍超 W27 但 p50≈{cost_primary['final_p50']:.0f}<100k "
            "→ 唔報穩健六位數"
        )
    if not primary_all_six:
        risks.append("主壓力包中位唔齊過 100k → 唔報研究線六位數已成")
    if is_edge_decay:
        risks.append(
            f"油線 IS E_R 遠低於 OOS（IS combo≈{is_time['combo_e_r']:.3f} vs "
            f"OOS≈{oos_time['combo_e_r']:.3f}）→ 過擬合／樣本選擇風險"
        )
    if not severe_ok:
        risks.append("成本×2.0 額外壓力下唔再超 W27 → 成本敏感")
    if not stacked_collapse_cost_ok:
        risks.append(
            f"油崩潰×成本×1.5 疊加：P≈{oil_collapse_cost['p_hit_100k']:.1%}／"
            f"p50≈{oil_collapse_cost['final_p50']:.0f} → 雙壓脆弱（資訊項）"
        )
    if not locked5["beats_w27"]:
        risks.append("純 locked5 唔超 W27（預期；爆發靠油邊）")
    risks.append("密封 OOS／G-11-14／G-PORT 對 W28 書冊：未做（本波只有組合層 MC）")
    risks.append("組合層 MC ≠ 密封 OOS ≠ 生產 ≠ 保證")

    condition_pack = {
        "required_for_any_six_digit_language": [
            "RESEARCH_ONLY 組合層 MC",
            "WF 成本×1.5 已嵌入測得 edge；額外成本壓力另計",
            "披露 OOS 傾斜 TS96+MEANREV（油槽質量高過 locked5；同市 USOIL）",
            "deg0.31/tap0.30/floor0.30 × R5% × max_scale=0.75",
            "硬停帽相對 W27／本輪針可接受",
            "ENABLE=false；AllowSend=false；生產 8% 不改",
            "期望≠保證；≠密封 OOS；≠生產結果",
        ],
        "robust_six_digit_gate": {
            "passed": robust_six_digit,
            "need": [
                "baseline reproduce",
                "cost_extra×1.5 p50≥100k & beats W27",
                "half_tilt p50≥100k & beats W27",
                "oil_collapse (no extra cost) p50≥100k & beats W27",
                f"neighbourhood beat_w27≥{NEIGH_BEAT_FRAC_MIN:.0%}",
                "neighbourhood p50≥100k ≥60%",
                "equal7 still beats W27",
                "time chunk OOS + half-pool ok",
            ],
        },
        "severe_stacked_informational": {
            "oil_collapse_cost_x1p5_beats_w27": stacked_collapse_cost_ok,
            "cost_x2p0_beats_w27": severe_ok,
        },
    }

    ts = now_hk()
    calibration = {
        "tag": "WAVE28_ROBUST_CALIBRATION",
        "claim_id": "WAVE28-ROBUST-V1",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "n_paths_note": N_PATHS_NOTE,
        "rng_seed": RNG_SEED,
        "needle_under_test": {
            "id": W28_ID,
            "published_p": W28_PIN_P,
            "published_p50": W28_PIN_P50,
            "published_hard": W28_PIN_HARD,
            "seed_mean_p": W28_SEED_MEAN_P,
            "seed_mean_p50": W28_SEED_MEAN_P50,
            "scheme_id": W28_SCHEME,
            "combo_e_r_oos": float(pin_scheme["combo_e_r_oos"]),
            "weights": pin_scheme.get("weights"),
            "oil_mass": float((pin_scheme.get("weights") or {}).get("ts96", 0))
            + float((pin_scheme.get("weights") or {}).get("meanrev", 0)),
            "concentration": bool(pin_scheme.get("concentration")),
        },
        "upstream": {
            "wave28_summary": str(W28_SUMMARY),
            "wave28_summary_sha256": sha256_file(W28_SUMMARY),
            "wave28_handoff_sha256": (
                sha256_file(W28_HANDOFF) if W28_HANDOFF.is_file() else None
            ),
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave28_status": w28.get("status"),
            "wave28_success_claim": w28.get("success_claim"),
            "wave28_six_digit_target_reached": w28.get("six_digit_target_reached"),
        },
        "baseline": {**baseline, "repro_ok": repro_ok},
        "cost_stress": cost_rows,
        "neighbourhood": {
            "n": len(neigh_rows),
            "frac_beat_w27": neigh_frac_beat,
            "frac_p50_ge_100k": neigh_frac_six,
            "gate_frac_min": NEIGH_BEAT_FRAC_MIN,
            "ok": neigh_ok,
            "rows": neigh_rows,
        },
        "oil_tilt": oil_rows,
        "time_chunks": {
            "sealed_oos_for_w28_book": False,
            "note": "IS/OOS edge swap + moment half-pools only; not G-PORT",
            "rows": time_rows,
            "oos_ok": bool(oos_time["beats_w27"]),
            "is_edge_decay": is_edge_decay,
            "half_pool_beat_frac": half_pool_beat_frac,
            "time_ok": time_ok,
        },
        "corr_collapse": corr_rows,
        "gates": {
            "primary_cells": {
                k: {
                    "p_hit_100k": v["p_hit_100k"],
                    "final_p50": v["final_p50"],
                    "p_hard_stop": v["p_hard_stop"],
                    "beats_w27": v["beats_w27"],
                    "p50_ge_100k": v["p50_ge_100k"],
                }
                for k, v in primary_cells.items()
            },
            "primary_all_six": primary_all_six,
            "primary_all_beat_w27": primary_all_beat_w27,
            "neigh_ok": neigh_ok,
            "equal7_beat": equal7_beat,
            "equal7_six": equal7_six,
            "collapse_beat": collapse_beat,
            "collapse_six": collapse_six,
            "time_ok": time_ok,
            "severe_cost_beats_w27": severe_ok,
            "stacked_collapse_cost_beats_w27": stacked_collapse_cost_ok,
            "severe_stacked": {
                k: {
                    "p_hit_100k": v["p_hit_100k"],
                    "final_p50": v["final_p50"],
                    "beats_w27": v["beats_w27"],
                    "p50_ge_100k": v["p50_ge_100k"],
                }
                for k, v in severe_stacked.items()
            },
            "robust_beats_w27": robust_beats_w27,
            "robust_six_digit": robust_six_digit,
        },
        "needle_status": needle_status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "downgrade": downgrade,
        "stands": stands,
        "overfit_risks": risks,
        "condition_pack": condition_pack,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
        },
    }

    # Recommended needle after robust
    if six_digit_claim:
        recommended = {
            "keep": W28_ID,
            "action": "keep_with_condition_pack",
            "six_digit_language_allowed": True,
            "must_cite_condition_pack": True,
        }
    elif success_claim:
        recommended = {
            "keep_research_lever": W28_ID,
            "action": "downgrade_six_digit_claim",
            "six_digit_language_allowed": False,
            "why_zh": (
                "基線／鄰域／半傾斜／單槽崩潰仍超 W27，但成本×1.5 額外後中位<100k，"
                "且等權 EQ7 唔再 pack_beats 超針 → 六位數降級；保留披露傾斜研究槓桿"
            ),
            "alternate_cleaner": {
                "id": "EQ7_TS96_PLUS_MEANREV × same micro × R5%/S0.75",
                "p": equal7["p_hit_100k"],
                "p50": equal7["final_p50"],
                "hard": equal7["p_hard_stop"],
                "note": "等權、無額外 OOS 傾斜；p50<100k 且未必超 W27 → 唔當六位數針",
            },
            "half_tilt": {
                "p": half_tilt["p_hit_100k"],
                "p50": half_tilt["final_p50"],
            },
            "cost_x1p5": {
                "p": cost_primary["p_hit_100k"],
                "p50": cost_primary["final_p50"],
            },
        }
    else:
        recommended = {
            "keep_research_lever": W28_ID if baseline["beats_w27"] else None,
            "action": "fragile_or_rework",
            "six_digit_language_allowed": False,
            "fallback": "W27 needle EQ7 × deg0.32/tap0.40/floor0.25 × R5%/S2.0",
        }
    calibration["recommended_needle"] = recommended

    one_liner = (
        f"Wave28 穩健：針 `{W28_ID}` 基線 P≈{baseline['p_hit_100k']:.1%}／"
        f"p50≈{baseline['final_p50']:.0f}。狀態 `{needle_status}`。"
        f" 主壓力六位數門={robust_six_digit}；仍超 W27 門={robust_beats_w27}。"
        " 密封 OOS 未做。唔改生產 8%。ENABLE=false。期望≠保證。"
    )
    calibration["one_liner_zh"] = one_liner

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave28_robust_calibration.json", calibration)

    summary = {
        "tag": "WAVE28_ROBUST_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": needle_status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "downgrade": downgrade,
        "headline": {
            "needle": W28_ID,
            "baseline": baseline,
            "repro_ok": repro_ok,
            "cost_x1p5": {
                "p": cost_primary["p_hit_100k"],
                "p50": cost_primary["final_p50"],
                "hard": cost_primary["p_hard_stop"],
            },
            "cost_x2p0": {
                "p": cost_severe["p_hit_100k"],
                "p50": cost_severe["final_p50"],
                "hard": cost_severe["p_hard_stop"],
            },
            "half_tilt": {
                "p": half_tilt["p_hit_100k"],
                "p50": half_tilt["final_p50"],
                "hard": half_tilt["p_hard_stop"],
            },
            "equal7": {
                "p": equal7["p_hit_100k"],
                "p50": equal7["final_p50"],
                "hard": equal7["p_hard_stop"],
            },
            "oil_collapse": {
                "p": collapse["p_hit_100k"],
                "p50": collapse["final_p50"],
                "hard": collapse["p_hard_stop"],
            },
            "neighbourhood": {
                "n": len(neigh_rows),
                "frac_beat_w27": neigh_frac_beat,
                "frac_p50_ge_100k": neigh_frac_six,
            },
            "gates": calibration["gates"],
            "recommended_needle": recommended,
        },
        "stands": stands,
        "overfit_risks": risks,
        "condition_pack": condition_pack,
        "one_liner_zh": one_liner,
        "calibration_sha256": cal_sha,
    }
    sum_sha = write_json(OUT_DIR / "wave28_robust_summary.json", summary)

    handoff = {
        "handoff_id": "WAVE28-ROBUST-DESKTOP",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": needle_status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "downgrade": downgrade,
        "needle": W28_ID,
        "baseline": baseline,
        "gates": calibration["gates"],
        "recommended_needle": recommended,
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
    }
    hand_sha = write_json(OUT_DIR / "wave28_robust_handoff.json", handoff)

    index = {
        "tag": "WAVE28_ROBUST_INDEX",
        "ts_hk": ts,
        "out_dir": str(OUT_DIR),
        "files": {
            "calibration": "wave28_robust_calibration.json",
            "calibration_sha256": cal_sha,
            "summary": "wave28_robust_summary.json",
            "summary_sha256": sum_sha,
            "handoff": "wave28_robust_handoff.json",
            "handoff_sha256": hand_sha,
        },
        "status": needle_status,
        "six_digit_claim": six_digit_claim,
        "ENABLE": False,
    }
    write_json(OUT_DIR / "wave28_robust_index.json", index)

    print(one_liner, flush=True)
    print(f"status={needle_status} six_digit={six_digit_claim} downgrade={downgrade}", flush=True)
    return OUT_DIR


if __name__ == "__main__":
    main()

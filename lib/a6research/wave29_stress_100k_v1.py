"""
RESEARCH_ONLY — Wave29 stress-100k condition-pack search (AC-122 follow-on).

Context (Wave28 robust downgrade):
  Needle W7_OOS_TILT_TS96_MR × deg0.31/tap0.30/floor0.30 × R5%/S0.75
  Baseline P≈73% / p50≈196k; cost×1.5 extra → p50≈88k < 100k.
  EQ7 no longer pack_beats; oil IS≪OOS; sealed OOS / G-PORT absent.

Wave29 goals (honest):
  1) Find a condition pack that under cost×1.5 (and a disclosed neighbourhood)
     keeps p50≥100k OR clearly high P(≥100k) without median collapse —
     while limiting oil tilt / single-market dependence where possible.
  2) Time-chunk / sealed-style holdout (discover vs holdout daily_r seeds;
     temporal half pools). NOT G-11-14 / G-PORT calendar seal.
  3) success_claim only if the stress-100k joint gate passes; else false
     and report the gap.

Joint gate (this wave):
  - Baseline (cost_extra=1.0): beats W27, hard_stop ≤ HARD_CAP, p50≥100k preferred
  - Primary stress cost_extra=1.5: p50≥100k AND beats W27 AND hard_stop ≤ HARD_CAP
  - Oil-limit honesty: prefer packs with oil_mass ≤ OIL_MASS_SOFT_CAP when tied
  - Holdout: discover seed package must still beat W27 on holdout daily_r

Prod 8% untouched. ENABLE=false. AllowSend=false. Expectation ≠ guarantee.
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
from a6research.wave28_robust_v1 import (  # type: ignore
    COST_PRIMARY,
    W28_DEG,
    W28_FLOOR,
    W28_ID,
    W28_PIN_P,
    W28_PIN_P50,
    W28_RISK,
    W28_SCALE,
    W28_SCHEME,
    W28_TAP,
    haircut_combo,
    mc_slim,
    scheme_combo,
    tilt_weights,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_2929

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave29_stress_100k_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W28_ROBUST_SUMMARY = (
    EVIDENCE_ROOT / "wave28_robust_2026_12_09" / "wave28_robust_summary.json"
)
W28_MEDIAN_SUMMARY = (
    EVIDENCE_ROOT / "wave28_median_2026_12_09" / "wave28_median_summary.json"
)

SIX_DIGIT = 100_000.0
HARD_CAP = 0.24  # ~W28 pin hard 0.176 + 5pp
COST_NEIGH = (1.25, 1.30, 1.35, 1.40, 1.45, 1.50, 1.55, 1.60)
OIL_MASS_SOFT_CAP = 7.0  # prefer ≤ locked5*1.4 when ranking
OIL_MASS_FULL = None  # sentinel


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
    slim["hard_ok"] = bool(slim["p_hard_stop"] <= HARD_CAP + 1e-12)
    return slim


def oil_capped_combo(
    e5: float, edges: Dict[str, Any], oil_mass_cap: float
) -> Tuple[float, Dict[str, Any]]:
    w = tilt_weights(e5, edges)
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mr = float(edges["best_meanrev"]["e_r_oos"])
    mass = float(w["ts96"]) + float(w["meanrev"])
    scale = min(1.0, float(oil_mass_cap) / max(1e-12, mass))
    w_ts = float(w["ts96"]) * scale
    w_mr = float(w["meanrev"]) * scale
    combo = weighted_combo([(e5, 5.0), (ts, w_ts), (mr, w_mr)])
    meta = {
        "kind": f"oil_mass_cap_{oil_mass_cap:g}",
        "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
        "oil_mass": w_ts + w_mr,
        "oil_mass_cap": float(oil_mass_cap),
        "full_oil_mass": mass,
        "cap_scale": scale,
    }
    return combo, meta


def book_combo(
    e5: float, edges: Dict[str, Any], book: str
) -> Tuple[float, Dict[str, Any]]:
    if book == "full":
        return scheme_combo(e5, edges, oil_scale=1.0)
    if book == "half":
        return scheme_combo(e5, edges, half_tilt=True)
    if book == "eq7":
        return scheme_combo(e5, edges, equal7=True)
    if book == "collapse":
        return scheme_combo(e5, edges, collapse_oil=True)
    if book.startswith("cap"):
        cap = float(book.replace("cap", ""))
        return oil_capped_combo(e5, edges, cap)
    if book.startswith("oil"):
        # oil0p75 → 0.75
        raw = book[3:].replace("p", ".")
        return scheme_combo(e5, edges, oil_scale=float(raw))
    raise ValueError(f"unknown book={book}")


def pack_id(
    book: str, deg: float, tap: float, floor: float, scale: float
) -> str:
    return (
        f"{book}__DEG{deg:.2f}_TAP{tap:.2f}_FL{floor:.2f}"
        f"__R{W28_RISK:.2f}_S{scale:.2f}".replace(".", "p")
    )


def eval_cost_curve(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_fn,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    costs: Tuple[float, ...] = COST_NEIGH,
) -> Dict[str, Any]:
    cells: Dict[str, Any] = {}
    max_cost_six: Optional[float] = None
    for c in costs:
        cell = run_pack(
            daily_r,
            combo_e_r=haircut_combo(combo, c),
            e5=e5,
            mdd_hard=mdd_hard,
            seed=seed_fn(),
            deg=deg,
            tap=tap,
            floor=floor,
            max_scale=scale,
        )
        cells[f"cost_x{c:g}"] = {**cell, "cost_extra_mult": c}
        if (
            cell["p50_ge_100k"]
            and cell["beats_w27"]
            and cell["hard_ok"]
            and (max_cost_six is None or c > max_cost_six)
        ):
            max_cost_six = float(c)
    return {"cells": cells, "max_cost_six": max_cost_six}


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")
    if not W28_ROBUST_SUMMARY.is_file():
        raise SystemExit(f"missing Wave28 robust summary: {W28_ROBUST_SUMMARY}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    w28r = json.loads(W28_ROBUST_SUMMARY.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()
    schemes = [annotate_concentration(s) for s in build_edge_schemes(e5, edges)]
    pin_scheme = next(s for s in schemes if s["id"] == W28_SCHEME)
    w_full = tilt_weights(e5, edges)
    full_oil_mass = float(w_full["ts96"]) + float(w_full["meanrev"])

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 1000 + n_seed

    # --- 0) W28 pin reproduce under this daily_r ---
    pin_combo = float(pin_scheme["combo_e_r_oos"])
    baseline = run_pack(
        daily_r,
        combo_e_r=pin_combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W28_DEG,
        tap=W28_TAP,
        floor=W28_FLOOR,
        max_scale=W28_SCALE,
    )
    cost15_pin = run_pack(
        daily_r,
        combo_e_r=haircut_combo(pin_combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W28_DEG,
        tap=W28_TAP,
        floor=W28_FLOOR,
        max_scale=W28_SCALE,
    )
    repro_ok = (
        abs(baseline["p_hit_100k"] - W28_PIN_P) < 0.04
        and abs(baseline["final_p50"] - W28_PIN_P50) < 20_000.0
    )
    print(
        f"W28 pin baseline P={baseline['p_hit_100k']:.4f} "
        f"p50={baseline['final_p50']:.0f} hard={baseline['p_hard_stop']:.3f} "
        f"| cost×1.5 p50={cost15_pin['final_p50']:.0f} "
        f"gap={SIX_DIGIT - cost15_pin['final_p50']:.0f} repro_ok={repro_ok}",
        flush=True,
    )

    # --- 1) Condition-pack search ---
    books = [
        "full",
        "oil0p85",
        "oil0p75",
        "half",
        "cap8",
        "cap7",
        "cap6",
        "cap5",
        "eq7",
        "collapse",
    ]
    micros = [
        (0.31, 0.30, 0.30),  # W28 pin micro
        (0.30, 0.28, 0.30),
        (0.32, 0.28, 0.32),
        (0.29, 0.32, 0.30),
        (0.33, 0.30, 0.28),
        (0.31, 0.26, 0.35),
        (0.30, 0.32, 0.35),
        (0.34, 0.36, 0.30),
    ]
    scales = [0.60, 0.70, 0.75, 0.78, 0.80, 0.82, 0.85, 0.90, 0.95, 1.00]

    pack_rows: List[Dict[str, Any]] = []
    book_meta_cache: Dict[str, Dict[str, Any]] = {}

    for book in books:
        combo, meta = book_combo(e5, edges, book)
        book_meta_cache[book] = meta
        oil_mass = float(meta.get("oil_mass") or sum(
            float(v)
            for k, v in (meta.get("weights") or {}).items()
            if k != "locked5_total"
        ))
        for deg, tap, floor in micros:
            for scale in scales:
                base = run_pack(
                    daily_r,
                    combo_e_r=combo,
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed=next_seed(),
                    deg=deg,
                    tap=tap,
                    floor=floor,
                    max_scale=scale,
                )
                # Skip packs that already break baseline hard / beat gates
                # (still record a slim skip for honesty on scale-up trap)
                if not base["hard_ok"] or not base["beats_w27"]:
                    pack_rows.append(
                        {
                            "id": pack_id(book, deg, tap, floor, scale),
                            "book": book,
                            "deg": deg,
                            "tap": tap,
                            "floor": floor,
                            "max_scale": scale,
                            "oil_mass": oil_mass,
                            "combo_e_r": combo,
                            "baseline": base,
                            "skipped_cost_curve": True,
                            "skip_reason": (
                                "baseline_hard_fail"
                                if not base["hard_ok"]
                                else "baseline_not_beat_w27"
                            ),
                            "max_cost_six": None,
                            "cost_x1p5": None,
                            "joint_pass_cost1p5": False,
                        }
                    )
                    continue
                curve = eval_cost_curve(
                    daily_r,
                    combo=combo,
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed_fn=next_seed,
                    deg=deg,
                    tap=tap,
                    floor=floor,
                    scale=scale,
                )
                c15 = curve["cells"][f"cost_x{COST_PRIMARY:g}"]
                joint = bool(
                    base["hard_ok"]
                    and base["beats_w27"]
                    and base["p50_ge_100k"]
                    and c15["p50_ge_100k"]
                    and c15["beats_w27"]
                    and c15["hard_ok"]
                )
                pack_rows.append(
                    {
                        "id": pack_id(book, deg, tap, floor, scale),
                        "book": book,
                        "deg": deg,
                        "tap": tap,
                        "floor": floor,
                        "max_scale": scale,
                        "oil_mass": oil_mass,
                        "combo_e_r": combo,
                        "meta": meta,
                        "baseline": base,
                        "skipped_cost_curve": False,
                        "max_cost_six": curve["max_cost_six"],
                        "cost_curve": {
                            k: {
                                "p_hit_100k": v["p_hit_100k"],
                                "final_p50": v["final_p50"],
                                "p_hard_stop": v["p_hard_stop"],
                                "beats_w27": v["beats_w27"],
                                "p50_ge_100k": v["p50_ge_100k"],
                                "hard_ok": v["hard_ok"],
                                "cost_extra_mult": v["cost_extra_mult"],
                            }
                            for k, v in curve["cells"].items()
                        },
                        "cost_x1p5": {
                            "p_hit_100k": c15["p_hit_100k"],
                            "final_p50": c15["final_p50"],
                            "final_p10": c15["final_p10"],
                            "p_hard_stop": c15["p_hard_stop"],
                            "beats_w27": c15["beats_w27"],
                            "p50_ge_100k": c15["p50_ge_100k"],
                            "hard_ok": c15["hard_ok"],
                            "gap_to_100k": float(SIX_DIGIT - c15["final_p50"]),
                        },
                        "joint_pass_cost1p5": joint,
                    }
                )
    print(f"pack_search n={len(pack_rows)}", flush=True)

    eligible = [
        r
        for r in pack_rows
        if not r.get("skipped_cost_curve") and r.get("max_cost_six") is not None
    ]
    joint_passers = [r for r in pack_rows if r.get("joint_pass_cost1p5")]
    print(
        f"eligible_with_any_cost_six={len(eligible)} "
        f"joint_pass_cost1p5={len(joint_passers)}",
        flush=True,
    )

    def rank_key(r: Dict[str, Any]) -> Tuple:
        oil_pen = 0 if float(r.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9 else 1
        return (
            -(r.get("max_cost_six") or 0.0),
            oil_pen,
            -float((r.get("cost_x1p5") or {}).get("final_p50") or 0.0),
            -float(r["baseline"]["final_p50"]),
            float(r["baseline"]["p_hard_stop"]),
        )

    ranked = sorted(eligible, key=rank_key)
    best = ranked[0] if ranked else None
    best_oil_limited = next(
        (
            r
            for r in ranked
            if float(r.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9
        ),
        None,
    )
    # Best at exact cost×1.5 among baseline-hard-ok (even if p50<100k)
    baseline_ok = [r for r in pack_rows if not r.get("skipped_cost_curve")]
    best_c15 = (
        sorted(
            baseline_ok,
            key=lambda r: (
                -float((r.get("cost_x1p5") or {}).get("final_p50") or 0.0),
                -float((r.get("cost_x1p5") or {}).get("p_hit_100k") or 0.0),
            ),
        )[0]
        if baseline_ok
        else None
    )

    # Scale-up trap summary: packs that pass cost×1.5 six but fail baseline hard
    scale_up_trap = [
        r
        for r in pack_rows
        if r.get("skipped_cost_curve")
        and r.get("skip_reason") == "baseline_hard_fail"
        and float(r["baseline"].get("final_p50") or 0) >= SIX_DIGIT
    ]

    # --- 2) Seed stability on best + W28 pin + best oil-limited ---
    def five_seed(
        combo: float,
        deg: float,
        tap: float,
        floor: float,
        scale: float,
        cost: float,
        label: str,
    ) -> Dict[str, Any]:
        rows = []
        for i in range(5):
            cell = run_pack(
                daily_r,
                combo_e_r=haircut_combo(combo, cost),
                e5=e5,
                mdd_hard=mdd_hard,
                seed=RNG_SEED + 7000 + i * 17 + (sum(ord(ch) for ch in label) % 97),
                deg=deg,
                tap=tap,
                floor=floor,
                max_scale=scale,
            )
            rows.append(cell)
        ps = [r["p_hit_100k"] for r in rows]
        p50s = [r["final_p50"] for r in rows]
        return {
            "label": label,
            "cost_extra_mult": cost,
            "n": 5,
            "p_mean": float(np.mean(ps)),
            "p_std": float(np.std(ps)),
            "p50_mean": float(np.mean(p50s)),
            "p50_std": float(np.std(p50s)),
            "hard_mean": float(np.mean([r["p_hard_stop"] for r in rows])),
            "all_beat_w27": all(r["beats_w27"] for r in rows),
            "all_six": all(r["p50_ge_100k"] for r in rows),
            "all_hard_ok": all(r["hard_ok"] for r in rows),
            "rows": rows,
        }

    seed_reports: List[Dict[str, Any]] = []
    # W28 pin at cost 1.0 and 1.5
    seed_reports.append(
        five_seed(pin_combo, W28_DEG, W28_TAP, W28_FLOOR, W28_SCALE, 1.0, "w28_pin_base")
    )
    seed_reports.append(
        five_seed(
            pin_combo, W28_DEG, W28_TAP, W28_FLOOR, W28_SCALE, COST_PRIMARY, "w28_pin_c1p5"
        )
    )
    if best is not None:
        seed_reports.append(
            five_seed(
                float(best["combo_e_r"]),
                float(best["deg"]),
                float(best["tap"]),
                float(best["floor"]),
                float(best["max_scale"]),
                1.0,
                "best_pack_base",
            )
        )
        seed_reports.append(
            five_seed(
                float(best["combo_e_r"]),
                float(best["deg"]),
                float(best["tap"]),
                float(best["floor"]),
                float(best["max_scale"]),
                COST_PRIMARY,
                "best_pack_c1p5",
            )
        )
        # farthest neighbourhood cost that still six
        if best.get("max_cost_six"):
            seed_reports.append(
                five_seed(
                    float(best["combo_e_r"]),
                    float(best["deg"]),
                    float(best["tap"]),
                    float(best["floor"]),
                    float(best["max_scale"]),
                    float(best["max_cost_six"]),
                    f"best_pack_c{best['max_cost_six']:g}",
                )
            )
    if best_oil_limited is not None and (
        best is None or best_oil_limited["id"] != best["id"]
    ):
        seed_reports.append(
            five_seed(
                float(best_oil_limited["combo_e_r"]),
                float(best_oil_limited["deg"]),
                float(best_oil_limited["tap"]),
                float(best_oil_limited["floor"]),
                float(best_oil_limited["max_scale"]),
                COST_PRIMARY,
                "oil_limited_c1p5",
            )
        )
    print(f"seed_reports n={len(seed_reports)}", flush=True)

    # --- 3) Sealed-style holdout (NOT G-PORT) ---
    # Discover on RNG_SEED daily_r; holdout on alternate moment seeds.
    holdout_seeds = (RNG_SEED + 101, RNG_SEED + 202, RNG_SEED + 303)
    holdout_rows: List[Dict[str, Any]] = []

    def holdout_eval(pack: Dict[str, Any], tag: str) -> List[Dict[str, Any]]:
        out = []
        combo = float(pack["combo_e_r"])
        for hs in holdout_seeds:
            d_h = moment_matched_daily_r(proxy, seed=hs)
            for cost, clabel in ((1.0, "base"), (COST_PRIMARY, "c1p5")):
                if pack.get("max_cost_six") and abs(cost - 1.0) > 1e-12:
                    # also eval at max_cost_six
                    pass
                cell = run_pack(
                    d_h,
                    combo_e_r=haircut_combo(combo, cost),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed=next_seed(),
                    deg=float(pack["deg"]),
                    tap=float(pack["tap"]),
                    floor=float(pack["floor"]),
                    max_scale=float(pack["max_scale"]),
                )
                out.append(
                    {
                        "pack_tag": tag,
                        "pack_id": pack["id"],
                        "holdout_daily_r_seed": hs,
                        "cost_extra_mult": cost,
                        "cost_label": clabel,
                        "sealed_oos": False,
                        "holdout_kind": "moment_seed_holdout",
                        **{
                            k: cell[k]
                            for k in (
                                "p_hit_100k",
                                "final_p50",
                                "final_p10",
                                "p_hard_stop",
                                "beats_w27",
                                "p50_ge_100k",
                                "hard_ok",
                                "combo_e_r",
                            )
                        },
                    }
                )
            if pack.get("max_cost_six"):
                mc = float(pack["max_cost_six"])
                cell = run_pack(
                    d_h,
                    combo_e_r=haircut_combo(combo, mc),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed=next_seed(),
                    deg=float(pack["deg"]),
                    tap=float(pack["tap"]),
                    floor=float(pack["floor"]),
                    max_scale=float(pack["max_scale"]),
                )
                out.append(
                    {
                        "pack_tag": tag,
                        "pack_id": pack["id"],
                        "holdout_daily_r_seed": hs,
                        "cost_extra_mult": mc,
                        "cost_label": f"c{mc:g}",
                        "sealed_oos": False,
                        "holdout_kind": "moment_seed_holdout",
                        **{
                            k: cell[k]
                            for k in (
                                "p_hit_100k",
                                "final_p50",
                                "final_p10",
                                "p_hard_stop",
                                "beats_w27",
                                "p50_ge_100k",
                                "hard_ok",
                                "combo_e_r",
                            )
                        },
                    }
                )
        # Temporal halves on discover pool
        mid = len(daily_r) // 2
        for pname, pool in (
            ("first_half", daily_r[:mid]),
            ("second_half", daily_r[mid:]),
        ):
            if len(pool) < 30:
                continue
            for cost, clabel in ((1.0, "base"), (COST_PRIMARY, "c1p5")):
                cell = run_pack(
                    pool,
                    combo_e_r=haircut_combo(combo, cost),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed=next_seed(),
                    deg=float(pack["deg"]),
                    tap=float(pack["tap"]),
                    floor=float(pack["floor"]),
                    max_scale=float(pack["max_scale"]),
                )
                out.append(
                    {
                        "pack_tag": tag,
                        "pack_id": pack["id"],
                        "holdout_daily_r_seed": RNG_SEED,
                        "pool": pname,
                        "pool_n": int(len(pool)),
                        "cost_extra_mult": cost,
                        "cost_label": clabel,
                        "sealed_oos": False,
                        "holdout_kind": "temporal_half_pool",
                        **{
                            k: cell[k]
                            for k in (
                                "p_hit_100k",
                                "final_p50",
                                "final_p10",
                                "p_hard_stop",
                                "beats_w27",
                                "p50_ge_100k",
                                "hard_ok",
                                "combo_e_r",
                            )
                        },
                    }
                )
        return out

    # Always holdout W28 pin
    pin_pack = {
        "id": W28_ID,
        "combo_e_r": pin_combo,
        "deg": W28_DEG,
        "tap": W28_TAP,
        "floor": W28_FLOOR,
        "max_scale": W28_SCALE,
        "max_cost_six": 1.4,  # from Wave29 search expectation; refined below
    }
    # refine pin max_cost_six from search row if present
    pin_row = next(
        (
            r
            for r in pack_rows
            if r["book"] == "full"
            and abs(r["deg"] - W28_DEG) < 1e-9
            and abs(r["tap"] - W28_TAP) < 1e-9
            and abs(r["floor"] - W28_FLOOR) < 1e-9
            and abs(r["max_scale"] - W28_SCALE) < 1e-9
            and not r.get("skipped_cost_curve")
        ),
        None,
    )
    if pin_row is not None:
        pin_pack["max_cost_six"] = pin_row.get("max_cost_six")

    holdout_rows.extend(holdout_eval(pin_pack, "w28_pin"))
    if best is not None:
        holdout_rows.extend(holdout_eval(best, "best_pack"))
    if best_oil_limited is not None and (
        best is None or best_oil_limited["id"] != best["id"]
    ):
        holdout_rows.extend(holdout_eval(best_oil_limited, "oil_limited"))

    # IS edge rebuild diagnostic (oil IS≪OOS)
    ts_is = float(edges["usoil_ts96"].get("e_r_is") or 0.0)
    mr_is = float(edges["best_meanrev"].get("e_r_is") or 0.0)
    w_ts_is = max(0.5, ts_is / max(1e-12, e5_is))
    w_mr_is = max(0.5, mr_is / max(1e-12, e5_is))
    combo_is = weighted_combo([(e5_is, 5.0), (ts_is, w_ts_is), (mr_is, w_mr_is)])
    is_cell = run_pack(
        daily_r,
        combo_e_r=combo_is,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W28_DEG,
        tap=W28_TAP,
        floor=W28_FLOOR,
        max_scale=W28_SCALE,
    )
    is_edge_decay = float(combo_is) < 0.6 * float(pin_combo)

    holdout_seed_beat_frac = (
        sum(
            1
            for r in holdout_rows
            if r["holdout_kind"] == "moment_seed_holdout"
            and r["cost_label"] == "base"
            and r["pack_tag"] == ("best_pack" if best else "w28_pin")
            and r["beats_w27"]
        )
        / max(
            1,
            sum(
                1
                for r in holdout_rows
                if r["holdout_kind"] == "moment_seed_holdout"
                and r["cost_label"] == "base"
                and r["pack_tag"] == ("best_pack" if best else "w28_pin")
            ),
        )
    )
    holdout_ok = holdout_seed_beat_frac >= 0.67
    print(
        f"holdout n={len(holdout_rows)} seed_base_beat_frac={holdout_seed_beat_frac:.2f} "
        f"ok={holdout_ok} sealed_oos=false",
        flush=True,
    )

    # --- 4) Gates / claims ---
    stress_gate_pass = bool(joint_passers)  # any joint cost×1.5 passer
    # Primary recommended pack: farthest cost-six among baseline-hard-ok
    recommended = best
    oil_ok_soft = bool(
        recommended is not None
        and float(recommended.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9
    )

    gap_best_c15 = None
    if best_c15 and best_c15.get("cost_x1p5"):
        gap_best_c15 = float(best_c15["cost_x1p5"]["gap_to_100k"])

    if stress_gate_pass and holdout_ok and repro_ok:
        status = "STRESS_100K_PASS_CONDITIONAL"
        success_claim = True
        six_digit_claim = True
    elif (
        recommended is not None
        and (recommended.get("max_cost_six") or 0) >= 1.40
        and holdout_ok
    ):
        status = "STRESS_NEIGH_HOLD_PRIMARY_GAP"
        success_claim = False
        six_digit_claim = False
    elif recommended is not None and (recommended.get("max_cost_six") or 0) >= 1.25:
        status = "STRESS_PARTIAL_NEIGH_ONLY"
        success_claim = False
        six_digit_claim = False
    else:
        status = "STRESS_100K_FAIL"
        success_claim = False
        six_digit_claim = False

    # Distance narrative
    pin_gap = float(SIX_DIGIT - cost15_pin["final_p50"])
    best_gap = (
        float(recommended["cost_x1p5"]["gap_to_100k"])
        if recommended and recommended.get("cost_x1p5")
        else pin_gap
    )

    stands: List[str] = []
    risks: List[str] = []
    if repro_ok:
        stands.append("W28 針喺本輪 daily_r 池可重現（組合層 MC）")
    if recommended and (recommended.get("max_cost_six") or 0) >= 1.40:
        stands.append(
            f"條件包 `{recommended['id']}` 喺成本鄰域最遠仍保 p50≥100k："
            f"cost×{recommended['max_cost_six']:g}（基線硬停合格）"
        )
    if best_oil_limited and (best_oil_limited.get("max_cost_six") or 0) >= 1.30:
        stands.append(
            f"油質量封頂包 `{best_oil_limited['id']}` "
            f"（oil_mass≈{best_oil_limited['oil_mass']:.2f}≤{OIL_MASS_SOFT_CAP:g}）"
            f"最遠 cost×{best_oil_limited['max_cost_six']:g} 仍六位數"
        )
    if holdout_ok:
        stands.append(
            f"密封式 holdout（替代 moment seed）基線超 W27 比例≈{holdout_seed_beat_frac:.0%}"
        )
    if not stress_gate_pass:
        risks.append(
            f"聯合閘未過：基線硬停≤{HARD_CAP:.0%} 且成本×1.5 額外 p50≥100k 嘅包數=0"
        )
        risks.append(
            f"主閘差距：最佳基線合格包喺 cost×1.5 嘅 p50 距 100k ≈{best_gap:.0f}"
            f"（W28 針距離 ≈{pin_gap:.0f}）"
        )
    risks.append(
        "抬高 max_scale 去「硬過」cost×1.5 會令基線硬停爆笠（scale-up trap）—"
        f"本波記錄 baseline_hard_fail 且基線 p50≥100k 嘅略過格≈{len(scale_up_trap)}"
    )
    if not oil_ok_soft and recommended is not None:
        risks.append(
            f"推薦包仍用接近滿傾斜 oil_mass≈{recommended.get('oil_mass'):.2f}"
            f"（軟帽 {OIL_MASS_SOFT_CAP:g}）；油限制包更早喺成本鄰域失六位數"
        )
    if is_edge_decay:
        risks.append(
            f"油線 IS≪OOS 仍在（IS combo≈{combo_is:.3f} vs OOS≈{pin_combo:.3f}）"
        )
    eq7_rows = [
        r
        for r in pack_rows
        if r["book"] == "eq7" and not r.get("skipped_cost_curve")
    ]
    if not any((r.get("max_cost_six") or 0) >= 1.25 for r in eq7_rows):
        risks.append("等權 EQ7 喺基線硬停合格前提下，成本鄰域幾乎無 p50≥100k 緩衝")
    risks.append("密封 OOS／G-11-14／G-PORT：未做（只有 moment-seed／半池 holdout）")
    risks.append("組合層 MC ≠ 密封 OOS ≠ 生產 ≠ 保證")

    condition_pack = {
        "wave29_primary_stress_gate": {
            "need": [
                "baseline hard_stop ≤ 24% AND beats W27 AND p50≥100k",
                "cost_extra×1.5 p50≥100k AND beats W27 AND hard_ok",
                "holdout moment-seed base beat_w27 ≥ 2/3",
                "W28 pin reproduce",
            ],
            "passed": bool(stress_gate_pass and holdout_ok and repro_ok),
        },
        "neighbourhood_language": {
            "allowed_if": "cite max_cost_six and that primary×1.5 still gaps",
            "best_max_cost_six": (
                recommended.get("max_cost_six") if recommended else None
            ),
            "note_zh": (
                "可以講「成本鄰域×{:.2f} 內研究中位仍≥100k」，"
                "但唔可以講「成本×1.5 抗壓六位數已成」"
            ).format(float(recommended.get("max_cost_six") or 0))
            if recommended
            else "無合格鄰域包",
        },
        "scale_up_trap": {
            "n_baseline_hard_fail_with_base_p50_ge_100k": len(scale_up_trap),
            "note_zh": "單靠抬高 max_scale 可喺 cost×1.5 做出 p50≥100k，但基線硬停不合格 → 唔認聯合條件包",
        },
        "oil_limit": {
            "soft_cap": OIL_MASS_SOFT_CAP,
            "full_oil_mass": full_oil_mass,
            "best_oil_limited_id": (
                best_oil_limited["id"] if best_oil_limited else None
            ),
            "best_oil_limited_max_cost_six": (
                best_oil_limited.get("max_cost_six") if best_oil_limited else None
            ),
        },
        "recommended_pack": (
            {
                "id": recommended["id"],
                "book": recommended["book"],
                "deg": recommended["deg"],
                "tap": recommended["tap"],
                "floor": recommended["floor"],
                "max_scale": recommended["max_scale"],
                "oil_mass": recommended.get("oil_mass"),
                "max_cost_six": recommended.get("max_cost_six"),
                "baseline": {
                    "p": recommended["baseline"]["p_hit_100k"],
                    "p50": recommended["baseline"]["final_p50"],
                    "hard": recommended["baseline"]["p_hard_stop"],
                },
                "cost_x1p5": recommended.get("cost_x1p5"),
            }
            if recommended
            else None
        ),
        "w28_pin_retained": {
            "id": W28_ID,
            "role": "research_lever_vs_W27_under_disclosed_tilt",
            "cost_x1p5_gap_to_100k": pin_gap,
            "max_cost_six": pin_pack.get("max_cost_six"),
        },
    }

    ts = now_hk()
    # Slim pack_rows for calibration (drop full curves for skipped / keep top + pin)
    top_for_cal = ranked[:40]
    pin_for_cal = [pin_row] if pin_row else []
    oil_for_cal = [best_oil_limited] if best_oil_limited else []
    seen_ids = set()
    slim_packs = []
    for r in pin_for_cal + top_for_cal + oil_for_cal:
        if not r or r["id"] in seen_ids:
            continue
        seen_ids.add(r["id"])
        slim = {k: v for k, v in r.items() if k != "cost_curve"}
        # keep a short cost curve snapshot if present
        if r.get("cost_curve"):
            slim["cost_curve_snapshot"] = {
                k: r["cost_curve"][k]
                for k in r["cost_curve"]
                if k
                in (
                    "cost_x1.25",
                    "cost_x1.3",
                    "cost_x1.35",
                    "cost_x1.4",
                    "cost_x1.45",
                    "cost_x1.5",
                    "cost_x1.55",
                    "cost_x1.6",
                )
            }
        slim_packs.append(slim)

    skip_counts: Dict[str, int] = {}
    for r in pack_rows:
        if r.get("skipped_cost_curve"):
            reason = str(r.get("skip_reason") or "unknown")
            skip_counts[reason] = skip_counts.get(reason, 0) + 1

    one_liner = (
        f"Wave29 抗壓：聯合閘 cost×1.5＋基線硬停＝{'過' if stress_gate_pass else '未過'}。"
        f" 最佳條件包 `{recommended['id'] if recommended else 'none'}` "
        f"最遠六位數鄰域 cost×{recommended.get('max_cost_six') if recommended else 'n/a'}；"
        f"主閘×1.5 差距≈{best_gap:.0f}。"
        f" success_claim={success_claim}。密封 OOS 未做。唔改生產 8%。ENABLE=false。期望≠保證。"
    )

    calibration = {
        "tag": "WAVE29_STRESS_100K_CALIBRATION",
        "claim_id": "WAVE29-STRESS-100K-V1",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "n_paths_note": N_PATHS_NOTE,
        "rng_seed": RNG_SEED,
        "hard_cap": HARD_CAP,
        "six_digit": SIX_DIGIT,
        "cost_primary": COST_PRIMARY,
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave28_robust_summary_sha256": sha256_file(W28_ROBUST_SUMMARY),
            "wave28_median_summary_sha256": (
                sha256_file(W28_MEDIAN_SUMMARY) if W28_MEDIAN_SUMMARY.is_file() else None
            ),
            "wave28_robust_status": w28r.get("status"),
            "wave28_six_digit_claim": w28r.get("six_digit_claim"),
        },
        "w28_pin": {
            "id": W28_ID,
            "baseline": baseline,
            "cost_x1p5": cost15_pin,
            "gap_to_100k_at_cost1p5": pin_gap,
            "repro_ok": repro_ok,
            "oil_mass_full": full_oil_mass,
            "max_cost_six": pin_pack.get("max_cost_six"),
        },
        "search": {
            "n_packs": len(pack_rows),
            "n_eligible_any_cost_six": len(eligible),
            "n_joint_pass_cost1p5": len(joint_passers),
            "skip_counts": skip_counts,
            "books": books,
            "micros": micros,
            "scales": scales,
            "ranked_top": slim_packs,
        },
        "seed_stability": seed_reports,
        "holdout": {
            "sealed_oos_for_book": False,
            "note": (
                "moment-matched alternate seeds + temporal half pools; "
                "NOT G-11-14 / G-PORT calendar seal"
            ),
            "holdout_ok": holdout_ok,
            "seed_base_beat_frac": holdout_seed_beat_frac,
            "rows": holdout_rows,
            "is_edge_rebuild": {
                "combo_e_r": combo_is,
                "cell": is_cell,
                "is_edge_decay": is_edge_decay,
            },
        },
        "gates": {
            "stress_100k_joint": stress_gate_pass,
            "holdout_ok": holdout_ok,
            "repro_ok": repro_ok,
            "success_claim": success_claim,
            "six_digit_claim": six_digit_claim,
            "status": status,
            "best_gap_to_100k_at_cost1p5": best_gap,
            "pin_gap_to_100k_at_cost1p5": pin_gap,
            "best_c15_among_baseline_ok": (
                {
                    "id": best_c15["id"],
                    "cost_x1p5": best_c15.get("cost_x1p5"),
                    "max_cost_six": best_c15.get("max_cost_six"),
                    "oil_mass": best_c15.get("oil_mass"),
                }
                if best_c15
                else None
            ),
        },
        "condition_pack": condition_pack,
        "stands": stands,
        "overfit_risks": risks,
        "book_meta": book_meta_cache,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
        },
        "one_liner_zh": one_liner,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave29_stress_100k_calibration.json", calibration)

    summary = {
        "tag": "WAVE29_STRESS_100K_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "headline": {
            "w28_pin_cost_x1p5": {
                "p": cost15_pin["p_hit_100k"],
                "p50": cost15_pin["final_p50"],
                "hard": cost15_pin["p_hard_stop"],
                "gap_to_100k": pin_gap,
            },
            "recommended_pack": condition_pack["recommended_pack"],
            "best_oil_limited": (
                {
                    "id": best_oil_limited["id"],
                    "oil_mass": best_oil_limited.get("oil_mass"),
                    "max_cost_six": best_oil_limited.get("max_cost_six"),
                    "cost_x1p5": best_oil_limited.get("cost_x1p5"),
                    "baseline": {
                        "p": best_oil_limited["baseline"]["p_hit_100k"],
                        "p50": best_oil_limited["baseline"]["final_p50"],
                        "hard": best_oil_limited["baseline"]["p_hard_stop"],
                    },
                }
                if best_oil_limited
                else None
            ),
            "joint_pass_n": len(joint_passers),
            "scale_up_trap_n": len(scale_up_trap),
            "holdout_ok": holdout_ok,
            "best_gap_to_100k_at_cost1p5": best_gap,
        },
        "stands": stands,
        "overfit_risks": risks,
        "condition_pack": condition_pack,
        "one_liner_zh": one_liner,
        "calibration_sha256": cal_sha,
    }
    sum_sha = write_json(OUT_DIR / "wave29_stress_100k_summary.json", summary)

    handoff = {
        "handoff_id": "WAVE29-STRESS-100K-DESKTOP",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "recommended_pack": condition_pack["recommended_pack"],
        "w28_pin": calibration["w28_pin"],
        "gates": calibration["gates"],
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
    }
    hand_sha = write_json(OUT_DIR / "wave29_stress_100k_handoff.json", handoff)

    index = {
        "tag": "WAVE29_STRESS_100K_INDEX",
        "ts_hk": ts,
        "out_dir": str(OUT_DIR),
        "files": {
            "calibration": "wave29_stress_100k_calibration.json",
            "calibration_sha256": cal_sha,
            "summary": "wave29_stress_100k_summary.json",
            "summary_sha256": sum_sha,
            "handoff": "wave29_stress_100k_handoff.json",
            "handoff_sha256": hand_sha,
        },
        "status": status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "ENABLE": False,
    }
    write_json(OUT_DIR / "wave29_stress_100k_index.json", index)

    print(one_liner, flush=True)
    print(
        f"status={status} success_claim={success_claim} six_digit={six_digit_claim}",
        flush=True,
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

"""
RESEARCH_ONLY — Wave30 gap-close around Wave29 best pack (AC-124).

Wave29 result (honest):
  Best pack full × DEG0.30/TAP0.28/FL0.30 × R5%/S0.85
  → baseline hard≈22.9% (cap 24%); cost×1.5 p50≈98.0k (gap≈2.0k); P≈55.6%
  Joint gate 0/800. Raising S→1.0 blows baseline hard (scale-up trap).

Wave30 goals:
  1) Micro / weight / edge search AROUND the W29 best pack to close the ~2k gap
     under the SAME joint anti-stress gate — without trading scale-up for hard-stop.
  2) success_claim only if joint gate passes; else false and report remaining gap.
  3) Holdout moment-seed + W29 pack / W28 pin reproduce.

Joint gate (unchanged):
  - Baseline: hard_stop ≤ HARD_CAP, beats W27, p50≥100k
  - cost_extra×1.5: p50≥100k, beats W27, hard_ok
  - Holdout moment-seed base beat_w27 ≥ 2/3
  - W29 best + W28 pin reproducible under this daily_r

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
from a6research.wave29_stress_100k_v1 import (  # type: ignore
    HARD_CAP,
    OIL_MASS_SOFT_CAP,
    SIX_DIGIT,
    book_combo as w29_book_combo,
    oil_capped_combo,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3030

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave30_gap_close_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W29_SUMMARY = (
    EVIDENCE_ROOT / "wave29_stress_100k_2026_12_09" / "wave29_stress_100k_summary.json"
)
W28_ROBUST_SUMMARY = (
    EVIDENCE_ROOT / "wave28_robust_2026_12_09" / "wave28_robust_summary.json"
)

# Wave29 published best pack (gap≈2k at cost×1.5)
W29_BEST_ID = "full__DEG0p30_TAP0p28_FL0p30__R0p05_S0p85"
W29_BEST_DEG = 0.30
W29_BEST_TAP = 0.28
W29_BEST_FLOOR = 0.30
W29_BEST_RISK = 0.05
W29_BEST_SCALE = 0.85
W29_BEST_BOOK = "full"

COST_NEIGH = (1.25, 1.30, 1.35, 1.40, 1.45, 1.50, 1.55, 1.60)
# Soft ban on scale-up trap: full-tilt packs with S≥SCALE_TRAP_SOFT still evaluated
# but baseline_hard_fail skips remain non-joint; we never raise S to "buy" cost×1.5.
SCALE_TRAP_SOFT = 0.95


def run_pack(
    daily_r: np.ndarray,
    *,
    combo_e_r: float,
    e5: float,
    mdd_hard: float,
    seed: int,
    deg: float = W29_BEST_DEG,
    tap: float = W29_BEST_TAP,
    floor: float = W29_BEST_FLOOR,
    base_risk: float = W29_BEST_RISK,
    max_scale: float = W29_BEST_SCALE,
    vol_shrink: float = 1.0,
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
        vol_shrink=float(vol_shrink),
        risk_taper_start_frac=float(tap),
        risk_taper_floor=float(floor),
    )
    slim = mc_slim(cell)
    slim["combo_e_r"] = float(combo_e_r)
    slim["vol_shrink"] = float(vol_shrink)
    slim["beats_w27"] = bool(
        pack_beats(slim["p_hit_100k"], slim["final_p50"], W27_PIN_P, W27_PIN_P50)
    )
    slim["p50_ge_100k"] = bool(slim["final_p50"] >= SIX_DIGIT - 1e-9)
    slim["hard_ok"] = bool(slim["p_hard_stop"] <= HARD_CAP + 1e-12)
    return slim


def asymmetric_oil_combo(
    e5: float,
    edges: Dict[str, Any],
    *,
    ts_mult: float,
    mr_mult: float,
    oil_scale: float = 1.0,
) -> Tuple[float, Dict[str, Any]]:
    w = tilt_weights(e5, edges)
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mr = float(edges["best_meanrev"]["e_r_oos"])
    w_ts = float(w["ts96"]) * float(oil_scale) * float(ts_mult)
    w_mr = float(w["meanrev"]) * float(oil_scale) * float(mr_mult)
    combo = weighted_combo([(e5, 5.0), (ts, w_ts), (mr, w_mr)])
    meta = {
        "kind": f"asymm_ts{ts_mult:g}_mr{mr_mult:g}_oil{oil_scale:g}",
        "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
        "oil_mass": w_ts + w_mr,
        "ts_mult": float(ts_mult),
        "mr_mult": float(mr_mult),
        "oil_scale": float(oil_scale),
    }
    return combo, meta


def book_combo(
    e5: float, edges: Dict[str, Any], book: str
) -> Tuple[float, Dict[str, Any]]:
    if book == "full":
        return scheme_combo(e5, edges, oil_scale=1.0)
    if book.startswith("oil"):
        raw = book[3:].replace("p", ".")
        return scheme_combo(e5, edges, oil_scale=float(raw))
    if book.startswith("cap"):
        cap = float(book.replace("cap", "").replace("p", "."))
        return oil_capped_combo(e5, edges, cap)
    if book == "ts_heavy":
        return asymmetric_oil_combo(e5, edges, ts_mult=1.15, mr_mult=0.85)
    if book == "mr_heavy":
        return asymmetric_oil_combo(e5, edges, ts_mult=0.85, mr_mult=1.15)
    if book == "ts_boost":
        return asymmetric_oil_combo(e5, edges, ts_mult=1.08, mr_mult=1.0)
    if book == "mr_boost":
        return asymmetric_oil_combo(e5, edges, ts_mult=1.0, mr_mult=1.08)
    if book == "half":
        return scheme_combo(e5, edges, half_tilt=True)
    if book == "eq7":
        return scheme_combo(e5, edges, equal7=True)
    # fallback to W29 parser for any shared tokens
    return w29_book_combo(e5, edges, book)


def pack_id(
    book: str,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    *,
    risk: float = W29_BEST_RISK,
    vol_shrink: float = 1.0,
) -> str:
    base = (
        f"{book}__DEG{deg:.2f}_TAP{tap:.2f}_FL{floor:.2f}"
        f"__R{risk:.3f}_S{scale:.2f}".replace(".", "p")
    )
    if abs(vol_shrink - 1.0) > 1e-12:
        base += f"__VS{vol_shrink:.2f}".replace(".", "p")
    return base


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
    base_risk: float,
    vol_shrink: float,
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
            base_risk=base_risk,
            max_scale=scale,
            vol_shrink=vol_shrink,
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
    if not W29_SUMMARY.is_file():
        raise SystemExit(f"missing Wave29 summary: {W29_SUMMARY}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    w29 = json.loads(W29_SUMMARY.read_text(encoding="utf-8"))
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
    # Also keep a W29-seed pool for pin reproduce honesty
    daily_r_w29 = moment_matched_daily_r(proxy, seed=20261209_2929)
    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 1000 + n_seed

    # --- 0) Reproduce W29 best + W28 pin on Wave30 daily_r ---
    pin_combo = float(pin_scheme["combo_e_r_oos"])
    w29_combo, w29_meta = book_combo(e5, edges, W29_BEST_BOOK)

    w29_base = run_pack(
        daily_r,
        combo_e_r=w29_combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W29_BEST_DEG,
        tap=W29_BEST_TAP,
        floor=W29_BEST_FLOOR,
        base_risk=W29_BEST_RISK,
        max_scale=W29_BEST_SCALE,
    )
    w29_c15 = run_pack(
        daily_r,
        combo_e_r=haircut_combo(w29_combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W29_BEST_DEG,
        tap=W29_BEST_TAP,
        floor=W29_BEST_FLOOR,
        base_risk=W29_BEST_RISK,
        max_scale=W29_BEST_SCALE,
    )
    # Cross-check on W29 seed pool
    w29_pool_c15 = run_pack(
        daily_r_w29,
        combo_e_r=haircut_combo(w29_combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W29_BEST_DEG,
        tap=W29_BEST_TAP,
        floor=W29_BEST_FLOOR,
        base_risk=W29_BEST_RISK,
        max_scale=W29_BEST_SCALE,
    )
    pin_base = run_pack(
        daily_r,
        combo_e_r=pin_combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W28_DEG,
        tap=W28_TAP,
        floor=W28_FLOOR,
        base_risk=W28_RISK,
        max_scale=W28_SCALE,
    )
    pin_c15 = run_pack(
        daily_r,
        combo_e_r=haircut_combo(pin_combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=next_seed(),
        deg=W28_DEG,
        tap=W28_TAP,
        floor=W28_FLOOR,
        base_risk=W28_RISK,
        max_scale=W28_SCALE,
    )
    w29_repro_ok = (
        abs(w29_base["final_p50"] - float(w29["headline"]["recommended_pack"]["baseline"]["p50"]))
        < 25_000.0
        and abs(w29_c15["final_p50"] - float(w29["headline"]["recommended_pack"]["cost_x1p5"]["final_p50"]))
        < 12_000.0
    )
    # Looser on new daily_r seed; also accept if W29-pool still near published
    w29_pool_ok = abs(w29_pool_c15["final_p50"] - 97958.0) < 8_000.0
    pin_repro_ok = (
        abs(pin_base["p_hit_100k"] - W28_PIN_P) < 0.05
        and abs(pin_base["final_p50"] - W28_PIN_P50) < 25_000.0
    )
    repro_ok = bool((w29_repro_ok or w29_pool_ok) and pin_repro_ok)
    print(
        f"W29best base p50={w29_base['final_p50']:.0f} hard={w29_base['p_hard_stop']:.3f} "
        f"| c1.5 p50={w29_c15['final_p50']:.0f} gap={SIX_DIGIT - w29_c15['final_p50']:.0f} "
        f"| w29_pool_c15={w29_pool_c15['final_p50']:.0f} "
        f"repro_ok={repro_ok}",
        flush=True,
    )

    # --- 1) Focused micro / weight / edge grid around W29 best ---
    books = [
        "full",
        "oil0p92",
        "oil0p95",
        "oil0p98",
        "oil1p02",
        "oil1p05",
        "ts_heavy",
        "mr_heavy",
        "ts_boost",
        "mr_boost",
        "cap8p5",
        "cap8p8",
    ]
    # Dense micro around W29 best + near-frontier W29 micros
    micros = [
        (0.30, 0.28, 0.30),  # W29 best
        (0.29, 0.28, 0.30),
        (0.31, 0.28, 0.30),
        (0.30, 0.27, 0.30),
        (0.30, 0.29, 0.30),
        (0.30, 0.28, 0.29),
        (0.30, 0.28, 0.31),
        (0.31, 0.27, 0.30),
        (0.29, 0.29, 0.30),
        (0.32, 0.28, 0.30),
        (0.33, 0.30, 0.28),  # W29 near-frontier
        (0.32, 0.29, 0.29),
        (0.31, 0.29, 0.29),
        (0.30, 0.26, 0.32),
        (0.28, 0.28, 0.32),
        (0.34, 0.30, 0.28),
    ]
    # Careful scale band — NO jump to 1.0; soft-trap ≥0.95 still recorded as skip
    scales = [0.82, 0.83, 0.84, 0.85, 0.86, 0.87, 0.88, 0.90]
    risks = [0.048, 0.050, 0.052]
    # vol_shrink as hard-headroom lever (≤1); not a scale-up substitute
    vol_shrinks = [1.00, 0.97, 0.95]

    # Phase A: full book × dense micro × scale × risk@0.05 × vol=1 (core)
    # Phase B: weight books × best micro neighbourhood × scale@0.85/0.86/0.87 × risk 0.05
    # Phase C: vol_shrink / risk micro on top candidates (done post-rank on top + explicit small grid)
    pack_rows: List[Dict[str, Any]] = []
    book_meta_cache: Dict[str, Dict[str, Any]] = {}

    def evaluate_cell(
        book: str,
        deg: float,
        tap: float,
        floor: float,
        scale: float,
        risk: float,
        vol_shrink: float,
    ) -> None:
        if book not in book_meta_cache:
            combo, meta = book_combo(e5, edges, book)
            book_meta_cache[book] = {"combo": combo, "meta": meta}
        combo = float(book_meta_cache[book]["combo"])
        meta = book_meta_cache[book]["meta"]
        oil_mass = float(
            meta.get("oil_mass")
            or sum(
                float(v)
                for k, v in (meta.get("weights") or {}).items()
                if k != "locked5_total"
            )
        )
        pid = pack_id(book, deg, tap, floor, scale, risk=risk, vol_shrink=vol_shrink)
        base = run_pack(
            daily_r,
            combo_e_r=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed=next_seed(),
            deg=deg,
            tap=tap,
            floor=floor,
            base_risk=risk,
            max_scale=scale,
            vol_shrink=vol_shrink,
        )
        if not base["hard_ok"] or not base["beats_w27"]:
            pack_rows.append(
                {
                    "id": pid,
                    "book": book,
                    "deg": deg,
                    "tap": tap,
                    "floor": floor,
                    "max_scale": scale,
                    "base_risk": risk,
                    "vol_shrink": vol_shrink,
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
                    "scale_trap_zone": bool(scale >= SCALE_TRAP_SOFT - 1e-12),
                }
            )
            return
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
            base_risk=risk,
            vol_shrink=vol_shrink,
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
                "id": pid,
                "book": book,
                "deg": deg,
                "tap": tap,
                "floor": floor,
                "max_scale": scale,
                "base_risk": risk,
                "vol_shrink": vol_shrink,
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
                "scale_trap_zone": bool(scale >= SCALE_TRAP_SOFT - 1e-12),
            }
        )

    # Phase A — core full-book micro×scale @ R=0.05, VS=1
    print("phase_A full micro×scale …", flush=True)
    for deg, tap, floor in micros:
        for scale in scales:
            evaluate_cell("full", deg, tap, floor, scale, 0.050, 1.0)

    # Phase B — weight/edge books around W29 micro + 2 neighbours × key scales
    print("phase_B weight/edge …", flush=True)
    micro_focus = [
        (0.30, 0.28, 0.30),
        (0.31, 0.28, 0.30),
        (0.30, 0.27, 0.30),
        (0.33, 0.30, 0.28),
        (0.32, 0.29, 0.29),
    ]
    scale_focus = [0.84, 0.85, 0.86, 0.87, 0.88]
    for book in books:
        if book == "full":
            continue
        for deg, tap, floor in micro_focus:
            for scale in scale_focus:
                evaluate_cell(book, deg, tap, floor, scale, 0.050, 1.0)

    # Phase C — risk + vol_shrink micro on full @ W29 micro + best scale band
    print("phase_C risk/vol_shrink …", flush=True)
    for risk in risks:
        for vs in vol_shrinks:
            if abs(risk - 0.05) < 1e-12 and abs(vs - 1.0) < 1e-12:
                continue  # already in phase A
            for deg, tap, floor in [
                (0.30, 0.28, 0.30),
                (0.31, 0.28, 0.30),
                (0.33, 0.30, 0.28),
            ]:
                for scale in [0.84, 0.85, 0.86, 0.87]:
                    evaluate_cell("full", deg, tap, floor, scale, risk, vs)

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
        # Prefer joint passers WITHOUT vol_shrink assist (VS=1) and R≈0.05 —
        # vol_shrink<1 is a disclosed secondary lever, not the primary gap-close claim.
        # Then farthest cost-six / smallest c1.5 gap / lower oil / lower hard.
        oil_pen = 0 if float(r.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9 else 1
        trap_pen = 1 if r.get("scale_trap_zone") else 0
        vs = float(r.get("vol_shrink") or 1.0)
        vs_pen = 0 if abs(vs - 1.0) < 1e-12 else 1
        risk = float(r.get("base_risk") or W29_BEST_RISK)
        risk_pen = abs(risk - W29_BEST_RISK)
        gap = float((r.get("cost_x1p5") or {}).get("gap_to_100k") or 1e9)
        return (
            0 if r.get("joint_pass_cost1p5") else 1,
            vs_pen,
            risk_pen,
            -(r.get("max_cost_six") or 0.0),
            gap,
            trap_pen,
            oil_pen,
            float(r["baseline"]["p_hard_stop"]),
            -float(r["baseline"]["final_p50"]),
        )

    ranked = sorted(
        [r for r in pack_rows if not r.get("skipped_cost_curve")],
        key=rank_key,
    )
    best = ranked[0] if ranked else None
    best_oil_limited = next(
        (
            r
            for r in ranked
            if float(r.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9
        ),
        None,
    )
    best_c15 = (
        sorted(
            [r for r in pack_rows if not r.get("skipped_cost_curve")],
            key=lambda r: (
                -float((r.get("cost_x1p5") or {}).get("final_p50") or 0.0),
                -float((r.get("cost_x1p5") or {}).get("p_hit_100k") or 0.0),
                float(r["baseline"]["p_hard_stop"]),
            ),
        )[0]
        if any(not r.get("skipped_cost_curve") for r in pack_rows)
        else None
    )

    scale_up_trap = [
        r
        for r in pack_rows
        if r.get("skipped_cost_curve")
        and r.get("skip_reason") == "baseline_hard_fail"
        and float(r["baseline"].get("final_p50") or 0) >= SIX_DIGIT
    ]

    # --- 2) Seed stability ---
    def five_seed(
        combo: float,
        deg: float,
        tap: float,
        floor: float,
        scale: float,
        risk: float,
        vol_shrink: float,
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
                seed=RNG_SEED + 8000 + i * 19 + (sum(ord(ch) for ch in label) % 97),
                deg=deg,
                tap=tap,
                floor=floor,
                base_risk=risk,
                max_scale=scale,
                vol_shrink=vol_shrink,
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
            "n_six": int(sum(1 for r in rows if r["p50_ge_100k"])),
            "rows": rows,
        }

    seed_reports: List[Dict[str, Any]] = []
    seed_reports.append(
        five_seed(
            w29_combo,
            W29_BEST_DEG,
            W29_BEST_TAP,
            W29_BEST_FLOOR,
            W29_BEST_SCALE,
            W29_BEST_RISK,
            1.0,
            COST_PRIMARY,
            "w29_best_c1p5",
        )
    )
    seed_reports.append(
        five_seed(
            pin_combo,
            W28_DEG,
            W28_TAP,
            W28_FLOOR,
            W28_SCALE,
            W28_RISK,
            1.0,
            COST_PRIMARY,
            "w28_pin_c1p5",
        )
    )

    # Seed-confirm top VS=1 joint passers; pick recommended from confirmed set.
    vs1_joints = sorted(
        [
            r
            for r in joint_passers
            if abs(float(r.get("vol_shrink") or 1.0) - 1.0) < 1e-12
            and abs(float(r.get("base_risk") or W29_BEST_RISK) - W29_BEST_RISK) < 1e-9
        ],
        key=rank_key,
    )
    confirm_reports: List[Dict[str, Any]] = []
    for jp in vs1_joints[:24]:
        rep = five_seed(
            float(jp["combo_e_r"]),
            float(jp["deg"]),
            float(jp["tap"]),
            float(jp["floor"]),
            float(jp["max_scale"]),
            float(jp["base_risk"]),
            float(jp["vol_shrink"]),
            COST_PRIMARY,
            f"confirm_{jp['id'][:48]}",
        )
        rep["pack_id"] = jp["id"]
        rep["confirmed"] = bool(
            rep.get("all_six")
            or (
                float(rep.get("p50_mean") or 0) >= SIX_DIGIT - 1e-9
                and int(rep.get("n_six") or 0) >= 3
            )
        )
        confirm_reports.append(rep)
        seed_reports.append(rep)
    confirmed_ids = {r["pack_id"] for r in confirm_reports if r.get("confirmed")}
    if confirmed_ids:
        best = sorted(
            [r for r in vs1_joints if r["id"] in confirmed_ids],
            key=lambda r: (
                -next(x["n_six"] for x in confirm_reports if x["pack_id"] == r["id"]),
                -next(x["p50_mean"] for x in confirm_reports if x["pack_id"] == r["id"]),
                float(r["baseline"]["p_hard_stop"]),
            ),
        )[0]
        best["seed_confirm"] = next(
            x for x in confirm_reports if x["pack_id"] == best["id"]
        )
    elif best is not None:
        seed_reports.append(
            five_seed(
                float(best["combo_e_r"]),
                float(best["deg"]),
                float(best["tap"]),
                float(best["floor"]),
                float(best["max_scale"]),
                float(best["base_risk"]),
                float(best["vol_shrink"]),
                COST_PRIMARY,
                "best_pack_c1p5",
            )
        )
    print(
        f"seed_reports n={len(seed_reports)} "
        f"vs1_confirm_tested={len(confirm_reports)} "
        f"vs1_confirm_ok={len(confirmed_ids)}",
        flush=True,
    )

    # --- 3) Holdout ---
    holdout_seeds = (RNG_SEED + 111, RNG_SEED + 222, RNG_SEED + 333)
    holdout_rows: List[Dict[str, Any]] = []

    def holdout_eval(pack: Dict[str, Any], tag: str) -> List[Dict[str, Any]]:
        out = []
        combo = float(pack["combo_e_r"])
        for hs in holdout_seeds:
            d_h = moment_matched_daily_r(proxy, seed=hs)
            for cost, clabel in ((1.0, "base"), (COST_PRIMARY, "c1p5")):
                cell = run_pack(
                    d_h,
                    combo_e_r=haircut_combo(combo, cost),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed=next_seed(),
                    deg=float(pack["deg"]),
                    tap=float(pack["tap"]),
                    floor=float(pack["floor"]),
                    base_risk=float(pack.get("base_risk", W29_BEST_RISK)),
                    max_scale=float(pack["max_scale"]),
                    vol_shrink=float(pack.get("vol_shrink", 1.0)),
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
                    base_risk=float(pack.get("base_risk", W29_BEST_RISK)),
                    max_scale=float(pack["max_scale"]),
                    vol_shrink=float(pack.get("vol_shrink", 1.0)),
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
        mid = len(daily_r) // 2
        for pname, pool in (("first_half", daily_r[:mid]), ("second_half", daily_r[mid:])):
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
                    base_risk=float(pack.get("base_risk", W29_BEST_RISK)),
                    max_scale=float(pack["max_scale"]),
                    vol_shrink=float(pack.get("vol_shrink", 1.0)),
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

    w29_anchor = {
        "id": W29_BEST_ID,
        "combo_e_r": w29_combo,
        "deg": W29_BEST_DEG,
        "tap": W29_BEST_TAP,
        "floor": W29_BEST_FLOOR,
        "max_scale": W29_BEST_SCALE,
        "base_risk": W29_BEST_RISK,
        "vol_shrink": 1.0,
        "max_cost_six": 1.45,
    }
    holdout_rows.extend(holdout_eval(w29_anchor, "w29_best"))
    if best is not None and best["id"] != W29_BEST_ID:
        holdout_rows.extend(holdout_eval(best, "best_pack"))
    elif best is not None:
        # same id family — still tag
        holdout_rows.extend(holdout_eval(best, "best_pack"))
    if best_oil_limited is not None and (
        best is None or best_oil_limited["id"] != best["id"]
    ):
        holdout_rows.extend(holdout_eval(best_oil_limited, "oil_limited"))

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
        deg=W29_BEST_DEG,
        tap=W29_BEST_TAP,
        floor=W29_BEST_FLOOR,
        base_risk=W29_BEST_RISK,
        max_scale=W29_BEST_SCALE,
    )
    is_edge_decay = float(combo_is) < 0.6 * float(pin_combo)

    holdout_tag = "best_pack" if best else "w29_best"
    holdout_seed_beat_frac = (
        sum(
            1
            for r in holdout_rows
            if r["holdout_kind"] == "moment_seed_holdout"
            and r["cost_label"] == "base"
            and r["pack_tag"] == holdout_tag
            and r["beats_w27"]
        )
        / max(
            1,
            sum(
                1
                for r in holdout_rows
                if r["holdout_kind"] == "moment_seed_holdout"
                and r["cost_label"] == "base"
                and r["pack_tag"] == holdout_tag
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
    # Joint gate requires discovery joint + holdout + repro.
    # Additionally: if joint passer exists, require 5-seed all_six OR p50_mean≥100k
    # for the recommended joint pack (honesty on seed noise).
    stress_gate_pass = bool(joint_passers)
    # Recommended already prefer seed-confirmed VS=1 joint (see confirm_reports above).
    recommended = best
    seed_confirms_joint = bool(
        recommended is not None
        and recommended.get("joint_pass_cost1p5")
        and (
            (recommended.get("seed_confirm") or {}).get("confirmed")
            or recommended["id"] in confirmed_ids
        )
    )

    oil_ok_soft = bool(
        recommended is not None
        and float(recommended.get("oil_mass") or 99) <= OIL_MASS_SOFT_CAP + 1e-9
    )

    pin_gap = float(SIX_DIGIT - pin_c15["final_p50"])
    w29_gap = float(SIX_DIGIT - w29_c15["final_p50"])
    best_gap = (
        float(recommended["cost_x1p5"]["gap_to_100k"])
        if recommended and recommended.get("cost_x1p5")
        else w29_gap
    )

    recommended_vs1 = bool(
        recommended is not None
        and abs(float(recommended.get("vol_shrink") or 1.0) - 1.0) < 1e-12
    )
    if (
        stress_gate_pass
        and holdout_ok
        and repro_ok
        and seed_confirms_joint
        and recommended_vs1
        and recommended is not None
        and recommended.get("joint_pass_cost1p5")
    ):
        status = "STRESS_100K_PASS_CONDITIONAL"
        success_claim = True
        six_digit_claim = True
    elif stress_gate_pass and holdout_ok and repro_ok and not recommended_vs1:
        # Only vol_shrink-assisted joint — disclose, do not primary-claim
        status = "STRESS_JOINT_VOL_SHRINK_ASSIST_ONLY"
        success_claim = False
        six_digit_claim = False
    elif stress_gate_pass and holdout_ok and repro_ok:
        # Discovery joint but seed not stable — do NOT claim
        status = "STRESS_JOINT_DISCOVERY_SEED_UNSTABLE"
        success_claim = False
        six_digit_claim = False
    elif (
        recommended is not None
        and (recommended.get("max_cost_six") or 0) >= 1.45
        and holdout_ok
        and best_gap <= 2500.0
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

    # Closed vs W29?
    gap_closed_vs_w29 = best_gap < w29_gap - 100.0  # meaningful close
    joint_improved = len(joint_passers) > 0

    stands: List[str] = []
    risks: List[str] = []
    if repro_ok:
        stands.append("W29 最佳包／W28 針喺本輪可對齊重現（組合層 MC）")
    if joint_improved:
        stands.append(
            f"發現池聯合閘通過包數={len(joint_passers)}（相對 W29 嘅 0）"
        )
    if recommended and (recommended.get("max_cost_six") or 0) >= 1.45:
        stands.append(
            f"條件包 `{recommended['id']}` 最遠六位數鄰域 cost×"
            f"{recommended['max_cost_six']:g}（基線硬停合格）"
        )
    if holdout_ok:
        stands.append(
            f"密封式 holdout（替代 moment seed）基線超 W27 比例≈{holdout_seed_beat_frac:.0%}"
        )
    if gap_closed_vs_w29:
        stands.append(
            f"主閘差距相對 W29 收窄：{w29_gap:.0f} → {best_gap:.0f}"
        )
    if not stress_gate_pass:
        risks.append(
            f"聯合閘未過：基線硬停≤{HARD_CAP:.0%} 且成本×1.5 額外 p50≥100k 嘅包數=0"
        )
        risks.append(
            f"主閘差距：最佳基線合格包喺 cost×1.5 嘅 p50 距 100k ≈{best_gap:.0f}"
            f"（W29 錨點距離 ≈{w29_gap:.0f}；W28 針 ≈{pin_gap:.0f}）"
        )
    elif not seed_confirms_joint:
        risks.append(
            "發現池有聯合通過格，但 5-seed 未穩定全過／中位均值未穩站 100k → success_claim=false"
        )
    risks.append(
        "唔用抬 max_scale 換硬停爆炸——scale-up trap 略過格≈"
        f"{len(scale_up_trap)}（S≥{SCALE_TRAP_SOFT:g} 區另標 scale_trap_zone）"
    )
    if not oil_ok_soft and recommended is not None:
        risks.append(
            f"推薦包 oil_mass≈{recommended.get('oil_mass'):.2f}"
            f"（軟帽 {OIL_MASS_SOFT_CAP:g}）"
        )
    if is_edge_decay:
        risks.append(
            f"油線 IS≪OOS 仍在（IS combo≈{combo_is:.3f} vs OOS≈{pin_combo:.3f}）"
        )
    risks.append("密封 OOS／G-11-14／G-PORT：未做（只有 moment-seed／半池 holdout）")
    risks.append("組合層 MC ≠ 密封 OOS ≠ 生產 ≠ 保證")

    condition_pack = {
        "wave30_primary_stress_gate": {
            "need": [
                "baseline hard_stop ≤ 24% AND beats W27 AND p50≥100k",
                "cost_extra×1.5 p50≥100k AND beats W27 AND hard_ok",
                "holdout moment-seed base beat_w27 ≥ 2/3",
                "W29 best + W28 pin reproduce",
                "5-seed confirm (all_six OR p50_mean≥100k with ≥3/5 six)",
            ],
            "passed": bool(
                stress_gate_pass and holdout_ok and repro_ok and seed_confirms_joint
            ),
        },
        "no_scale_up_trade": {
            "rule_zh": "唔用抬 scale 換硬停爆炸；baseline_hard_fail 唔認聯合條件包",
            "scale_trap_soft": SCALE_TRAP_SOFT,
            "n_baseline_hard_fail_with_base_p50_ge_100k": len(scale_up_trap),
        },
        "vol_shrink_policy": {
            "primary_claim_requires_vol_shrink": 1.0,
            "note_zh": (
                "vol_shrink<1 可作硬停頭寸診斷槓桿，但主推薦／success_claim "
                "優先用 VS=1 微網／權重／edge 通過包；VS 輔助包另列"
            ),
            "n_joint_vs1": sum(
                1
                for r in joint_passers
                if abs(float(r.get("vol_shrink") or 1.0) - 1.0) < 1e-12
            ),
            "n_joint_vs_lt1": sum(
                1
                for r in joint_passers
                if abs(float(r.get("vol_shrink") or 1.0) - 1.0) >= 1e-12
            ),
        },
        "neighbourhood_language": {
            "allowed_if": "cite max_cost_six and that primary×1.5 still gaps unless joint passed",
            "best_max_cost_six": (
                recommended.get("max_cost_six") if recommended else None
            ),
            "note_zh": (
                (
                    "聯合閘已過（條件性）"
                    if success_claim
                    else (
                        "可以講「成本鄰域×{:.2f} 內研究中位仍≥100k」，"
                        "但唔可以講「成本×1.5 抗壓六位數已成」"
                    ).format(float(recommended.get("max_cost_six") or 0))
                    if recommended
                    else "無合格鄰域包"
                )
            ),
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
        "w29_anchor": {
            "id": W29_BEST_ID,
            "baseline": {
                "p": w29_base["p_hit_100k"],
                "p50": w29_base["final_p50"],
                "hard": w29_base["p_hard_stop"],
            },
            "cost_x1p5": {
                "p": w29_c15["p_hit_100k"],
                "p50": w29_c15["final_p50"],
                "hard": w29_c15["p_hard_stop"],
                "gap_to_100k": w29_gap,
            },
            "w29_pool_c15_p50": w29_pool_c15["final_p50"],
        },
        "recommended_pack": (
            {
                "id": recommended["id"],
                "book": recommended["book"],
                "deg": recommended["deg"],
                "tap": recommended["tap"],
                "floor": recommended["floor"],
                "max_scale": recommended["max_scale"],
                "base_risk": recommended.get("base_risk"),
                "vol_shrink": recommended.get("vol_shrink"),
                "oil_mass": recommended.get("oil_mass"),
                "max_cost_six": recommended.get("max_cost_six"),
                "baseline": {
                    "p": recommended["baseline"]["p_hit_100k"],
                    "p50": recommended["baseline"]["final_p50"],
                    "hard": recommended["baseline"]["p_hard_stop"],
                },
                "cost_x1p5": recommended.get("cost_x1p5"),
                "joint_pass_cost1p5": recommended.get("joint_pass_cost1p5"),
            }
            if recommended
            else None
        ),
        "w28_pin_retained": {
            "id": W28_ID,
            "role": "research_lever_vs_W27_under_disclosed_tilt",
            "cost_x1p5_gap_to_100k": pin_gap,
        },
    }

    ts = now_hk()
    top_for_cal = ranked[:50]
    seen_ids = set()
    slim_packs = []
    for r in top_for_cal:
        if not r or r["id"] in seen_ids:
            continue
        seen_ids.add(r["id"])
        slim = {k: v for k, v in r.items() if k != "cost_curve"}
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
        f"Wave30 收口：聯合閘 cost×1.5＋基線硬停＝{'過' if (stress_gate_pass and seed_confirms_joint) else '未過'}。"
        f" 最佳 `{recommended['id'] if recommended else 'none'}` "
        f"最遠六位數鄰域 cost×{recommended.get('max_cost_six') if recommended else 'n/a'}；"
        f"主閘×1.5 差距≈{best_gap:.0f}（W29≈{w29_gap:.0f}）。"
        f" success_claim={success_claim}。密封 OOS 未做。唔改生產 8%。ENABLE=false。期望≠保證。"
    )

    calibration = {
        "tag": "WAVE30_GAP_CLOSE_CALIBRATION",
        "claim_id": "WAVE30-GAP-CLOSE-V1",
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
            "wave29_summary_sha256": sha256_file(W29_SUMMARY),
            "wave28_robust_summary_sha256": (
                sha256_file(W28_ROBUST_SUMMARY) if W28_ROBUST_SUMMARY.is_file() else None
            ),
            "wave29_status": w29.get("status"),
            "wave29_success_claim": w29.get("success_claim"),
            "wave29_best_id": W29_BEST_ID,
        },
        "anchors": {
            "w29_best": {
                "id": W29_BEST_ID,
                "baseline": w29_base,
                "cost_x1p5": w29_c15,
                "gap_to_100k_at_cost1p5": w29_gap,
                "w29_pool_c15": w29_pool_c15,
                "repro_ok": w29_repro_ok or w29_pool_ok,
            },
            "w28_pin": {
                "id": W28_ID,
                "baseline": pin_base,
                "cost_x1p5": pin_c15,
                "gap_to_100k_at_cost1p5": pin_gap,
                "repro_ok": pin_repro_ok,
            },
            "repro_ok": repro_ok,
        },
        "search": {
            "n_packs": len(pack_rows),
            "n_eligible_any_cost_six": len(eligible),
            "n_joint_pass_cost1p5": len(joint_passers),
            "skip_counts": skip_counts,
            "books": books,
            "micros": micros,
            "scales": scales,
            "risks": risks,
            "vol_shrinks": vol_shrinks,
            "ranked_top": slim_packs,
            "joint_passer_ids": [r["id"] for r in joint_passers[:20]],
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
            "seed_confirms_joint": seed_confirms_joint,
            "holdout_ok": holdout_ok,
            "repro_ok": repro_ok,
            "success_claim": success_claim,
            "six_digit_claim": six_digit_claim,
            "status": status,
            "best_gap_to_100k_at_cost1p5": best_gap,
            "w29_gap_to_100k_at_cost1p5": w29_gap,
            "pin_gap_to_100k_at_cost1p5": pin_gap,
            "gap_closed_vs_w29": gap_closed_vs_w29,
            "best_c15_among_baseline_ok": (
                {
                    "id": best_c15["id"],
                    "cost_x1p5": best_c15.get("cost_x1p5"),
                    "max_cost_six": best_c15.get("max_cost_six"),
                    "oil_mass": best_c15.get("oil_mass"),
                    "base_risk": best_c15.get("base_risk"),
                    "vol_shrink": best_c15.get("vol_shrink"),
                }
                if best_c15
                else None
            ),
        },
        "condition_pack": condition_pack,
        "stands": stands,
        "overfit_risks": risks,
        "book_meta": {k: v["meta"] for k, v in book_meta_cache.items()},
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_scale_up_for_hard_stop": True,
        },
        "one_liner_zh": one_liner,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave30_gap_close_calibration.json", calibration)

    summary = {
        "tag": "WAVE30_GAP_CLOSE_SUMMARY",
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
            "w29_anchor_cost_x1p5": {
                "p": w29_c15["p_hit_100k"],
                "p50": w29_c15["final_p50"],
                "hard": w29_c15["p_hard_stop"],
                "gap_to_100k": w29_gap,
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
            "seed_confirms_joint": seed_confirms_joint,
            "best_gap_to_100k_at_cost1p5": best_gap,
            "w29_gap_to_100k_at_cost1p5": w29_gap,
            "gap_closed_vs_w29": gap_closed_vs_w29,
        },
        "stands": stands,
        "overfit_risks": risks,
        "condition_pack": condition_pack,
        "one_liner_zh": one_liner,
        "calibration_sha256": cal_sha,
    }
    sum_sha = write_json(OUT_DIR / "wave30_gap_close_summary.json", summary)

    handoff = {
        "handoff_id": "WAVE30-GAP-CLOSE-DESKTOP",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "recommended_pack": condition_pack["recommended_pack"],
        "w29_anchor": condition_pack["w29_anchor"],
        "gates": calibration["gates"],
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
    }
    hand_sha = write_json(OUT_DIR / "wave30_gap_close_handoff.json", handoff)

    index = {
        "tag": "WAVE30_GAP_CLOSE_INDEX",
        "ts_hk": ts,
        "out_dir": str(OUT_DIR),
        "files": {
            "calibration": "wave30_gap_close_calibration.json",
            "calibration_sha256": cal_sha,
            "summary": "wave30_gap_close_summary.json",
            "summary_sha256": sum_sha,
            "handoff": "wave30_gap_close_handoff.json",
            "handoff_sha256": hand_sha,
        },
        "status": status,
        "success_claim": success_claim,
        "six_digit_claim": six_digit_claim,
        "ENABLE": False,
    }
    write_json(OUT_DIR / "wave30_gap_close_index.json", index)

    print(one_liner, flush=True)
    print(
        f"status={status} success_claim={success_claim} six_digit={six_digit_claim}",
        flush=True,
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

"""
RESEARCH_ONLY — Wave28 median climb (on the Wave27 needle).

Wave27 needle (published):
  EQ7_FAILFADE+MEANREV × MICRO_DEG0p32_TAP0p40_FL0p25 × R0.05 / max_scale=2.0
  → P≈42.7% / p50≈54.2k (5-seed mean P≈43.2%)

Angles (vol_shrink=1 only; no fabricated bars):
  1) Dense degrade×taper×floor micro-grid AT the needle risk (not at scale 3)
  2) Measured-edge bookkeeping (W23–W25) crossed with the best micro layers
  3) Disclosed OOS-tilt weights
  4) Risk curve around the needle — higher base risk or higher max_scale is
     excluded from success (do not buy P by adding risk)

Success vs the published W27 needle AND this-run reconfirm, and only if a
fresh 5-seed mean also clears pack_beats. Same parameters as the needle are
a reconfirm, not a new lever. Cells whose hard-stop rate is materially worse
than this-run needle are not success. Prod 8% untouched. ENABLE=false.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore
    moment_matched_daily_r,
)
from a6research.relaxed_mdd_100k_theory_v1 import (  # type: ignore
    first_principles,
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
    load_json,
    pack_beats,
)
from a6research.wave27_ceiling_v1 import (  # type: ignore
    build_edge_schemes,
    weighted_combo,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_28
W27_RNG_SEED = 20261209_27
# Wave27 risk curve: second base starts at ri=10; R0.05/S2.0 is index 2.
W27_WINNER_SEED = W27_RNG_SEED + 5012

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave28_median_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W27_SUMMARY = EVIDENCE_ROOT / "wave27_ceiling_2026_12_09" / "wave27_ceiling_summary.json"
W27_HANDOFF = EVIDENCE_ROOT / "wave27_ceiling_2026_12_09" / "wave27_ceiling_handoff.json"

# Published Wave27 headline (discovery cell, not the 5-seed mean).
W27_PIN_P = 0.4266666666666667
W27_PIN_P50 = 54162.422270974435
W27_PIN_HARD = 0.19666666666666666
W27_PIN_ID = "EQ7_FAILFADE_PLUS_MEANREV__MICRO_DEG0p32_TAP0p40_FL0p25__R0p05_S2p0"
W27_SCHEME = "EQ7_FAILFADE_PLUS_MEANREV"
W27_DEG = 0.32
W27_TAP = 0.40
W27_FLOOR = 0.25
W27_RISK = 0.05
W27_SCALE = 2.0
W27_SEED_MEAN_P = 0.4317666666666667
W27_SEED_MEAN_P50 = 56014.69277761644

# Hard-stop gate: do not call success if survival is materially worse than
# this-run needle. +5pp is far outside the W27 5-seed hard-stop scatter (~1pp).
HARD_STOP_SLACK = 0.05

MICRO_DEGS: List[float] = [0.26, 0.28, 0.30, 0.31, 0.32, 0.33, 0.34, 0.36, 0.38]
MICRO_TAPERS: List[float] = [0.30, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44, 0.48]
MICRO_FLOORS: List[float] = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35]

# Around the needle. Anything with base_risk>0.05 or max_scale>2.0 is risk-up
# and cannot be success (do not blindly add risk).
RISK_CURVE: List[Dict[str, Any]] = [
    {"base_risk": 0.05, "max_scale": 2.00},
    {"base_risk": 0.05, "max_scale": 1.90},
    {"base_risk": 0.05, "max_scale": 1.75},
    {"base_risk": 0.05, "max_scale": 1.50},
    {"base_risk": 0.05, "max_scale": 1.25},
    {"base_risk": 0.045, "max_scale": 2.00},
    {"base_risk": 0.04, "max_scale": 2.00},
    {"base_risk": 0.04, "max_scale": 1.75},
    {"base_risk": 0.035, "max_scale": 2.00},
    {"base_risk": 0.03, "max_scale": 2.00},
    {"base_risk": 0.05, "max_scale": 2.10},
    {"base_risk": 0.05, "max_scale": 2.25},
    {"base_risk": 0.05, "max_scale": 2.50},
    {"base_risk": 0.055, "max_scale": 2.00},
    {"base_risk": 0.06, "max_scale": 2.00},
    {"base_risk": 0.06, "max_scale": 2.25},
]


def fmt_risk(x: float) -> str:
    """Keep 0.035 distinct from 0.04; trailing zeros stay at 2 decimals (0.05 → 0p05)."""
    text = f"{float(x):.3f}"
    if text.endswith("0"):
        text = f"{float(x):.2f}"
    return text.replace(".", "p")


def fmt_scale(x: float) -> str:
    if abs(x * 10 - round(x * 10)) < 1e-9:
        return f"{x:.1f}".replace(".", "p")
    return f"{x:.2f}".replace(".", "p")


def layer_id(deg: float, tap: float, floor: float) -> str:
    return (
        f"MICRO_DEG{deg:.2f}_TAP{tap:.2f}_FL{floor:.2f}".replace(".", "p")
    )


def pin_sig() -> Tuple[str, float, float, float, float, float]:
    return (W27_SCHEME, W27_DEG, W27_TAP, W27_FLOOR, W27_RISK, W27_SCALE)


def row_sig(row: Dict[str, Any]) -> Tuple[str, float, float, float, float, float]:
    mc = row["mc"]
    spec = row["spec"]
    return (
        str(row["scheme"]["id"]),
        round(float(spec["mdd_degrade_frac"]), 4),
        round(float(spec["risk_taper_start_frac"]), 4),
        round(float(spec["risk_taper_floor"]), 4),
        round(float(mc["base_risk"]), 4),
        round(float(mc["max_scale"]), 4),
    )


def is_pin_config(row: Dict[str, Any]) -> bool:
    return row_sig(row) == pin_sig()


def risk_kind_of(base_risk: float, max_scale: float) -> str:
    risk_up = base_risk > W27_RISK + 1e-12 or max_scale > W27_SCALE + 1e-12
    if risk_up:
        return "risk_up_excluded"
    same_r = abs(base_risk - W27_RISK) <= 1e-12
    same_s = abs(max_scale - W27_SCALE) <= 1e-12
    if same_r and same_s:
        return "pin_risk"
    if (not same_r) and (not same_s):
        return "risk_and_scale_down"
    if not same_r:
        return "risk_down"
    return "scale_down"


def make_spec(deg: float, tap: float, floor: float, mdd_hard: float, grid: str) -> Dict[str, Any]:
    deg_f, tap_f, fl_f = float(deg), float(tap), float(floor)
    return {
        "id": layer_id(deg_f, tap_f, fl_f),
        "mdd_degrade_frac": deg_f,
        "trigger_mdd_abs": deg_f * mdd_hard,
        "risk_taper_start_frac": tap_f,
        "risk_taper_floor": fl_f,
        "vol_shrink": 1.0,
        "grid": grid,
        "note": f"micro deg={deg_f:.0%} tap={tap_f:.0%} floor={fl_f:.0%}",
    }


def pack_key(row: Dict[str, Any]) -> Tuple[float, float]:
    mc = row["mc"]
    return (float(mc["p_hit_100k"]), float(mc["final_p50"]))


def annotate_concentration(scheme: Dict[str, Any]) -> Dict[str, Any]:
    """Oil-slot mass above the locked-5 book is concentration, not a new market."""
    weights = scheme.get("weights") or {}
    if not weights:
        return scheme
    oil = 0.0
    for key, val in weights.items():
        if key == "locked5_total":
            continue
        oil += float(val)
    locked = float(weights.get("locked5_total") or 0.0)
    scheme["oil_mass"] = oil
    scheme["locked5_mass"] = locked
    if oil > locked + 1e-9:
        scheme["concentration"] = True
    return scheme


def dirty_scheme(scheme: Dict[str, Any]) -> bool:
    kind = str(scheme.get("kind") or "")
    return ("same_market" in kind) or bool(scheme.get("concentration"))


def extra_tilt_schemes(e5: float, edges: Dict[str, Any]) -> List[Dict[str, Any]]:
    """OOS/e5 tilt multipliers not already in the Wave27 scheme list."""
    ff = float(edges["usoil_failfade"]["e_r_oos"])
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    best = edges.get("best_meanrev")
    if best is None or e5 <= 0:
        return []
    mr = float(best["e_r_oos"])
    base_ff = max(0.5, ff / e5)
    base_mr = max(0.5, mr / e5)
    base_ts = max(0.5, ts / e5)
    out: List[Dict[str, Any]] = []
    for mult in (0.75, 1.5, 2.5):
        w_ff = base_ff * mult
        w_mr = base_mr * mult
        oil = w_ff + w_mr
        out.append(
            {
                "id": f"W7_OOS_TILT_FF_MR_M{mult:.2f}".replace(".", "p"),
                "combo_e_r_oos": weighted_combo([(e5, 5.0), (ff, w_ff), (mr, w_mr)]),
                "label": f"OOS_TILT_M{mult:.2f}",
                "kind": "measured_oos_tilt_7",
                "success_eligible": True,
                "concentration": oil > 5.0,
                "weights": {"locked5_total": 5.0, "failfade": w_ff, "meanrev": w_mr},
                "note": (
                    "Disclosed OOS/e5 tilt on the W27 oil slots; "
                    "not a new market and not a vol-shrink toy"
                ),
            }
        )
        w_ts = base_ts * mult
        out.append(
            {
                "id": f"W7_OOS_TILT_TS96_MR_M{mult:.2f}".replace(".", "p"),
                "combo_e_r_oos": weighted_combo([(e5, 5.0), (ts, w_ts), (mr, w_mr)]),
                "label": f"OOS_TILT_TS96_M{mult:.2f}",
                "kind": "measured_oos_tilt_7",
                "success_eligible": True,
                "concentration": (w_ts + w_mr) > 5.0,
                "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
                "note": "Disclosed OOS/e5 tilt on TS96+MEANREV; measured edges only",
            }
        )
    return out


def run_row(
    daily_r: np.ndarray,
    *,
    scheme: Dict[str, Any],
    spec: Dict[str, Any],
    e5: float,
    seed: int,
    base_risk: float,
    max_scale: float,
    kind: str,
    mdd_hard: float,
) -> Dict[str, Any]:
    er_m = float(scheme["combo_e_r_oos"]) / max(1e-12, e5)
    rk = risk_kind_of(base_risk, max_scale)
    cell = run_mc_cell(
        daily_r,
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_m,
        seed=int(seed),
        mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
        vol_shrink=1.0,
        risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
        risk_taper_floor=float(spec["risk_taper_floor"]),
    )
    cid = (
        f"{scheme['id']}__{spec['id']}__R{fmt_risk(base_risk)}_S{fmt_scale(max_scale)}"
    )
    cell["layer_id"] = spec["id"]
    cell["scheme_id"] = scheme["id"]
    cell["compound_id"] = cid
    cell["grid"] = spec.get("grid")
    cell["kind"] = kind
    cell["risk_kind"] = rk
    cell["trigger_mdd_abs"] = spec["trigger_mdd_abs"]
    cell["implied_combo_e_r_oos"] = float(scheme["combo_e_r_oos"])
    cell["er_mult"] = er_m
    cell["vol_shrink_hypothesized"] = False
    cell["edge_honesty"] = scheme.get("honesty")
    cell["concentration"] = bool(scheme.get("concentration"))
    # Risk-up is never success. Hard-stop cap is applied later, once this-run
    # needle hard-stop is known.
    cell["success_eligible"] = (rk != "risk_up_excluded") and bool(
        scheme.get("success_eligible", True)
    )
    return {
        "kind": kind,
        "id": cid,
        "scheme_id": scheme["id"],
        "mc": cell,
        "spec": spec,
        "scheme": scheme,
        "risk_kind": rk,
    }


def seed_stability_of(
    daily_r: np.ndarray,
    row: Dict[str, Any],
    *,
    e5: float,
    mdd_hard: float,
) -> Dict[str, Any]:
    spec = row["spec"]
    mc = row["mc"]
    rows = []
    for k in range(5):
        scell = run_mc_cell(
            daily_r,
            mdd_hard=mdd_hard,
            base_risk=float(mc["base_risk"]),
            max_scale=float(mc["max_scale"]),
            er_mult=float(mc["er_mult"]),
            seed=int(RNG_SEED + 91001 + 1000 * k),
            mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
            vol_shrink=1.0,
            risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
            risk_taper_floor=float(spec["risk_taper_floor"]),
        )
        rows.append(
            {
                "seed": int(RNG_SEED + 91001 + 1000 * k),
                "p_hit_100k": scell["p_hit_100k"],
                "final_p50": scell["final_p50"],
                "p_hard_stop": scell["p_hard_stop"],
            }
        )
    ps = np.array([r["p_hit_100k"] for r in rows], dtype=np.float64)
    p50s = np.array([r["final_p50"] for r in rows], dtype=np.float64)
    hards = np.array([r["p_hard_stop"] for r in rows], dtype=np.float64)
    return {
        "n_seeds": 5,
        "rows": rows,
        "p_mean": float(np.mean(ps)),
        "p_std": float(np.std(ps)),
        "p50_mean": float(np.mean(p50s)),
        "p50_std": float(np.std(p50s)),
        "hard_mean": float(np.mean(hards)),
        "mean_beats_w27_headline": bool(
            pack_beats(float(np.mean(ps)), float(np.mean(p50s)), W27_PIN_P, W27_PIN_P50)
        ),
        "all_seeds_beat_w27_headline": bool(
            all(pack_beats(r["p_hit_100k"], r["final_p50"], W27_PIN_P, W27_PIN_P50) for r in rows)
        ),
    }


def table_row(row: Dict[str, Any], *, this_p: float, this_p50: float, hard_cap: float) -> Dict[str, Any]:
    mc = row["mc"]
    spec = row["spec"]
    eligible = bool(mc.get("success_eligible")) and float(mc["p_hard_stop"]) <= hard_cap + 1e-12
    beats = (not is_pin_config(row)) and eligible and pack_beats(
        float(mc["p_hit_100k"]), float(mc["final_p50"]), W27_PIN_P, W27_PIN_P50
    ) and pack_beats(
        float(mc["p_hit_100k"]), float(mc["final_p50"]), this_p, this_p50
    )
    return {
        "compound_id": mc["compound_id"],
        "kind": row["kind"],
        "scheme_id": row["scheme_id"],
        "layer_id": mc.get("layer_id"),
        "deg": spec["mdd_degrade_frac"],
        "taper": spec["risk_taper_start_frac"],
        "floor": spec["risk_taper_floor"],
        "base_risk": mc["base_risk"],
        "max_scale": mc["max_scale"],
        "risk_kind": row["risk_kind"],
        "combo_e_r_oos": mc.get("implied_combo_e_r_oos"),
        "p_hit_100k": mc["p_hit_100k"],
        "final_p50": mc["final_p50"],
        "p_hard_stop": mc["p_hard_stop"],
        "delta_p_vs_w27": mc["p_hit_100k"] - W27_PIN_P,
        "delta_p50_vs_w27": mc["final_p50"] - W27_PIN_P50,
        "delta_p_vs_reconfirm": mc["p_hit_100k"] - this_p,
        "delta_p50_vs_reconfirm": mc["final_p50"] - this_p50,
        "hard_cap": hard_cap,
        "within_hard_cap": bool(float(mc["p_hard_stop"]) <= hard_cap + 1e-12),
        "success_eligible": eligible,
        "is_pin_reconfirm": is_pin_config(row),
        "beats_w27": beats,
        "honesty": mc.get("edge_honesty"),
        "concentration": bool(mc.get("concentration")),
        "same_market": "same_market" in str((row["scheme"] or {}).get("kind") or ""),
    }


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    fp = scan.get("first_principles") or first_principles(proxy)
    e5 = float(proxy["e_r_combo_daily_oos"])
    mdd_hard = float(EXPLOSIVE["mdd_hard"])

    edges = extract_measured_edges()
    schemes = [
        annotate_concentration(s)
        for s in (build_edge_schemes(e5, edges) + extra_tilt_schemes(e5, edges))
    ]
    pin_scheme = next(s for s in schemes if s["id"] == W27_SCHEME)

    # Integrity: the published Wave27 cell must reproduce exactly before we scan.
    daily_w27 = moment_matched_daily_r(proxy, seed=W27_RNG_SEED)
    repro = run_mc_cell(
        daily_w27,
        mdd_hard=mdd_hard,
        base_risk=W27_RISK,
        max_scale=W27_SCALE,
        er_mult=float(pin_scheme["combo_e_r_oos"]) / max(1e-12, e5),
        seed=W27_WINNER_SEED,
        mdd_degrade_frac=W27_DEG,
        vol_shrink=1.0,
        risk_taper_start_frac=W27_TAP,
        risk_taper_floor=W27_FLOOR,
    )
    if abs(float(repro["p_hit_100k"]) - W27_PIN_P) > 1e-12 or abs(
        float(repro["final_p50"]) - W27_PIN_P50
    ) > 1e-6:
        raise SystemExit(
            f"W27 needle failed to reproduce: P={repro['p_hit_100k']} p50={repro['final_p50']}"
        )
    print("w27_needle_reproduced", flush=True)

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    seen: Dict[Tuple[float, float, float], Dict[str, Any]] = {}
    micro_rows: List[Dict[str, Any]] = []
    n_seed = 0

    def add_micro(deg: float, tap: float, floor: float, grid: str) -> None:
        nonlocal n_seed
        key = (round(float(deg), 4), round(float(tap), 4), round(float(floor), 4))
        if key in seen:
            return
        if not (0.20 <= key[0] <= 0.50 and 0.20 <= key[1] <= 0.70 and 0.05 <= key[2] <= 0.50):
            return
        spec = make_spec(key[0], key[1], key[2], mdd_hard, grid)
        seen[key] = spec
        row = run_row(
            daily_r,
            scheme=pin_scheme,
            spec=spec,
            e5=e5,
            seed=RNG_SEED + 1000 + n_seed,
            base_risk=W27_RISK,
            max_scale=W27_SCALE,
            kind="micro_grid",
            mdd_hard=mdd_hard,
        )
        n_seed += 1
        micro_rows.append(row)

    for deg in MICRO_DEGS:
        for tap in MICRO_TAPERS:
            for floor in MICRO_FLOORS:
                add_micro(deg, tap, floor, "micro_at_w27_risk")
    add_micro(W27_DEG, W27_TAP, W27_FLOOR, "w27_pin_reconfirm")
    print(f"micro_coarse n={len(micro_rows)}", flush=True)

    ranked_micro = sorted(micro_rows, key=pack_key, reverse=True)
    for base in ranked_micro[:2]:
        d0 = float(base["spec"]["mdd_degrade_frac"])
        t0 = float(base["spec"]["risk_taper_start_frac"])
        f0 = float(base["spec"]["risk_taper_floor"])
        for deg in (d0 - 0.01, d0, d0 + 0.01):
            for tap in (t0 - 0.02, t0, t0 + 0.02):
                for floor in (f0 - 0.05, f0, f0 + 0.05):
                    add_micro(deg, tap, floor, "micro_refine")
    print(f"micro_plus_refine n={len(micro_rows)}", flush=True)

    pin_row = next(r for r in micro_rows if is_pin_config(r))
    this_p = float(pin_row["mc"]["p_hit_100k"])
    this_p50 = float(pin_row["mc"]["final_p50"])
    this_hard = float(pin_row["mc"]["p_hard_stop"])
    hard_cap = this_hard + HARD_STOP_SLACK

    focus: List[Dict[str, Any]] = []
    seen_l = set()
    for r in sorted(micro_rows, key=pack_key, reverse=True):
        lid = r["mc"]["layer_id"]
        if lid in seen_l:
            continue
        focus.append(r)
        seen_l.add(lid)
        if len(focus) >= 8:
            break
    if pin_row["mc"]["layer_id"] not in seen_l:
        focus.append(pin_row)

    edge_rows: List[Dict[str, Any]] = []
    for scheme in schemes:
        if scheme["id"] == W27_SCHEME:
            continue
        kind = "weight_tilt" if "tilt" in str(scheme.get("kind")) else "edge_x_micro"
        for base in focus:
            row = run_row(
                daily_r,
                scheme=scheme,
                spec=base["spec"],
                e5=e5,
                seed=RNG_SEED + 4000 + n_seed,
                base_risk=W27_RISK,
                max_scale=W27_SCALE,
                kind=kind,
                mdd_hard=mdd_hard,
            )
            n_seed += 1
            edge_rows.append(row)
    print(f"edge_x_weight n={len(edge_rows)}", flush=True)

    best_micro = max(micro_rows, key=pack_key)
    best_edge = max(edge_rows, key=pack_key) if edge_rows else None
    risk_bases: List[Dict[str, Any]] = [pin_row]
    if row_sig(best_micro) != row_sig(pin_row):
        risk_bases.append(best_micro)
    if best_edge is not None and best_edge["scheme_id"] != W27_SCHEME:
        risk_bases.append(best_edge)

    risk_rows: List[Dict[str, Any]] = []
    for base in risk_bases:
        for rc in RISK_CURVE:
            # Skip the exact needle — already measured as the reconfirm.
            if (
                base["scheme_id"] == W27_SCHEME
                and abs(float(base["spec"]["mdd_degrade_frac"]) - W27_DEG) < 1e-12
                and abs(float(base["spec"]["risk_taper_start_frac"]) - W27_TAP) < 1e-12
                and abs(float(base["spec"]["risk_taper_floor"]) - W27_FLOOR) < 1e-12
                and abs(float(rc["base_risk"]) - W27_RISK) < 1e-12
                and abs(float(rc["max_scale"]) - W27_SCALE) < 1e-12
            ):
                continue
            row = run_row(
                daily_r,
                scheme=base["scheme"],
                spec=base["spec"],
                e5=e5,
                seed=RNG_SEED + 7000 + n_seed,
                base_risk=float(rc["base_risk"]),
                max_scale=float(rc["max_scale"]),
                kind="risk_curve",
                mdd_hard=mdd_hard,
            )
            n_seed += 1
            risk_rows.append(row)
    print(f"risk_curve n={len(risk_rows)}", flush=True)

    # Follow-up: the first risk curve only moves the single best edge at scale 2.
    # Higher measured edge can look worse at scale 2 (hard-stop) and better once
    # scale is capped. Sweep the shortlist down through max_scale ≤ needle.
    by_scheme: Dict[str, List[Dict[str, Any]]] = {}
    for row in edge_rows:
        by_scheme.setdefault(str(row["scheme_id"]), []).append(row)
    ranked_schemes = sorted(
        by_scheme,
        key=lambda sid: max(pack_key(r) for r in by_scheme[sid]),
        reverse=True,
    )
    always_ids = [
        "EQ7_TS96_PLUS_MEANREV",
        "EQ6_TS96_ONLY",
        "W7_OOS_TILT_FF_MR",
        "W7_OOS_TILT_TS96_MR",
        "W7_OOS_TILT_TS96_MR_M0p75",
        "EQ8_FF_TS96_MEANREV",
    ]
    shortlist: List[Dict[str, Any]] = []
    seen_sid = set()
    for sid in list(ranked_schemes[:5]) + always_ids:
        if sid in seen_sid:
            continue
        seen_sid.add(sid)
        found = next((s for s in schemes if s["id"] == sid), None)
        if found is not None:
            shortlist.append(found)
    follow_scales = [0.50, 0.60, 0.75, 0.90, 1.00, 1.10, 1.25, 1.40, 1.50, 1.75]
    seen_sig = {row_sig(r) for r in (micro_rows + edge_rows + risk_rows)}
    n_follow = 0
    for sch in shortlist:
        layers: List[Dict[str, Any]] = []
        if sch["id"] in by_scheme:
            layers.append(max(by_scheme[sch["id"]], key=pack_key)["spec"])
        layers.append(pin_row["spec"])
        if row_sig(best_micro) != row_sig(pin_row):
            layers.append(best_micro["spec"])
        uniq_layers = []
        seen_layer = set()
        for spec in layers:
            if spec["id"] in seen_layer:
                continue
            seen_layer.add(spec["id"])
            uniq_layers.append(spec)
        for spec in uniq_layers:
            for scale in follow_scales:
                trial = {
                    "scheme": sch,
                    "spec": spec,
                    "mc": {"base_risk": W27_RISK, "max_scale": scale},
                }
                if row_sig(trial) in seen_sig:
                    continue
                row = run_row(
                    daily_r,
                    scheme=sch,
                    spec=spec,
                    e5=e5,
                    seed=RNG_SEED + 8000 + n_seed,
                    base_risk=W27_RISK,
                    max_scale=float(scale),
                    kind="risk_curve",
                    mdd_hard=mdd_hard,
                )
                n_seed += 1
                n_follow += 1
                risk_rows.append(row)
                seen_sig.add(row_sig(row))
    print(f"scale_follow n_new={n_follow} risk_total={len(risk_rows)}", flush=True)

    all_rows = micro_rows + edge_rows + risk_rows

    def eligible_challenger(row: Dict[str, Any]) -> bool:
        mc = row["mc"]
        if is_pin_config(row):
            return False
        if not mc.get("success_eligible"):
            return False
        if float(mc.get("vol_shrink", 1.0)) != 1.0:
            return False
        if float(mc["p_hard_stop"]) > hard_cap + 1e-12:
            return False
        return True

    challengers = []
    for row in all_rows:
        if not eligible_challenger(row):
            continue
        mc = row["mc"]
        if pack_beats(float(mc["p_hit_100k"]), float(mc["final_p50"]), W27_PIN_P, W27_PIN_P50) and pack_beats(
            float(mc["p_hit_100k"]), float(mc["final_p50"]), this_p, this_p50
        ):
            challengers.append(row)
    challengers.sort(key=pack_key, reverse=True)

    clean = [r for r in challengers if not dirty_scheme(r["scheme"])]
    pick_order: List[Dict[str, Any]] = []
    if challengers:
        best_abs = challengers[0]
        if clean and (pack_key(best_abs)[0] - pack_key(clean[0])[0] < 0.02):
            pick_order = clean[:3]
        else:
            pick_order = challengers[:3]

    seed_stability: Optional[Dict[str, Any]] = None
    best_winner: Optional[Dict[str, Any]] = None
    seed_attempts: List[Dict[str, Any]] = []
    for cand in pick_order:
        stab = seed_stability_of(daily_r, cand, e5=e5, mdd_hard=mdd_hard)
        seed_attempts.append(
            {
                "id": cand["id"],
                "p_mean": stab["p_mean"],
                "p50_mean": stab["p50_mean"],
                "hard_mean": stab["hard_mean"],
                "mean_beats_w27_headline": stab["mean_beats_w27_headline"],
                "all_seeds_beat_w27_headline": stab["all_seeds_beat_w27_headline"],
            }
        )
        # Stable only if the mean clears the published needle AND this-run
        # reconfirm, and the mean hard-stop stays inside the cap.
        mean_ok = (
            stab["mean_beats_w27_headline"]
            and pack_beats(stab["p_mean"], stab["p50_mean"], this_p, this_p50)
            and stab["hard_mean"] <= hard_cap + 1e-12
        )
        if mean_ok and best_winner is None:
            best_winner = cand
            seed_stability = stab
            break

    success_claim = best_winner is not None
    # Holdout: a second moment-matched draw. Do not re-pick the winner on it.
    holdout: Optional[Dict[str, Any]] = None
    if best_winner is not None:
        daily_hold = moment_matched_daily_r(proxy, seed=RNG_SEED + 777)
        def _replay(row: Dict[str, Any], seed: int) -> Dict[str, Any]:
            spec = row["spec"]
            mc0 = row["mc"]
            return run_mc_cell(
                daily_hold,
                mdd_hard=mdd_hard,
                base_risk=float(mc0["base_risk"]),
                max_scale=float(mc0["max_scale"]),
                er_mult=float(mc0["er_mult"]),
                seed=int(seed),
                mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
                vol_shrink=1.0,
                risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
                risk_taper_floor=float(spec["risk_taper_floor"]),
            )

        pin_h = _replay(pin_row, RNG_SEED + 778)
        win_h = _replay(best_winner, RNG_SEED + 779)
        hold_ok = (
            pack_beats(float(win_h["p_hit_100k"]), float(win_h["final_p50"]), W27_PIN_P, W27_PIN_P50)
            and pack_beats(
                float(win_h["p_hit_100k"]),
                float(win_h["final_p50"]),
                float(pin_h["p_hit_100k"]),
                float(pin_h["final_p50"]),
            )
            and float(win_h["p_hard_stop"]) <= float(pin_h["p_hard_stop"]) + HARD_STOP_SLACK
        )
        holdout = {
            "daily_r_seed": RNG_SEED + 777,
            "pin": {
                "p_hit_100k": pin_h["p_hit_100k"],
                "final_p50": pin_h["final_p50"],
                "p_hard_stop": pin_h["p_hard_stop"],
            },
            "winner": {
                "id": best_winner["id"],
                "p_hit_100k": win_h["p_hit_100k"],
                "final_p50": win_h["final_p50"],
                "p_hard_stop": win_h["p_hard_stop"],
            },
            "ok": hold_ok,
        }
        if not hold_ok:
            success_claim = False
        print(
            f"holdout ok={hold_ok} win_p={win_h['p_hit_100k']:.3f} "
            f"pin_p={pin_h['p_hit_100k']:.3f}",
            flush=True,
        )

    best_any = max(all_rows, key=pack_key)
    report = best_winner or best_any
    report_mc = report["mc"]
    delta_p = float(report_mc["p_hit_100k"]) - W27_PIN_P
    delta_p50 = float(report_mc["final_p50"]) - W27_PIN_P50
    six_digit = float(report_mc["final_p50"]) >= 100_000.0

    micro_table = [
        table_row(r, this_p=this_p, this_p50=this_p50, hard_cap=hard_cap) for r in micro_rows
    ]
    micro_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)
    edge_table = [
        table_row(r, this_p=this_p, this_p50=this_p50, hard_cap=hard_cap) for r in edge_rows
    ]
    edge_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)
    risk_table = [
        table_row(r, this_p=this_p, this_p50=this_p50, hard_cap=hard_cap) for r in risk_rows
    ]
    risk_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)

    n_beat = sum(1 for t in (micro_table + edge_table + risk_table) if t["beats_w27"])
    n_hard_excluded = sum(
        1
        for t in (micro_table + edge_table + risk_table)
        if (not t["is_pin_reconfirm"]) and (not t["within_hard_cap"]) and t["risk_kind"] != "risk_up_excluded"
    )
    n_risk_up = sum(1 for t in risk_table if t["risk_kind"] == "risk_up_excluded")

    fail_notes: List[Dict[str, Any]] = []
    risk_up_rows = [t for t in risk_table if t["risk_kind"] == "risk_up_excluded"]
    if risk_up_rows:
        fail_notes.append(
            {
                "kind": "risk_up_excluded",
                "best_id": risk_up_rows[0]["compound_id"],
                "best_p": risk_up_rows[0]["p_hit_100k"],
                "best_p50": risk_up_rows[0]["final_p50"],
                "best_hard": risk_up_rows[0]["p_hard_stop"],
                "reason": "higher base risk or max_scale than the W27 needle — not a success lever",
            }
        )
    if best_winner is None:
        fail_notes.append(
            {
                "kind": "no_stable_lift",
                "n_discovery_beats": len(challengers),
                "seed_attempts": seed_attempts,
                "reason": (
                    "no challenger cleared pack_beats on the discovery cell "
                    "and on a fresh 5-seed mean, inside the hard-stop cap"
                ),
            }
        )
    elif not success_claim:
        fail_notes.append(
            {
                "kind": "holdout_failed",
                "holdout": holdout,
                "reason": (
                    "discovery cell and 5-seed mean beat the needle, "
                    "but the second moment-matched draw did not"
                ),
            }
        )

    status = "SUCCESS_LEVER_PROVEN" if success_claim else "NO_LARGER_LEVER_VS_WAVE27"
    reported_kind = report["kind"] if success_claim else report["kind"]

    if success_claim and seed_stability is not None:
        one_liner = (
            f"Wave28：對照 W27 針 `{W27_PIN_ID}` P≈{W27_PIN_P:.1%}/p50≈{W27_PIN_P50:.0f}"
            f"（5-seed mean P≈{W27_SEED_MEAN_P:.1%}）。"
            f" 更大槓桿：`{report['id']}` → P≈{report_mc['p_hit_100k']:.1%}"
            f"、p50≈{report_mc['final_p50']:.0f}"
            f"（ΔP {delta_p:+.1%}／Δp50 {delta_p50:+.0f}；"
            f"5-seed mean P≈{seed_stability['p_mean']:.1%}；"
            f"第二抽樣亦超針）。"
        )
    elif best_winner is not None and holdout is not None and not holdout.get("ok"):
        one_liner = (
            f"Wave28：對照 W27 針 `{W27_PIN_ID}` P≈{W27_PIN_P:.1%}/p50≈{W27_PIN_P50:.0f}。"
            f" 發現格 `{report['id']}` P≈{report_mc['p_hit_100k']:.1%}"
            f"/p50≈{report_mc['final_p50']:.0f} 未過第二個 moment-matched 抽樣"
            f"（holdout P≈{holdout['winner']['p_hit_100k']:.1%}）。"
            " success_claim=false。"
        )
    else:
        one_liner = (
            f"Wave28：對照 W27 針 `{W27_PIN_ID}` P≈{W27_PIN_P:.1%}/p50≈{W27_PIN_P50:.0f}"
            f"（5-seed mean P≈{W27_SEED_MEAN_P:.1%}）。"
            f" 本輪再爬未見穩定超針：計量最佳 `{report['id']}` → "
            f"P≈{report_mc['p_hit_100k']:.1%}/p50≈{report_mc['final_p50']:.0f}"
            f"（ΔP {delta_p:+.1%}／Δp50 {delta_p50:+.0f}）。"
            " success_claim=false。"
        )
    if success_claim and six_digit:
        one_liner += (
            " 本波 MC 中位過 100k（研究線）；≠ 密封 OOS、≠ 生產結果、≠ 保證。"
        )
    elif not six_digit:
        one_liner += (
            f" 中位≈{float(report_mc['final_p50'])/1000:.1f}k，未到 100k，唔報六位數達標。"
        )
    else:
        one_liner += " 發現格中位過 100k，但未過確認，唔報六位數達標。"
    one_liner += " 唔改生產 8%。ENABLE=false。期望≠保證。"

    best_measured = {
        "id": report["id"],
        "kind": reported_kind,
        "claimed": success_claim,
        "p_hit_100k": report_mc["p_hit_100k"],
        "final_p50": report_mc["final_p50"],
        "final_p10": report_mc.get("final_p10"),
        "p_hard_stop": report_mc["p_hard_stop"],
        "mdd_degrade_frac": report_mc.get("mdd_degrade_frac"),
        "risk_taper_start_frac": report_mc.get("risk_taper_start_frac"),
        "risk_taper_floor": report_mc.get("risk_taper_floor"),
        "base_risk": report_mc.get("base_risk"),
        "max_scale": report_mc.get("max_scale"),
        "scheme_id": report["scheme_id"],
        "combo_e_r_oos": report_mc.get("implied_combo_e_r_oos"),
        "risk_kind": report["risk_kind"],
        "delta_p_vs_w27": delta_p,
        "delta_p50_vs_w27": delta_p50,
    }

    calibration = {
        "tag": "WAVE28_MEDIAN_CALIBRATION",
        "claim_id": "WAVE28-MEDIAN-V1",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "ENABLE": False,
        "AllowSend": False,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "six_digit_target_reached": six_digit,
        "angle": {
            "micro_at_w27_risk": True,
            "micro_refine": True,
            "measured_edges": True,
            "oos_tilt_weights": True,
            "risk_curve_around_needle": True,
            "excluded": [
                "vol_shrink<1",
                "risk_up_success",
                "fabricated_markets",
                "same_config_reroll_as_new_lever",
                "hard_stop_materially_worse",
            ],
        },
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave27_summary_sha256": sha256_file(W27_SUMMARY) if W27_SUMMARY.is_file() else None,
            "wave27_handoff_sha256": sha256_file(W27_HANDOFF) if W27_HANDOFF.is_file() else None,
        },
        "proxy": {"e_r_combo_daily_oos": e5, "lines": proxy.get("lines")},
        "first_principles": fp,
        "pins": {
            "wave27_published": {
                "id": W27_PIN_ID,
                "p": W27_PIN_P,
                "p50": W27_PIN_P50,
                "p_hard_stop": W27_PIN_HARD,
                "seed_mean_p": W27_SEED_MEAN_P,
                "seed_mean_p50": W27_SEED_MEAN_P50,
                "deg": W27_DEG,
                "taper": W27_TAP,
                "floor": W27_FLOOR,
                "base_risk": W27_RISK,
                "max_scale": W27_SCALE,
            },
            "reproduction": {
                "seed": W27_WINNER_SEED,
                "daily_r_seed": W27_RNG_SEED,
                "p": repro["p_hit_100k"],
                "p50": repro["final_p50"],
                "p_hard_stop": repro["p_hard_stop"],
                "exact": True,
            },
            "this_run_reconfirm": {
                "id": pin_row["id"],
                "p": this_p,
                "p50": this_p50,
                "p_hard_stop": this_hard,
                "hard_cap": hard_cap,
            },
        },
        "measured_edges": edges,
        "schemes": schemes,
        "mc": {
            "paths_note": N_PATHS_NOTE,
            "rng_seed": RNG_SEED,
            "pack": EXPLOSIVE,
            "n_micro": len(micro_rows),
            "n_edge": len(edge_rows),
            "n_risk": len(risk_rows),
            "n_cells": len(all_rows),
            "n_discovery_beats": len(challengers),
            "n_table_beats": n_beat,
            "n_hard_cap_excluded": n_hard_excluded,
            "n_risk_up": n_risk_up,
            "hard_stop_slack": HARD_STOP_SLACK,
            "micro_table_top": micro_table[:25],
            "edge_table_top": edge_table[:20],
            "risk_table": risk_table,
            "best_measured": best_measured,
            "seed_stability_best": seed_stability,
            "seed_attempts": seed_attempts,
            "holdout_second_draw": holdout,
        },
        "deltas": {"vs_w27_pin_p": delta_p, "vs_w27_pin_p50": delta_p50},
        "fail_notes": fail_notes,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "success_claim 要發現格同 5-seed mean 都過 pack_beats（對已公布 W27 針同本輪重確認），而且硬停率唔明顯差過本輪針",
            "同一組參數再抽樣唔當新槓桿",
            "vol_shrink<1 唔做／唔當成功",
            "base_risk>5% 或 max_scale>2.0 係相對 W27 針加 risk，排除",
            "EQ8/EQ9 同市油線係書冊探測，唔當獨立新市場 alpha",
            "權重只係已量度 OOS 嘅披露傾斜，唔係新 edge",
            "edge 全部來自既有真 bar WF（W23/W24/W25）— 唔假造",
            "MC moment-matched ≠ 密封 OOS／G-PORT",
            "格網有多重比較；未過 seed mean 唔報成功",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "中位未到 100k 唔報六位數達標",
        ],
        "gaps_remaining": [
            "p50≥100k 未達" if not six_digit else "p50≥100k 已達（仍≠生產閘）",
            "密封 E_R／G-11-14／G-PORT 未因本波重裁",
            "未引入未經 bar WF 嘅新市場",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave28_median_calibration.json", calibration)

    summary = {
        "tag": "WAVE28_MEDIAN_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "six_digit_target_reached": six_digit,
        "headline": {
            "wave27_pin": calibration["pins"]["wave27_published"],
            "reproduction": calibration["pins"]["reproduction"],
            "this_run_reconfirm": calibration["pins"]["this_run_reconfirm"],
            "wave28_best_measured": best_measured,
            "deltas_vs_w27": {"delta_p": delta_p, "delta_p50": delta_p50},
            "micro_top": micro_table[:12],
            "edge_top": edge_table[:12],
            "risk_table_top": risk_table[:12],
            "risk_up_top": risk_up_rows[:5],
            "seed_stability": seed_stability,
            "seed_attempts": seed_attempts,
            "holdout_second_draw": holdout,
            "n_cells": len(all_rows),
            "n_discovery_beats": len(challengers),
            "one_liner_zh": one_liner,
        },
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave28_median_summary.json", summary)

    index = {
        "tag": "WAVE28_MEDIAN_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "six_digit_target_reached": six_digit,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave28_median_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave28_median_summary.json"),
            "summary_sha256": sum_sha,
        },
        "contrast": {
            "wave27_p": W27_PIN_P,
            "wave27_p50": W27_PIN_P50,
            "wave28_p": report_mc["p_hit_100k"],
            "wave28_p50": report_mc["final_p50"],
            "wave28_success": success_claim,
            "six_digit_target_reached": six_digit,
        },
    }
    write_json(OUT_DIR / "wave28_median_index.json", index)

    handoff = {
        "handoff_id": "WAVE28-MEDIAN-DESKTOP",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "six_digit_target_reached": six_digit,
        "wave27_pin": {"id": W27_PIN_ID, "p": W27_PIN_P, "p50": W27_PIN_P50},
        "this_run_reconfirm": calibration["pins"]["this_run_reconfirm"],
        "best": best_measured,
        "seed_stability": seed_stability,
        "holdout_second_draw": holdout,
        "one_liner_zh": one_liner,
    }
    write_json(OUT_DIR / "wave28_median_handoff.json", handoff)

    print(
        json.dumps(
            {
                "ok": True,
                "status": status,
                "success_claim": success_claim,
                "six_digit_target_reached": six_digit,
                "out_dir": str(OUT_DIR),
                "best_id": report["id"],
                "best_p": report_mc["p_hit_100k"],
                "best_p50": report_mc["final_p50"],
                "delta_p_vs_w27": delta_p,
                "delta_p50_vs_w27": delta_p50,
                "this_reconfirm_p": this_p,
                "this_reconfirm_p50": this_p50,
                "this_reconfirm_hard": this_hard,
                "n_cells": len(all_rows),
                "n_discovery_beats": len(challengers),
                "n_risk_up": n_risk_up,
                "one_liner_zh": one_liner,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

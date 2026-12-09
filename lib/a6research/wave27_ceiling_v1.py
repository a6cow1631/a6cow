"""
RESEARCH_ONLY — Wave27 ceiling climb (AC-120).

Climb on Wave26 needle:
  EQ7_FAILFADE+MEANREV × STACK_DEG0p35_TAP0p50
  → P≈33.3% / p50≈35.8k (5-seed mean P≈32.2%)

Angles (vol=1 only for success):
  1) Dense degrade×taper×floor micro-grid around the W26 stack
  2) Extra measured-edge bookkeeping (TS96, 2nd MEANREV, EQ8) — no fabricated bars
  3) Discrete OOS-tilt weights (disclosed; not corr toys)
  4) Risk-curve scan (risk-up EXCLUDED from success; risk-down allowed)

Success vs W26 pin only via pack_beats. Prod 8% untouched. ENABLE=false.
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
    write_json,
    sha256_file,
    now_hk,
)
from a6research.wave25_er_push_v1 import (  # type: ignore
    run_mc_cell,
)
from a6research.wave26_compound_v1 import (  # type: ignore
    extract_measured_edges,
    pack_beats,
    load_json,
)

N_PATHS = 6000
RNG_SEED = 20261209_27

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave27_ceiling_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W26_SUMMARY = EVIDENCE_ROOT / "wave26_compound_2026_12_09" / "wave26_compound_summary.json"
W26_HANDOFF = EVIDENCE_ROOT / "wave26_compound_2026_12_09" / "wave26_compound_handoff.json"
W25_SUMMARY = EVIDENCE_ROOT / "wave25_alpha_2026_12_09" / "wave25_alpha_summary.json"
W23_SUMMARY = EVIDENCE_ROOT / "wave23_er_push_2026_12_09" / "wave23_er_push_summary.json"

# Wave26 headline needle (compound success)
W26_PIN_P = 0.33266666666666667
W26_PIN_P50 = 35761.410413410515
W26_PIN_ID = "EQ7_FAILFADE_PLUS_MEANREV__STACK_DEG0p35_TAP0p50"
W26_PIN_FRAC = 0.35
W26_PIN_TAPER = 0.50
W26_PIN_FLOOR = 0.35
W26_SEED_MEAN_P = 0.32153333333333334

# Micro-grid around W26 stack
MICRO_DEGS: List[float] = [0.28, 0.30, 0.32, 0.34, 0.35, 0.36, 0.38, 0.40]
MICRO_TAPERS: List[float] = [0.40, 0.45, 0.50, 0.55, 0.60]
MICRO_FLOORS: List[float] = [0.25, 0.35, 0.45]

# Risk-curve (hard stays 0.40). risk_up excluded from success_claim.
RISK_CURVE: List[Dict[str, Any]] = [
    {"base_risk": 0.03, "max_scale": 3.0, "kind": "risk_down"},
    {"base_risk": 0.04, "max_scale": 3.0, "kind": "risk_down"},
    {"base_risk": 0.05, "max_scale": 2.0, "kind": "scale_down"},
    {"base_risk": 0.05, "max_scale": 2.5, "kind": "scale_down"},
    {"base_risk": 0.05, "max_scale": 3.0, "kind": "pin_risk"},
    {"base_risk": 0.05, "max_scale": 3.5, "kind": "risk_up_excluded"},
    {"base_risk": 0.06, "max_scale": 3.0, "kind": "risk_up_excluded"},
    {"base_risk": 0.07, "max_scale": 3.0, "kind": "risk_up_excluded"},
    {"base_risk": 0.04, "max_scale": 2.5, "kind": "risk_down"},
    {"base_risk": 0.03, "max_scale": 2.5, "kind": "risk_down"},
]


def weighted_combo(parts: List[Tuple[float, float]]) -> float:
    """parts = [(e_r, weight), ...]; weights need not sum to 1 (renormalized)."""
    wsum = sum(max(0.0, w) for _, w in parts)
    if wsum <= 0:
        return 0.0
    return sum(float(e) * max(0.0, w) for e, w in parts) / wsum


def build_edge_schemes(e5: float, edges: Dict[str, Any]) -> List[Dict[str, Any]]:
    ff = float(edges["usoil_failfade"]["e_r_oos"])
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mrs = list(edges.get("meanrev_passers") or [])
    best_mr = edges.get("best_meanrev")
    mr = float(best_mr["e_r_oos"]) if best_mr else None
    mr2 = None
    mr2_meta = None
    if len(mrs) >= 2:
        # second-best by OOS (same family/market — honesty flagged)
        ordered = sorted(mrs, key=lambda x: float(x["e_r_oos"]), reverse=True)
        mr2_meta = ordered[1]
        mr2 = float(mr2_meta["e_r_oos"])

    schemes: List[Dict[str, Any]] = [
        {
            "id": "EQ7_FAILFADE_PLUS_MEANREV",
            "combo_e_r_oos": (5.0 * e5 + ff + (mr or 0.0)) / 7.0,
            "label": "W26_PIN_EDGE",
            "kind": "measured_equal_7",
            "success_eligible": True,
            "note": "W26 needle edge book (locked5 + FAILFADE + best MEANREV)",
        },
        {
            "id": "EQ7_TS96_PLUS_MEANREV",
            "combo_e_r_oos": (5.0 * e5 + ts + (mr or 0.0)) / 7.0,
            "label": "TS96_PLUS_MEANREV",
            "kind": "measured_equal_7",
            "success_eligible": True,
            "note": "Replace FAILFADE slot with higher-line TS96",
        },
        {
            "id": "EQ6_TS96_ONLY",
            "combo_e_r_oos": (5.0 * e5 + ts) / 6.0,
            "label": "TS96_SIXTH",
            "kind": "measured_equal_6",
            "success_eligible": True,
            "note": "W24 TS96 as sixth line only",
        },
    ]
    if mr is not None:
        # Discrete OOS-tilt: locked5 unit mass each; oil slots weighted by OOS/e5
        # so stronger measured oil edges get more book mass (disclosed, not corr toys).
        tilt_ff = max(0.5, ff / max(1e-12, e5))
        tilt_mr = max(0.5, mr / max(1e-12, e5))
        tilt_ts = max(0.5, ts / max(1e-12, e5))
        schemes.append(
            {
                "id": "W7_OOS_TILT_FF_MR",
                "combo_e_r_oos": weighted_combo(
                    [(e5, 5.0), (ff, tilt_ff), (mr, tilt_mr)]
                ),
                "label": "OOS_TILT_7",
                "kind": "measured_oos_tilt_7",
                "success_eligible": True,
                "weights": {
                    "locked5_total": 5.0,
                    "failfade": tilt_ff,
                    "meanrev": tilt_mr,
                },
                "note": "Disclosed discrete OOS/e5 tilt on oil slots; locked5 equal mass",
            }
        )
        # Stronger tilt (2× relative oil mass)
        schemes.append(
            {
                "id": "W7_OOS_TILT_STRONG",
                "combo_e_r_oos": weighted_combo(
                    [(e5, 5.0), (ff, tilt_ff * 2.0), (mr, tilt_mr * 2.0)]
                ),
                "label": "OOS_TILT_7_STRONG",
                "kind": "measured_oos_tilt_7",
                "success_eligible": True,
                "weights": {
                    "locked5_total": 5.0,
                    "failfade": tilt_ff * 2.0,
                    "meanrev": tilt_mr * 2.0,
                },
                "note": "Stronger oil-slot tilt (2× OOS/e5 mass) — still measured edges only",
            }
        )
        # TS96 + MEANREV tilt
        schemes.append(
            {
                "id": "W7_OOS_TILT_TS96_MR",
                "combo_e_r_oos": weighted_combo(
                    [(e5, 5.0), (ts, tilt_ts), (mr, tilt_mr)]
                ),
                "label": "OOS_TILT_TS96_MR",
                "kind": "measured_oos_tilt_7",
                "success_eligible": True,
                "weights": {
                    "locked5_total": 5.0,
                    "ts96": tilt_ts,
                    "meanrev": tilt_mr,
                },
                "note": "Tilt locked5+TS96+MEANREV by OOS/e5",
            }
        )

    # EQ8: locked5 + FF + TS96 + MEANREV — same-market dual USOIL FAILFADE honesty
    if mr is not None:
        schemes.append(
            {
                "id": "EQ8_FF_TS96_MEANREV",
                "combo_e_r_oos": (5.0 * e5 + ff + ts + mr) / 8.0,
                "label": "EQ8_DUAL_USOIL_PLUS_MR",
                "kind": "measured_equal_8_same_market_honesty",
                "success_eligible": True,
                "honesty": "FAILFADE+TS96 same market/family — bookkeeping probe, not independent alpha",
                "note": "Eight-slot equal book; dual USOIL failfade variants",
            }
        )
    if mr is not None and mr2 is not None:
        schemes.append(
            {
                "id": "EQ8_FF_MR_MR2",
                "combo_e_r_oos": (5.0 * e5 + ff + mr + mr2) / 8.0,
                "label": "EQ8_DUAL_MEANREV",
                "kind": "measured_equal_8_same_market_honesty",
                "success_eligible": True,
                "second_meanrev": mr2_meta,
                "honesty": "Both MEANREV passers are USOIL — same-market stack",
                "note": "locked5 + FAILFADE + 2 MEANREV passers",
            }
        )
        schemes.append(
            {
                "id": "EQ9_FF_TS96_MR_MR2",
                "combo_e_r_oos": (5.0 * e5 + ff + ts + mr + mr2) / 9.0,
                "label": "EQ9_ALL_MEASURED_OIL",
                "kind": "measured_equal_9_same_market_honesty",
                "success_eligible": True,
                "honesty": "All extra lines USOIL — saturation / pseudo-diversification risk",
                "note": "Kitchen-sink measured oil stack — honesty probe",
            }
        )
    return schemes


def micro_stack_specs(mdd_hard: float) -> List[Dict[str, Any]]:
    specs: List[Dict[str, Any]] = []
    for deg in MICRO_DEGS:
        for tap in MICRO_TAPERS:
            if tap <= deg - 0.02:
                # taper should generally start at/after degrade band; allow mild overlap
                pass
            for floor in MICRO_FLOORS:
                specs.append(
                    {
                        "id": (
                            f"MICRO_DEG{deg:.2f}_TAP{tap:.2f}_FL{floor:.2f}".replace(
                                ".", "p"
                            )
                        ),
                        "mdd_degrade_frac": float(deg),
                        "trigger_mdd_abs": float(deg) * mdd_hard,
                        "risk_taper_start_frac": float(tap),
                        "risk_taper_floor": float(floor),
                        "vol_shrink": 1.0,
                        "grid": "micro_deg_tap_floor",
                        "note": f"micro deg={deg:.0%} tap={tap:.0%} floor={floor:.0%}",
                    }
                )
    # Explicit W26 pin stack reconfirm
    specs.append(
        {
            "id": "W26_PIN_STACK_DEG0p35_TAP0p50_FL0p35",
            "mdd_degrade_frac": W26_PIN_FRAC,
            "trigger_mdd_abs": W26_PIN_FRAC * mdd_hard,
            "risk_taper_start_frac": W26_PIN_TAPER,
            "risk_taper_floor": W26_PIN_FLOOR,
            "vol_shrink": 1.0,
            "grid": "w26_pin_reconfirm",
            "note": "Exact W26 stack reconfirm under this-run seed",
        }
    )
    return specs


def pack_key(mc: Dict[str, Any]) -> Tuple[float, float]:
    return (float(mc["p_hit_100k"]), float(mc["final_p50"]))


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    fp = scan.get("first_principles") or first_principles(proxy)
    e5_oos = float(proxy["e_r_combo_daily_oos"])

    w26 = load_json(W26_SUMMARY)
    w26_h = load_json(W26_HANDOFF)
    w25 = load_json(W25_SUMMARY)
    w23 = load_json(W23_SUMMARY)

    edges = extract_measured_edges()
    schemes = build_edge_schemes(e5_oos, edges)
    pin_scheme = next(s for s in schemes if s["id"] == "EQ7_FAILFADE_PLUS_MEANREV")
    pin_combo = float(pin_scheme["combo_e_r_oos"])
    pin_er_mult = pin_combo / max(1e-12, e5_oos)

    # Pins from W26 evidence when present
    w26_pin_p = float(
        ((w26.get("headline") or {}).get("wave26_best_measured") or {}).get(
            "p_hit_100k", W26_PIN_P
        )
    )
    w26_pin_p50 = float(
        ((w26.get("headline") or {}).get("wave26_best_measured") or {}).get(
            "final_p50", W26_PIN_P50
        )
    )
    w26_seed_mean_p = float(
        (
            ((w26.get("headline") or {}).get("seed_stability") or {}).get("p_mean")
            or ((w26_h.get("next_lever_proven") or {}).get("seed_stability") or {}).get(
                "p_mean"
            )
            or W26_SEED_MEAN_P
        )
    )

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    base_risk = float(EXPLOSIVE["base_risk"])
    max_scale = float(EXPLOSIVE["max_scale"])

    # --- A) Micro-grid at W26 pin edge ---
    micro_specs = micro_stack_specs(mdd_hard)
    micro_rows: List[Dict[str, Any]] = []
    for i, spec in enumerate(micro_specs):
        cell = run_mc_cell(
            daily_r,
            mdd_hard=mdd_hard,
            base_risk=base_risk,
            max_scale=max_scale,
            er_mult=pin_er_mult,
            seed=RNG_SEED + 1000 + i,
            mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
            vol_shrink=1.0,
            risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
            risk_taper_floor=float(spec["risk_taper_floor"]),
        )
        cell["layer_id"] = spec["id"]
        cell["grid"] = spec["grid"]
        cell["scheme_id"] = pin_scheme["id"]
        cell["compound_id"] = f"{pin_scheme['id']}__{spec['id']}"
        cell["trigger_mdd_abs"] = spec["trigger_mdd_abs"]
        cell["implied_combo_e_r_oos"] = pin_combo
        cell["success_eligible"] = True
        cell["vol_shrink_hypothesized"] = False
        cell["risk_kind"] = "pin_risk"
        micro_rows.append({"spec": spec, "mc": cell, "scheme": pin_scheme})

    # --- B) Edge schemes × selected process layers ---
    # Pick W26 pin + top-N micro by P/p50 for compounding other edges
    micro_sorted = sorted(micro_rows, key=lambda r: pack_key(r["mc"]), reverse=True)
    focus_layers = []
    seen_l = set()
    for r in micro_sorted:
        lid = r["mc"]["layer_id"]
        if lid in seen_l:
            continue
        focus_layers.append(r)
        seen_l.add(lid)
        if len(focus_layers) >= 12:
            break
    # Always keep explicit pin reconfirm
    pin_layer = next(
        (r for r in micro_rows if r["spec"]["grid"] == "w26_pin_reconfirm"), None
    )
    if pin_layer is not None and pin_layer["mc"]["layer_id"] not in seen_l:
        focus_layers.append(pin_layer)

    compound_rows: List[Dict[str, Any]] = []
    ci = 0
    for scheme in schemes:
        if scheme["id"] == "EQ7_FAILFADE_PLUS_MEANREV":
            continue  # already fully gridded in micro
        er_m = float(scheme["combo_e_r_oos"]) / max(1e-12, e5_oos)
        for base in focus_layers:
            spec = base["spec"]
            cell = run_mc_cell(
                daily_r,
                mdd_hard=mdd_hard,
                base_risk=base_risk,
                max_scale=max_scale,
                er_mult=er_m,
                seed=RNG_SEED + 3000 + ci,
                mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
                vol_shrink=1.0,
                risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
                risk_taper_floor=float(spec["risk_taper_floor"]),
            )
            ci += 1
            cell["layer_id"] = spec["id"]
            cell["scheme_id"] = scheme["id"]
            cell["compound_id"] = f"{scheme['id']}__{spec['id']}"
            cell["grid"] = "edge_x_micro"
            cell["trigger_mdd_abs"] = spec["trigger_mdd_abs"]
            cell["implied_combo_e_r_oos"] = float(scheme["combo_e_r_oos"])
            cell["er_mult"] = er_m
            cell["success_eligible"] = bool(scheme.get("success_eligible", True))
            cell["vol_shrink_hypothesized"] = False
            cell["risk_kind"] = "pin_risk"
            cell["edge_honesty"] = scheme.get("honesty")
            compound_rows.append({"scheme": scheme, "spec": spec, "mc": cell})

    # --- C) Risk curve under W26 pin stack + best micro so far ---
    best_micro_so_far = max(micro_rows, key=lambda r: pack_key(r["mc"]))
    risk_bases = [pin_layer or best_micro_so_far, best_micro_so_far]
    risk_rows: List[Dict[str, Any]] = []
    ri = 0
    for rb in risk_bases:
        for rc in RISK_CURVE:
            cell = run_mc_cell(
                daily_r,
                mdd_hard=mdd_hard,
                base_risk=float(rc["base_risk"]),
                max_scale=float(rc["max_scale"]),
                er_mult=pin_er_mult,
                seed=RNG_SEED + 5000 + ri,
                mdd_degrade_frac=float(rb["spec"]["mdd_degrade_frac"]),
                vol_shrink=1.0,
                risk_taper_start_frac=float(rb["spec"]["risk_taper_start_frac"]),
                risk_taper_floor=float(rb["spec"]["risk_taper_floor"]),
            )
            ri += 1
            risk_up = str(rc["kind"]) == "risk_up_excluded"
            cell["layer_id"] = rb["mc"]["layer_id"]
            cell["scheme_id"] = pin_scheme["id"]
            cell["compound_id"] = (
                f"{pin_scheme['id']}__{rb['mc']['layer_id']}"
                f"__R{rc['base_risk']:.2f}_S{rc['max_scale']:.1f}".replace(".", "p")
            )
            cell["grid"] = "risk_curve"
            cell["risk_kind"] = rc["kind"]
            cell["implied_combo_e_r_oos"] = pin_combo
            cell["success_eligible"] = not risk_up  # never claim success on risk-up
            cell["vol_shrink_hypothesized"] = False
            cell["trigger_mdd_abs"] = rb["spec"]["trigger_mdd_abs"]
            risk_rows.append({"scheme": pin_scheme, "spec": rb["spec"], "mc": cell, "risk": rc})

    # --- Judge vs W26 pin ---
    all_measured: List[Dict[str, Any]] = []
    for r in micro_rows:
        all_measured.append(
            {
                "kind": "micro_grid",
                "id": r["mc"]["compound_id"],
                "scheme_id": r["mc"]["scheme_id"],
                "mc": r["mc"],
                "spec": r["spec"],
                "scheme": r["scheme"],
            }
        )
    for r in compound_rows:
        if r["mc"].get("success_eligible", True):
            all_measured.append(
                {
                    "kind": "edge_x_micro",
                    "id": r["mc"]["compound_id"],
                    "scheme_id": r["mc"]["scheme_id"],
                    "mc": r["mc"],
                    "spec": r["spec"],
                    "scheme": r["scheme"],
                }
            )
    for r in risk_rows:
        if r["mc"].get("success_eligible", True):
            all_measured.append(
                {
                    "kind": "risk_curve",
                    "id": r["mc"]["compound_id"],
                    "scheme_id": r["mc"]["scheme_id"],
                    "mc": r["mc"],
                    "spec": r["spec"],
                    "scheme": r["scheme"],
                    "risk": r["risk"],
                }
            )

    # This-run W26 pin reconfirm
    w26_reconfirm = next(
        (r for r in micro_rows if r["spec"]["grid"] == "w26_pin_reconfirm"),
        None,
    )
    this_w26_p = float(w26_reconfirm["mc"]["p_hit_100k"]) if w26_reconfirm else w26_pin_p
    this_w26_p50 = (
        float(w26_reconfirm["mc"]["final_p50"]) if w26_reconfirm else w26_pin_p50
    )

    def beats_w26(mc: Dict[str, Any]) -> bool:
        return pack_beats(
            float(mc["p_hit_100k"]),
            float(mc["final_p50"]),
            w26_pin_p,
            w26_pin_p50,
        ) and pack_beats(
            float(mc["p_hit_100k"]),
            float(mc["final_p50"]),
            this_w26_p,
            this_w26_p50,
        )

    winners = [r for r in all_measured if beats_w26(r["mc"])]
    success_claim = len(winners) > 0
    best = max(all_measured, key=lambda r: pack_key(r["mc"])) if all_measured else None
    best_winner = max(winners, key=lambda r: pack_key(r["mc"])) if winners else None

    # Prefer non-risk_curve / non-same-market-honesty when tied-ish — still take max pack_key among winners
    if winners:
        preferred = [
            r
            for r in winners
            if r["kind"] != "risk_curve"
            and "same_market" not in str((r.get("scheme") or {}).get("kind") or "")
        ]
        if preferred:
            best_winner = max(preferred, key=lambda r: pack_key(r["mc"]))
            # If preferred is materially worse than absolute best winner, keep absolute
            abs_w = max(winners, key=lambda r: pack_key(r["mc"]))
            if pack_key(abs_w["mc"])[0] - pack_key(best_winner["mc"])[0] >= 0.02:
                best_winner = abs_w

    report = best_winner or best
    report_mc = report["mc"] if report else {"p_hit_100k": 0.0, "final_p50": 0.0}
    report_id = report["id"] if report else None

    delta_p = float(report_mc["p_hit_100k"]) - w26_pin_p
    delta_p50 = float(report_mc["final_p50"]) - w26_pin_p50

    # Tables
    micro_table = []
    for r in micro_rows:
        mc = r["mc"]
        micro_table.append(
            {
                "compound_id": mc["compound_id"],
                "deg": r["spec"]["mdd_degrade_frac"],
                "taper": r["spec"]["risk_taper_start_frac"],
                "floor": r["spec"]["risk_taper_floor"],
                "grid": r["spec"]["grid"],
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "delta_p_vs_w26": mc["p_hit_100k"] - w26_pin_p,
                "delta_p50_vs_w26": mc["final_p50"] - w26_pin_p50,
                "beats_w26": beats_w26(mc),
            }
        )
    micro_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)

    compound_table = []
    for r in compound_rows:
        mc = r["mc"]
        compound_table.append(
            {
                "compound_id": mc["compound_id"],
                "scheme_id": mc["scheme_id"],
                "layer_id": mc["layer_id"],
                "combo_e_r_oos": mc.get("implied_combo_e_r_oos"),
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "delta_p_vs_w26": mc["p_hit_100k"] - w26_pin_p,
                "delta_p50_vs_w26": mc["final_p50"] - w26_pin_p50,
                "beats_w26": beats_w26(mc),
                "honesty": mc.get("edge_honesty"),
            }
        )
    compound_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)

    risk_table = []
    for r in risk_rows:
        mc = r["mc"]
        risk_table.append(
            {
                "compound_id": mc["compound_id"],
                "layer_id": mc["layer_id"],
                "base_risk": mc["base_risk"],
                "max_scale": mc["max_scale"],
                "risk_kind": mc["risk_kind"],
                "success_eligible": mc["success_eligible"],
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "delta_p_vs_w26": mc["p_hit_100k"] - w26_pin_p,
                "delta_p50_vs_w26": mc["final_p50"] - w26_pin_p50,
                "beats_w26": bool(mc["success_eligible"] and beats_w26(mc)),
            }
        )
    risk_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)

    # Seed stability on reported best (if success) else on absolute best measured
    stab_target = best_winner or best
    seed_stability: Optional[Dict[str, Any]] = None
    if stab_target is not None:
        bmc = stab_target["mc"]
        bspec = stab_target.get("spec") or {}
        ber = float(bmc.get("implied_combo_e_r_oos") or pin_combo) / max(1e-12, e5_oos)
        br = float(bmc.get("base_risk") or base_risk)
        ms = float(bmc.get("max_scale") or max_scale)
        stab_seeds = [RNG_SEED + 91001 + 1000 * k for k in range(5)]
        stab_rows = []
        for sseed in stab_seeds:
            scell = run_mc_cell(
                daily_r,
                mdd_hard=mdd_hard,
                base_risk=br,
                max_scale=ms,
                er_mult=ber,
                seed=int(sseed),
                mdd_degrade_frac=float(
                    bmc.get("mdd_degrade_frac") or bspec.get("mdd_degrade_frac") or 0.35
                ),
                vol_shrink=1.0,
                risk_taper_start_frac=float(
                    bmc.get("risk_taper_start_frac")
                    if bmc.get("risk_taper_start_frac") is not None
                    else bspec.get("risk_taper_start_frac", 0.50)
                ),
                risk_taper_floor=float(
                    bmc.get("risk_taper_floor")
                    if bmc.get("risk_taper_floor") is not None
                    else bspec.get("risk_taper_floor", 0.35)
                ),
            )
            stab_rows.append(
                {
                    "seed": int(sseed),
                    "p_hit_100k": scell["p_hit_100k"],
                    "final_p50": scell["final_p50"],
                    "p_hard_stop": scell["p_hard_stop"],
                }
            )
        ps = np.array([r["p_hit_100k"] for r in stab_rows], dtype=np.float64)
        p50s = np.array([r["final_p50"] for r in stab_rows], dtype=np.float64)
        seed_stability = {
            "n_seeds": len(stab_rows),
            "rows": stab_rows,
            "p_mean": float(np.mean(ps)),
            "p_std": float(np.std(ps)),
            "p50_mean": float(np.mean(p50s)),
            "p50_std": float(np.std(p50s)),
            "all_beat_w26_pin": bool(
                all(
                    pack_beats(r["p_hit_100k"], r["final_p50"], w26_pin_p, w26_pin_p50)
                    for r in stab_rows
                )
            ),
            "all_beat_this_w26_reconfirm": bool(
                all(
                    pack_beats(r["p_hit_100k"], r["final_p50"], this_w26_p, this_w26_p50)
                    for r in stab_rows
                )
            ),
        }

    next_lever = None
    if success_claim and best_winner is not None:
        mc = best_winner["mc"]
        next_lever = {
            "kind": {
                "micro_grid": "micro_deg_tap_floor",
                "edge_x_micro": "extra_edge_x_micro",
                "risk_curve": "risk_curve_down",
            }.get(best_winner["kind"], best_winner["kind"]),
            "id": best_winner["id"],
            "scheme_id": best_winner.get("scheme_id"),
            "under_40pct": {
                "p_hit_100k": mc["p_hit_100k"],
                "final_p10": mc.get("final_p10"),
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc.get("p_hard_stop"),
                "mdd_degrade_frac": mc.get("mdd_degrade_frac"),
                "risk_taper_start_frac": mc.get("risk_taper_start_frac"),
                "risk_taper_floor": mc.get("risk_taper_floor"),
                "base_risk": mc.get("base_risk"),
                "max_scale": mc.get("max_scale"),
                "vol_shrink": mc.get("vol_shrink"),
                "combo_e_r_oos": mc.get("implied_combo_e_r_oos"),
            },
            "vs_w26_pin": {
                "pin_p": w26_pin_p,
                "pin_p50": w26_pin_p50,
                "delta_p": mc["p_hit_100k"] - w26_pin_p,
                "delta_p50": mc["final_p50"] - w26_pin_p50,
            },
            "vs_this_run_w26_reconfirm": {
                "p": this_w26_p,
                "p50": this_w26_p50,
                "delta_p": mc["p_hit_100k"] - this_w26_p,
                "delta_p50": mc["final_p50"] - this_w26_p50,
            },
            "seed_stability": seed_stability,
        }

    status = "SUCCESS_LEVER_PROVEN" if success_claim else "NO_LARGER_LEVER_VS_WAVE26"

    one_liner = (
        f"Wave27：對照 W26 針 `{W26_PIN_ID}` P≈{w26_pin_p:.1%}/p50≈{w26_pin_p50:.0f}"
        f"（5-seed mean P≈{w26_seed_mean_p:.1%}）。"
    )
    if success_claim and next_lever:
        u = next_lever["under_40pct"]
        one_liner += (
            f" 更大槓桿：{next_lever['kind']} `{next_lever['id']}` → "
            f"P≈{u['p_hit_100k']:.1%}、p50≈{u['final_p50']:.0f}"
            f"（ΔP {delta_p:+.1%}／Δp50 {delta_p50:+.0f}）。"
        )
    else:
        one_liner += (
            f" 計量最佳 `{report_id}` → P≈{report_mc['p_hit_100k']:.1%}/"
            f"p50≈{report_mc['final_p50']:.0f}"
            f"（ΔP vs W26 {delta_p:+.1%}／Δp50 {delta_p50:+.0f}）；"
            " 未明顯超 W26 針 → success_claim=false。"
        )
    one_liner += " 中位仍遠未 100k。唔改生產 8%。ENABLE=false。期望≠保證。"

    # Fail notes
    fail_notes = []
    # Risk-up honesty
    risk_up_best = [r for r in risk_table if r["risk_kind"] == "risk_up_excluded"]
    if risk_up_best:
        b = max(risk_up_best, key=lambda x: (x["p_hit_100k"], x["final_p50"]))
        fail_notes.append(
            {
                "kind": "risk_up_excluded",
                "best": b,
                "reason": "risk-up excluded from success_claim (hard-stop saturation risk)",
            }
        )
    # Schemes that never beat W26
    for scheme in schemes:
        sid = scheme["id"]
        if sid == "EQ7_FAILFADE_PLUS_MEANREV":
            rows = micro_table
            any_beat = any(r["beats_w26"] for r in rows)
            best_s = rows[0] if rows else None
        else:
            rows = [r for r in compound_table if r["scheme_id"] == sid]
            any_beat = any(r["beats_w26"] for r in rows)
            best_s = rows[0] if rows else None
        if rows and not any_beat and best_s is not None:
            fail_notes.append(
                {
                    "scheme_id": sid,
                    "best_id": best_s.get("compound_id"),
                    "best_p": best_s["p_hit_100k"],
                    "best_p50": best_s["final_p50"],
                    "delta_p_vs_w26": best_s.get("delta_p_vs_w26"),
                    "delta_p50_vs_w26": best_s.get("delta_p50_vs_w26"),
                    "reason": "did not materially beat W26 pin under tested layers",
                }
            )

    calibration = {
        "tag": "WAVE27_CEILING_CALIBRATION",
        "claim_id": "AC120-WAVE27-CEILING-V1",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "ENABLE": False,
        "AllowSend": False,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "angle": {
            "micro_deg_tap_floor": True,
            "extra_measured_edges": True,
            "oos_tilt_weights": True,
            "risk_curve_scan": True,
            "excluded": ["vol_shrink<1", "risk_up_success", "fabricated_markets"],
        },
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave26_summary_sha256": sha256_file(W26_SUMMARY) if W26_SUMMARY.is_file() else None,
            "wave26_handoff_sha256": sha256_file(W26_HANDOFF) if W26_HANDOFF.is_file() else None,
            "wave25_summary_sha256": sha256_file(W25_SUMMARY) if W25_SUMMARY.is_file() else None,
            "wave23_summary_sha256": sha256_file(W23_SUMMARY) if W23_SUMMARY.is_file() else None,
        },
        "proxy": {
            "e_r_combo_daily_oos": e5_oos,
            "lines": proxy.get("lines"),
        },
        "first_principles": fp,
        "pins": {
            "wave26": {
                "id": W26_PIN_ID,
                "p": w26_pin_p,
                "p50": w26_pin_p50,
                "frac": W26_PIN_FRAC,
                "taper": W26_PIN_TAPER,
                "seed_mean_p": w26_seed_mean_p,
            },
            "this_run_w26_reconfirm": {
                "p": this_w26_p,
                "p50": this_w26_p50,
                "layer": "W26_PIN_STACK_DEG0p35_TAP0p50_FL0p35",
            },
        },
        "measured_edges": edges,
        "schemes": schemes,
        "mc": {
            "n_paths": N_PATHS,
            "rng_seed": RNG_SEED,
            "pack": EXPLOSIVE,
            "n_micro_specs": len(micro_specs),
            "n_compound_rows": len(compound_rows),
            "n_risk_rows": len(risk_rows),
            "n_winners_vs_w26": len(winners),
            "micro_table_top": micro_table[:30],
            "compound_table_top": compound_table[:30],
            "risk_table": risk_table,
            "best_measured": {
                "id": report_id,
                "kind": report.get("kind") if report else None,
                "p_hit_100k": report_mc.get("p_hit_100k"),
                "final_p50": report_mc.get("final_p50"),
                "p_hard_stop": report_mc.get("p_hard_stop"),
                "mdd_degrade_frac": report_mc.get("mdd_degrade_frac"),
                "risk_taper_start_frac": report_mc.get("risk_taper_start_frac"),
                "risk_taper_floor": report_mc.get("risk_taper_floor"),
                "base_risk": report_mc.get("base_risk"),
                "max_scale": report_mc.get("max_scale"),
                "scheme_id": report_mc.get("scheme_id") or (report or {}).get("scheme_id"),
            },
            "seed_stability_best": seed_stability,
            "best_micro_only": (
                {
                    "id": micro_table[0]["compound_id"],
                    "p_hit_100k": micro_table[0]["p_hit_100k"],
                    "final_p50": micro_table[0]["final_p50"],
                    "p_hard_stop": micro_table[0]["p_hard_stop"],
                    "deg": micro_table[0]["deg"],
                    "taper": micro_table[0]["taper"],
                    "floor": micro_table[0]["floor"],
                    "beats_w26": micro_table[0]["beats_w26"],
                }
                if micro_table
                else None
            ),
        },
        "deltas": {
            "vs_w26_pin_p": delta_p,
            "vs_w26_pin_p50": delta_p50,
        },
        "fail_notes": fail_notes,
        "next_lever_proven": next_lever,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "success_claim 只對 W26 針；要 ΔP/Δp50 過 pack_beats 先報成功",
            "vol_shrink<1 唔做／唔當成功",
            "risk-up 列只作誠實對照 — 唔當成功",
            "EQ8/EQ9 雙油線＝同市書冊探測，唔當獨立新市場 alpha",
            "edge 全部來自既有真 bar WF（W23/W24/W25/W26）— 唔假造",
            "MC moment-matched ≠ 密封 OOS／G-PORT",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "中位未到 100k 唔報六位數達標",
        ],
        "gaps_remaining": [
            "p50≥100k 未達",
            "密封 E_R／G-11-14／G-PORT 未因本波重裁",
            "未引入未經 bar WF 嘅新市場",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave27_ceiling_calibration.json", calibration)

    summary = {
        "tag": "WAVE27_CEILING_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "headline": {
            "wave26_pin": {
                "id": W26_PIN_ID,
                "p_hit_100k": w26_pin_p,
                "final_p50": w26_pin_p50,
                "seed_mean_p": w26_seed_mean_p,
            },
            "this_run_w26_reconfirm": {"p": this_w26_p, "p50": this_w26_p50},
            "wave27_best_measured": calibration["mc"]["best_measured"],
            "deltas_vs_w26": {"delta_p": delta_p, "delta_p50": delta_p50},
            "micro_top": micro_table[:12],
            "compound_top": compound_table[:12],
            "risk_table": risk_table,
            "next_lever_proven": next_lever,
            "fail_notes": fail_notes,
            "seed_stability": seed_stability,
            "best_micro_only": calibration["mc"].get("best_micro_only"),
            "one_liner_zh": one_liner,
            "n_winners_vs_w26": len(winners),
        },
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave27_ceiling_summary.json", summary)

    index = {
        "tag": "WAVE27_CEILING_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave27_ceiling_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave27_ceiling_summary.json"),
            "summary_sha256": sum_sha,
        },
        "contrast": {
            "wave26_p": w26_pin_p,
            "wave26_p50": w26_pin_p50,
            "wave27_p": report_mc.get("p_hit_100k"),
            "wave27_p50": report_mc.get("final_p50"),
            "wave27_success": success_claim,
        },
    }
    write_json(OUT_DIR / "wave27_ceiling_index.json", index)

    handoff = {
        "handoff_id": "WAVE27-CEILING-DESKTOP",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "wave26_pin": {"id": W26_PIN_ID, "p": w26_pin_p, "p50": w26_pin_p50},
        "best": calibration["mc"]["best_measured"],
        "next_lever_proven": next_lever,
        "measured_edges": {
            "failfade": edges["usoil_failfade"],
            "ts96": edges["usoil_ts96"],
            "best_meanrev": edges["best_meanrev"],
            "meanrev_passers": edges.get("meanrev_passers"),
        },
        "one_liner_zh": one_liner,
    }
    write_json(OUT_DIR / "wave27_ceiling_handoff.json", handoff)

    print(
        json.dumps(
            {
                "ok": True,
                "status": status,
                "success_claim": success_claim,
                "out_dir": str(OUT_DIR),
                "best_id": report_id,
                "best_p": report_mc.get("p_hit_100k"),
                "best_p50": report_mc.get("final_p50"),
                "delta_p_vs_w26": delta_p,
                "delta_p50_vs_w26": delta_p50,
                "n_winners": len(winners),
                "this_w26_reconfirm_p": this_w26_p,
                "this_w26_reconfirm_p50": this_w26_p50,
                "one_liner_zh": one_liner,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

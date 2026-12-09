"""
RESEARCH_ONLY — Wave26 compound lever (AC-119).

Vs Wave25 pin (EARLY_DEGRADE_0p45 → P≈20.3% / p50≈23.9k):
  1) Dense early_degrade grid: frac × absolute trigger MDD
  2) Stack measured bar edges (W23 FAILFADE / W24 TS96 / W25 MEANREV)
     under the best process layers — not risk-only toys
  3) vol_shrink<1 / corr reweight EXCLUDED from success_claim

Success vs W25 pin only (also report vs W23). ENABLE=false. Prod 8% untouched.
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
    SCENARIOS,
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
    W23_USOIL_OOS,
    W23_USOIL_CELL,
    W23_PIN_P,
    W23_PIN_P50,
)

N_PATHS = 6000
RNG_SEED = 20261209_26

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave26_compound_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W23_SUMMARY = EVIDENCE_ROOT / "wave23_er_push_2026_12_09" / "wave23_er_push_summary.json"
W24_SUMMARY = EVIDENCE_ROOT / "wave24_er_push_2026_12_09" / "wave24_er_push_summary.json"
W25_SUMMARY = EVIDENCE_ROOT / "wave25_alpha_2026_12_09" / "wave25_alpha_summary.json"
W25_HANDOFF = EVIDENCE_ROOT / "wave25_alpha_2026_12_09" / "wave25_alpha_handoff.json"
W24_HANDOFF = EVIDENCE_ROOT / "wave24_er_push_2026_12_09" / "wave24_edge_handoff.json"

# Wave25 headline pin (portfolio early-degrade lever)
W25_PIN_P = 0.20333333333333334
W25_PIN_P50 = 23938.541765460803
W25_PIN_FRAC = 0.45
W25_PIN_LAYER = "EARLY_DEGRADE_0p45"

# Dense frac grid around / beyond W25 (absolute trigger = frac * mdd_hard)
DEGRADE_FRACS: List[float] = [
    0.25,
    0.30,
    0.35,
    0.40,
    0.45,
    0.50,
    0.55,
    0.60,
    0.65,
    0.70,
    0.75,
    0.80,
]

# Absolute trigger MDD levels (independent of frac naming); hard stays 0.40
ABS_TRIGGER_MDD: List[float] = [
    0.08,
    0.10,
    0.12,
    0.14,
    0.16,
    0.18,
    0.20,
    0.22,
    0.24,
    0.28,
    0.32,
]


def pack_beats(p: float, p50: float, base_p: float, base_p50: float) -> bool:
    """Material lift vs pin — same thresholds as Wave25."""
    dp = p - base_p
    dp50 = p50 - base_p50
    return (dp >= 0.015 and dp50 >= 0) or (dp50 >= 2000 and dp >= 0.005)


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def extract_measured_edges() -> Dict[str, Any]:
    """Pull measured bar-WF OOS edges from W23/W24/W25 evidence (no fabrication)."""
    w25_h = load_json(W25_HANDOFF)
    w24_h = load_json(W24_HANDOFF)
    w24_s = load_json(W24_SUMMARY)
    w25_s = load_json(W25_SUMMARY)

    usoil_failfade = {
        "id": "USOIL_FAILFADE_W23",
        "cell_id": W23_USOIL_CELL,
        "e_r_oos": W23_USOIL_OOS,
        "source": "wave23",
        "family": "failfade-ukfix",
        "measured": True,
    }
    # Prefer live control passer from W25 handoff when present
    for c in (w25_h.get("control_passers") or []) + (w25_h.get("candidates") or []):
        if str(c.get("cell_id", "")).startswith("USOIL-CONTROL-") and c.get("pass"):
            usoil_failfade = {
                "id": "USOIL_FAILFADE_W23",
                "cell_id": str(c["cell_id"]),
                "e_r_oos": float(c["e_r_oos"]),
                "e_r_is": float(c.get("e_r_is") or 0.0),
                "n_is": int(c.get("n_is") or 0),
                "source": "wave25_control_reconfirm",
                "family": "failfade-ukfix",
                "measured": True,
                "evidence_sha256": c.get("evidence_sha256"),
            }
            break

    ts96 = ((w24_s.get("headline") or {}).get("usoil_variant_line")) or {}
    if not ts96 and w24_h:
        for p in (w24_h.get("passers") or []) + (w24_h.get("candidates") or []):
            if "TS96" in str(p.get("cell_id", "")) and p.get("pass"):
                ts96 = p
                break
    usoil_ts96 = {
        "id": "USOIL_FAILFADE_TS96_W24",
        "cell_id": str(ts96.get("cell_id") or "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS96-RR2p5"),
        "e_r_oos": float(ts96.get("e_r_oos") or 0.19469548195123143),
        "e_r_is": float(ts96.get("e_r_is") or 0.03574843867702107),
        "n_is": int(ts96.get("n_is") or 145),
        "source": "wave24_bar_wf",
        "family": "failfade-ukfix-ts96",
        "measured": True,
        "evidence_sha256": ts96.get("evidence_sha256"),
        "note": "W24 line lift; pack failed under default degrade — retest under early_degrade",
    }

    meanrev_passers = []
    for p in (w25_h.get("new_family_passers") or []):
        if "MEANREV" in str(p.get("cell_id", "")) or p.get("family") == "atr-band-meanrev":
            meanrev_passers.append(
                {
                    "id": f"MEANREV_{p['cell_id']}",
                    "cell_id": p["cell_id"],
                    "e_r_oos": float(p["e_r_oos"]),
                    "e_r_is": float(p.get("e_r_is") or 0.0),
                    "n_is": int(p.get("n_is") or 0),
                    "source": "wave25_bar_wf",
                    "family": p.get("family") or "atr-band-meanrev",
                    "measured": True,
                    "evidence_sha256": p.get("evidence_sha256"),
                }
            )
    # Fallback from W25 summary
    if not meanrev_passers:
        for p in (
            ((w25_s.get("headline") or {}).get("next_lever_proven") or {}).get(
                "new_family_passers"
            )
            or []
        ):
            meanrev_passers.append(
                {
                    "id": f"MEANREV_{p['cell_id']}",
                    "cell_id": p["cell_id"],
                    "e_r_oos": float(p["e_r_oos"]),
                    "source": "wave25_summary",
                    "family": p.get("family") or "atr-band-meanrev",
                    "measured": True,
                }
            )

    best_meanrev = (
        max(meanrev_passers, key=lambda x: float(x["e_r_oos"])) if meanrev_passers else None
    )

    return {
        "usoil_failfade": usoil_failfade,
        "usoil_ts96": usoil_ts96,
        "meanrev_passers": meanrev_passers,
        "best_meanrev": best_meanrev,
    }


def build_edge_schemes(e5: float, edges: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Equal-weight accounting schemes using measured OOS edges only."""
    ff = float(edges["usoil_failfade"]["e_r_oos"])
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mr = edges.get("best_meanrev")
    mr_oos = float(mr["e_r_oos"]) if mr else None

    schemes: List[Dict[str, Any]] = [
        {
            "id": "EQ6_W23_FAILFADE",
            "combo_e_r_oos": (5.0 * e5 + ff) / 6.0,
            "sixth_edge": edges["usoil_failfade"],
            "label": "W23_PIN_EDGE",
            "kind": "measured_equal_6",
        },
        {
            "id": "EQ6_W24_TS96",
            "combo_e_r_oos": (5.0 * e5 + ts) / 6.0,
            "sixth_edge": edges["usoil_ts96"],
            "label": "W24_TS96_EDGE",
            "kind": "measured_equal_6",
            "note": "Higher line E_R; W24 pack failed at degrade=0.75",
        },
    ]
    if mr_oos is not None and mr is not None:
        schemes.append(
            {
                "id": "EQ6_W25_MEANREV",
                "combo_e_r_oos": (5.0 * e5 + mr_oos) / 6.0,
                "sixth_edge": mr,
                "label": "W25_MEANREV_EDGE",
                "kind": "measured_equal_6",
                "note": "Replace USOIL FAILFADE slot with best MEANREV passer",
            }
        )
        schemes.append(
            {
                "id": "EQ7_FAILFADE_PLUS_MEANREV",
                "combo_e_r_oos": (5.0 * e5 + ff + mr_oos) / 7.0,
                "parts": [edges["usoil_failfade"], mr],
                "label": "SEVENTH_LINE_STACK",
                "kind": "measured_equal_7",
                "note": "Locked 5 + FAILFADE + MEANREV",
            }
        )
        schemes.append(
            {
                "id": "EQ7_TS96_PLUS_MEANREV",
                "combo_e_r_oos": (5.0 * e5 + ts + mr_oos) / 7.0,
                "parts": [edges["usoil_ts96"], mr],
                "label": "TS96_PLUS_MEANREV_STACK",
                "kind": "measured_equal_7",
                "note": "Locked 5 + TS96 + MEANREV — dual measured edges",
            }
        )
    return schemes


def degrade_grid_specs(mdd_hard: float) -> List[Dict[str, Any]]:
    """Build frac grid + absolute-trigger grid (vol=1; optional taper stacks)."""
    specs: List[Dict[str, Any]] = []
    seen_frac: set[float] = set()

    for frac in DEGRADE_FRACS:
        key = round(frac, 4)
        seen_frac.add(key)
        specs.append(
            {
                "id": f"DEGRADE_FRAC_{frac:.2f}".replace(".", "p"),
                "mdd_degrade_frac": float(frac),
                "trigger_mdd_abs": float(frac) * mdd_hard,
                "vol_shrink": 1.0,
                "risk_taper_start_frac": 1.0,
                "risk_taper_floor": 0.35,
                "grid": "frac",
                "note": f"Scale degrade starts at {frac:.0%} of MDD hard ({frac * mdd_hard:.0%} abs)",
            }
        )

    for abs_t in ABS_TRIGGER_MDD:
        frac = abs_t / mdd_hard
        if frac <= 0.05 or frac >= 0.95:
            continue
        key = round(frac, 4)
        # Still emit abs-labeled rows even if frac overlaps — for trigger-MDD readability
        specs.append(
            {
                "id": f"TRIGGER_ABS_{abs_t:.2f}".replace(".", "p"),
                "mdd_degrade_frac": float(frac),
                "trigger_mdd_abs": float(abs_t),
                "vol_shrink": 1.0,
                "risk_taper_start_frac": 1.0,
                "risk_taper_floor": 0.35,
                "grid": "abs_trigger",
                "note": f"Absolute degrade trigger MDD={abs_t:.0%} (frac={frac:.3f})",
            }
        )

    # Process stacks at promising fracs (vol=1 only): early degrade + pre-hard taper
    for frac, taper in ((0.35, 0.50), (0.40, 0.55), (0.45, 0.55), (0.45, 0.60), (0.50, 0.60)):
        specs.append(
            {
                "id": f"STACK_DEG{frac:.2f}_TAP{taper:.2f}".replace(".", "p"),
                "mdd_degrade_frac": float(frac),
                "trigger_mdd_abs": float(frac) * mdd_hard,
                "vol_shrink": 1.0,
                "risk_taper_start_frac": float(taper),
                "risk_taper_floor": 0.35,
                "grid": "degrade_plus_taper",
                "note": f"Compound process: degrade@{frac:.0%} + taper@{taper:.0%} (vol=1)",
            }
        )

    # Honesty: one hypothesized vol_shrink row for contrast — NEVER success-eligible
    specs.append(
        {
            "id": "HYPO_VOLSHRINK_0p70_AT_0p45",
            "mdd_degrade_frac": 0.45,
            "trigger_mdd_abs": 0.45 * mdd_hard,
            "vol_shrink": 0.70,
            "risk_taper_start_frac": 1.0,
            "risk_taper_floor": 0.35,
            "grid": "hypothesized_excluded",
            "note": "Hypothesized — excluded from success_claim",
        }
    )
    return specs


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    fp = scan.get("first_principles") or first_principles(proxy)
    e5_oos = float(proxy["e_r_combo_daily_oos"])

    w23 = load_json(W23_SUMMARY)
    w24 = load_json(W24_SUMMARY)
    w25 = load_json(W25_SUMMARY)

    edges = extract_measured_edges()
    schemes = build_edge_schemes(e5_oos, edges)

    w23_combo = next(s for s in schemes if s["id"] == "EQ6_W23_FAILFADE")["combo_e_r_oos"]
    w23_er_mult = w23_combo / max(1e-12, e5_oos)

    # Pin from W25 summary if present
    w25_pin_p = float(
        ((w25.get("headline") or {}).get("wave25_best_measured_40pct_risk5") or {}).get(
            "p_hit_100k", W25_PIN_P
        )
    )
    w25_pin_p50 = float(
        ((w25.get("headline") or {}).get("wave25_best_measured_40pct_risk5") or {}).get(
            "final_p50", W25_PIN_P50
        )
    )
    w23_pin_p = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("p_hit_100k", W23_PIN_P)
    )
    w23_pin_p50 = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("final_p50", W23_PIN_P50)
    )

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    base_risk = float(EXPLOSIVE["base_risk"])
    max_scale = float(EXPLOSIVE["max_scale"])

    # --- A) Process grid at W23 er_mult (fair vs W25 process pin) ---
    specs = degrade_grid_specs(mdd_hard)
    grid_rows: List[Dict[str, Any]] = []
    for i, spec in enumerate(specs):
        cell = run_mc_cell(
            daily_r,
            mdd_hard=mdd_hard,
            base_risk=base_risk,
            max_scale=max_scale,
            er_mult=w23_er_mult,
            seed=RNG_SEED + 1000 + i,
            mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
            vol_shrink=float(spec["vol_shrink"]),
            risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
            risk_taper_floor=float(spec["risk_taper_floor"]),
        )
        cell["layer_id"] = spec["id"]
        cell["grid"] = spec["grid"]
        cell["trigger_mdd_abs"] = spec["trigger_mdd_abs"]
        cell["layer_note"] = spec["note"]
        cell["implied_combo_e_r_oos"] = w23_combo
        cell["er_edge_id"] = "EQ6_W23_FAILFADE"
        cell["vol_shrink_hypothesized"] = float(spec["vol_shrink"]) < 1.0
        cell["success_eligible"] = float(spec["vol_shrink"]) >= 0.999
        grid_rows.append({"spec": spec, "mc": cell})

    # --- B) Compound: each measured edge × selected process layers ---
    # Focus layers: W25 pin frac, best-of-grid candidates later; pre-select key fracs + tapers
    compound_layer_ids = {
        "DEGRADE_FRAC_0p35",
        "DEGRADE_FRAC_0p40",
        "DEGRADE_FRAC_0p45",
        "DEGRADE_FRAC_0p50",
        "DEGRADE_FRAC_0p55",
        "STACK_DEG0p45_TAP0p55",
        "STACK_DEG0p45_TAP0p60",
        "STACK_DEG0p40_TAP0p55",
        "TRIGGER_ABS_0p16",
        "TRIGGER_ABS_0p18",
        "TRIGGER_ABS_0p20",
    }
    # Always include best vol=1 grid row after first pass
    measured_grid = [r for r in grid_rows if r["mc"]["success_eligible"]]

    def pack_key(mc: Dict[str, Any]) -> Tuple[float, float]:
        return (float(mc["p_hit_100k"]), float(mc["final_p50"]))

    best_process = max(measured_grid, key=lambda r: pack_key(r["mc"])) if measured_grid else None
    if best_process is not None:
        compound_layer_ids.add(str(best_process["mc"]["layer_id"]))

    layer_by_id = {r["mc"]["layer_id"]: r for r in grid_rows}
    compound_rows: List[Dict[str, Any]] = []
    ci = 0
    for scheme in schemes:
        er_m = float(scheme["combo_e_r_oos"]) / max(1e-12, e5_oos)
        for lid in sorted(compound_layer_ids):
            base = layer_by_id.get(lid)
            if base is None:
                continue
            spec = base["spec"]
            if float(spec["vol_shrink"]) < 0.999:
                continue  # never compound hypothesized vol into success path
            cell = run_mc_cell(
                daily_r,
                mdd_hard=mdd_hard,
                base_risk=base_risk,
                max_scale=max_scale,
                er_mult=er_m,
                seed=RNG_SEED + 2000 + ci,
                mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
                vol_shrink=1.0,
                risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
                risk_taper_floor=float(spec["risk_taper_floor"]),
            )
            ci += 1
            cell["layer_id"] = lid
            cell["scheme_id"] = scheme["id"]
            cell["compound_id"] = f"{scheme['id']}__{lid}"
            cell["grid"] = "edge_x_process"
            cell["trigger_mdd_abs"] = spec["trigger_mdd_abs"]
            cell["implied_combo_e_r_oos"] = float(scheme["combo_e_r_oos"])
            cell["er_mult"] = er_m
            cell["edge_label"] = scheme.get("label")
            cell["success_eligible"] = True
            cell["vol_shrink_hypothesized"] = False
            compound_rows.append({"scheme": scheme, "spec": spec, "mc": cell})

    # Also run all schemes at default degrade 0.75 (W23/W24 baseline process) for honesty
    for i, scheme in enumerate(schemes):
        er_m = float(scheme["combo_e_r_oos"]) / max(1e-12, e5_oos)
        cell = run_mc_cell(
            daily_r,
            mdd_hard=mdd_hard,
            base_risk=base_risk,
            max_scale=max_scale,
            er_mult=er_m,
            seed=RNG_SEED + 3000 + i,
            mdd_degrade_frac=0.75,
            vol_shrink=1.0,
        )
        cell["layer_id"] = "DEGRADE_FRAC_0p75"
        cell["scheme_id"] = scheme["id"]
        cell["compound_id"] = f"{scheme['id']}__DEGRADE_FRAC_0p75"
        cell["grid"] = "edge_at_default_layer"
        cell["trigger_mdd_abs"] = 0.75 * mdd_hard
        cell["implied_combo_e_r_oos"] = float(scheme["combo_e_r_oos"])
        cell["er_mult"] = er_m
        cell["success_eligible"] = True
        compound_rows.append(
            {
                "scheme": scheme,
                "spec": {
                    "id": "DEGRADE_FRAC_0p75",
                    "mdd_degrade_frac": 0.75,
                    "vol_shrink": 1.0,
                    "risk_taper_start_frac": 1.0,
                },
                "mc": cell,
            }
        )

    # --- Judge success vs W25 pin ---
    all_measured: List[Dict[str, Any]] = []
    for r in grid_rows:
        if r["mc"]["success_eligible"]:
            all_measured.append(
                {
                    "kind": "process_grid",
                    "id": r["mc"]["layer_id"],
                    "scheme_id": "EQ6_W23_FAILFADE",
                    "mc": r["mc"],
                    "spec": r["spec"],
                }
            )
    for r in compound_rows:
        if r["mc"].get("success_eligible", True):
            all_measured.append(
                {
                    "kind": "compound",
                    "id": r["mc"]["compound_id"],
                    "scheme_id": r["mc"]["scheme_id"],
                    "mc": r["mc"],
                    "spec": r["spec"],
                    "scheme": r["scheme"],
                }
            )

    # This-run W25 pin reconfirm (frac=0.45, W23 er, vol=1)
    w25_reconfirm = next(
        (
            r
            for r in grid_rows
            if r["mc"]["layer_id"] == "DEGRADE_FRAC_0p45" and r["mc"]["success_eligible"]
        ),
        None,
    )
    this_w25_p = (
        float(w25_reconfirm["mc"]["p_hit_100k"]) if w25_reconfirm else w25_pin_p
    )
    this_w25_p50 = (
        float(w25_reconfirm["mc"]["final_p50"]) if w25_reconfirm else w25_pin_p50
    )

    best = max(all_measured, key=lambda r: pack_key(r["mc"])) if all_measured else None
    best_mc = best["mc"] if best else {"p_hit_100k": 0.0, "final_p50": 0.0}
    best_id = best["id"] if best else None

    # Hypothesized contrast
    hyp_rows = [r for r in grid_rows if not r["mc"]["success_eligible"]]
    best_hyp = max(hyp_rows, key=lambda r: pack_key(r["mc"])) if hyp_rows else None

    def beats_w25(mc: Dict[str, Any]) -> bool:
        return pack_beats(
            float(mc["p_hit_100k"]),
            float(mc["final_p50"]),
            w25_pin_p,
            w25_pin_p50,
        ) and pack_beats(
            float(mc["p_hit_100k"]),
            float(mc["final_p50"]),
            this_w25_p,
            this_w25_p50,
        )

    winners = [r for r in all_measured if beats_w25(r["mc"])]
    success_claim = len(winners) > 0
    best_winner = max(winners, key=lambda r: pack_key(r["mc"])) if winners else None

    # Prefer compound (edge×process) over pure process when both win
    if winners:
        compound_winners = [r for r in winners if r["kind"] == "compound"]
        if compound_winners:
            best_winner = max(compound_winners, key=lambda r: pack_key(r["mc"]))

    report_mc = best_winner["mc"] if best_winner else best_mc
    report_id = best_winner["id"] if best_winner else best_id

    delta_p_vs_w25 = float(report_mc["p_hit_100k"]) - w25_pin_p
    delta_p50_vs_w25 = float(report_mc["final_p50"]) - w25_pin_p50
    delta_p_vs_w23 = float(report_mc["p_hit_100k"]) - w23_pin_p
    delta_p50_vs_w23 = float(report_mc["final_p50"]) - w23_pin_p50

    # Frac grid summary (dedupe by rounded frac, keep first frac-grid then abs)
    frac_curve = []
    for r in grid_rows:
        if r["spec"]["grid"] != "frac":
            continue
        mc = r["mc"]
        frac_curve.append(
            {
                "frac": r["spec"]["mdd_degrade_frac"],
                "trigger_mdd_abs": r["spec"]["trigger_mdd_abs"],
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "beats_w25": beats_w25(mc),
            }
        )

    abs_curve = []
    for r in grid_rows:
        if r["spec"]["grid"] != "abs_trigger":
            continue
        mc = r["mc"]
        abs_curve.append(
            {
                "trigger_mdd_abs": r["spec"]["trigger_mdd_abs"],
                "frac": r["spec"]["mdd_degrade_frac"],
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "beats_w25": beats_w25(mc),
            }
        )

    stack_curve = []
    for r in grid_rows:
        if r["spec"]["grid"] != "degrade_plus_taper":
            continue
        mc = r["mc"]
        stack_curve.append(
            {
                "id": r["mc"]["layer_id"],
                "frac": r["spec"]["mdd_degrade_frac"],
                "taper": r["spec"]["risk_taper_start_frac"],
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "beats_w25": beats_w25(mc),
            }
        )

    compound_table = []
    for r in compound_rows:
        mc = r["mc"]
        compound_table.append(
            {
                "compound_id": mc.get("compound_id"),
                "scheme_id": mc.get("scheme_id"),
                "layer_id": mc.get("layer_id"),
                "combo_e_r_oos": mc.get("implied_combo_e_r_oos"),
                "mdd_degrade_frac": mc.get("mdd_degrade_frac"),
                "p_hit_100k": mc["p_hit_100k"],
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc["p_hard_stop"],
                "delta_p_vs_w25": mc["p_hit_100k"] - w25_pin_p,
                "delta_p50_vs_w25": mc["final_p50"] - w25_pin_p50,
                "beats_w25": beats_w25(mc),
            }
        )
    compound_table.sort(key=lambda x: (x["p_hit_100k"], x["final_p50"]), reverse=True)

    # Multi-seed stability on reported best (vol=1 only)
    seed_stability: Optional[Dict[str, Any]] = None
    if best_winner is not None:
        bmc = best_winner["mc"]
        bspec = best_winner.get("spec") or {}
        ber = float(bmc.get("er_mult") or w23_er_mult)
        if bmc.get("implied_combo_e_r_oos") is not None:
            ber = float(bmc["implied_combo_e_r_oos"]) / max(1e-12, e5_oos)
        stab_seeds = [RNG_SEED + 91001 + 1000 * k for k in range(5)]
        stab_rows = []
        for sseed in stab_seeds:
            scell = run_mc_cell(
                daily_r,
                mdd_hard=mdd_hard,
                base_risk=base_risk,
                max_scale=max_scale,
                er_mult=ber,
                seed=int(sseed),
                mdd_degrade_frac=float(bmc.get("mdd_degrade_frac") or bspec.get("mdd_degrade_frac") or 0.45),
                vol_shrink=1.0,
                risk_taper_start_frac=float(
                    bmc.get("risk_taper_start_frac")
                    if bmc.get("risk_taper_start_frac") is not None
                    else bspec.get("risk_taper_start_frac", 1.0)
                ),
                risk_taper_floor=float(bspec.get("risk_taper_floor") or 0.35),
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
            "all_beat_w25_pin": bool(
                all(
                    pack_beats(r["p_hit_100k"], r["final_p50"], w25_pin_p, w25_pin_p50)
                    for r in stab_rows
                )
            ),
        }

    # Honesty: EQ7 (or best edge scheme) under default degrade 0.75 must still show hard-stop saturation
    eq7_default = next(
        (
            r
            for r in compound_table
            if r["scheme_id"] == "EQ7_FAILFADE_PLUS_MEANREV"
            and r["layer_id"] == "DEGRADE_FRAC_0p75"
        ),
        None,
    )

    next_lever = None
    if success_claim and best_winner is not None:
        mc = best_winner["mc"]
        next_lever = {
            "kind": (
                "compound_edge_x_early_degrade"
                if best_winner["kind"] == "compound"
                else "process_grid_beyond_w25"
            ),
            "id": best_winner["id"],
            "scheme_id": best_winner.get("scheme_id"),
            "under_40pct_risk5": {
                "p_hit_100k": mc["p_hit_100k"],
                "final_p10": mc.get("final_p10"),
                "final_p50": mc["final_p50"],
                "p_hard_stop": mc.get("p_hard_stop"),
                "mdd_degrade_frac": mc.get("mdd_degrade_frac"),
                "trigger_mdd_abs": mc.get("trigger_mdd_abs"),
                "risk_taper_start_frac": mc.get("risk_taper_start_frac"),
                "vol_shrink": mc.get("vol_shrink"),
                "combo_e_r_oos": mc.get("implied_combo_e_r_oos"),
            },
            "vs_w25_pin": {
                "pin_p": w25_pin_p,
                "pin_p50": w25_pin_p50,
                "delta_p": mc["p_hit_100k"] - w25_pin_p,
                "delta_p50": mc["final_p50"] - w25_pin_p50,
            },
            "vs_this_run_w25_reconfirm": {
                "p": this_w25_p,
                "p50": this_w25_p50,
                "delta_p": mc["p_hit_100k"] - this_w25_p,
                "delta_p50": mc["final_p50"] - this_w25_p50,
            },
            "seed_stability": seed_stability,
            "honesty_eq7_at_default_degrade_0p75": eq7_default,
        }

    status = "SUCCESS_LEVER_PROVEN" if success_claim else "NO_LARGER_LEVER_VS_WAVE25"

    one_liner = (
        f"Wave26：對照 W25 針 P≈{w25_pin_p:.1%}/p50≈{w25_pin_p50:.0f}"
        f"（early_degrade frac={W25_PIN_FRAC}）。"
    )
    if success_claim and next_lever:
        u = next_lever["under_40pct_risk5"]
        one_liner += (
            f" 更大槓桿：{next_lever['kind']} `{next_lever['id']}` → "
            f"P≈{u['p_hit_100k']:.1%}、p50≈{u['final_p50']:.0f}"
            f"（ΔP {delta_p_vs_w25:+.1%}／Δp50 {delta_p50_vs_w25:+.0f}）。"
        )
    else:
        one_liner += (
            f" 計量最佳 `{report_id}` → P≈{report_mc['p_hit_100k']:.1%}/"
            f"p50≈{report_mc['final_p50']:.0f}"
            f"（ΔP vs W25 {delta_p_vs_w25:+.1%}／Δp50 {delta_p50_vs_w25:+.0f}）；"
            " 未超 W25 針 → 唔報成功。"
        )
    one_liner += " 中位仍遠未 100k。唔改生產 8%。ENABLE=false。期望≠保證。"

    # Failures to disclose
    fail_notes = []
    # Edges that never beat W25 under any compound layer
    for scheme in schemes:
        sid = scheme["id"]
        rows = [r for r in compound_table if r["scheme_id"] == sid]
        if rows and not any(r["beats_w25"] for r in rows):
            best_s = rows[0]
            fail_notes.append(
                {
                    "scheme_id": sid,
                    "best_compound": best_s["compound_id"],
                    "best_p": best_s["p_hit_100k"],
                    "best_p50": best_s["final_p50"],
                    "delta_p_vs_w25": best_s["delta_p_vs_w25"],
                    "delta_p50_vs_w25": best_s["delta_p50_vs_w25"],
                    "reason": "measured edge × process stack did not materially beat W25 pin",
                }
            )

    calibration = {
        "tag": "WAVE26_COMPOUND_CALIBRATION",
        "claim_id": "AC119-WAVE26-COMPOUND-V1",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "ENABLE": False,
        "AllowSend": False,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "angle": {
            "dense_early_degrade_grid": True,
            "abs_trigger_mdd_grid": True,
            "stack_measured_edges": True,
            "edges_sources": ["wave23_failfade", "wave24_ts96", "wave25_meanrev"],
            "excluded": ["vol_shrink<1", "corr_reweight_toys", "risk_only_scale_up"],
        },
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave23_summary_sha256": sha256_file(W23_SUMMARY) if W23_SUMMARY.is_file() else None,
            "wave24_summary_sha256": sha256_file(W24_SUMMARY) if W24_SUMMARY.is_file() else None,
            "wave25_summary_sha256": sha256_file(W25_SUMMARY) if W25_SUMMARY.is_file() else None,
            "wave25_handoff_sha256": sha256_file(W25_HANDOFF) if W25_HANDOFF.is_file() else None,
        },
        "proxy": {
            "e_r_combo_daily_oos": e5_oos,
            "lines": proxy.get("lines"),
        },
        "first_principles": fp,
        "pins": {
            "wave23": {"p": w23_pin_p, "p50": w23_pin_p50},
            "wave25": {
                "p": w25_pin_p,
                "p50": w25_pin_p50,
                "layer": W25_PIN_LAYER,
                "frac": W25_PIN_FRAC,
            },
            "this_run_w25_reconfirm": {
                "p": this_w25_p,
                "p50": this_w25_p50,
                "layer": "DEGRADE_FRAC_0p45",
            },
        },
        "measured_edges": edges,
        "schemes": schemes,
        "mc": {
            "n_paths": N_PATHS,
            "rng_seed": RNG_SEED,
            "pack": EXPLOSIVE,
            "frac_curve": frac_curve,
            "abs_trigger_curve": abs_curve,
            "degrade_taper_stacks": stack_curve,
            "compound_table_top": compound_table[:40],
            "best_measured": {
                "id": report_id,
                "p_hit_100k": report_mc.get("p_hit_100k"),
                "final_p50": report_mc.get("final_p50"),
                "p_hard_stop": report_mc.get("p_hard_stop"),
                "mdd_degrade_frac": report_mc.get("mdd_degrade_frac"),
                "scheme_id": report_mc.get("scheme_id") or (best or {}).get("scheme_id"),
            },
            "best_hypothesized": (
                {
                    "id": best_hyp["mc"]["layer_id"],
                    "p_hit_100k": best_hyp["mc"]["p_hit_100k"],
                    "final_p50": best_hyp["mc"]["final_p50"],
                    "vol_shrink": best_hyp["mc"].get("vol_shrink"),
                    "note": "Excluded from success_claim",
                }
                if best_hyp
                else None
            ),
            "n_grid_specs": len(specs),
            "n_compound_rows": len(compound_rows),
            "n_winners_vs_w25": len(winners),
            "seed_stability_best": seed_stability,
            "eq7_at_default_degrade_0p75": eq7_default,
            "process_only_best_stack": (
                max(
                    (
                        {
                            "id": r["id"],
                            "p_hit_100k": r["p_hit_100k"],
                            "final_p50": r["final_p50"],
                            "p_hard_stop": r["p_hard_stop"],
                        }
                        for r in stack_curve
                    ),
                    key=lambda x: (x["p_hit_100k"], x["final_p50"]),
                    default=None,
                )
                if stack_curve
                else None
            ),
        },
        "deltas": {
            "vs_w25_pin_p": delta_p_vs_w25,
            "vs_w25_pin_p50": delta_p50_vs_w25,
            "vs_w23_pin_p": delta_p_vs_w23,
            "vs_w23_pin_p50": delta_p50_vs_w23,
        },
        "fail_notes": fail_notes,
        "next_lever_proven": next_lever,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "success_claim 只對 W25 針；要 ΔP/Δp50 過 pack_beats 先報成功",
            "vol_shrink<1 假想分散化 — 唔當成功",
            "edge 全部來自既有真 bar WF（W23/W24/W25 evidence）— 唔假造",
            "MC moment-matched ≠ 密封 OOS／G-PORT",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "中位未到 100k 唔報中位達標",
        ],
        "gaps_remaining": [
            "p50≥100k 未達",
            "密封 E_R／G-11-14／G-PORT 未因本波重裁",
            "未引入未經 bar WF 嘅新市場",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave26_compound_calibration.json", calibration)

    summary = {
        "tag": "WAVE26_COMPOUND_SUMMARY",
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
            "wave25_pin": {"p_hit_100k": w25_pin_p, "final_p50": w25_pin_p50, "frac": W25_PIN_FRAC},
            "wave23_pin": {"p_hit_100k": w23_pin_p, "final_p50": w23_pin_p50},
            "wave26_best_measured": calibration["mc"]["best_measured"],
            "deltas_vs_w25": {
                "delta_p": delta_p_vs_w25,
                "delta_p50": delta_p50_vs_w25,
            },
            "frac_curve": frac_curve,
            "top_compounds": compound_table[:12],
            "next_lever_proven": next_lever,
            "fail_notes": fail_notes,
            "seed_stability": seed_stability,
            "eq7_at_default_degrade_0p75": eq7_default,
            "process_only_best_stack": calibration["mc"].get("process_only_best_stack"),
            "one_liner_zh": one_liner,
            "n_winners_vs_w25": len(winners),
        },
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave26_compound_summary.json", summary)

    index = {
        "tag": "WAVE26_COMPOUND_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave26_compound_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave26_compound_summary.json"),
            "summary_sha256": sum_sha,
        },
        "contrast": {
            "wave23_p": w23_pin_p,
            "wave23_p50": w23_pin_p50,
            "wave25_p": w25_pin_p,
            "wave25_p50": w25_pin_p50,
            "wave26_p": report_mc.get("p_hit_100k"),
            "wave26_p50": report_mc.get("final_p50"),
            "wave26_success": success_claim,
        },
    }
    write_json(OUT_DIR / "wave26_compound_index.json", index)

    # Compact handoff for downstream
    handoff = {
        "handoff_id": "WAVE26-COMPOUND-DESKTOP",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "wave25_pin": {"p": w25_pin_p, "p50": w25_pin_p50},
        "best": calibration["mc"]["best_measured"],
        "next_lever_proven": next_lever,
        "measured_edges": {
            "failfade": edges["usoil_failfade"],
            "ts96": edges["usoil_ts96"],
            "best_meanrev": edges["best_meanrev"],
        },
        "one_liner_zh": one_liner,
    }
    write_json(OUT_DIR / "wave26_compound_handoff.json", handoff)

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
                "delta_p_vs_w25": delta_p_vs_w25,
                "delta_p50_vs_w25": delta_p50_vs_w25,
                "n_winners": len(winners),
                "one_liner_zh": one_liner,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

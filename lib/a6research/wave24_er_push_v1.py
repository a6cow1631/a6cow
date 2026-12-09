"""
RESEARCH_ONLY — Wave24 durable daily E_R push (AC-117).

Builds on Wave23 USOIL sixth-line:
  1) Pin AC-115 + Wave23 fold-in baselines.
  2) Load wave24_edge_handoff.json (real local WF).
  3) Evaluate combo schemes: equal 1/N, edge-reweight, multi-passer blend.
  4) MC recalibrate 40% pack P/p50 under durable er_mult.
  5) Success claim only if lever > Wave23 (higher combo E_R / P / p50).

ENABLE=false. Production 8% unchanged. Expectation ≠ guarantee.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import numpy as np

from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore
    moment_matched_daily_r,
    pick_cell,
    slim_summary,
)
from a6research.relaxed_mdd_100k_theory_v1 import (  # type: ignore
    SCENARIOS,
    SEED_EQ,
    TARGET,
    TRADING_DAYS,
    first_principles,
    simulate_batch,
)
from a6research.wave23_er_push_v1 import (  # type: ignore
    ER_MULT_SWEEP,
    EXPLOSIVE,
    EXPLOSIVE_RISK1,
    CONTROL_8,
    lever_map_from_mc,
    run_mc_cell,
    write_json,
    sha256_file,
    now_hk,
)

HK = ZoneInfo("Asia/Hong_Kong")
N_PATHS = 6000
RNG_SEED = 20261209_24

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave24_er_push_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave24_edge_handoff.json"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
AC115_SUMMARY = (
    EVIDENCE_ROOT
    / "explosive_40pct_maintrack_2026_12_09"
    / "explosive_40pct_maintrack_summary.json"
)
W23_SUMMARY = (
    EVIDENCE_ROOT
    / "wave23_er_push_2026_12_09"
    / "wave23_er_push_summary.json"
)
W23_HANDOFF = (
    EVIDENCE_ROOT
    / "wave23_er_push_2026_12_09"
    / "wave23_sixth_line_handoff.json"
)

# Wave23 pin (from prior handoff)
W23_USOIL_OOS = 0.10499992169754892
W23_USOIL_IS = 0.029509659546519268
W23_USOIL_CELL = "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5"


def load_handoff() -> Tuple[Optional[Dict[str, Any]], str]:
    if not HANDOFF_PATH.is_file():
        return None, "ABSENT"
    raw = json.loads(HANDOFF_PATH.read_text(encoding="utf-8"))
    if not raw.get("RESEARCH_ONLY", False):
        raise SystemExit("handoff must set RESEARCH_ONLY=true")
    if raw.get("ENABLE", False):
        raise SystemExit("handoff ENABLE must be false")
    passers = raw.get("passers") or []
    if not passers:
        return raw, "PRESENT_NO_PASSERS"
    for p in passers:
        for k in ("symbol", "cell_id", "n_is", "n_oos", "e_r_is", "e_r_oos"):
            if k not in p:
                raise SystemExit(f"passer missing {k}")
        if int(p["n_is"]) < 100:
            raise SystemExit(f"passer {p['symbol']} n_is<100")
        if not (float(p["e_r_is"]) > 0 and float(p["e_r_oos"]) > 0):
            raise SystemExit(f"passer {p['symbol']} E_R not both >0")
    return raw, "PRESENT_WITH_PASSERS"


def locked_line_oos(proxy: Dict[str, Any]) -> Dict[str, float]:
    return {r["symbol"]: float(r["e_r_oos"]) for r in (proxy.get("lines") or [])}


def scheme_equal_n(e_lines: List[float]) -> Dict[str, Any]:
    n = len(e_lines)
    combo = float(np.mean(e_lines)) if n else 0.0
    return {
        "id": f"EQUAL_1_OVER_{n}",
        "n_lines": n,
        "weights": [1.0 / n] * n if n else [],
        "combo_e_r_oos": combo,
    }


def scheme_edge_reweight_5(by_sym: Dict[str, float]) -> Dict[str, Any]:
    """Discrete edge reweight of locked five (not optimized grid)."""
    w = {
        "EURUSD": 0.30,
        "XAUUSD": 0.25,
        "US30": 0.18,
        "XAGUSD": 0.17,
        "USTEC": 0.10,
    }
    missing = [s for s in w if s not in by_sym]
    if missing:
        return {"id": "EDGE_REWEIGHT_5", "ok": False, "missing": missing}
    combo = sum(w[s] * by_sym[s] for s in w)
    return {
        "id": "EDGE_REWEIGHT_5",
        "ok": True,
        "weights": w,
        "combo_e_r_oos": combo,
        "label": "DISCRETE_BOOK_NOT_OPTIMIZED",
    }


def scheme_edge_reweight_5_plus_usoil(
    by_sym: Dict[str, float], usoil_oos: float
) -> Dict[str, Any]:
    """Shrink USTEC further; add USOIL sixth with material weight."""
    w = {
        "EURUSD": 0.26,
        "XAUUSD": 0.22,
        "US30": 0.14,
        "XAGUSD": 0.14,
        "USTEC": 0.08,
        "USOIL": 0.16,
    }
    missing = [s for s in w if s != "USOIL" and s not in by_sym]
    if missing:
        return {"id": "EDGE_REWEIGHT_5_PLUS_USOIL", "ok": False, "missing": missing}
    vals = {**by_sym, "USOIL": usoil_oos}
    combo = sum(w[s] * vals[s] for s in w)
    return {
        "id": "EDGE_REWEIGHT_5_PLUS_USOIL",
        "ok": True,
        "weights": w,
        "combo_e_r_oos": combo,
        "usoil_e_r_oos": usoil_oos,
        "label": "DISCRETE_BOOK_NOT_OPTIMIZED",
    }


def scheme_equal_5_plus_passers(
    e5: float, passer_oos: List[float]
) -> Dict[str, Any]:
    """Equal-weight blend: locked-five average counts as 5 slots + each passer 1 slot.

    Same accounting as Wave23: combo = (5*e5 + sum(passers)) / (5+n_passers).
    One passer → (5/6)*e5 + (1/6)*e6. Do NOT mean([e5, e6]) (that is 50/50).
    """
    n_p = len(passer_oos)
    n = 5 + n_p
    combo = (5.0 * e5 + float(sum(passer_oos))) / float(n) if n else 0.0
    return {
        "id": f"EQUAL_LOCKED_PLUS_{n_p}_PASSERS",
        "n_parts": n,
        "locked_slots": 5,
        "passer_slots": n_p,
        "parts_e_r_oos": [e5] * 5 + list(passer_oos),
        "combo_e_r_oos": combo,
        "accounting": f"(5*e5 + sum(passers))/{n}",
    }


def pick_best_usoil_variant(
    candidates: List[Dict[str, Any]], control_oos: float
) -> Optional[Dict[str, Any]]:
    """Best USOIL passer/variant with OOS > Wave23 control (material lift)."""
    usoil = [
        c
        for c in candidates
        if c.get("pass")
        and c.get("symbol") == "USOIL"
        and not str(c.get("cell_id", "")).startswith("USOIL-CONTROL-")
    ]
    if not usoil:
        return None
    best = max(usoil, key=lambda c: float(c["e_r_oos"]))
    if float(best["e_r_oos"]) <= control_oos * 1.05:
        # require ≥5% relative OOS lift vs Wave23 to call a rule lever
        best = dict(best)
        best["material_lift_vs_w23"] = False
        best["lift_note"] = (
            f"best USOIL OOS={best['e_r_oos']:.4f} ≤ 1.05×W23({control_oos:.4f}); "
            "not a material rule lever"
        )
        return best
    best = dict(best)
    best["material_lift_vs_w23"] = True
    best["lift_note"] = (
        f"OOS {best['e_r_oos']:.4f} vs W23 {control_oos:.4f} "
        f"(×{float(best['e_r_oos'])/control_oos:.3f})"
    )
    return best


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    fp = scan.get("first_principles") or first_principles(proxy)
    ac115 = (
        json.loads(AC115_SUMMARY.read_text(encoding="utf-8"))
        if AC115_SUMMARY.is_file()
        else {}
    )
    w23 = (
        json.loads(W23_SUMMARY.read_text(encoding="utf-8"))
        if W23_SUMMARY.is_file()
        else {}
    )

    e5_oos = float(proxy["e_r_combo_daily_oos"])
    by_sym = locked_line_oos(proxy)

    # Resolve USOIL OOS: prefer control reconfirm from handoff, else W23 pin
    handoff, handoff_status = load_handoff()
    usoil_oos = W23_USOIL_OOS
    usoil_is = W23_USOIL_IS
    usoil_cell = W23_USOIL_CELL
    if handoff:
        for c in (handoff.get("control_passers") or []) + (handoff.get("candidates") or []):
            if str(c.get("cell_id", "")).startswith("USOIL-CONTROL-") and c.get("pass"):
                usoil_oos = float(c["e_r_oos"])
                usoil_is = float(c["e_r_is"])
                usoil_cell = str(c["cell_id"])
                break

    passers = list((handoff or {}).get("passers") or [])
    new_market_passers = [p for p in passers if p.get("symbol") != "USOIL"]
    usoil_variant = pick_best_usoil_variant(
        list((handoff or {}).get("candidates") or []), W23_USOIL_OOS
    )

    # --- Combo schemes (accounting; not sealed) ---
    schemes: List[Dict[str, Any]] = []
    schemes.append(
        {
            **scheme_equal_n([e5_oos]),
            "id": "EQUAL_LOCKED_5",
            "combo_e_r_oos": e5_oos,
            "label": "AC115_BASE",
        }
    )
    schemes.append(
        {
            **scheme_equal_5_plus_passers(e5_oos, [usoil_oos]),
            "id": "EQUAL_1_OVER_6_W23_USOIL",
            "label": "WAVE23_PIN",
            "usoil_cell": usoil_cell,
        }
    )
    rw5 = scheme_edge_reweight_5(by_sym)
    schemes.append(rw5)
    rw6 = scheme_edge_reweight_5_plus_usoil(by_sym, usoil_oos)
    schemes.append(rw6)

    if new_market_passers:
        oos_list = [usoil_oos] + [float(p["e_r_oos"]) for p in new_market_passers]
        schemes.append(
            {
                **scheme_equal_5_plus_passers(e5_oos, oos_list),
                "label": "WAVE24_MULTI_PASSER",
                "passer_cells": [usoil_cell] + [p["cell_id"] for p in new_market_passers],
            }
        )
        # also equal across locked lines individually + all passers
        locked_vals = [by_sym[s] for s in ("EURUSD", "XAUUSD", "US30", "XAGUSD", "USTEC") if s in by_sym]
        all_vals = locked_vals + oos_list
        schemes.append(
            {
                **scheme_equal_n(all_vals),
                "label": "EQUAL_ALL_LINES_PLUS_PASSERS",
                "symbols": [s for s in ("EURUSD", "XAUUSD", "US30", "XAGUSD", "USTEC") if s in by_sym]
                + ["USOIL"]
                + [p["symbol"] for p in new_market_passers],
            }
        )

    if usoil_variant and usoil_variant.get("material_lift_vs_w23"):
        v_oos = float(usoil_variant["e_r_oos"])
        schemes.append(
            {
                **scheme_equal_5_plus_passers(e5_oos, [v_oos]),
                "id": "EQUAL_1_OVER_6_USOIL_VARIANT",
                "label": "USOIL_RULE_VARIANT",
                "cell_id": usoil_variant["cell_id"],
                "variant": usoil_variant,
            }
        )
        schemes.append(
            {
                **scheme_edge_reweight_5_plus_usoil(by_sym, v_oos),
                "id": "EDGE_REWEIGHT_5_PLUS_USOIL_VARIANT",
                "cell_id": usoil_variant["cell_id"],
            }
        )

    ok_schemes = [s for s in schemes if s.get("combo_e_r_oos") is not None and s.get("ok", True)]
    w23_combo = (5.0 / 6.0) * e5_oos + (1.0 / 6.0) * usoil_oos
    w23_er_mult = w23_combo / max(1e-12, e5_oos)

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)

    base_expl = run_mc_cell(
        daily_r,
        mdd_hard=EXPLOSIVE["mdd_hard"],
        base_risk=EXPLOSIVE["base_risk"],
        max_scale=EXPLOSIVE["max_scale"],
        er_mult=1.0,
        seed=RNG_SEED + 1,
    )
    w23_mc = run_mc_cell(
        daily_r,
        mdd_hard=EXPLOSIVE["mdd_hard"],
        base_risk=EXPLOSIVE["base_risk"],
        max_scale=EXPLOSIVE["max_scale"],
        er_mult=w23_er_mult,
        seed=RNG_SEED + 23,
    )
    w23_mc["implied_combo_e_r_oos"] = w23_combo
    w23_mc["label"] = "WAVE23_USOIL_EQUAL_1_6"

    explosive_rows: List[Dict[str, Any]] = []
    for i, er in enumerate(ER_MULT_SWEEP):
        row = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE["mdd_hard"],
            base_risk=EXPLOSIVE["base_risk"],
            max_scale=EXPLOSIVE["max_scale"],
            er_mult=er,
            seed=RNG_SEED + 100 + i,
        )
        row["implied_combo_e_r_oos"] = e5_oos * er
        row["label"] = "HYPOTHETICAL_ER_MULT" if er != 1.0 else "BASELINE_ER_X1"
        explosive_rows.append(row)
    levers_expl = lever_map_from_mc(explosive_rows, base_expl)

    # Evaluate each scheme's risk5 MC; pick max by (p_hit, p50).
    # High er_mult at risk5% hard-stop saturates (Wave23 diagnosis).
    scheme_mcs: List[Dict[str, Any]] = []
    for i, s in enumerate(ok_schemes):
        er_m = float(s["combo_e_r_oos"]) / max(1e-12, e5_oos)
        cell = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE["mdd_hard"],
            base_risk=EXPLOSIVE["base_risk"],
            max_scale=EXPLOSIVE["max_scale"],
            er_mult=er_m,
            seed=RNG_SEED + 300 + i,
        )
        cell["implied_combo_e_r_oos"] = float(s["combo_e_r_oos"])
        cell["scheme_id"] = s.get("id") or s.get("label")
        cell["er_mult"] = er_m
        cell["label"] = f"WAVE24_{cell['scheme_id']}"
        scheme_mcs.append({"scheme": s, "mc": cell})

    top_combo_scheme = max(ok_schemes, key=lambda s: float(s["combo_e_r_oos"]))
    top_er = float(top_combo_scheme["combo_e_r_oos"]) / max(1e-12, e5_oos)
    top_risk1 = run_mc_cell(
        daily_r,
        mdd_hard=EXPLOSIVE_RISK1["mdd_hard"],
        base_risk=EXPLOSIVE_RISK1["base_risk"],
        max_scale=EXPLOSIVE_RISK1["max_scale"],
        er_mult=top_er,
        seed=RNG_SEED + 400,
    )
    top_risk1["implied_combo_e_r_oos"] = float(top_combo_scheme["combo_e_r_oos"])
    top_risk1["scheme_id"] = top_combo_scheme.get("id") or top_combo_scheme.get("label")
    w23_risk1 = run_mc_cell(
        daily_r,
        mdd_hard=EXPLOSIVE_RISK1["mdd_hard"],
        base_risk=EXPLOSIVE_RISK1["base_risk"],
        max_scale=EXPLOSIVE_RISK1["max_scale"],
        er_mult=w23_er_mult,
        seed=RNG_SEED + 401,
    )
    w23_risk1["implied_combo_e_r_oos"] = w23_combo

    best_pack = max(
        scheme_mcs, key=lambda r: (r["mc"]["p_hit_100k"], r["mc"]["final_p50"])
    )
    best_scheme = best_pack["scheme"]
    best_mc = best_pack["mc"]
    best_er_mult = float(best_mc["er_mult"])

    delta_combo = float(best_scheme["combo_e_r_oos"]) - w23_combo
    delta_p = best_mc["p_hit_100k"] - w23_mc["p_hit_100k"]
    delta_p50 = best_mc["final_p50"] - w23_mc["final_p50"]
    # Compare vs Wave23 *headline* pack numbers (AC-116 pin), not only this-run MC seed.
    w23_p_pin = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("p_hit_100k", w23_mc["p_hit_100k"])
    )
    w23_p50_pin = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("final_p50", w23_mc["final_p50"])
    )
    delta_p_vs_pin = best_mc["p_hit_100k"] - w23_p_pin
    delta_p50_vs_pin = best_mc["final_p50"] - w23_p50_pin

    # User bar: 明顯拉高 P 同 p50 vs Wave23 under same 40% *risk5* main pack.
    pack_lift = (delta_p_vs_pin >= 0.015 and delta_p50_vs_pin >= 0) or (
        delta_p50_vs_pin >= 2000 and delta_p_vs_pin >= 0.005
    )
    has_new_edge = bool(new_market_passers) or bool(
        usoil_variant and usoil_variant.get("material_lift_vs_w23")
    )
    line_er_proof = bool(
        usoil_variant
        and usoil_variant.get("material_lift_vs_w23")
        and float(usoil_variant["e_r_oos"]) >= W23_USOIL_OOS * 1.25
    )
    # Equal-weight variant risk1 vs equal-weight W23 risk1 (exclude EDGE_REWEIGHT toys)
    eq_var = next(
        (
            r
            for r in scheme_mcs
            if (r["scheme"].get("id") == "EQUAL_1_OVER_6_USOIL_VARIANT")
        ),
        None,
    )
    if eq_var is not None:
        eq_var_risk1 = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE_RISK1["mdd_hard"],
            base_risk=EXPLOSIVE_RISK1["base_risk"],
            max_scale=EXPLOSIVE_RISK1["max_scale"],
            er_mult=float(eq_var["mc"]["er_mult"]),
            seed=RNG_SEED + 402,
        )
    else:
        eq_var_risk1 = None
    delta_p_r1 = (
        (eq_var_risk1["p_hit_100k"] - w23_risk1["p_hit_100k"]) if eq_var_risk1 else 0.0
    )
    delta_p50_r1 = (
        (eq_var_risk1["final_p50"] - w23_risk1["final_p50"]) if eq_var_risk1 else 0.0
    )
    # risk1 equal-weight lift only counts if P moves materially (not just p50 scrape)
    risk1_lift = bool(
        eq_var_risk1
        and has_new_edge
        and delta_p_r1 >= 0.02
        and delta_p50_r1 >= 0
    )
    # SUCCESS only when the 40% main pack (risk5) clearly beats Wave23, or
    # equal-weight durable-E_R lift clearly moves risk1 P. Reweight toys ≠ success.
    success_claim = bool(pack_lift or risk1_lift)

    ac115_expl = ((ac115.get("headline") or {}).get("explosive_40pct") or {})
    primary_baseline = {
        "pack": "MDD40% / risk5% / scale≤3 / er×1",
        "p_hit_100k": ac115_expl.get("p_hit_100k", 0.139),
        "final_p10": ac115_expl.get("final_p10", 9161.5),
        "final_p50": ac115_expl.get("final_p50", 20575.7),
        "source": "AC-115 primary",
    }
    w23_headline = (w23.get("headline") or {}).get("next_lever_proven") or {}
    w23_under = w23_headline.get("under_40pct_risk5") or {
        "p_hit_100k": w23_mc["p_hit_100k"],
        "final_p10": w23_mc["final_p10"],
        "final_p50": w23_mc["final_p50"],
    }

    next_lever = None
    if success_claim:
        kind = "reweight"
        if pack_lift:
            kind = "pack_risk5_lift"
        if risk1_lift and not pack_lift:
            kind = "pack_risk1_durable_er"
        if new_market_passers:
            kind = "seventh_line_or_multi"
        elif usoil_variant and usoil_variant.get("material_lift_vs_w23"):
            kind = "usoil_rule_variant"
        next_lever = {
            "kind": kind,
            "best_scheme": {
                "id": best_scheme.get("id"),
                "label": best_scheme.get("label"),
                "combo_e_r_oos": float(best_scheme["combo_e_r_oos"]),
            },
            "combo_e_r_oos": float(best_scheme["combo_e_r_oos"]),
            "er_mult_vs_locked_oos": best_er_mult,
            "vs_wave23_combo": {
                "wave23_combo_e_r_oos": w23_combo,
                "delta_combo_e_r": delta_combo,
                "delta_p_hit_100k": delta_p,
                "delta_p50": delta_p50,
            },
            "under_40pct_risk5": {
                "p_hit_100k": best_mc["p_hit_100k"],
                "final_p10": best_mc["final_p10"],
                "final_p50": best_mc["final_p50"],
            },
            "under_40pct_risk1_top_combo": {
                "scheme_id": top_risk1.get("scheme_id"),
                "p_hit_100k": top_risk1["p_hit_100k"],
                "final_p10": top_risk1["final_p10"],
                "final_p50": top_risk1["final_p50"],
                "vs_w23_risk1": {
                    "delta_p": delta_p_r1,
                    "delta_p50": delta_p50_r1,
                },
            },
            "new_market_passers": [
                {"symbol": p["symbol"], "cell_id": p["cell_id"], "e_r_oos": p["e_r_oos"]}
                for p in new_market_passers
            ],
            "usoil_variant": usoil_variant,
        }

    status = (
        "SUCCESS_LEVER_PROVEN"
        if success_claim
        else (
            "NO_LARGER_LEVER_VS_WAVE23"
            if handoff_status in ("PRESENT_WITH_PASSERS", "PRESENT_NO_PASSERS")
            else "SCAFFOLD_PENDING_LOCAL_BACKTEST"
        )
    )

    fail_table = []
    if handoff:
        for c in handoff.get("candidates") or []:
            if c.get("pass"):
                continue
            fail_table.append(
                {
                    "cell_id": c.get("cell_id"),
                    "symbol": c.get("symbol"),
                    "n_is": c.get("n_is"),
                    "e_r_is": c.get("e_r_is"),
                    "e_r_oos": c.get("e_r_oos"),
                    "fail_reason": c.get("fail_reason"),
                }
            )

    variant_note = ""
    if usoil_variant and usoil_variant.get("material_lift_vs_w23"):
        variant_note = (
            f" USOIL變體線證 {usoil_variant['cell_id']} OOS≈{float(usoil_variant['e_r_oos']):.3f}"
            f"（vs W23≈{W23_USOIL_OOS:.3f}）；"
        )
    elif usoil_variant:
        variant_note = f" USOIL變體無足夠升幅；"

    one_liner = (
        f"Wave24：基線 AC-115 P≈{primary_baseline['p_hit_100k']:.1%}/p50≈{primary_baseline['final_p50']:.0f}；"
        f"Wave23+USOIL P≈{w23_under.get('p_hit_100k', w23_mc['p_hit_100k']):.1%}/"
        f"p50≈{w23_under.get('final_p50', w23_mc['final_p50']):.0f}。"
    )
    if success_claim and next_lever:
        u = next_lever["under_40pct_risk5"]
        one_liner += variant_note
        one_liner += (
            f" 更大槓桿：{next_lever['kind']} → combo OOS E_R≈{next_lever['combo_e_r_oos']:.3f}"
            f"（×{next_lever['er_mult_vs_locked_oos']:.2f} vs 鎖定）；"
            f"同包 P≈{u['p_hit_100k']:.1%}、p50≈{u['final_p50']:.0f}。"
        )
    else:
        one_liner += variant_note
        one_liner += (
            f" risk5最佳包 P≈{best_mc['p_hit_100k']:.1%}/p50≈{best_mc['final_p50']:.0f}"
            f"（ΔP vs W23針 {delta_p_vs_pin:+.1%}／Δp50 {delta_p50_vs_pin:+.0f}）；"
            f"等權變體 risk1% P≈{(eq_var_risk1 or {}).get('p_hit_100k', 0):.1%}。"
            " 線 E_R 有升但爆發包 P／p50 未明顯拉高 → 唔報成功。"
            f" 新市 passer={len(new_market_passers)}／FAIL={len(fail_table)}。"
            " 中位仍遠未 100k。唔改生產 8%。ENABLE=false。"
        )

    calibration = {
        "tag": "WAVE24_ER_PUSH_CALIBRATION",
        "claim_id": "AC117-WAVE24-ER-PUSH-V1",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "ENABLE": False,
        "AllowSend": False,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "handoff_status": handoff_status,
        "handoff_path": str(HANDOFF_PATH),
        "handoff_sha256": sha256_file(HANDOFF_PATH) if HANDOFF_PATH.is_file() else None,
        "upstream": {
            "ac113_scan": str(UPSTREAM_SCAN),
            "ac113_scan_sha256": sha256_file(UPSTREAM_SCAN),
            "ac115_summary_sha256": sha256_file(AC115_SUMMARY) if AC115_SUMMARY.is_file() else None,
            "wave23_summary_sha256": sha256_file(W23_SUMMARY) if W23_SUMMARY.is_file() else None,
        },
        "proxy": {
            "e_r_combo_daily_oos": e5_oos,
            "e_r_combo_daily_full": proxy["e_r_combo_daily_full"],
            "lines": proxy.get("lines"),
            "scheme": proxy.get("scheme"),
        },
        "first_principles": fp,
        "wave23_pin": {
            "combo_e_r_oos": w23_combo,
            "usoil_e_r_oos": usoil_oos,
            "usoil_cell": usoil_cell,
            "under_40pct_risk5": w23_under,
            "mc_confirm": w23_mc,
        },
        "schemes": schemes,
        "best_scheme": best_scheme,
        "usoil_variant": usoil_variant,
        "new_market_passers": new_market_passers,
        "fail_table": fail_table,
        "primary_baseline_40pct": primary_baseline,
        "mc": {
            "n_paths": N_PATHS,
            "rng_seed": RNG_SEED,
            "baseline_er1": base_expl,
            "wave23_foldin": w23_mc,
            "wave24_best_risk5": best_mc,
            "scheme_mcs_risk5": [
                {
                    "scheme_id": r["mc"].get("scheme_id"),
                    "combo_e_r_oos": r["mc"].get("implied_combo_e_r_oos"),
                    "er_mult": r["mc"].get("er_mult"),
                    "p_hit_100k": r["mc"]["p_hit_100k"],
                    "final_p50": r["mc"]["final_p50"],
                    "p_hard_stop": r["mc"]["p_hard_stop"],
                }
                for r in scheme_mcs
            ],
            "top_combo_risk1": top_risk1,
            "wave23_risk1": w23_risk1,
            "lever_map_explosive_risk5": levers_expl,
        },
        "deltas_vs_wave23": {
            "delta_combo_e_r_best_pack": delta_combo,
            "delta_p_hit_100k_risk5_vs_mc": delta_p,
            "delta_p50_risk5_vs_mc": delta_p50,
            "delta_p_hit_100k_risk5_vs_pin": delta_p_vs_pin,
            "delta_p50_risk5_vs_pin": delta_p50_vs_pin,
            "wave23_pin_p": w23_p_pin,
            "wave23_pin_p50": w23_p50_pin,
            "pack_lift": pack_lift,
            "risk1_lift": risk1_lift,
            "delta_p_risk1_equal_variant": delta_p_r1,
            "delta_p50_risk1_equal_variant": delta_p50_r1,
            "equal_variant_risk1": (
                {
                    "p_hit_100k": eq_var_risk1["p_hit_100k"],
                    "final_p50": eq_var_risk1["final_p50"],
                }
                if eq_var_risk1
                else None
            ),
            "has_new_edge": has_new_edge,
            "line_er_proof": line_er_proof,
            "top_combo_e_r_oos": float(top_combo_scheme["combo_e_r_oos"]),
            "note": (
                "pack_lift judged vs Wave23 headline pin under MDD40%/risk5%. "
                "risk1_lift only for EQUAL_1_OVER_6 variant vs W23 equal — "
                "EDGE_REWEIGHT toys excluded from success_claim."
            ),
        },
        "next_lever_proven": next_lever,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "唔假造新市場粗切 WF 數字",
            "MC er_mult／reweight＝會計＋moment-matched；≠密封 OOS／G-PORT",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "達標先報：要有比 Wave23 更大嘅可重播槓桿先 success_claim",
            "中位未到 100k 唔報中位達標",
        ],
        "gaps_remaining": [
            "p50≥100k 未達",
            "密封 E_R／G-11-14／G-PORT 未因本波重裁",
            "corr 矩陣對新 passer 未完整針",
            "reweight 未過正式閘、未寫入生產",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave24_er_push_calibration.json", calibration)

    summary = {
        "tag": "WAVE24_ER_PUSH_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "handoff_status": handoff_status,
        "headline": {
            "baseline_40pct_risk5_er1": primary_baseline,
            "wave23_40pct_risk5": {
                "p_hit_100k": w23_under.get("p_hit_100k", w23_mc["p_hit_100k"]),
                "final_p10": w23_under.get("final_p10", w23_mc["final_p10"]),
                "final_p50": w23_under.get("final_p50", w23_mc["final_p50"]),
                "combo_e_r_oos": w23_combo,
            },
            "wave24_best_40pct_risk5": {
                "scheme_id": best_scheme.get("id") or best_scheme.get("label"),
                "combo_e_r_oos": float(best_scheme["combo_e_r_oos"]),
                "er_mult_vs_locked": best_er_mult,
                "p_hit_100k": best_mc["p_hit_100k"],
                "final_p10": best_mc["final_p10"],
                "final_p50": best_mc["final_p50"],
            },
            "wave24_top_combo_40pct_risk1": {
                "scheme_id": top_risk1.get("scheme_id"),
                "combo_e_r_oos": top_risk1.get("implied_combo_e_r_oos"),
                "p_hit_100k": top_risk1["p_hit_100k"],
                "final_p10": top_risk1["final_p10"],
                "final_p50": top_risk1["final_p50"],
            },
            "usoil_variant_line": usoil_variant,
            "deltas_vs_wave23": calibration["deltas_vs_wave23"],
            "next_lever_proven": next_lever,
            "n_new_market_passers": len(new_market_passers),
            "n_fails": len(fail_table),
            "one_liner_zh": one_liner,
        },
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave24_er_push_summary.json", summary)

    index = {
        "tag": "WAVE24_ER_PUSH_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave24_er_push_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave24_er_push_summary.json"),
            "summary_sha256": sum_sha,
            "handoff": str(HANDOFF_PATH) if HANDOFF_PATH.is_file() else None,
            "handoff_status": handoff_status,
        },
        "contrast": {
            "ac115_p": primary_baseline["p_hit_100k"],
            "ac115_p50": primary_baseline["final_p50"],
            "wave23_p": w23_under.get("p_hit_100k"),
            "wave23_p50": w23_under.get("final_p50"),
            "wave24_p": best_mc["p_hit_100k"],
            "wave24_p50": best_mc["final_p50"],
            "wave24_success": success_claim,
        },
    }
    write_json(OUT_DIR / "wave24_er_push_index.json", index)

    print(
        json.dumps(
            {
                "ok": True,
                "status": status,
                "success_claim": success_claim,
                "out_dir": str(OUT_DIR),
                "best_combo_e_r": float(best_scheme["combo_e_r_oos"]),
                "delta_vs_w23": delta_combo,
                "p_hit": best_mc["p_hit_100k"],
                "p50": best_mc["final_p50"],
                "one_liner_zh": one_liner,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

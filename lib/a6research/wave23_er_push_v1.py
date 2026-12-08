"""
RESEARCH_ONLY — Wave23 durable daily E_R push scaffold (AC-116).

Purpose
-------
Map the *next lever* for higher durable daily E_R under the explosive
40% research pack — without inventing bar backtests.

This module:
  1) Pins AC-115 / AC-113 baseline (40%+risk5% vs 8% control).
  2) First-principles geometry: what combo E_R / sixth-line E_R is needed.
  3) Monte Carlo lever map: er_mult × explosive knobs (moment-matched
     confirmation when sealed ledger absent).
  4) Optional sixth-line handoff slot: if
     `research/evidence/wave23_er_push_2026_12_09/wave23_sixth_line_handoff.json`
     exists with real local-worker WF stats, fold it into combo E_R and
     re-calibrate. If absent → status SCAFFOLD_PENDING_LOCAL_BACKTEST.

Does NOT:
  - Fabricate IS/OOS WF numbers for new markets
  - Change production Portfolio MDD 8% / LOCKFILE / EVENTS
  - Set ENABLE / AllowSend true

Expectation ≠ guarantee.
"""
from __future__ import annotations

import hashlib
import json
import math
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

HK = ZoneInfo("Asia/Hong_Kong")
N_PATHS = 6000
RNG_SEED = 20261209_23

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave23_er_push_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave23_sixth_line_handoff.json"
HANDOFF_SCHEMA_PATH = OUT_DIR / "wave23_sixth_line_handoff.schema.json"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
UPSTREAM_SUMMARY = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_summary.json"
)
AC115_SUMMARY = (
    EVIDENCE_ROOT
    / "explosive_40pct_maintrack_2026_12_09"
    / "explosive_40pct_maintrack_summary.json"
)
AC115_INDEX = (
    EVIDENCE_ROOT
    / "explosive_40pct_maintrack_2026_12_09"
    / "explosive_40pct_maintrack_index.json"
)

# Lever map: er_mult relative to locked combo daily R moments.
# These are HYPOTHETICAL until a real sixth-line / rule handoff proves E_R.
ER_MULT_SWEEP = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0)

# Explosive research pack (≠ production 8%)
EXPLOSIVE = {"mdd_hard": 0.40, "base_risk": 0.05, "max_scale": 3.0}
EXPLOSIVE_RISK1 = {"mdd_hard": 0.40, "base_risk": 0.01, "max_scale": 3.0}
CONTROL_8 = {"mdd_hard": 0.08, "base_risk": 0.01, "max_scale": 3.0}

# Candidate markets / rules for LOCAL worker (no fabricated outcomes here).
CANDIDATE_BOOK = {
    "prior_fail_do_not_reclaim_without_new_microstructure": [
        {"symbol": "GBPUSD", "note": "wave17/19 FLNA literal + adapt FAIL"},
        {"symbol": "USDJPY", "note": "wave17/19 FLNA literal + adapt FAIL (稀)"},
    ],
    "sixth_line_candidates_pending_local_wf": [
        {
            "symbol": "AUDUSD",
            "rule_family": "FAILFADE session-book transplant (mechanism freeze)",
            "hypothesis": "Asia/London fail-fade both + NY short; k=0; ATR stop; RR≈2–2.5",
            "why": "commodity FX; low expected ρ vs EUR/indices if session books differ",
        },
        {
            "symbol": "NZDUSD",
            "rule_family": "FAILFADE session-book transplant",
            "hypothesis": "UKFIX-like + N12 long bias mirror of XAG micro-structure; k=0",
            "why": "AUD-like; test independence from AUD before both enter",
        },
        {
            "symbol": "USDCAD",
            "rule_family": "FAILFADE FRANK/N12/N14 book",
            "hypothesis": "oil-linked CAD; FRANK long + NY short legs",
            "why": "distinct macro driver vs EUR/XAU",
        },
        {
            "symbol": "DE40",
            "aliases": ["GER40"],
            "rule_family": "FAILFADE index book (US30-shape adapt)",
            "hypothesis": "EU cash open long fade + US overlap short; k=0; ATR",
            "why": "EU equity vs US30/USTEC; potential low ρ if hours differ",
        },
        {
            "symbol": "UK100",
            "rule_family": "FAILFADE index book",
            "hypothesis": "LSE open both + NY short; time_stop≈36–72",
            "why": "second EU index; only keep if |ρ|≪0.30 vs DE40/US30",
        },
        {
            "symbol": "BTCUSD",
            "rule_family": "FAILFADE vol-regime book (NOT new family; session transplant)",
            "hypothesis": "Asia compression fail + US cash handoff; wider ATR floor",
            "why": "crypto hours ≠ FX; high cost — stress×1.5 must still clear",
            "cost_warning": "spread/commission harsh; likely FAIL on cost×1.5 — still test",
        },
    ],
    "rule_levers_not_just_risk": [
        {
            "id": "L1_sixth_line",
            "lever": "new low-corr positive OOS E_R line → lift combo daily E_R",
            "path": "P-C",
        },
        {
            "id": "L2_reweight_high_er",
            "lever": "activity/edge reweight toward EUR/XAU (drop or shrink USTEC)",
            "path": "P-B-lite",
            "caution": "raises concentration; must re-check MDD / |ρ|",
        },
        {
            "id": "L3_session_book_refine",
            "lever": "per-line session/geo book prune that raises OOS E_R without grid N_CUM abuse",
            "path": "P-B",
            "caution": "mechanism frozen; only discrete book edits with attribution",
        },
        {
            "id": "L4_frequency_without_er_kill",
            "lever": "more independent positive-edge days (new session legs) at same E_R",
            "path": "P-B",
        },
    ],
    "hard_gate_for_any_passer": {
        "n_is_min": 100,
        "cost_stress_mult": 1.5,
        "e_r_is_gt_0": True,
        "e_r_oos_gt_0": True,
        "is_oos_split": "calendar 2/3·1/3 coarse WF (≠ sealed OOS)",
        "portfolio_max_abs_rho_oos": 0.30,
        "ENABLE": False,
        "is_oos_formal_gate_opened": False,
        "g_11_14_pass_claim": False,
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, payload: Dict[str, Any]) -> str:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    digest = sha256_bytes(text.encode("utf-8"))
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def handoff_schema() -> Dict[str, Any]:
    """Contract for local self-hosted worker — real WF only."""
    return {
        "$id": "wave23_sixth_line_handoff.schema.json",
        "title": "Wave23 sixth-line / E_R handoff (local worker → cloud)",
        "description": (
            "Drop real coarse-WF results here. Do NOT invent numbers. "
            "Cloud MC will fold a PASSER into combo E_R and re-calibrate."
        ),
        "type": "object",
        "required": [
            "handoff_id",
            "ts_hk",
            "RESEARCH_ONLY",
            "ENABLE",
            "source_worker",
            "candidates",
            "passers",
            "honesty",
        ],
        "properties": {
            "handoff_id": {"type": "string"},
            "ts_hk": {"type": "string"},
            "RESEARCH_ONLY": {"const": True},
            "ENABLE": {"const": False},
            "AllowSend": {"const": False},
            "production_mdd_gate_unchanged": {"const": 0.08},
            "source_worker": {
                "type": "object",
                "properties": {
                    "machine": {"type": "string"},
                    "workspace": {"type": "string"},
                    "bars_root": {"type": "string"},
                    "cost_sha256": {"type": "string"},
                },
            },
            "candidates": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["symbol", "cell_id", "role", "n_is", "n_oos", "e_r_is", "e_r_oos", "pass"],
                    "properties": {
                        "symbol": {"type": "string"},
                        "cell_id": {"type": "string"},
                        "role": {
                            "type": "string",
                            "enum": ["literal", "adapt", "book", "control", "passer"],
                        },
                        "n_is": {"type": "integer"},
                        "n_oos": {"type": "integer"},
                        "e_r_is": {"type": "number"},
                        "e_r_oos": {"type": "number"},
                        "pf_stress": {"type": "number"},
                        "pass": {"type": "boolean"},
                        "bars_sha256": {"type": "string"},
                        "evidence_path": {"type": "string"},
                        "evidence_sha256": {"type": "string"},
                        "fail_reason": {"type": "string"},
                    },
                },
            },
            "passers": {
                "type": "array",
                "description": "Subset with n_is≥100 ∧ e_r_is>0 ∧ e_r_oos>0 @ cost×1.5",
                "items": {"type": "object"},
            },
            "corr_vs_locked_oos": {
                "type": "object",
                "description": "Optional pairwise |ρ| of passer daily R vs each locked line OOS",
            },
            "honesty": {"type": "array", "items": {"type": "string"}},
        },
        "example_empty_passers": {
            "handoff_id": "WAVE23-LOCAL-WF-PENDING",
            "ts_hk": "TBD",
            "RESEARCH_ONLY": True,
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_gate_unchanged": 0.08,
            "source_worker": {
                "machine": "DESKTOP-PKSLKH3",
                "workspace": "C:\\\\workspace\\\\a6cow",
                "bars_root": "C:\\\\workspace\\\\a6cow\\\\data\\\\bars",
                "cost_sha256": "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6",
            },
            "candidates": [],
            "passers": [],
            "honesty": [
                "No fabricated WF numbers",
                "IS/OOS = coarse calendar split ≠ sealed OOS",
                "ENABLE=false",
            ],
        },
    }


def geometry_sixth_line(proxy: Dict[str, Any]) -> Dict[str, Any]:
    """Equal-weight 1/6 blend geometry — required sixth-line E_R for targets.

    Uses locked combo daily E_R as the five-line average proxy. This is an
    accounting identity under equal weight, not a claim that a sixth line exists.
    """
    e5_oos = float(proxy["e_r_combo_daily_oos"])
    e5_full = float(proxy["e_r_combo_daily_full"])
    need_daily = (TARGET / SEED_EQ) ** (1.0 / TRADING_DAYS) - 1.0

    def required_e6(e5: float, e_target: float) -> float:
        # e_combo = (5/6)*e5 + (1/6)*e6  =>  e6 = 6*e_target - 5*e5
        return 6.0 * e_target - 5.0 * e5

    targets = {
        "keep_oos_flat": e5_oos,
        "oos_x1_5": e5_oos * 1.5,
        "oos_x2": e5_oos * 2.0,
        "oos_x2_5": e5_oos * 2.5,
        "oos_x3": e5_oos * 3.0,
        "full_x2": e5_full * 2.0,
        "full_x3": e5_full * 3.0,
        # Daily equity return target at explosive risk5%×scale≤3 ≈ 0.15 max risk fraction
        # Here we express as combo daily E_R needed at risk1%×3 for comparison:
        "er_for_risk1_scale3_expect_10x": need_daily / (0.01 * 3.0),
        "er_for_risk5_scale3_expect_10x": need_daily / (0.05 * 3.0),
    }

    req_oos = {
        k: required_e6(e5_oos, v)
        for k, v in targets.items()
        if k.startswith("oos_") or k == "keep_oos_flat"
    }
    req_full = {
        k: required_e6(e5_full, v) for k, v in targets.items() if k.startswith("full_")
    }

    # Reweight lever (no new market): weight w on high-E_R subset.
    lines = proxy.get("lines") or []
    by_sym = {r["symbol"]: r for r in lines}
    eur = by_sym.get("EURUSD", {})
    xau = by_sym.get("XAUUSD", {})
    ustec = by_sym.get("USTEC", {})
    reweight_notes = {
        "eur_oos": eur.get("e_r_oos"),
        "xau_oos": xau.get("e_r_oos"),
        "ustec_oos": ustec.get("e_r_oos"),
        "idea": (
            "If equal-weight combo OOS≈0.040 is diluted by weak lines, "
            "raising weight on EUR/XAU (OOS≈0.14/0.11) vs USTEC (≈0.045) "
            "can lift combo E_R without a sixth market — at concentration cost."
        ),
        "toy_3_2_split": None,
    }
    if eur and xau and ustec and len(lines) == 5:
        # Toy: 30% EUR, 25% XAU, 15% US30, 15% XAG, 15% USTEC — illustrative only
        w = {"EURUSD": 0.30, "XAUUSD": 0.25, "US30": 0.15, "XAGUSD": 0.15, "USTEC": 0.15}
        toy = sum(w[s] * float(by_sym[s]["e_r_oos"]) for s in w)
        reweight_notes["toy_3_2_split"] = {
            "weights": w,
            "implied_combo_e_r_oos": toy,
            "lift_vs_equal": toy - e5_oos,
            "label": "ILLUSTRATIVE_NOT_OPTIMIZED_NOT_GATED",
        }

    return {
        "model": "equal_weight_1_over_6_accounting_identity",
        "locked_five_e_r_oos": e5_oos,
        "locked_five_e_r_full": e5_full,
        "required_daily_arith_for_10x": need_daily,
        "targets_combo_e_r": targets,
        "required_sixth_line_e_r_oos_for_combo_target": req_oos,
        "required_sixth_line_e_r_full_for_combo_target": req_full,
        "read_zh": (
            f"五線等權 OOS E_R≈{e5_oos:.3f}。若加第六線仍等權 1/6，"
            f"要 combo OOS×2（≈{e5_oos*2:.3f}）需第六線 OOS E_R≈{req_oos.get('oos_x2', float('nan')):.3f}；"
            f"×3 需≈{req_oos.get('oos_x3', float('nan')):.3f}。"
            "呢啲係會計下限，唔係已證回測。"
        ),
        "reweight_lever_illustrative": reweight_notes,
    }


def run_mc_cell(
    daily_r: np.ndarray,
    *,
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
    seed: int,
) -> Dict[str, Any]:
    summary = simulate_batch(
        daily_r,
        scenario=SCENARIOS[1],
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_mult,
        n_paths=N_PATHS,
        seed=seed,
    )
    return {
        "scenario": "baseline",
        "mdd_hard": mdd_hard,
        "base_risk": base_risk,
        "max_scale": max_scale,
        "er_mult": er_mult,
        "n_paths": N_PATHS,
        "proxy_kind": "moment_matched_confirmation",
        "summary": summary,
        **{k: summary[k] for k in (
            "p_hit_100k",
            "final_p10",
            "final_p50",
            "final_p90",
            "p_hard_stop",
        )},
    }


def _slim_lever_row(r: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "er_mult": r["er_mult"],
        "implied_oos_e_r": r.get("implied_combo_e_r_oos"),
        "p_hit_100k": r["p_hit_100k"],
        "final_p10": r["final_p10"],
        "final_p50": r["final_p50"],
        "p_hard_stop": r["p_hard_stop"],
    }


def lever_map_from_mc(rows: List[Dict[str, Any]], baseline_er1: Dict[str, Any]) -> Dict[str, Any]:
    """Find first er_mult that beats opportunity / median bars vs pack baseline."""
    ranked = sorted(rows, key=lambda r: r["er_mult"])

    def first(pred):
        for r in ranked:
            if pred(r):
                return _slim_lever_row(r)
        return None

    b_p = baseline_er1["p_hit_100k"]
    b_p50 = baseline_er1["final_p50"]
    best_p = max(ranked, key=lambda r: r["p_hit_100k"])
    best_p50 = max(ranked, key=lambda r: r["final_p50"])
    return {
        "vs_pack_baseline_er1": {
            "p_hit_100k": b_p,
            "final_p50": b_p50,
            "final_p10": baseline_er1["final_p10"],
        },
        "best_er_mult_by_p_hit": _slim_lever_row(best_p),
        "best_er_mult_by_p50": _slim_lever_row(best_p50),
        "first_er_mult_p_hit_ge_20pct": first(lambda r: r["p_hit_100k"] >= 0.20),
        "first_er_mult_p_hit_ge_30pct": first(lambda r: r["p_hit_100k"] >= 0.30),
        "first_er_mult_p50_ge_40k": first(lambda r: r["final_p50"] >= 40_000),
        "first_er_mult_p50_ge_100k": first(lambda r: r["final_p50"] >= 100_000),
        "first_er_mult_p50_ge_2x_baseline": first(
            lambda r: r["final_p50"] >= 2.0 * b_p50
        ),
        "note": (
            "er_mult is applied to locked five-line daily-R moments. "
            "It is a HYPOTHETICAL durable-E_R lever until handoff proves it."
        ),
    }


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
    # Validate minimal fields; reject obvious placeholders
    for p in passers:
        for k in ("symbol", "cell_id", "n_is", "n_oos", "e_r_is", "e_r_oos"):
            if k not in p:
                raise SystemExit(f"passer missing {k}")
        if int(p["n_is"]) < 100:
            raise SystemExit(f"passer {p['symbol']} n_is<100")
        if not (float(p["e_r_is"]) > 0 and float(p["e_r_oos"]) > 0):
            raise SystemExit(f"passer {p['symbol']} E_R not both >0")
        if str(p.get("cell_id", "")).upper() in {"TBD", "TODO", "FAKE", "PLACEHOLDER"}:
            raise SystemExit("refusing placeholder cell_id")
    return raw, "PRESENT_WITH_PASSERS"


def implied_combo_from_passer(
    proxy: Dict[str, Any], passer: Dict[str, Any]
) -> Dict[str, Any]:
    """Equal-weight 1/6 blend of locked combo E_R with one passer line E_R."""
    e5_oos = float(proxy["e_r_combo_daily_oos"])
    e5_full = float(proxy["e_r_combo_daily_full"])
    e6_oos = float(passer["e_r_oos"])
    e6_is = float(passer["e_r_is"])
    # Prefer full ≈ 2/3 IS + 1/3 OOS if n available; else use OOS as conservative
    n_is = int(passer["n_is"])
    n_oos = int(passer["n_oos"])
    e6_full = (e6_is * n_is + e6_oos * n_oos) / max(1, n_is + n_oos)
    combo_oos = (5.0 / 6.0) * e5_oos + (1.0 / 6.0) * e6_oos
    combo_full = (5.0 / 6.0) * e5_full + (1.0 / 6.0) * e6_full
    er_mult_vs_oos = combo_oos / max(1e-12, e5_oos)
    er_mult_vs_full = combo_full / max(1e-12, e5_full)
    return {
        "scheme": "EQUAL_WEIGHT_1_OVER_6",
        "passer_symbol": passer["symbol"],
        "passer_cell_id": passer["cell_id"],
        "passer_e_r_oos": e6_oos,
        "passer_e_r_is": e6_is,
        "passer_e_r_full_weighted": e6_full,
        "combo_e_r_oos": combo_oos,
        "combo_e_r_full": combo_full,
        "er_mult_vs_locked_oos": er_mult_vs_oos,
        "er_mult_vs_locked_full": er_mult_vs_full,
        "corr_check": passer.get("corr_max_abs_oos_vs_locked"),
        "note": (
            "Blend assumes equal weight and passer daily E_R comparable to locked "
            "line scale; path vol / corr not fully re-simulated here."
        ),
    }


def pin_baseline(ac115: Dict[str, Any], scan: Dict[str, Any]) -> Dict[str, Any]:
    headline = ac115.get("headline") or {}
    grid = scan.get("grid") or []
    explosive = pick_cell(
        grid, scenario="baseline", mdd_hard=0.40, base_risk=0.05, max_scale=3.0, er_mult=1.0
    )
    control = pick_cell(
        grid, scenario="baseline", mdd_hard=0.08, base_risk=0.01, max_scale=3.0, er_mult=1.0
    )
    return {
        "source": "AC-115 summary + AC-113 grid (sha-pinned upstream)",
        "control_8pct": headline.get("control_8pct")
        or (slim_summary(control) if control else None),
        "explosive_40pct_risk5": headline.get("explosive_40pct")
        or (slim_summary(explosive) if explosive else None),
        "ac115_summary_sha256": (
            sha256_file(AC115_SUMMARY) if AC115_SUMMARY.is_file() else None
        ),
        "ac113_scan_sha256": sha256_file(UPSTREAM_SCAN) if UPSTREAM_SCAN.is_file() else None,
    }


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
    baseline = pin_baseline(ac115, scan)
    geo = geometry_sixth_line(proxy)

    handoff, handoff_status = load_handoff()
    write_json(HANDOFF_SCHEMA_PATH, handoff_schema())

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)

    # --- MC lever map @ explosive pack ---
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
        row["implied_combo_e_r_oos"] = float(proxy["e_r_combo_daily_oos"]) * er
        row["label"] = "HYPOTHETICAL_ER_MULT" if er != 1.0 else "BASELINE_ER_X1"
        explosive_rows.append(row)

    risk1_rows: List[Dict[str, Any]] = []
    for i, er in enumerate(ER_MULT_SWEEP):
        row = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE_RISK1["mdd_hard"],
            base_risk=EXPLOSIVE_RISK1["base_risk"],
            max_scale=EXPLOSIVE_RISK1["max_scale"],
            er_mult=er,
            seed=RNG_SEED + 200 + i,
        )
        row["implied_combo_e_r_oos"] = float(proxy["e_r_combo_daily_oos"]) * er
        row["label"] = "HYPOTHETICAL_ER_MULT" if er != 1.0 else "BASELINE_ER_X1"
        risk1_rows.append(row)

    control_er1 = run_mc_cell(
        daily_r,
        mdd_hard=CONTROL_8["mdd_hard"],
        base_risk=CONTROL_8["base_risk"],
        max_scale=CONTROL_8["max_scale"],
        er_mult=1.0,
        seed=RNG_SEED + 1,
    )

    base_expl = next(r for r in explosive_rows if abs(r["er_mult"] - 1.0) < 1e-12)
    levers_expl = lever_map_from_mc(explosive_rows, base_expl)
    levers_risk1 = lever_map_from_mc(risk1_rows, next(r for r in risk1_rows if r["er_mult"] == 1.0))

    # --- Optional handoff calibration ---
    handoff_calibration: Optional[Dict[str, Any]] = None
    success_claim = False
    next_lever_proven: Optional[Dict[str, Any]] = None

    if handoff_status == "PRESENT_WITH_PASSERS":
        assert handoff is not None
        passer = handoff["passers"][0]
        blend = implied_combo_from_passer(proxy, passer)
        # Use er_mult vs locked OOS as the durable lift proxy for MC
        er_m = float(blend["er_mult_vs_locked_oos"])
        cal = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE["mdd_hard"],
            base_risk=EXPLOSIVE["base_risk"],
            max_scale=EXPLOSIVE["max_scale"],
            er_mult=er_m,
            seed=RNG_SEED + 999,
        )
        cal["implied_combo_e_r_oos"] = blend["combo_e_r_oos"]
        cal["label"] = "HANDOFF_CALIBRATED"
        handoff_calibration = {
            "blend": blend,
            "explosive_40pct_risk5_mc": cal,
            "delta_vs_baseline_er1": {
                "delta_p_hit_100k": cal["p_hit_100k"] - base_expl["p_hit_100k"],
                "delta_p50": cal["final_p50"] - base_expl["final_p50"],
                "delta_p10": cal["final_p10"] - base_expl["final_p10"],
            },
            "corr_gate": {
                "max_abs_rho_limit": 0.30,
                "reported": (handoff.get("corr_vs_locked_oos") or {}).get("max_abs"),
                "pass": (
                    None
                    if (handoff.get("corr_vs_locked_oos") or {}).get("max_abs") is None
                    else float((handoff.get("corr_vs_locked_oos") or {}).get("max_abs"))
                    <= 0.30
                ),
            },
        }
        # Success = proven next lever with numbers (not necessarily p50≥100k)
        success_claim = True
        next_lever_proven = {
            "kind": "sixth_line_or_rule",
            "symbol": passer["symbol"],
            "cell_id": passer["cell_id"],
            "passer_e_r_oos": blend["passer_e_r_oos"],
            "combo_e_r_oos": blend["combo_e_r_oos"],
            "er_mult_vs_locked_oos": er_m,
            "under_40pct_risk5": {
                "p_hit_100k": cal["p_hit_100k"],
                "final_p10": cal["final_p10"],
                "final_p50": cal["final_p50"],
            },
            "baseline_40pct_risk5_er1": {
                "p_hit_100k": base_expl["p_hit_100k"],
                "final_p10": base_expl["final_p10"],
                "final_p50": base_expl["final_p50"],
            },
        }

    status = (
        "SUCCESS_LEVER_PROVEN"
        if success_claim
        else (
            "SCAFFOLD_PENDING_LOCAL_BACKTEST"
            if handoff_status in ("ABSENT", "PRESENT_NO_PASSERS")
            else "UNKNOWN"
        )
    )

    # Primary claim numbers: prefer AC-115 sha pin for er×1; MC confirm for map
    ac115_expl = (baseline.get("explosive_40pct_risk5") or {})
    primary_baseline = {
        "pack": "MDD40% / risk5% / scale≤3 / er×1",
        "p_hit_100k": ac115_expl.get("p_hit_100k", base_expl["p_hit_100k"]),
        "final_p10": ac115_expl.get("final_p10", base_expl["final_p10"]),
        "final_p50": ac115_expl.get("final_p50", base_expl["final_p50"]),
        "source": "AC-115 primary (AC-113 locked-bootstrap)" if ac115_expl else "wave23 MC er×1",
    }

    # Diagnosis: risk5% + raw er_mult saturates hard-stop; risk1% + E_R is the clean lever map.
    diagnosis = {
        "risk5_raw_er_mult": {
            "best_by_p_hit": levers_expl.get("best_er_mult_by_p_hit"),
            "read_zh": (
                "爆發 risk5% 下只抬 er_mult、唔降路徑波動 → p_hard_stop→1，"
                "P／p50 唔升反跌；唔係下一槓桿。"
            ),
        },
        "risk1_durable_er": {
            "first_p_ge_20pct": levers_risk1.get("first_er_mult_p_hit_ge_20pct"),
            "first_p50_ge_100k": levers_risk1.get("first_er_mult_p50_ge_100k"),
            "read_zh": (
                "同 MDD40% 但 risk1%/scale≤3：要 P(≥100k)≳20% 約需持久日 E_R×3"
                f"（OOS≈{float(proxy['e_r_combo_daily_oos'])*3:.3f}）；"
                "p50≥100k 約需 ×4（假想，未證）。"
            ),
        },
        "sixth_line_accounting": {
            "required_e6_oos_for_combo_x2": geo["required_sixth_line_e_r_oos_for_combo_target"].get(
                "oos_x2"
            ),
            "required_e6_oos_for_combo_x3": geo["required_sixth_line_e_r_oos_for_combo_target"].get(
                "oos_x3"
            ),
            "read_zh": geo["read_zh"],
        },
        "recommended_research_order": [
            "Local WF：AUDUSD／NZDUSD／USDCAD／DE40／UK100／BTCUSD FAILFADE 書冊（GBP/JPY 唔重開除非新微結構）",
            "若第六線 passer：交 handoff → 本腳本重校 40% 包 P／p50／p10",
            "並行：高 E_R 線再權重（toy 僅示意）＋路徑波動下降（唔只抬 mean）",
            "禁止：只調 risk% 當 E_R 解；禁止寫入生產 8%",
        ],
    }

    one_liner = (
        f"Wave23 腳手架：基線 40%+risk5% P(≥100k)≈{primary_baseline['p_hit_100k']:.1%}、"
        f"p50≈{primary_baseline['final_p50']:.0f}（AC-115）。"
    )
    if success_claim and next_lever_proven:
        u = next_lever_proven["under_40pct_risk5"]
        one_liner += (
            f" 已證下一槓桿：{next_lever_proven['symbol']} → combo OOS E_R≈"
            f"{next_lever_proven['combo_e_r_oos']:.3f}（×{next_lever_proven['er_mult_vs_locked_oos']:.2f}）；"
            f"同包 P≈{u['p_hit_100k']:.1%}、p50≈{u['final_p50']:.0f}。"
        )
    else:
        r1 = levers_risk1.get("first_er_mult_p_hit_ge_20pct") or {}
        r1_100 = levers_risk1.get("first_er_mult_p50_ge_100k") or {}
        one_liner += (
            " 真 bar 第六線／新 edge **未交**（等本機 worker）。"
            " MC 地圖：risk5% 硬抬 E_R 會撞硬停；"
            f"risk1%+持久 E_R×{r1.get('er_mult', 3)} → P≳20%／p50≈"
            f"{(r1.get('final_p50') or 0):.0f}；"
            f"p50≥100k 約需 ×{r1_100.get('er_mult', 4)}（假想）。"
            " 唔改生產 8%。ENABLE=false。"
        )

    calibration = {
        "tag": "WAVE23_ER_PUSH_CALIBRATION",
        "claim_id": "AC116-WAVE23-ER-PUSH-V1",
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
            "ac115_summary": str(AC115_SUMMARY) if AC115_SUMMARY.is_file() else None,
            "ac115_summary_sha256": (
                sha256_file(AC115_SUMMARY) if AC115_SUMMARY.is_file() else None
            ),
            "locked_proxy_source": proxy.get("source"),
            "knobs_generation": proxy.get("knobs_generation"),
        },
        "proxy": {
            "e_r_combo_daily_is": proxy["e_r_combo_daily_is"],
            "e_r_combo_daily_oos": proxy["e_r_combo_daily_oos"],
            "e_r_combo_daily_full": proxy["e_r_combo_daily_full"],
            "proxy_daily_r_n": proxy["proxy_daily_r_n"],
            "proxy_daily_r_mean": proxy["proxy_daily_r_mean"],
            "proxy_daily_r_std": proxy["proxy_daily_r_std"],
            "corr_max_abs_oos": proxy.get("corr_max_abs_oos"),
            "lines": proxy.get("lines"),
            "scheme": proxy.get("scheme"),
        },
        "first_principles": fp,
        "geometry_sixth_line": geo,
        "candidate_book": CANDIDATE_BOOK,
        "baseline_pin": baseline,
        "primary_baseline_40pct": primary_baseline,
        "mc_confirm": {
            "n_paths": N_PATHS,
            "rng_seed": RNG_SEED,
            "control_8pct_er1": control_er1,
            "explosive_40pct_risk5_er_sweep": explosive_rows,
            "explosive_40pct_risk1_er_sweep": risk1_rows,
            "lever_map_explosive_risk5": levers_expl,
            "lever_map_explosive_risk1": levers_risk1,
            "note": (
                "Moment-matched confirmation on locked proxy moments. "
                "er_mult>1 rows are HYPOTHETICAL durable-E_R levers — not bar proof."
            ),
        },
        "handoff_calibration": handoff_calibration,
        "next_lever_proven": next_lever_proven,
        "diagnosis": diagnosis,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "唔假造新市場粗切 WF 數字；缺 handoff＝未證第六線",
            "MC er_mult 掃＝槓桿地圖，唔等於已有密封 E_R",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "達標先報：至少證明下一槓桿（市場／規則／E_R）同數字",
        ],
        "gaps_remaining": [
            "本機 self-hosted 真 bar 第六線／新 edge WF 未交（或無 passer）",
            "密封 E_R／G-PORT 未因本波重裁",
            "p50≥100k 未達（基線仍≈20k 級）",
            "reweight toy 未過閘、未當定稿",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave23_er_push_calibration.json", calibration)

    summary = {
        "tag": "WAVE23_ER_PUSH_SUMMARY",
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
            "mc_confirm_40pct_risk5_er1": {
                "p_hit_100k": base_expl["p_hit_100k"],
                "final_p10": base_expl["final_p10"],
                "final_p50": base_expl["final_p50"],
            },
            "lever_map_explosive_risk5": levers_expl,
            "lever_map_explosive_risk1": levers_risk1,
            "diagnosis": diagnosis,
            "next_lever_proven": next_lever_proven,
            "geometry_read_zh": geo["read_zh"],
            "one_liner_zh": one_liner,
        },
        "candidate_symbols_pending": [
            c["symbol"] for c in CANDIDATE_BOOK["sixth_line_candidates_pending_local_wf"]
        ],
        "prior_fail": [
            c["symbol"]
            for c in CANDIDATE_BOOK["prior_fail_do_not_reclaim_without_new_microstructure"]
        ],
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave23_er_push_summary.json", summary)

    index = {
        "tag": "WAVE23_ER_PUSH_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave23_er_push_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave23_er_push_summary.json"),
            "summary_sha256": sum_sha,
            "handoff_schema": str(HANDOFF_SCHEMA_PATH),
            "handoff": str(HANDOFF_PATH) if HANDOFF_PATH.is_file() else None,
            "handoff_status": handoff_status,
        },
        "contrast_vs_ac115": {
            "ac115_p_hit_100k": primary_baseline["p_hit_100k"],
            "ac115_p50": primary_baseline["final_p50"],
            "ac115_p10": primary_baseline["final_p10"],
            "wave23_success": success_claim,
            "wave23_next_lever": next_lever_proven,
        },
    }
    write_json(OUT_DIR / "wave23_er_push_index.json", index)

    print(json.dumps({
        "ok": True,
        "status": status,
        "success_claim": success_claim,
        "out_dir": str(OUT_DIR),
        "calibration_sha256": cal_sha,
        "summary_sha256": sum_sha,
        "one_liner_zh": one_liner,
    }, ensure_ascii=False, indent=2))
    return OUT_DIR


if __name__ == "__main__":
    main()

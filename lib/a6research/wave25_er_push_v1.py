"""
RESEARCH_ONLY — Wave25 alpha / portfolio-layer push (AC-118).

Angles (vs Wave24 FAILFADE scan):
  A) New-family passers from wave25_alpha_handoff (ORB / mean-rev)
  B) Portfolio layer under 40% pack: early degrade, vol shrink,
     corr-aware discrete weights — target P(≥100k)/p50 not just line E_R

Success vs Wave23 pin 17.0%/21.2k only. ENABLE=false. Prod 8% untouched.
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
)
from a6research.relaxed_mdd_100k_theory_v1 import (  # type: ignore
    SCENARIOS,
    SEED_EQ,
    TARGET,
    TRADING_DAYS,
    MIN_SCALE,
    STEP_PCT,
    DELTA,
    first_principles,
)
from a6research.wave23_er_push_v1 import (  # type: ignore
    ER_MULT_SWEEP,
    EXPLOSIVE,
    EXPLOSIVE_RISK1,
    write_json,
    sha256_file,
    now_hk,
)

HK = ZoneInfo("Asia/Hong_Kong")
N_PATHS = 6000
RNG_SEED = 20261209_25

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave25_alpha_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave25_alpha_handoff.json"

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
W24_SUMMARY = (
    EVIDENCE_ROOT
    / "wave24_er_push_2026_12_09"
    / "wave24_er_push_summary.json"
)

W23_USOIL_OOS = 0.10499992169754892
W23_USOIL_CELL = "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5"
W23_PIN_P = 0.17016666666666666
W23_PIN_P50 = 21175.260512745015


def simulate_batch_flex(
    daily_r: np.ndarray,
    *,
    scenario: Dict[str, float],
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
    n_paths: int,
    seed: int,
    mdd_degrade_frac: float = 0.75,
    vol_shrink: float = 1.0,
    risk_taper_start_frac: float = 1.0,
    risk_taper_floor: float = 0.35,
) -> Dict[str, float]:
    """MC with portfolio-layer knobs: early degrade, vol shrink, pre-hard risk taper.

    risk_taper_start_frac: when MDD ≥ this×mdd_hard, linearly taper base risk toward
    risk_taper_floor × base (in addition to scale overlay). frac=1.0 → no extra taper.
    """
    rng = np.random.default_rng(seed)
    mdd_degrade = max(0.04, mdd_hard * float(mdd_degrade_frac))
    taper_start = max(0.0, min(1.0, float(risk_taper_start_frac))) * mdd_hard
    eq = np.full(n_paths, SEED_EQ, dtype=np.float64)
    peak = np.full(n_paths, SEED_EQ, dtype=np.float64)
    alive = np.ones(n_paths, dtype=bool)
    hit = np.zeros(n_paths, dtype=bool)
    max_mdd = np.zeros(n_paths, dtype=np.float64)
    hard = np.zeros(n_paths, dtype=bool)
    n_pool = len(daily_r)
    mu0 = float(np.mean(daily_r)) if n_pool else 0.0

    for _ in range(TRADING_DAYS):
        if not np.any(alive):
            break
        idx = rng.integers(0, n_pool, size=n_paths)
        raw = daily_r[idx]
        # Default path MUST match wave23/24 simulate_batch for pin-fair compare:
        #   r = raw * mean_mult * er_mult + noise + shock
        # vol_shrink≠1 is an EXPLICIT hypothesized lever: compress residual around
        # the boosted mean (does NOT amplify losses the same way) — not pin-comparable.
        if abs(float(vol_shrink) - 1.0) < 1e-12:
            r = raw * scenario["mean_mult"] * er_mult
            r = r + rng.normal(0.0, 0.15 * scenario["vol_mult"], size=n_paths)
            shock = rng.random(n_paths) < scenario["shock_prob"]
            r = r + shock * (scenario["shock_r"] * scenario["vol_mult"])
        else:
            boosted_mu = mu0 * scenario["mean_mult"] * er_mult
            resid = (raw * scenario["mean_mult"] * er_mult - boosted_mu) * float(vol_shrink)
            r = boosted_mu + resid
            r = r + rng.normal(
                0.0, 0.15 * scenario["vol_mult"] * float(vol_shrink), size=n_paths
            )
            shock = rng.random(n_paths) < scenario["shock_prob"]
            r = r + shock * (scenario["shock_r"] * scenario["vol_mult"] * float(vol_shrink))

        mdd = np.where(peak > 0, np.maximum(0.0, (peak - eq) / peak), 0.0)
        max_mdd = np.maximum(max_mdd, mdd)
        stop_now = alive & (mdd >= mdd_hard)
        hard |= stop_now
        alive &= ~stop_now

        growth = np.maximum(0.0, eq / SEED_EQ - 1.0)
        steps = np.floor(growth / STEP_PCT + 1e-12).astype(np.int32)
        target = np.minimum(max_scale, np.maximum(MIN_SCALE, 1.0 + steps * DELTA))
        scale = target.copy()
        in_band = (mdd >= mdd_degrade) & (mdd < mdd_hard)
        span = max(1e-9, mdd_hard - mdd_degrade)
        t = np.clip((mdd - mdd_degrade) / span, 0.0, 1.0)
        scale = np.where(in_band, target + (MIN_SCALE - target) * t, scale)
        scale = np.where(mdd >= mdd_hard, MIN_SCALE, scale)

        # Pre-hard risk taper (degrade risk before hard stop)
        risk_mult = np.ones(n_paths, dtype=np.float64)
        if taper_start < mdd_hard - 1e-12:
            in_taper = (mdd >= taper_start) & (mdd < mdd_hard)
            tspan = max(1e-9, mdd_hard - taper_start)
            tt = np.clip((mdd - taper_start) / tspan, 0.0, 1.0)
            risk_mult = np.where(
                in_taper,
                1.0 + (float(risk_taper_floor) - 1.0) * tt,
                risk_mult,
            )
            risk_mult = np.where(mdd >= mdd_hard, float(risk_taper_floor), risk_mult)

        eff = base_risk * scale * risk_mult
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
        "p_hit_100k": float(np.mean(hit)),
        "final_p10": float(np.percentile(finals, 10)),
        "final_p50": float(np.percentile(finals, 50)),
        "final_p90": float(np.percentile(finals, 90)),
        "p_hard_stop": float(np.mean(hard)),
        "mdd_p50": float(np.percentile(max_mdd, 50)),
        "mdd_p95": float(np.percentile(max_mdd, 95)),
    }


def run_mc_cell(
    daily_r: np.ndarray,
    *,
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
    seed: int,
    mdd_degrade_frac: float = 0.75,
    vol_shrink: float = 1.0,
    risk_taper_start_frac: float = 1.0,
    risk_taper_floor: float = 0.35,
) -> Dict[str, Any]:
    summary = simulate_batch_flex(
        daily_r,
        scenario=SCENARIOS[1],
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_mult,
        n_paths=N_PATHS,
        seed=seed,
        mdd_degrade_frac=mdd_degrade_frac,
        vol_shrink=vol_shrink,
        risk_taper_start_frac=risk_taper_start_frac,
        risk_taper_floor=risk_taper_floor,
    )
    return {
        "scenario": "baseline",
        "mdd_hard": mdd_hard,
        "base_risk": base_risk,
        "max_scale": max_scale,
        "er_mult": er_mult,
        "mdd_degrade_frac": mdd_degrade_frac,
        "vol_shrink": vol_shrink,
        "risk_taper_start_frac": risk_taper_start_frac,
        "risk_taper_floor": risk_taper_floor,
        "n_paths": N_PATHS,
        "proxy_kind": "moment_matched_portfolio_layer",
        "summary": summary,
        **{k: summary[k] for k in ("p_hit_100k", "final_p10", "final_p50", "final_p90", "p_hard_stop")},
    }


def load_handoff() -> Tuple[Optional[Dict[str, Any]], str]:
    if not HANDOFF_PATH.is_file():
        return None, "ABSENT"
    raw = json.loads(HANDOFF_PATH.read_text(encoding="utf-8"))
    if not raw.get("RESEARCH_ONLY", False):
        raise SystemExit("handoff must set RESEARCH_ONLY=true")
    if raw.get("ENABLE", False):
        raise SystemExit("handoff ENABLE must be false")
    passers = raw.get("new_family_passers") or raw.get("passers") or []
    for p in passers:
        for k in ("symbol", "cell_id", "n_is", "n_oos", "e_r_is", "e_r_oos"):
            if k not in p:
                raise SystemExit(f"passer missing {k}")
        if int(p["n_is"]) < 100:
            raise SystemExit(f"passer {p['symbol']} n_is<100")
        if not (float(p["e_r_is"]) > 0 and float(p["e_r_oos"]) > 0):
            raise SystemExit(f"passer {p['symbol']} E_R not both >0")
    if passers:
        return raw, "PRESENT_WITH_PASSERS"
    return raw, "PRESENT_NO_PASSERS"


def locked_line_oos(proxy: Dict[str, Any]) -> Dict[str, float]:
    return {r["symbol"]: float(r["e_r_oos"]) for r in (proxy.get("lines") or [])}


def scheme_equal_5_plus_passers(e5: float, passer_oos: List[float]) -> Dict[str, Any]:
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


def scheme_corr_aware_6(
    by_sym: Dict[str, float], usoil_oos: float
) -> Dict[str, Any]:
    """Discrete corr-aware book: downweight clustered indices; lift FX/metal/oil.

    Not optimized — fixed discrete weights disclosing index clustering.
    """
    w = {
        "EURUSD": 0.22,
        "XAUUSD": 0.20,
        "XAGUSD": 0.16,
        "USOIL": 0.18,
        "US30": 0.12,
        "USTEC": 0.12,
    }
    missing = [s for s in w if s != "USOIL" and s not in by_sym]
    if missing:
        return {"id": "CORR_AWARE_6", "ok": False, "missing": missing}
    vals = {**by_sym, "USOIL": usoil_oos}
    combo = sum(w[s] * vals[s] for s in w)
    return {
        "id": "CORR_AWARE_6",
        "ok": True,
        "weights": w,
        "combo_e_r_oos": combo,
        "label": "DISCRETE_CORR_BOOK_NOT_OPTIMIZED",
        "note": "Downweight US30/USTEC cluster; lift EUR/XAU/XAG/USOIL",
    }


def scheme_vol_scaled_equal_6(e5: float, usoil_oos: float) -> Dict[str, Any]:
    """Equal 1/6 accounting; vol-scale applied at MC path layer (flag only)."""
    combo = (5.0 * e5 + usoil_oos) / 6.0
    return {
        "id": "EQUAL_1_OVER_6_VOLSCALE_MC",
        "combo_e_r_oos": combo,
        "mc_vol_shrink": 0.80,
        "label": "VOL_SHRINK_PATH_LAYER",
    }


PORTFOLIO_LAYER_SPECS: List[Dict[str, Any]] = [
    {
        "id": "W23_BASE_LAYER",
        "mdd_degrade_frac": 0.75,
        "vol_shrink": 1.0,
        "risk_taper_start_frac": 1.0,
        "risk_taper_floor": 0.35,
        "note": "Match default simulate_batch degrade",
    },
    {
        "id": "EARLY_DEGRADE_0p55",
        "mdd_degrade_frac": 0.55,
        "vol_shrink": 1.0,
        "risk_taper_start_frac": 1.0,
        "risk_taper_floor": 0.35,
        "note": "Start scale degrade earlier (55% of MDD hard)",
    },
    {
        "id": "EARLY_DEGRADE_0p45",
        "mdd_degrade_frac": 0.45,
        "vol_shrink": 1.0,
        "risk_taper_start_frac": 1.0,
        "risk_taper_floor": 0.35,
        "note": "Aggressive early degrade",
    },
    {
        "id": "VOL_SHRINK_0p85",
        "mdd_degrade_frac": 0.75,
        "vol_shrink": 0.85,
        "risk_taper_start_frac": 1.0,
        "risk_taper_floor": 0.35,
        "note": "Path residual ×0.85 (hypothesized diversification)",
    },
    {
        "id": "VOL_SHRINK_0p70",
        "mdd_degrade_frac": 0.75,
        "vol_shrink": 0.70,
        "risk_taper_start_frac": 1.0,
        "risk_taper_floor": 0.35,
        "note": "Path residual ×0.70",
    },
    {
        "id": "TAPER_BEFORE_HARD_0p60",
        "mdd_degrade_frac": 0.75,
        "vol_shrink": 1.0,
        "risk_taper_start_frac": 0.60,
        "risk_taper_floor": 0.35,
        "note": "Linear risk taper from 60% MDD-hard toward floor",
    },
    {
        "id": "COMBO_EARLY_VOL_TAPER",
        "mdd_degrade_frac": 0.55,
        "vol_shrink": 0.85,
        "risk_taper_start_frac": 0.55,
        "risk_taper_floor": 0.40,
        "note": "Stack early degrade + mild vol shrink + taper",
    },
    {
        "id": "COMBO_HARD_STACK",
        "mdd_degrade_frac": 0.45,
        "vol_shrink": 0.70,
        "risk_taper_start_frac": 0.50,
        "risk_taper_floor": 0.30,
        "note": "Aggressive stack — honesty: vol_shrink is hypothesized not measured",
    },
]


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
    w24 = (
        json.loads(W24_SUMMARY.read_text(encoding="utf-8"))
        if W24_SUMMARY.is_file()
        else {}
    )

    e5_oos = float(proxy["e_r_combo_daily_oos"])
    by_sym = locked_line_oos(proxy)

    handoff, handoff_status = load_handoff()
    usoil_oos = W23_USOIL_OOS
    usoil_cell = W23_USOIL_CELL
    if handoff:
        for c in (handoff.get("control_passers") or []) + (handoff.get("candidates") or []):
            if str(c.get("cell_id", "")).startswith("USOIL-CONTROL-") and c.get("pass"):
                usoil_oos = float(c["e_r_oos"])
                usoil_cell = str(c["cell_id"])
                break

    new_family_passers = list((handoff or {}).get("new_family_passers") or [])
    # Only count passers whose family is new (exclude any FAILFADE leak)
    new_family_passers = [
        p
        for p in new_family_passers
        if p.get("family") in ("session-orb-continuation", "atr-band-meanrev")
        or (
            "ORB" in str(p.get("cell_id", ""))
            or "MEANREV" in str(p.get("cell_id", ""))
        )
    ]

    w23_combo = (5.0 / 6.0) * e5_oos + (1.0 / 6.0) * usoil_oos
    w23_er_mult = w23_combo / max(1e-12, e5_oos)

    schemes: List[Dict[str, Any]] = []
    schemes.append(
        {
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
    schemes.append(scheme_corr_aware_6(by_sym, usoil_oos))
    schemes.append(scheme_vol_scaled_equal_6(e5_oos, usoil_oos))

    if new_family_passers:
        # pick best new-family passer by OOS
        best_nf = max(new_family_passers, key=lambda p: float(p["e_r_oos"]))
        schemes.append(
            {
                **scheme_equal_5_plus_passers(e5_oos, [float(best_nf["e_r_oos"])]),
                "id": "EQUAL_1_OVER_6_NEW_FAMILY",
                "label": "NEW_FAMILY_SEVENTH_OR_REPLACE",
                "cell_id": best_nf["cell_id"],
                "family": best_nf.get("family"),
                "note": "Replace USOIL slot with best new-family passer (1/6 accounting)",
            }
        )
        # locked 5 + USOIL FAILFADE + best new family → 1/7
        schemes.append(
            {
                **scheme_equal_5_plus_passers(
                    e5_oos, [usoil_oos, float(best_nf["e_r_oos"])]
                ),
                "id": "EQUAL_1_OVER_7_USOIL_PLUS_NEW_FAMILY",
                "label": "SEVENTH_LINE_NEW_FAMILY",
                "cell_id": best_nf["cell_id"],
            }
        )

    ok_schemes = [s for s in schemes if s.get("combo_e_r_oos") is not None and s.get("ok", True)]

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)

    # Wave23 risk5 pin under default layer (reconfirm)
    w23_mc = run_mc_cell(
        daily_r,
        mdd_hard=EXPLOSIVE["mdd_hard"],
        base_risk=EXPLOSIVE["base_risk"],
        max_scale=EXPLOSIVE["max_scale"],
        er_mult=w23_er_mult,
        seed=RNG_SEED + 23,
        mdd_degrade_frac=0.75,
        vol_shrink=1.0,
    )
    w23_mc["implied_combo_e_r_oos"] = w23_combo
    w23_mc["label"] = "WAVE23_USOIL_EQUAL_1_6_DEFAULT_LAYER"

    # Portfolio-layer scan at Wave23 durable er_mult (same mean, change path/degrade)
    layer_rows: List[Dict[str, Any]] = []
    for i, spec in enumerate(PORTFOLIO_LAYER_SPECS):
        cell = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE["mdd_hard"],
            base_risk=EXPLOSIVE["base_risk"],
            max_scale=EXPLOSIVE["max_scale"],
            er_mult=w23_er_mult,
            seed=RNG_SEED + 500 + i,
            mdd_degrade_frac=float(spec["mdd_degrade_frac"]),
            vol_shrink=float(spec["vol_shrink"]),
            risk_taper_start_frac=float(spec["risk_taper_start_frac"]),
            risk_taper_floor=float(spec["risk_taper_floor"]),
        )
        cell["implied_combo_e_r_oos"] = w23_combo
        cell["layer_id"] = spec["id"]
        cell["layer_note"] = spec["note"]
        cell["label"] = f"LAYER_{spec['id']}"
        # Honesty flags for hypothesized (not measured) vol shrink
        cell["vol_shrink_hypothesized"] = float(spec["vol_shrink"]) < 1.0
        layer_rows.append({"spec": spec, "mc": cell})

    # Scheme MCs with default layer
    scheme_mcs: List[Dict[str, Any]] = []
    for i, s in enumerate(ok_schemes):
        er_m = float(s["combo_e_r_oos"]) / max(1e-12, e5_oos)
        vol = float(s.get("mc_vol_shrink") or 1.0)
        cell = run_mc_cell(
            daily_r,
            mdd_hard=EXPLOSIVE["mdd_hard"],
            base_risk=EXPLOSIVE["base_risk"],
            max_scale=EXPLOSIVE["max_scale"],
            er_mult=er_m,
            seed=RNG_SEED + 300 + i,
            mdd_degrade_frac=0.75,
            vol_shrink=vol,
        )
        cell["implied_combo_e_r_oos"] = float(s["combo_e_r_oos"])
        cell["scheme_id"] = s.get("id") or s.get("label")
        cell["er_mult"] = er_m
        cell["label"] = f"WAVE25_{cell['scheme_id']}"
        scheme_mcs.append({"scheme": s, "mc": cell})

    # Success-eligible = pin-fair MC only:
    #   - equal-weight schemes with vol_shrink=1 (incl. new-family 1/6 or 1/7)
    #   - portfolio early-degrade / risk-taper layers with vol_shrink=1 at W23 er_mult
    # EXCLUDE: CORR_AWARE / EDGE reweight toys; EXCLUDE vol_shrink<1 (hypothesized)
    SUCCESS_SCHEME_IDS = {
        "EQUAL_LOCKED_5",
        "EQUAL_1_OVER_6_W23_USOIL",
        "EQUAL_1_OVER_6_NEW_FAMILY",
        "EQUAL_1_OVER_7_USOIL_PLUS_NEW_FAMILY",
    }

    def is_success_eligible(r: Dict[str, Any]) -> bool:
        mc = r["mc"]
        if float(mc.get("vol_shrink", 1.0)) < 0.999:
            return False
        sid = str((r.get("scheme") or {}).get("id") or mc.get("scheme_id") or mc.get("layer_id") or "")
        if sid in SUCCESS_SCHEME_IDS:
            return True
        if (r.get("scheme") or {}).get("label") == "PORTFOLIO_LAYER" or mc.get("layer_id"):
            # early degrade / taper only
            return True
        return False

    all_candidates = scheme_mcs + [
        {
            "scheme": {
                "id": r["mc"]["layer_id"],
                "combo_e_r_oos": w23_combo,
                "label": "PORTFOLIO_LAYER",
            },
            "mc": r["mc"],
        }
        for r in layer_rows
    ]
    measured_candidates = [r for r in all_candidates if is_success_eligible(r)]

    def pack_key(r: Dict[str, Any]) -> Tuple[float, float]:
        return (r["mc"]["p_hit_100k"], r["mc"]["final_p50"])

    best_measured = (
        max(measured_candidates, key=pack_key) if measured_candidates else max(all_candidates, key=pack_key)
    )
    best_mc = best_measured["mc"]
    best_scheme = best_measured["scheme"]
    best_hyp = max(all_candidates, key=pack_key)
    best_hyp_mc = best_hyp["mc"]

    # Equal-weight new-family (or 1/7) under default layer — primary family lever
    eq_nf = next(
        (r for r in scheme_mcs if r["scheme"].get("id") == "EQUAL_1_OVER_6_NEW_FAMILY"),
        None,
    )
    eq_7 = next(
        (
            r
            for r in scheme_mcs
            if r["scheme"].get("id") == "EQUAL_1_OVER_7_USOIL_PLUS_NEW_FAMILY"
        ),
        None,
    )
    eq_w23 = next(
        (r for r in scheme_mcs if r["scheme"].get("id") == "EQUAL_1_OVER_6_W23_USOIL"),
        None,
    )

    w23_p_pin = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("p_hit_100k", W23_PIN_P)
    )
    w23_p50_pin = float(
        ((w23.get("headline") or {}).get("next_lever_proven") or {})
        .get("under_40pct_risk5", {})
        .get("final_p50", W23_PIN_P50)
    )

    # Prefer this-run equal W23 MC as secondary pin when seed differs slightly
    w23_mc_p = float((eq_w23 or {}).get("mc", w23_mc)["p_hit_100k"]) if eq_w23 else w23_mc["p_hit_100k"]
    w23_mc_p50 = float((eq_w23 or {}).get("mc", w23_mc)["final_p50"]) if eq_w23 else w23_mc["final_p50"]

    delta_p_vs_pin = best_mc["p_hit_100k"] - w23_p_pin
    delta_p50_vs_pin = best_mc["final_p50"] - w23_p50_pin
    delta_p_hyp = best_hyp_mc["p_hit_100k"] - w23_p_pin
    delta_p50_hyp = best_hyp_mc["final_p50"] - w23_p50_pin

    def pack_beats(p: float, p50: float, base_p: float, base_p50: float) -> bool:
        dp = p - base_p
        dp50 = p50 - base_p50
        return (dp >= 0.015 and dp50 >= 0) or (dp50 >= 2000 and dp >= 0.005)

    pack_lift = pack_beats(
        best_mc["p_hit_100k"], best_mc["final_p50"], w23_p_pin, w23_p50_pin
    )
    has_new_family = len(new_family_passers) >= 1

    # Family lever: equal-weight new-family must beat BOTH headline pin AND this-run W23 equal MC
    family_lever = False
    family_best = None
    for cand in (eq_nf, eq_7):
        if cand is None:
            continue
        mc = cand["mc"]
        if pack_beats(mc["p_hit_100k"], mc["final_p50"], w23_p_pin, w23_p50_pin) and pack_beats(
            mc["p_hit_100k"], mc["final_p50"], w23_mc_p, w23_mc_p50
        ):
            family_lever = True
            if family_best is None or pack_key(cand) > pack_key(family_best):
                family_best = cand

    # Portfolio process lever (early degrade / taper) at W23 er — must beat pin + this-run W23
    layer_lever = False
    layer_best = None
    for r in layer_rows:
        mc = r["mc"]
        if float(mc.get("vol_shrink", 1.0)) < 0.999:
            continue
        if pack_beats(mc["p_hit_100k"], mc["final_p50"], w23_p_pin, w23_p50_pin) and pack_beats(
            mc["p_hit_100k"], mc["final_p50"], w23_mc_p, w23_mc_p50
        ):
            layer_lever = True
            wrap = {
                "scheme": {"id": mc["layer_id"], "combo_e_r_oos": w23_combo, "label": "PORTFOLIO_LAYER"},
                "mc": mc,
            }
            if layer_best is None or pack_key(wrap) > pack_key(layer_best):
                layer_best = wrap

    # Prefer family equal-weight as the reported success lever when both qualify
    if family_lever and family_best is not None:
        best_mc = family_best["mc"]
        best_scheme = family_best["scheme"]
        pack_lift = True
    elif layer_lever and layer_best is not None:
        best_mc = layer_best["mc"]
        best_scheme = layer_best["scheme"]
        pack_lift = True

    delta_p_vs_pin = best_mc["p_hit_100k"] - w23_p_pin
    delta_p50_vs_pin = best_mc["final_p50"] - w23_p50_pin

    success_claim = bool(family_lever or layer_lever)

    ac115_expl = ((ac115.get("headline") or {}).get("explosive_40pct") or {})
    primary_baseline = {
        "pack": "MDD40% / risk5% / scale≤3 / er×1",
        "p_hit_100k": ac115_expl.get("p_hit_100k", 0.139),
        "final_p10": ac115_expl.get("final_p10", 9161.5),
        "final_p50": ac115_expl.get("final_p50", 20575.7),
        "source": "AC-115 primary",
    }
    w23_under = ((w23.get("headline") or {}).get("next_lever_proven") or {}).get(
        "under_40pct_risk5"
    ) or {
        "p_hit_100k": w23_p_pin,
        "final_p50": w23_p50_pin,
    }

    fail_table = []
    if handoff:
        for c in handoff.get("candidates") or []:
            if c.get("pass") and not str(c.get("cell_id", "")).startswith("USOIL-CONTROL-"):
                continue
            if str(c.get("cell_id", "")).startswith("USOIL-CONTROL-"):
                continue
            fail_table.append(
                {
                    "cell_id": c.get("cell_id"),
                    "symbol": c.get("symbol"),
                    "family": c.get("family"),
                    "n_is": c.get("n_is"),
                    "e_r_is": c.get("e_r_is"),
                    "e_r_oos": c.get("e_r_oos"),
                    "fail_reason": c.get("fail_reason"),
                }
            )

    next_lever = None
    if success_claim:
        kind = "portfolio_layer_early_degrade"
        if family_lever:
            kind = "new_family_equal_weight"
        next_lever = {
            "kind": kind,
            "best_scheme": {
                "id": best_scheme.get("id"),
                "label": best_scheme.get("label"),
                "combo_e_r_oos": float(best_scheme.get("combo_e_r_oos") or w23_combo),
            },
            "under_40pct_risk5": {
                "p_hit_100k": best_mc["p_hit_100k"],
                "final_p10": best_mc["final_p10"],
                "final_p50": best_mc["final_p50"],
                "p_hard_stop": best_mc["p_hard_stop"],
                "layer": {
                    "mdd_degrade_frac": best_mc.get("mdd_degrade_frac"),
                    "vol_shrink": best_mc.get("vol_shrink"),
                    "risk_taper_start_frac": best_mc.get("risk_taper_start_frac"),
                },
            },
            "vs_this_run_w23_equal": {
                "p_hit_100k": w23_mc_p,
                "final_p50": w23_mc_p50,
                "delta_p": best_mc["p_hit_100k"] - w23_mc_p,
                "delta_p50": best_mc["final_p50"] - w23_mc_p50,
            },
            "new_family_passers": [
                {
                    "symbol": p["symbol"],
                    "cell_id": p["cell_id"],
                    "family": p.get("family"),
                    "e_r_oos": p["e_r_oos"],
                }
                for p in new_family_passers
            ],
            "family_lever": family_lever,
            "layer_lever": layer_lever,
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

    one_liner = (
        f"Wave25：對照 Wave23 針 P≈{w23_p_pin:.1%}/p50≈{w23_p50_pin:.0f}。"
        f" 新族 passer={len(new_family_passers)}。"
    )
    if success_claim and next_lever:
        u = next_lever["under_40pct_risk5"]
        one_liner += (
            f" 更大槓桿：{next_lever['kind']} → 同包 P≈{u['p_hit_100k']:.1%}、"
            f"p50≈{u['final_p50']:.0f}。"
        )
    else:
        one_liner += (
            f" 計量層最佳 P≈{best_mc['p_hit_100k']:.1%}/p50≈{best_mc['final_p50']:.0f}"
            f"（ΔP {delta_p_vs_pin:+.1%}／Δp50 {delta_p50_vs_pin:+.0f}）；"
            f"假想 vol-shrink 含內最佳 P≈{best_hyp_mc['p_hit_100k']:.1%}/"
            f"p50≈{best_hyp_mc['final_p50']:.0f}（唔當成功）。"
            " 未超 Wave23 針 → 唔報成功。"
            f" FAIL={len(fail_table)}。"
            " 中位仍遠未 100k。唔改生產 8%。ENABLE=false。"
        )

    calibration = {
        "tag": "WAVE25_ALPHA_CALIBRATION",
        "claim_id": "AC118-WAVE25-ALPHA-V1",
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
        "angle": {
            "not_wave24_failfade_scan": True,
            "new_families": ["session-orb-continuation", "atr-band-meanrev"],
            "portfolio_layer": [
                "early_mdd_degrade",
                "vol_shrink_path",
                "risk_taper_before_hard",
                "corr_aware_discrete_weights",
            ],
        },
        "upstream": {
            "ac113_scan": str(UPSTREAM_SCAN),
            "ac113_scan_sha256": sha256_file(UPSTREAM_SCAN),
            "ac115_summary_sha256": sha256_file(AC115_SUMMARY) if AC115_SUMMARY.is_file() else None,
            "wave23_summary_sha256": sha256_file(W23_SUMMARY) if W23_SUMMARY.is_file() else None,
            "wave24_summary_sha256": sha256_file(W24_SUMMARY) if W24_SUMMARY.is_file() else None,
        },
        "proxy": {
            "e_r_combo_daily_oos": e5_oos,
            "lines": proxy.get("lines"),
            "scheme": proxy.get("scheme"),
        },
        "first_principles": fp,
        "wave23_pin": {
            "combo_e_r_oos": w23_combo,
            "usoil_e_r_oos": usoil_oos,
            "usoil_cell": usoil_cell,
            "under_40pct_risk5": w23_under,
            "mc_confirm_default_layer": w23_mc,
            "pin_p": w23_p_pin,
            "pin_p50": w23_p50_pin,
        },
        "schemes": schemes,
        "portfolio_layer_specs": PORTFOLIO_LAYER_SPECS,
        "new_family_passers": new_family_passers,
        "fail_table": fail_table,
        "primary_baseline_40pct": primary_baseline,
        "mc": {
            "n_paths": N_PATHS,
            "rng_seed": RNG_SEED,
            "wave23_foldin_default_layer": w23_mc,
            "wave25_best_measured_risk5": best_mc,
            "wave25_best_including_hyp_volshrink": best_hyp_mc,
            "layer_mcs_risk5": [
                {
                    "layer_id": r["mc"].get("layer_id"),
                    "vol_shrink": r["mc"].get("vol_shrink"),
                    "mdd_degrade_frac": r["mc"].get("mdd_degrade_frac"),
                    "risk_taper_start_frac": r["mc"].get("risk_taper_start_frac"),
                    "p_hit_100k": r["mc"]["p_hit_100k"],
                    "final_p50": r["mc"]["final_p50"],
                    "p_hard_stop": r["mc"]["p_hard_stop"],
                    "vol_shrink_hypothesized": r["mc"].get("vol_shrink_hypothesized"),
                }
                for r in layer_rows
            ],
            "scheme_mcs_risk5": [
                {
                    "scheme_id": r["mc"].get("scheme_id"),
                    "combo_e_r_oos": r["mc"].get("implied_combo_e_r_oos"),
                    "er_mult": r["mc"].get("er_mult"),
                    "vol_shrink": r["mc"].get("vol_shrink"),
                    "p_hit_100k": r["mc"]["p_hit_100k"],
                    "final_p50": r["mc"]["final_p50"],
                    "p_hard_stop": r["mc"]["p_hard_stop"],
                }
                for r in scheme_mcs
            ],
        },
        "deltas_vs_wave23": {
            "delta_p_hit_100k_risk5_vs_pin_measured": delta_p_vs_pin,
            "delta_p50_risk5_vs_pin_measured": delta_p50_vs_pin,
            "delta_p_hit_100k_risk5_vs_pin_incl_hyp": delta_p_hyp,
            "delta_p50_risk5_vs_pin_incl_hyp": delta_p50_hyp,
            "wave23_pin_p": w23_p_pin,
            "wave23_pin_p50": w23_p50_pin,
            "this_run_w23_equal_p": w23_mc_p,
            "this_run_w23_equal_p50": w23_mc_p50,
            "pack_lift_measured": pack_lift,
            "family_lever": family_lever,
            "layer_lever": layer_lever,
            "has_new_family": has_new_family,
            "equal_new_family": (
                {
                    "scheme_id": eq_nf["scheme"].get("id"),
                    "p_hit_100k": eq_nf["mc"]["p_hit_100k"],
                    "final_p50": eq_nf["mc"]["final_p50"],
                    "combo_e_r_oos": eq_nf["scheme"].get("combo_e_r_oos"),
                }
                if eq_nf
                else None
            ),
            "equal_1_over_7": (
                {
                    "scheme_id": eq_7["scheme"].get("id"),
                    "p_hit_100k": eq_7["mc"]["p_hit_100k"],
                    "final_p50": eq_7["mc"]["final_p50"],
                    "combo_e_r_oos": eq_7["scheme"].get("combo_e_r_oos"),
                }
                if eq_7
                else None
            ),
            "note": (
                "success_claim only if equal-weight new-family OR vol=1 early-degrade/taper "
                "beats BOTH Wave23 headline pin AND this-run equal W23 MC. "
                "CORR_AWARE / vol_shrink<1 excluded (toys / hypothesized)."
            ),
        },
        "next_lever_proven": next_lever,
        "one_liner_zh": one_liner,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8%／LOCKFILE／EVENTS",
            "唔假造新市場／新族粗切 WF 數字",
            "vol_shrink<1 = 假想分散化，唔等於已測 corr；單獨唔當成功",
            "MC er_mult／layer＝會計＋moment-matched；≠密封 OOS／G-PORT",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
            "達標先報：要有比 Wave23 針更大嘅可重播槓桿先 success_claim",
            "中位未到 100k 唔報中位達標",
            "唔重複 Wave24 FAILFADE 同族掃市",
        ],
        "gaps_remaining": [
            "p50≥100k 未達",
            "密封 E_R／G-11-14／G-PORT 未因本波重裁",
            "vol_shrink 未用真實多線日 R 共變異數校準",
            "新族若 0 passer → 組合層單獨未夠",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave25_alpha_calibration.json", calibration)

    summary = {
        "tag": "WAVE25_ALPHA_SUMMARY",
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
                "p_hit_100k": w23_under.get("p_hit_100k", w23_p_pin),
                "final_p50": w23_under.get("final_p50", w23_p50_pin),
                "combo_e_r_oos": w23_combo,
            },
            "wave24_note": {
                "status": w24.get("status"),
                "success_claim": w24.get("success_claim"),
                "best_p": ((w24.get("headline") or {}).get("wave24_best_40pct_risk5") or {}).get(
                    "p_hit_100k"
                ),
                "best_p50": ((w24.get("headline") or {}).get("wave24_best_40pct_risk5") or {}).get(
                    "final_p50"
                ),
            },
            "wave25_best_measured_40pct_risk5": {
                "scheme_or_layer_id": best_scheme.get("id") or best_scheme.get("label"),
                "combo_e_r_oos": float(best_scheme.get("combo_e_r_oos") or w23_combo),
                "p_hit_100k": best_mc["p_hit_100k"],
                "final_p10": best_mc["final_p10"],
                "final_p50": best_mc["final_p50"],
                "p_hard_stop": best_mc["p_hard_stop"],
                "mdd_degrade_frac": best_mc.get("mdd_degrade_frac"),
                "vol_shrink": best_mc.get("vol_shrink"),
                "risk_taper_start_frac": best_mc.get("risk_taper_start_frac"),
            },
            "wave25_best_incl_hyp_volshrink": {
                "id": best_hyp["scheme"].get("id"),
                "p_hit_100k": best_hyp_mc["p_hit_100k"],
                "final_p50": best_hyp_mc["final_p50"],
                "vol_shrink": best_hyp_mc.get("vol_shrink"),
                "note": "Hypothesized vol_shrink alone ≠ success_claim",
            },
            "deltas_vs_wave23": calibration["deltas_vs_wave23"],
            "next_lever_proven": next_lever,
            "n_new_family_passers": len(new_family_passers),
            "n_fails": len(fail_table),
            "one_liner_zh": one_liner,
        },
        "calibration_sha256": cal_sha,
        "honesty": calibration["honesty"],
    }
    sum_sha = write_json(OUT_DIR / "wave25_alpha_summary.json", summary)

    index = {
        "tag": "WAVE25_ALPHA_INDEX",
        "ts_hk": calibration["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "headline_one_liner_zh": one_liner,
        "files": {
            "calibration": str(OUT_DIR / "wave25_alpha_calibration.json"),
            "calibration_sha256": cal_sha,
            "summary": str(OUT_DIR / "wave25_alpha_summary.json"),
            "summary_sha256": sum_sha,
            "handoff": str(HANDOFF_PATH) if HANDOFF_PATH.is_file() else None,
            "handoff_status": handoff_status,
        },
        "contrast": {
            "ac115_p": primary_baseline["p_hit_100k"],
            "ac115_p50": primary_baseline["final_p50"],
            "wave23_p": w23_p_pin,
            "wave23_p50": w23_p50_pin,
            "wave25_p_measured": best_mc["p_hit_100k"],
            "wave25_p50_measured": best_mc["final_p50"],
            "wave25_success": success_claim,
        },
    }
    write_json(OUT_DIR / "wave25_alpha_index.json", index)

    print(
        json.dumps(
            {
                "ok": True,
                "status": status,
                "success_claim": success_claim,
                "out_dir": str(OUT_DIR),
                "n_new_family_passers": len(new_family_passers),
                "best_measured_p": best_mc["p_hit_100k"],
                "best_measured_p50": best_mc["final_p50"],
                "delta_p_vs_w23": delta_p_vs_pin,
                "delta_p50_vs_w23": delta_p50_vs_pin,
                "one_liner_zh": one_liner,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return OUT_DIR


if __name__ == "__main__":
    main()

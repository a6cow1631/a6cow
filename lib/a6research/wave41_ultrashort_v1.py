"""
RESEARCH_ONLY — Wave41 ultrashort: sparse impulse / expansion-fade (after Wave40 pause).

G0: public-arithmetic 3-day geometric floor (NOT a gate pass).
U5 NEW: m1-impulse-burst — ATR/range percentile jump → ride impulse (sparse).
U6 NEW: m5-range-expansion-fade — expansion trigger THEN fade (≠ U1 always-on MR).

Gate: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50; cost×1.5; $1000 feas.
ENABLE=false. AllowSend=false. oil_mass=0. Prod MDD 8% untouched. Leverage ≠ edge.
force_fetch=false (reuse Wave40 M1 cache).
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import now_hk, sha256_file, write_json  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # noqa: E402
    BROKER_EXT,
    E_IS_FLOOR,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
)
from a6research.wave39_ultrashort_v1 import (  # noqa: E402
    ACCOUNT_USD,
    HARD_N_IS_ULTRA,
    OIL_EXCLUDED,
    SYMBOLS_CANDIDATE,
    family_stop,
    feasibility_1000,
    fold_passers,
    has_tf_cache,
    load_bars,
    resolve_valid,
    ultra_gate,
)
from a6research.wave41_ultrashort_strats_v1 import (  # noqa: E402
    assert_wave41_geometry,
    register_wave41_ultrashort_runners,
)

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4141
TOP_FOLD = 3
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "trading_days": 3,
    "clock_hours_alt": 72,
    "primary_eval": "cost_x1p5_path_median_mdd",
    "leverage_is_not_edge": True,
    "mdd_research_hard_approx": 0.40,
    "note": "Do not fabricate 3-day terminal via all-in leverage / VS<1",
}

# Priority candidates for cost/ATR ranking (assignment).
PRIORITY_CANDIDATES = ["XAUUSD", "US30", "USTEC", "EURUSD", "GBPUSD", "XAGUSD", "US500", "JP225"]
U5_TOP_N = 4

# U5 locked grid — sparse impulse. 2×2×2×2 = 16 specs / symbol
U5_TRIGGERS = ("atr", "range")
U5_ATR_K = (48, 96)
U5_ATR_Q = (0.85, 0.92)
# Declared: trigger × atr_k × atr_q × (ts,rr) paired → 2*2*2*2 = 16 / symbol
U5_TS_RR = ((6, 1.5), (12, 2.5))
U5_IMPULSE_N = 3
# Sparsity from high-q expansion trigger; day cap only anti-spam.
# M1≈100d cache ⇒ need ≥~5/day headroom for n_is≥300 under IS split.
U5_MAX_PER_DAY = 5
U5_STOP_ATR_MULT = 1.5

# U6 locked grid — expansion then fade. 2×2×2×2 = 16 specs / symbol
U6_TRIGGERS = ("range", "atr")
U6_ATR_K = (36, 72)
U6_ATR_Q = (0.80, 0.90)
U6_TS_RR = ((6, 1.2), (12, 1.8))
U6_MID_LEN = 20
U6_Z_K = 0.5
# M5≈490d cache; 3/day already >> n_is floor; keep low vs always-on MR.
U6_MAX_PER_DAY = 3
U6_STOP_ATR_MULT = 1.2

# Risk fractions for G0 public arithmetic (not traded live here).
G0_RISK_FRACS = (0.01, 0.02, 0.05)
G0_MULTIPLIERS = (2.0, 5.0, 10.0)
G0_TRADES_PER_DAY = (1, 2, 3, 5, 10)
G0_MDD_HARD = 0.40


def a6cost_row(symbol: str) -> Dict[str, Any]:
    import a6cost

    params = a6cost.load_live_params()
    return next((s for s in (params.get("symbols") or []) if s.get("key") == symbol), {})


def round_trip_cost_price(crow: Dict[str, Any], stress: float = 1.5) -> float:
    """Price-unit round-trip under cost×stress (spread + 2×slippage). Commission ignored if 0."""
    spread = float(crow.get("spread_med_overall") or 0.0)
    slip = float(crow.get("slippage_floor_per_side") or 0.0)
    return float(stress) * (spread + 2.0 * slip)


def g0_geometry_floor() -> Dict[str, Any]:
    """
    Public arithmetic: $1000, ≈3 trading days, ~40% MDD hard, cost×1.5 context.
    What per-trade / per-day after-cost expectation is needed for 2×/5×/10×.
    NOT a gate pass — geometry only.
    """
    base = float(SUCCESS_HORIZON["base_usd"])
    days = int(SUCCESS_HORIZON["trading_days"])
    rows = []
    for mult in G0_MULTIPLIERS:
        # Compound daily return needed: (1+d)^T = M → d = M^(1/T) - 1
        d_needed = float(mult ** (1.0 / days) - 1.0)
        for f in G0_RISK_FRACS:
            # Under hard MDD≈40%, crude ruin bound: consecutive losses of size f
            # before hitting ~40%: n_loss ≈ floor(0.40/f). Disclosure only.
            max_consec_loss_before_hard = int(math.floor(G0_MDD_HARD / f)) if f > 0 else None
            for n_tpd in G0_TRADES_PER_DAY:
                # Approx: daily_e ≈ n_tpd * f * e_r  (fixed fractional; small-r)
                # → e_r_needed = d_needed / (n_tpd * f)
                denom = float(n_tpd) * float(f)
                e_r_needed = float(d_needed / denom) if denom > 0 else float("inf")
                e_day_needed = float(d_needed)  # fraction of equity / day
                rows.append(
                    {
                        "target_multiple": mult,
                        "terminal_usd": base * mult,
                        "trading_days": days,
                        "daily_return_needed": d_needed,
                        "risk_frac": f,
                        "trades_per_day": n_tpd,
                        "e_r_per_trade_needed_after_cost": e_r_needed,
                        "e_equity_per_day_needed": e_day_needed,
                        "max_consec_full_loss_before_mdd40": max_consec_loss_before_hard,
                        "line_gate_e_is_floor": E_IS_FLOOR,
                        "note_if_e_r_ge_floor": (
                            f"at e_is={E_IS_FLOOR}, need ≈"
                            f"{(d_needed / (E_IS_FLOOR * f)) if (E_IS_FLOOR * f) > 0 else float('inf'):.1f}"
                            f" trades/day for {mult}×"
                        ),
                    }
                )
    # Sparse-burst highlight: at 2 tpd, f=2%, what e_r for 2×/5×/10×
    sparse_highlight = []
    for mult in G0_MULTIPLIERS:
        d_needed = float(mult ** (1.0 / days) - 1.0)
        for f, n_tpd in ((0.02, 2), (0.02, 3), (0.05, 2)):
            sparse_highlight.append(
                {
                    "target_multiple": mult,
                    "risk_frac": f,
                    "trades_per_day": n_tpd,
                    "e_r_per_trade_needed_after_cost": float(d_needed / (n_tpd * f)),
                    "daily_return_needed": d_needed,
                }
            )
    return {
        "tag": "WAVE41_G0_GEOMETRY_FLOOR",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "NOT_A_GATE_PASS": True,
        "success_claim": False,
        "assumptions": {
            "base_usd": base,
            "trading_days": days,
            "mdd_hard_research": G0_MDD_HARD,
            "cost_stress": 1.5,
            "model": "(1+d)^T=M; daily_e≈n_tpd*f*e_r; fixed fractional; no fake leverage",
            "prod_mdd_8pct_unchanged": True,
        },
        "table": rows,
        "sparse_burst_highlight": sparse_highlight,
        "interpretation": (
            "Sparse burst (few trades/day) needs thick after-cost e_r (often ≫0.03 line floor) "
            "to have any arithmetic chance at 2×/5×/10× in ≈3 days under fixed risk%. "
            "Dense mean-rev that eats cost every tick fails when e_r stays ≤0. "
            "G0 does not claim success; it only writes the geometric floor."
        ),
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "leverage_is_not_edge": True,
            "oil_mass": 0.0,
        },
    }


def rank_cost_atr(
    mb: Any, w19: Any, symbols: List[str], tf: str = "M1"
) -> List[Dict[str, Any]]:
    """Lower round-trip×1.5 / ATR_med is better (more ATR per unit cost)."""
    rows: List[Dict[str, Any]] = []
    for sym in symbols:
        if sym in OIL_EXCLUDED:
            continue
        if not has_tf_cache(sym, tf):
            rows.append({"symbol": sym, "ok": False, "reason": f"no_{tf}_cache"})
            continue
        crow = a6cost_row(sym)
        if not crow:
            rows.append({"symbol": sym, "ok": False, "reason": "no_a6cost"})
            continue
        try:
            bars, info = load_bars(mb, sym, tf)
            atr_med = float(w19.atr_median(bars))
            rtc = round_trip_cost_price(crow, 1.5)
            ratio = float(rtc / atr_med) if atr_med > 0 else float("inf")
            rows.append(
                {
                    "symbol": sym,
                    "ok": True,
                    "tf": tf,
                    "atr_med": atr_med,
                    "round_trip_x1p5": rtc,
                    "cost_over_atr": ratio,
                    "spread_med": float(crow.get("spread_med_overall") or 0.0),
                    "n_bars": info.get("n"),
                    "bars_sha256": info.get("bars_sha256"),
                }
            )
        except Exception as exc:  # noqa: BLE001
            rows.append({"symbol": sym, "ok": False, "reason": f"{type(exc).__name__}: {exc}"})
    ok = [r for r in rows if r.get("ok")]
    ok.sort(key=lambda r: float(r["cost_over_atr"]))
    return ok + [r for r in rows if not r.get("ok")]


def build_u5_books(top_syms: List[str]) -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for sym in top_syms:
        for trig in U5_TRIGGERS:
            for k in U5_ATR_K:
                for q in U5_ATR_Q:
                    for ts, rr in U5_TS_RR:
                        qtag = str(q).replace(".", "p")
                        rtag = str(rr).replace(".", "p")
                        cid = (
                            f"{sym}-U5-M1-IMP-{trig.upper()}-K{k}-Q{qtag}"
                            f"-N{U5_IMPULSE_N}-TS{ts}-RR{rtag}"
                        )
                        books.append(
                            {
                                "symbol": sym,
                                "cell_id": cid,
                                "tf": "M1",
                                "runner": "m1_impulse_burst",
                                "params": {
                                    "atr_len": 14,
                                    "atr_pct_k": int(k),
                                    "atr_pct_q": float(q),
                                    "trigger": trig,
                                    "impulse_n": U5_IMPULSE_N,
                                    "time_stop_bars": int(ts),
                                    "rr_overlay": float(rr),
                                    "stop_atr_mult": U5_STOP_ATR_MULT,
                                    "side_mode": "both",
                                    "max_per_day": U5_MAX_PER_DAY,
                                    "stop_distance_price": None,
                                    "take_distance_price": None,
                                },
                                "hypothesis": (
                                    f"{sym} M1 impulse-burst after {trig} pct jump; "
                                    f"sparse max_per_day={U5_MAX_PER_DAY}; oil_mass=0"
                                ),
                            }
                        )
    return books


def build_u6_books(valid_m5: List[str]) -> List[Dict[str, Any]]:
    # Prefer same top set if present; else all valid M5 non-oil (capped).
    prefer = [s for s in PRIORITY_CANDIDATES if s in valid_m5]
    syms = prefer[:U5_TOP_N] if prefer else valid_m5[:U5_TOP_N]
    books: List[Dict[str, Any]] = []
    for sym in syms:
        for trig in U6_TRIGGERS:
            for k in U6_ATR_K:
                for q in U6_ATR_Q:
                    for ts, rr in U6_TS_RR:
                        qtag = str(q).replace(".", "p")
                        rtag = str(rr).replace(".", "p")
                        cid = (
                            f"{sym}-U6-M5-FADE-{trig.upper()}-K{k}-Q{qtag}"
                            f"-M{U6_MID_LEN}-TS{ts}-RR{rtag}"
                        )
                        books.append(
                            {
                                "symbol": sym,
                                "cell_id": cid,
                                "tf": "M5",
                                "runner": "m5_range_expansion_fade",
                                "params": {
                                    "atr_len": 14,
                                    "atr_pct_k": int(k),
                                    "atr_pct_q": float(q),
                                    "trigger": trig,
                                    "mid_len": U6_MID_LEN,
                                    "z_k": U6_Z_K,
                                    "time_stop_bars": int(ts),
                                    "rr_overlay": float(rr),
                                    "stop_atr_mult": U6_STOP_ATR_MULT,
                                    "side_mode": "both",
                                    "max_per_day": U6_MAX_PER_DAY,
                                    "stop_distance_price": None,
                                    "take_distance_price": None,
                                },
                                "hypothesis": (
                                    f"{sym} M5 range-expansion THEN fade; "
                                    f"≠ always-on mean-rev; oil_mass=0"
                                ),
                            }
                        )
    return books


def _e_is_stats(scanned: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not scanned:
        return {"n": 0}
    vals = np.array([float(r["e_r_is"]) for r in scanned], dtype=np.float64)
    return {
        "n": int(len(vals)),
        "min": float(vals.min()),
        "max": float(vals.max()),
        "median": float(np.median(vals)),
        "p90": float(np.percentile(vals, 90)),
        "n_positive": int(np.sum(vals > 0)),
        "n_ge_floor_0p03": int(np.sum(vals >= E_IS_FLOOR)),
        "gap_to_floor_from_best": float(E_IS_FLOOR - vals.max()) if vals.max() < E_IS_FLOOR else 0.0,
    }


def run_family(
    *,
    family: str,
    experiment: str,
    out_dir: Path,
    books: List[Dict[str, Any]],
    w19: Any,
    mb: Any,
    eur_atr: float,
    structural: Optional[str] = None,
    next_name: str,
    locked_meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    lines_dir = out_dir / "lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    lines_dir.mkdir(parents=True, exist_ok=True)
    scope = {
        "experiment": experiment,
        "family": family,
        "wave": 41,
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "declared_n": len(books),
        "cell_ids": [b["cell_id"] for b in books],
        "structural_blocker": structural,
        "force_fetch": False,
        "locked_grid": locked_meta,
        "success_horizon": SUCCESS_HORIZON,
    }
    scope_path = out_dir / "declared_scope.json"
    write_json(scope_path, scope)

    rows: List[Dict[str, Any]] = []
    if structural:
        for b in books:
            rows.append(
                {
                    "symbol": b["symbol"],
                    "cell_id": b["cell_id"],
                    "family": family,
                    "n_is": 0,
                    "n_oos": 0,
                    "e_r_is": 0.0,
                    "e_r_oos": 0.0,
                    "is_stable_pass": False,
                    "fail_reasons": [structural],
                    "scanned": False,
                    "feasibility_1000": None,
                    "oil_mass": 0.0,
                }
            )
    else:
        for i, book in enumerate(books):
            print(f"  [{i + 1}/{len(books)}] {book['cell_id']}", flush=True)
            try:
                bars, info = load_bars(mb, book["symbol"], book["tf"])
                hid = f"H-W41-{book['cell_id']}-20261209-DRAFT"
                w19.ACTIVE_CANDIDATES[hid] = {
                    "role": f"WAVE41_{experiment}",
                    "symbol_key": book["symbol"],
                    "family": family,
                    "counts_for_stop_line": True,
                    "counts_for_hard_gate": False,
                    "origin": f"wave41: {book['hypothesis']}",
                    "runner": book["runner"],
                    "params": deepcopy(book["params"]),
                    "mechanism": book["hypothesis"],
                }
                res = w19.run_simple_wf(
                    bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
                )
                n_is = int(res.is_fold.n_trades)
                n_oos = int(res.oos_fold.n_trades)
                e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
                e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
                gate = ultra_gate(e_is, e_oos, n_is)
                span = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
                tpd = float(n_oos) / (span * max(1.0 / 3.0, 1e-6))
                stop_px = float((res.params_used or {}).get("stop_distance_price") or 0.0)
                if stop_px <= 0:
                    stop_px = float(eur_atr) if book["symbol"] == "EURUSD" else float(eur_atr) * 10
                crow = a6cost_row(book["symbol"])
                feas = feasibility_1000(
                    book["symbol"],
                    stop_px if stop_px > 0 else 0.0003,
                    float(crow.get("point") or 0.00001),
                    float(crow.get("contract_size") or 100000.0),
                )
                pass_line = bool(gate["pass"] and feas["feasible_1000"])
                if gate["pass"] and not feas["feasible_1000"]:
                    gate = dict(gate)
                    gate["pass"] = False
                    gate["fail_reasons"] = list(gate["fail_reasons"]) + ["feasibility_1000_fail"]
                evidence = {
                    "cell_id": book["cell_id"],
                    "symbol": book["symbol"],
                    "family": family,
                    "n_is": n_is,
                    "n_oos": n_oos,
                    "e_r_is": e_is,
                    "e_r_oos": e_oos,
                    "is_stable": gate,
                    "feasibility_1000": feas,
                    "tpd_oos_measured": tpd,
                    "bars": info,
                    "ENABLE": False,
                    "AllowSend": False,
                    "wave": 41,
                    "experiment": experiment,
                    "oil_mass": 0.0,
                    "params": book["params"],
                }
                ev_path = lines_dir / f"{book['cell_id']}_evidence.json"
                write_json(ev_path, evidence)
                row = {
                    "symbol": book["symbol"],
                    "cell_id": book["cell_id"],
                    "family": family,
                    "n_is": n_is,
                    "n_oos": n_oos,
                    "e_r_is": e_is,
                    "e_r_oos": e_oos,
                    "is_stable_pass": pass_line,
                    "is_ratio": gate["is_ratio"],
                    "oos_keep": gate["oos_keep"],
                    "fail_reasons": gate["fail_reasons"],
                    "tpd_oos_measured": tpd,
                    "feasibility_1000": feas,
                    "scanned": True,
                    "oil_mass": 0.0,
                    "evidence_path": str(ev_path),
                }
                print(
                    f"    {'PASS' if pass_line else 'FAIL'} n_is={n_is} e_is={e_is:.6f} "
                    f"feas={feas['feasible_1000']} reasons={gate['fail_reasons']}",
                    flush=True,
                )
                rows.append(row)
            except Exception as exc:  # noqa: BLE001
                rows.append(
                    {
                        "symbol": book["symbol"],
                        "cell_id": book["cell_id"],
                        "family": family,
                        "n_is": 0,
                        "n_oos": 0,
                        "e_r_is": 0.0,
                        "e_r_oos": 0.0,
                        "is_stable_pass": False,
                        "fail_reasons": [f"{type(exc).__name__}: {exc}"],
                        "scanned": False,
                        "oil_mass": 0.0,
                        "traceback": traceback.format_exc()[-1000:],
                    }
                )
                print(f"    SKIP {exc}", flush=True)

    scanned = [r for r in rows if r.get("scanned")]
    n_scanned_for_stop = len(books) if structural else len(scanned)
    passers = [r for r in scanned if r.get("is_stable_pass")]
    fold_rows, best_x15, fold_note = fold_passers(passers, RNG_SEED + hash(family) % 1000)
    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    success = bool(passers) and n_both > 0
    stop = family_stop(
        declared_n=len(books),
        n_scanned=n_scanned_for_stop,
        n_pass=len(passers),
        n_joint=n_joint,
        n_seal=n_seal,
        best_x15=best_x15,
        next_name=next_name,
        structural=structural,
    )
    if success:
        status = f"{experiment}_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = f"{experiment}_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = f"{experiment}_FAMILY_EXHAUSTED_ZERO"
    else:
        status = f"{experiment}_SCAN_INCOMPLETE"

    slug = family.replace("-", "_")
    summary = {
        "tag": f"WAVE41_{experiment}_SUMMARY",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "success_claim": success,
        "upgrade_shiwan_claim": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
        "gate_n_is_min": HARD_N_IS_ULTRA,
        "family_stop": stop,
        "success_horizon": SUCCESS_HORIZON,
        "screens": {
            "n_declared": len(books),
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "passers": passers,
            "rows": rows,
        },
        "fold": {
            "executed": bool(fold_rows),
            "note": fold_note,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "rows": fold_rows,
            "best_x15": best_x15,
        },
        "headline": {
            "status": status,
            "success_claim": success,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "n_pass": len(passers),
            "best_x15": best_x15,
            "structural_blocker": structural,
        },
        "gates": {
            "line_pass": bool(passers),
            "joint_stress_pass": n_joint > 0,
            "seal_core_pass": n_seal > 0,
            "success_claim": success,
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "oil_mass": 0.0,
            "leverage_is_not_edge": True,
            "force_fetch": False,
        },
        "e_is_distribution": _e_is_stats(scanned),
    }
    handoff = {
        "handoff_id": f"WAVE41-{experiment}-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "status": status,
        "success_claim": success,
        "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
        "n_declared": len(books),
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "best_x15": best_x15,
        "family_stop": stop,
        "structural_blocker": structural,
        "ENABLE": False,
        "oil_mass": 0.0,
    }
    write_json(out_dir / f"wave41_{slug}_summary.json", summary)
    write_json(out_dir / f"wave41_{slug}_handoff.json", handoff)
    write_json(
        out_dir / f"wave41_{slug}_index.json",
        {
            "status": status,
            "success_claim": success,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "declared_scope": str(scope_path),
            "sha256_scope": sha256_file(scope_path),
        },
    )
    print(
        f"WAVE41 {experiment} status={status} scanned={len(scanned)}/{len(books)} "
        f"pass={len(passers)} FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"success_claim={success} ENABLE=false",
        flush=True,
    )
    return summary


def three_day_path_sim(passer: Dict[str, Any], seed: int = RNG_SEED) -> Dict[str, Any]:
    """
    Research-only 3-day path under fixed risk% + cost×1.5 e_r.
    Not fake leverage; hard stop disclosure at ~40% MDD.
    """
    rng = np.random.default_rng(seed)
    e_r = float(min(float(passer.get("e_r_is") or 0.0), float(passer.get("e_r_oos") or 0.0)))
    tpd = max(float(passer.get("tpd_oos_measured") or 1.0), 0.1)
    f = 0.02
    n_paths = 500
    days = 3
    finals = []
    mdds = []
    for _ in range(n_paths):
        eq = 1000.0
        peak = eq
        mdd = 0.0
        stopped = False
        for _d in range(days):
            n_tr = max(1, int(round(tpd)))
            for _t in range(n_tr):
                # Moment-matched: mean e_r, sd≈1 R (unit risk)
                r = float(rng.normal(e_r, 1.0))
                eq = eq * (1.0 + f * r)
                peak = max(peak, eq)
                mdd = max(mdd, (peak - eq) / peak if peak > 0 else 0.0)
                if mdd >= G0_MDD_HARD:
                    stopped = True
                    break
            if stopped:
                break
        finals.append(eq)
        mdds.append(mdd)
    arr_f = np.asarray(finals, dtype=np.float64)
    arr_m = np.asarray(mdds, dtype=np.float64)
    return {
        "cell_id": passer.get("cell_id"),
        "e_r_used": e_r,
        "risk_frac": f,
        "tpd": tpd,
        "n_paths": n_paths,
        "final_p50": float(np.median(arr_f)),
        "final_p10": float(np.percentile(arr_f, 10)),
        "final_p90": float(np.percentile(arr_f, 90)),
        "mdd_p50": float(np.median(arr_m)),
        "mdd_hard": G0_MDD_HARD,
        "frac_hit_mdd_hard": float(np.mean(arr_m >= G0_MDD_HARD)),
        "leverage_is_not_edge": True,
        "note": "expectation≠guarantee; research path only",
    }


def cost_gap_payload(
    results: Dict[str, Any],
    g0: Dict[str, Any],
    cost_atr_rank: List[Dict[str, Any]],
    m1_manifest: Dict[str, Any],
) -> Dict[str, Any]:
    gaps = {}
    for k, v in results.items():
        dist = v.get("e_is_distribution") or {}
        gaps[k] = {
            "best_e_is": dist.get("max"),
            "median_e_is": dist.get("median"),
            "n_positive": dist.get("n_positive"),
            "n_ge_floor": dist.get("n_ge_floor_0p03"),
            "e_is_floor": E_IS_FLOOR,
            "gap_best_to_floor": dist.get("gap_to_floor_from_best"),
            "n_scanned": (v.get("screens") or {}).get("n_scanned"),
            "n_pass": (v.get("screens") or {}).get("n_pass"),
        }
    best_any = None
    for g in gaps.values():
        be = g.get("best_e_is")
        if be is None:
            continue
        best_any = be if best_any is None else max(best_any, be)
    geom_needs_unobserved = bool(best_any is None or best_any < E_IS_FLOOR)
    return {
        "tag": "WAVE41_ULTRASHORT_COST_GAP",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "ULTRASHORT_LINE_PAUSE": True,
        "success_claim": False,
        "m1_cache": {
            "n_ok": m1_manifest.get("n_ok"),
            "broker": m1_manifest.get("broker"),
            "force_fetch_seed_only": True,
            "wave40_reuse": True,
        },
        "G0_geometry_floor_ref": {
            "NOT_A_GATE_PASS": True,
            "sparse_burst_highlight": g0.get("sparse_burst_highlight"),
            "interpretation": g0.get("interpretation"),
        },
        "cost_atr_rank_top": [r for r in cost_atr_rank if r.get("ok")][:8],
        "families": gaps,
        "prior_wave40": {
            "U1_best_e_is": -0.0109,
            "U4_best_e_is": 0.0,
            "note": "dense mean-rev / spread-window still ≤0 after cost×1.5",
        },
        "success_horizon": SUCCESS_HORIZON,
        "interpretation": (
            "Under measured a6cost×1.5, if U5/U6 best e_is still <0.03, then reaching a "
            "materially larger $1000→3-day terminal is geometrically contingent on an "
            "after-cost edge that was NOT observed in the declared sparse-burst grids. "
            "That is not a leverage gap — do not fabricate VS<1 / all-in terminals."
        ),
        "geometry_requires_unobserved_edge": geom_needs_unobserved,
        "three_day_geometry_note": (
            "G0: sparse 2 tpd @ 2% risk needs e_r≈6.5R/trade for 2× in 3 days "
            "(3 tpd ≈4.3R); line floor 0.03 alone is nowhere near that without "
            "huge trade counts. Without observed e_is≥0.03 there is no honest 3-day path."
        ),
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "leverage_is_not_edge": True,
            "force_fetch_on_scan": False,
        },
    }


def main() -> Dict[str, Any]:
    assert_wave41_geometry()
    cost_meta = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave41_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    manifest_path = (
        EVIDENCE_ROOT / "wave40_ultrashort_m1_cache_2026_12_09" / "m1_cache_manifest.json"
    )
    m1_manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}

    # --- G0 first (not a gate pass) ---
    g0 = g0_geometry_floor()
    g0_path = EVIDENCE_ROOT / "wave41_ultrashort_g0_geometry_floor_2026_12_09.json"
    write_json(g0_path, g0)
    print(
        f"WAVE41 G0 geometry floor written (NOT_A_GATE_PASS) → {g0_path}",
        flush=True,
    )

    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    valid_m1, skip_m1 = resolve_valid("M1")
    valid_m5, skip_m5 = resolve_valid("M5")

    # cost/ATR rank on priority ∩ cache
    rank_pool = [s for s in PRIORITY_CANDIDATES if s in valid_m1]
    if not rank_pool:
        rank_pool = list(valid_m1)
    cost_atr = rank_cost_atr(mb, w19, rank_pool, "M1")
    top_ok = [r["symbol"] for r in cost_atr if r.get("ok")][:U5_TOP_N]
    print(f"WAVE41 cost/ATR top={top_ok}", flush=True)
    for r in cost_atr:
        if r.get("ok"):
            print(
                f"  {r['symbol']}: cost/ATR={r['cost_over_atr']:.4f} "
                f"rtc×1.5={r['round_trip_x1p5']:.6g} atr={r['atr_med']:.6g}",
                flush=True,
            )

    books_u5 = build_u5_books(top_ok) if top_ok else []
    books_u6 = build_u6_books(valid_m5)

    declared_lock = {
        "tag": "WAVE41_DECLARED_N_LOCK",
        "ts_hk": now_hk(),
        "G0": {"NOT_A_GATE_PASS": True, "path": str(g0_path)},
        "U5": {
            "family": "m1-impulse-burst",
            "declared_n": len(books_u5),
            "top_symbols_cost_atr": top_ok,
            "cost_atr_rank": cost_atr,
            "triggers": list(U5_TRIGGERS),
            "atr_k": list(U5_ATR_K),
            "atr_q": list(U5_ATR_Q),
            "ts_rr": [list(x) for x in U5_TS_RR],
            "max_per_day": U5_MAX_PER_DAY,
            "cell_ids_head": [b["cell_id"] for b in books_u5[:8]],
            "skip_m1": skip_m1,
        },
        "U6": {
            "family": "m5-range-expansion-fade",
            "declared_n": len(books_u6),
            "symbols": sorted({b["symbol"] for b in books_u6}),
            "triggers": list(U6_TRIGGERS),
            "atr_k": list(U6_ATR_K),
            "atr_q": list(U6_ATR_Q),
            "ts_rr": [list(x) for x in U6_TS_RR],
            "max_per_day": U6_MAX_PER_DAY,
            "cell_ids_head": [b["cell_id"] for b in books_u6[:8]],
            "skip_m5": skip_m5,
        },
        "force_fetch": False,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "success_horizon": SUCCESS_HORIZON,
    }
    lock_path = EVIDENCE_ROOT / "wave41_ultrashort_declared_n_lock_2026_12_09.json"
    write_json(lock_path, declared_lock)
    print(
        f"WAVE41 declared_n locked U5={declared_lock['U5']['declared_n']} "
        f"U6={declared_lock['U6']['declared_n']} force_fetch=false",
        flush=True,
    )

    results: Dict[str, Any] = {}

    # --- U5 ---
    out_u5 = EVIDENCE_ROOT / "wave41_ultrashort_m1_impulse_burst_2026_12_09"
    if not top_ok:
        phantom = [
            {
                "symbol": "EURUSD",
                "cell_id": "EURUSD-U5-M1-NOCACHE-0",
                "tf": "M1",
                "runner": "m1_impulse_burst",
                "params": {},
                "hypothesis": "no M1 top set",
            }
        ]
        results["U5"] = run_family(
            family="m1-impulse-burst",
            experiment="U5_M1_IMPULSE_BURST",
            out_dir=out_u5,
            books=phantom,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            structural="no_m1_top_set_force_fetch_false",
            next_name="open_U6_m5_range_expansion_fade",
            locked_meta={"structural": True},
        )
    else:
        print(f"WAVE41 U5 books n={len(books_u5)} syms={top_ok}", flush=True)
        results["U5"] = run_family(
            family="m1-impulse-burst",
            experiment="U5_M1_IMPULSE_BURST",
            out_dir=out_u5,
            books=books_u5,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            next_name="open_U6_m5_range_expansion_fade",
            locked_meta={
                "triggers": list(U5_TRIGGERS),
                "atr_k": list(U5_ATR_K),
                "atr_q": list(U5_ATR_Q),
                "ts_rr": [list(x) for x in U5_TS_RR],
                "max_per_day": U5_MAX_PER_DAY,
                "top_symbols": top_ok,
            },
        )

    # --- U6 ---
    out_u6 = EVIDENCE_ROOT / "wave41_ultrashort_m5_range_expansion_fade_2026_12_09"
    print(f"WAVE41 U6 books n={len(books_u6)}", flush=True)
    results["U6"] = run_family(
        family="m5-range-expansion-fade",
        experiment="U6_M5_RANGE_EXPANSION_FADE",
        out_dir=out_u6,
        books=books_u6,
        w19=w19,
        mb=mb,
        eur_atr=eur_atr,
        next_name="write_ultrashort_cost_gap_if_exhausted",
        locked_meta={
            "triggers": list(U6_TRIGGERS),
            "atr_k": list(U6_ATR_K),
            "atr_q": list(U6_ATR_Q),
            "ts_rr": [list(x) for x in U6_TS_RR],
            "max_per_day": U6_MAX_PER_DAY,
        },
    )

    # 3-day path sims for any passers
    path_sims = []
    for fam, summ in results.items():
        for p in (summ.get("screens") or {}).get("passers") or []:
            path_sims.append({"family": fam, **three_day_path_sim(p)})
    if path_sims:
        write_json(
            EVIDENCE_ROOT / "wave41_ultrashort_3day_path_sims_2026_12_09.json",
            {
                "tag": "WAVE41_3DAY_PATH_SIMS",
                "ts_hk": now_hk(),
                "RESEARCH_ONLY": True,
                "ENABLE": False,
                "paths": path_sims,
            },
        )

    exhausted = all((results[k].get("family_stop") or {}).get("FAMILY_EXHAUSTED") for k in results)
    any_success = any(v.get("success_claim") for v in results.values())
    rollup = {
        "tag": "WAVE41_ULTRASHORT_ROLLUP",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
        "success_horizon": SUCCESS_HORIZON,
        "G0_path": str(g0_path),
        "G0_NOT_A_GATE_PASS": True,
        "declared_n_lock": str(lock_path),
        "m1_cache_manifest": str(manifest_path) if manifest_path.is_file() else None,
        "cost_atr_top": top_ok,
        "families": {
            k: {
                "status": v.get("status"),
                "success_claim": v.get("success_claim"),
                "FAMILY_EXHAUSTED": (v.get("family_stop") or {}).get("FAMILY_EXHAUSTED"),
                "n_pass": (v.get("screens") or {}).get("n_pass"),
                "n_scanned": (v.get("screens") or {}).get("n_scanned"),
                "n_declared": (v.get("screens") or {}).get("n_declared"),
                "best_x15": (v.get("fold") or {}).get("best_x15"),
                "structural_blocker": (v.get("headline") or {}).get("structural_blocker"),
                "e_is_distribution": v.get("e_is_distribution"),
            }
            for k, v in results.items()
        },
        "ULTRASHORT_LINE_PAUSE": bool(exhausted and not any_success),
        "success_claim_any": any_success,
        "n_3day_path_sims": len(path_sims),
        "cost_overlay": cost_meta,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "leverage_is_not_edge": True,
            "force_fetch": False,
            "oil_mass": 0.0,
        },
    }
    roll_path = EVIDENCE_ROOT / "wave41_ultrashort_rollup_2026_12_09.json"
    write_json(roll_path, rollup)

    if exhausted and not any_success:
        gap = cost_gap_payload(results, g0, cost_atr, m1_manifest)
        gap_path = EVIDENCE_ROOT / "wave41_ultrashort_cost_gap_2026_12_09.json"
        write_json(gap_path, gap)
        print(f"WAVE41 cost gap written {gap_path}", flush=True)

    print(
        f"WAVE41 rollup ULTRASHORT_LINE_PAUSE={rollup['ULTRASHORT_LINE_PAUSE']} "
        f"success_any={any_success} ENABLE=false",
        flush=True,
    )
    return rollup


if __name__ == "__main__":
    main()

"""
RESEARCH_ONLY — Wave40 ultrashort continuation after Wave39 pause.

1) M1 cache must already be seeded (see scripts/wave40_fetch_m1_cache_v1.py).
2) Re-open U1 m1-micro-meanrev with force_fetch=false.
3) NEW U4 spread-aware-scalp (locked spread×a6cost + liquid session grid).
   Does NOT expand/alter U2/U3 declared grids.

Gate: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50; cost×1.5; $1000 feas.
ENABLE=false. AllowSend=false. oil_mass=0. Prod MDD 8% untouched. Leverage ≠ edge.
"""
from __future__ import annotations

import json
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
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    EXPLOSIVE,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    PACK_DEG,
    PACK_FLOOR,
    PACK_RISK,
    PACK_SCALE,
    PACK_TAP,
    PACK_VS,
    UPSTREAM_SCAN,
    calendar_core,
    eval_pack_pair,
    install_a6cost,
    line_daily_er,
    resolve_cache,
)
from a6research.wave39_ultrashort_v1 import (  # noqa: E402
    ACCOUNT_USD,
    HARD_N_IS_ULTRA,
    OIL_EXCLUDED,
    SYMBOLS_CANDIDATE,
    U1_SPECS,
    W33_DEOIL_BEST_X15,
    build_u1_books,
    cost_keys,
    family_stop,
    feasibility_1000,
    fold_passers,
    has_tf_cache,
    load_bars,
    resolve_valid,
    ultra_gate,
)
from a6research.wave40_ultrashort_strats_v1 import (  # noqa: E402
    assert_wave40_geometry,
    register_wave40_ultrashort_runners,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import moment_matched_daily_r  # noqa: E402

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4040
TOP_FOLD = 3
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
# User success horizon (expectation ≠ guarantee): $1000 × ≈3 trading days.
SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "trading_days": 3,
    "clock_hours_alt": 72,
    "primary_eval": "cost_x1p5_path_median_mdd",
    "leverage_is_not_edge": True,
    "note": "Do not fabricate 3-day terminal via all-in leverage / VS<1",
}

# U4 locked grid — NEW declaration; does not touch U2/U3.
# 2 TF × 3 spread_mult × 2 sessions × 2 time_stops = 24 specs / symbol
U4_SESSIONS = [
    ("london_ny", [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
    ("ny_overlap", [12, 13, 14, 15, 16]),
]
U4_SPREAD_MULTS = (0.75, 1.0, 1.25)
U4_TIMEFRAMES = ("M1", "M5")
U4_TIME_STOPS = (4, 8)
U4_DONCHIAN_N = 12
U4_RR = 1.0


def a6cost_row(symbol: str) -> Dict[str, Any]:
    import a6cost

    params = a6cost.load_live_params()
    return next((s for s in (params.get("symbols") or []) if s.get("key") == symbol), {})


def build_u4_books(valid_by_tf: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for tf in U4_TIMEFRAMES:
        for sym in valid_by_tf.get(tf, []):
            crow = a6cost_row(sym)
            point = float(crow.get("point") or 1e-5)
            spread_med = float(crow.get("spread_med_overall") or 0.0)
            if spread_med <= 0:
                continue
            for sm in U4_SPREAD_MULTS:
                for sess_name, hours in U4_SESSIONS:
                    for ts in U4_TIME_STOPS:
                        sm_tag = str(sm).replace(".", "p")
                        cid = (
                            f"{sym}-U4-{tf}-SAS-SM{sm_tag}-{sess_name.upper()}"
                            f"-N{U4_DONCHIAN_N}-TS{ts}-RR{str(U4_RR).replace('.', 'p')}"
                        )
                        books.append(
                            {
                                "symbol": sym,
                                "cell_id": cid,
                                "tf": tf,
                                "runner": "spread_aware_scalp",
                                "params": {
                                    "donchian_n": U4_DONCHIAN_N,
                                    "time_stop_bars": ts,
                                    "rr_overlay": U4_RR,
                                    "atr_len": 14,
                                    "stop_atr_mult": 1.5,
                                    "side_mode": "both",
                                    "max_per_day": 6,
                                    "allow_hours": list(hours),
                                    "session_name": sess_name,
                                    "spread_mult": float(sm),
                                    "spread_med_overall": spread_med,
                                    "point": point,
                                    "stop_distance_price": None,
                                    "take_distance_price": None,
                                },
                                "hypothesis": (
                                    f"{sym} {tf} spread-aware scalp; "
                                    f"spread≤{sm}×a6cost_med; session={sess_name}; oil_mass=0"
                                ),
                            }
                        )
    return books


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
) -> Dict[str, Any]:
    lines_dir = out_dir / "lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    lines_dir.mkdir(parents=True, exist_ok=True)
    scope = {
        "experiment": experiment,
        "family": family,
        "wave": 40,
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
        "u4_locked_grid": {
            "spread_mults": list(U4_SPREAD_MULTS),
            "sessions": [s[0] for s in U4_SESSIONS],
            "timeframes": list(U4_TIMEFRAMES),
            "time_stops": list(U4_TIME_STOPS),
            "donchian_n": U4_DONCHIAN_N,
            "rr": U4_RR,
        }
        if family == "spread-aware-scalp"
        else None,
        "u1_locked_specs_n": len(U1_SPECS) if family == "m1-micro-meanrev" else None,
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
                hid = f"H-W40-{book['cell_id']}-20261209-DRAFT"
                w19.ACTIVE_CANDIDATES[hid] = {
                    "role": f"WAVE40_{experiment}",
                    "symbol_key": book["symbol"],
                    "family": family,
                    "counts_for_stop_line": True,
                    "counts_for_hard_gate": False,
                    "origin": f"wave40: {book['hypothesis']}",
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
                    "wave": 40,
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
        "tag": f"WAVE40_{experiment}_SUMMARY",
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
        "handoff_id": f"WAVE40-{experiment}-DESKTOP",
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
    write_json(out_dir / f"wave40_{slug}_summary.json", summary)
    write_json(out_dir / f"wave40_{slug}_handoff.json", handoff)
    write_json(
        out_dir / f"wave40_{slug}_index.json",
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
        f"WAVE40 {experiment} status={status} scanned={len(scanned)}/{len(books)} "
        f"pass={len(passers)} FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"success_claim={success} ENABLE=false",
        flush=True,
    )
    return summary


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


def cost_gap_payload(results: Dict[str, Any], m1_manifest: Dict[str, Any]) -> Dict[str, Any]:
    """How much e_is is still needed; spread ceiling notes. No fake leverage."""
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
    return {
        "tag": "WAVE40_ULTRASHORT_COST_GAP",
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
        },
        "families": gaps,
        "success_horizon": SUCCESS_HORIZON,
        "interpretation": (
            "Aligned to $1000 × ≈3 trading days (alt 72h clock). "
            "If best_e_is still negative after cost×1.5, the gap is edge < round-trip cost, "
            "not insufficient leverage — no 3-day terminal story without positive edge. "
            "Spread ceiling (U4) tests liquid/narrow-spread windows; if still negative, "
            "need larger per-trade edge or lower effective cost — never VS<1 / all-in leverage."
        ),
        "spread_ceiling_note": (
            f"U4 locked spread_mults={list(U4_SPREAD_MULTS)} × a6cost spread_med_overall; "
            f"sessions={[s[0] for s in U4_SESSIONS]}"
        ),
        "three_day_geometry_note": (
            "Without e_is≥0.03 after cost×1.5 there is no honest path from $1000 to a "
            "materially larger 3-day terminal under fixed-risk sizing."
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
    assert_wave40_geometry()
    cost_meta = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave40_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    manifest_path = (
        EVIDENCE_ROOT / "wave40_ultrashort_m1_cache_2026_12_09" / "m1_cache_manifest.json"
    )
    m1_manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}

    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    results: Dict[str, Any] = {}

    # --- Lock declared scopes before scan ---
    valid_m1, skip_m1 = resolve_valid("M1")
    valid_m5, skip_m5 = resolve_valid("M5")
    books_u1 = build_u1_books(valid_m1) if valid_m1 else []
    books_u4 = build_u4_books({"M1": valid_m1, "M5": valid_m5})
    declared_lock = {
        "tag": "WAVE40_DECLARED_N_LOCK",
        "ts_hk": now_hk(),
        "U1": {
            "family": "m1-micro-meanrev",
            "declared_n": len(books_u1),
            "n_symbols_m1": len(valid_m1),
            "specs_per_symbol": len(U1_SPECS),
            "cell_ids_head": [b["cell_id"] for b in books_u1[:8]],
            "skip_m1": skip_m1,
        },
        "U4": {
            "family": "spread-aware-scalp",
            "declared_n": len(books_u4),
            "n_symbols_m1": len(valid_m1),
            "n_symbols_m5": len(valid_m5),
            "spread_mults": list(U4_SPREAD_MULTS),
            "sessions": [s[0] for s in U4_SESSIONS],
            "timeframes": list(U4_TIMEFRAMES),
            "time_stops": list(U4_TIME_STOPS),
            "cell_ids_head": [b["cell_id"] for b in books_u4[:8]],
        },
        "force_fetch": False,
        "ENABLE": False,
        "AllowSend": False,
    }
    lock_path = EVIDENCE_ROOT / "wave40_ultrashort_declared_n_lock_2026_12_09.json"
    write_json(lock_path, declared_lock)
    print(
        f"WAVE40 declared_n locked U1={declared_lock['U1']['declared_n']} "
        f"U4={declared_lock['U4']['declared_n']} force_fetch=false",
        flush=True,
    )

    # --- U1 ---
    out_u1 = EVIDENCE_ROOT / "wave40_ultrashort_m1_micro_meanrev_2026_12_09"
    if not valid_m1:
        phantom = [
            {
                "symbol": "EURUSD",
                "cell_id": "EURUSD-U1-M1-NOCACHE-0",
                "tf": "M1",
                "runner": "m1_micro_meanrev",
                "params": {},
                "hypothesis": "no M1 cache after Wave40 seed attempt",
            }
        ]
        print(f"WAVE40 U1: still no M1 cache; structural. skipped={skip_m1}", flush=True)
        results["U1"] = run_family(
            family="m1-micro-meanrev",
            experiment="U1_M1_MICRO_MEANREV",
            out_dir=out_u1,
            books=phantom,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            structural="no_m1_cache_force_fetch_false",
            next_name="open_U4_spread_aware_scalp",
        )
    else:
        print(f"WAVE40 U1 books n={len(books_u1)} syms={valid_m1}", flush=True)
        results["U1"] = run_family(
            family="m1-micro-meanrev",
            experiment="U1_M1_MICRO_MEANREV",
            out_dir=out_u1,
            books=books_u1,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            next_name="open_U4_spread_aware_scalp",
        )

    # --- U4 ---
    out_u4 = EVIDENCE_ROOT / "wave40_ultrashort_spread_aware_scalp_2026_12_09"
    print(f"WAVE40 U4 books n={len(books_u4)}", flush=True)
    results["U4"] = run_family(
        family="spread-aware-scalp",
        experiment="U4_SPREAD_AWARE_SCALP",
        out_dir=out_u4,
        books=books_u4,
        w19=w19,
        mb=mb,
        eur_atr=eur_atr,
        next_name="write_ultrashort_cost_gap_if_exhausted",
    )

    exhausted = all((results[k].get("family_stop") or {}).get("FAMILY_EXHAUSTED") for k in results)
    any_success = any(v.get("success_claim") for v in results.values())
    rollup = {
        "tag": "WAVE40_ULTRASHORT_ROLLUP",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
        "success_horizon": SUCCESS_HORIZON,
        "declared_n_lock": str(lock_path),
        "m1_cache_manifest": str(manifest_path) if manifest_path.is_file() else None,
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
        "cost_overlay": cost_meta,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "leverage_is_not_edge": True,
            "force_fetch": False,
            "u2_u3_grids_unchanged": True,
        },
    }
    roll_path = EVIDENCE_ROOT / "wave40_ultrashort_rollup_2026_12_09.json"
    write_json(roll_path, rollup)

    if exhausted and not any_success:
        gap = cost_gap_payload(results, m1_manifest)
        gap_path = EVIDENCE_ROOT / "wave40_ultrashort_cost_gap_2026_12_09.json"
        write_json(gap_path, gap)
        print(f"WAVE40 cost gap written {gap_path}", flush=True)

    print(
        f"WAVE40 rollup ULTRASHORT_LINE_PAUSE={rollup['ULTRASHORT_LINE_PAUSE']} "
        f"success_any={any_success} ENABLE=false",
        flush=True,
    )
    return rollup


if __name__ == "__main__":
    main()

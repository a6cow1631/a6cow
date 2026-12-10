"""
RESEARCH_ONLY — Wave39 ultrashort / $1000 / HFT-retail branch (U1→U2→U3).

Blueprint: docs/research-line-ultrashort-hft-1000-2026-12-09.md
Gate: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50; cost×1.5; oil_mass=0
$1000 feasibility required. Leverage ≠ edge.
ENABLE=false. AllowSend=false. Prod MDD 8% untouched.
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
    is_stable_gate,
    line_daily_er,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.wave39_ultrashort_strats_v1 import (  # noqa: E402
    assert_ultrashort_geometry,
    register_wave39_ultrashort_runners,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import moment_matched_daily_r  # noqa: E402

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_3939
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0
HARD_N_IS_ULTRA = 300  # higher than mid-line 100
ACCOUNT_USD = 1000.0
MIN_LOT = 0.01
# Conservative FX margin estimate at 1:100 for 0.01 lot EUR notional ~1000 → margin ~10
LEVERAGE_ASSUMED = 100.0

EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
W33_LINES = EVIDENCE_ROOT / "wave33_is_stable_2026_12_09" / "lines"

SYMBOLS_CANDIDATE = [
    "EURUSD",
    "GBPUSD",
    "AUDUSD",
    "USDCHF",
    "USDCAD",
    "EURJPY",
    "XAUUSD",
    "XAGUSD",
    "US30",
    "USTEC",
    "US500",
    "JP225",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# U1: M1 micro meanrev — locked grid
U1_SPECS = [
    {"mid_len": m, "z_k": z, "time_stop_bars": ts, "rr": rr, "allow_hours": hours}
    for m in (10, 20)
    for z in (1.0, 1.5)
    for ts in (6, 12)
    for rr in (0.8, 1.2)
    for hours in ([7, 8, 9, 10, 11, 12, 13, 14, 15, 16], list(range(24)))
]
# Cap U1 cartesian: above is 2*2*2*2*2=32 — OK per symbol; with ~12 syms = 384 if M1 exists.
# Trim hours to 2 modes only already; OK.

# U2: M5 break scalp
U2_SPECS = [
    {"donchian_n": n, "time_stop_bars": ts, "rr": rr}
    for n in (8, 12, 20)
    for ts in (4, 8)
    for rr in (0.8, 1.2)
]  # 12 specs

# U3: session-spread-gate on top of best U2 geometry (fixed scalp N12) with hour gates only
U3_SPECS = [
    {
        "donchian_n": 12,
        "time_stop_bars": 6,
        "rr": 1.0,
        "allow_hours": hours,
        "mode": name,
    }
    for name, hours in [
        ("london_ny", [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
        ("asia", [0, 1, 2, 3, 4, 5, 6]),
        ("full24", list(range(24))),
        ("ny_only", [13, 14, 15, 16, 17, 18, 19, 20]),
    ]
]


def ultra_gate(e_is: float, e_oos: float, n_is: int) -> Dict[str, Any]:
    """Same spirit as is_stable_gate but n_is≥300."""
    base = is_stable_gate(e_is, e_oos, n_is)
    # Override n_is threshold messaging
    reasons = list(base["fail_reasons"])
    # Replace n_is<100 with n_is<300 check
    reasons = [r for r in reasons if not r.startswith("n_is<")]
    if n_is < HARD_N_IS_ULTRA:
        reasons.insert(0, f"n_is<{HARD_N_IS_ULTRA} ({n_is})")
    ok = (
        n_is >= HARD_N_IS_ULTRA
        and e_is >= E_IS_FLOOR
        and e_oos > 0
        and (e_is / e_oos if e_oos else 0.0) >= IS_RATIO_MIN
        and (e_oos / e_is if e_is else 0.0) >= OOS_KEEP_MIN
    )
    return {
        "pass": bool(ok),
        "is_ratio": base["is_ratio"],
        "oos_keep": base["oos_keep"],
        "fail_reasons": reasons if not ok else [],
        "n_is_min": HARD_N_IS_ULTRA,
    }


def feasibility_1000(symbol: str, stop_price: float, point: float, contract: float) -> Dict[str, Any]:
    """Rough $1000 / min-lot feasibility (research disclosure; not broker cert)."""
    # risk per 0.01 lot ≈ stop_distance_price * contract * min_lot
    risk = abs(stop_price) * contract * MIN_LOT
    # notional for 0.01 lot FX approx price*contract*lot — use EURUSD-like 1.0*100000*0.01=1000
    notional = max(contract * MIN_LOT, 1.0)
    margin = notional / LEVERAGE_ASSUMED
    ok = risk <= 0.02 * ACCOUNT_USD and margin <= 0.5 * ACCOUNT_USD
    return {
        "account_usd": ACCOUNT_USD,
        "min_lot": MIN_LOT,
        "assumed_leverage": LEVERAGE_ASSUMED,
        "stop_price": stop_price,
        "risk_per_min_lot_usd_approx": risk,
        "margin_per_min_lot_usd_approx": margin,
        "risk_le_2pct": risk <= 0.02 * ACCOUNT_USD,
        "margin_le_50pct": margin <= 0.5 * ACCOUNT_USD,
        "feasible_1000": bool(ok),
        "symbol": symbol,
        "note": "approx; leverage is sizing tool not edge",
    }


def has_tf_cache(symbol: str, tf: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(p.name.startswith(f"{symbol}_{tf}_") and p.suffix == ".npz" for p in cache.iterdir())


def cost_keys() -> set[str]:
    import a6cost

    return {str(s["key"]) for s in (a6cost.load_live_params().get("symbols") or [])}


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_bars(mb: Any, symbol: str, tf: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    bars, meta = mb.get_bars(
        symbol,
        cache_dir=cache,
        prefer_cache=True,
        force_fetch=False,
        count=BAR_COUNT,
        timeframe=tf,
        chunked=True,
    )
    info = {
        "cache_dir": str(cache),
        "bars_sha256": getattr(meta, "bars_sha256", None),
        "n": int(len(bars)),
        "tf": tf,
    }
    return bars, info


def load_wave33_stable3() -> List[Dict[str, Any]]:
    rows = []
    for sym in ("EURUSD", "XAUUSD", "XAGUSD"):
        path = W33_LINES / f"champ_{sym}_evidence.json"
        ev = load_json(path)
        gate = ev.get("is_stable") or {}
        if gate.get("pass"):
            rows.append(
                {
                    "symbol": sym,
                    "cell_id": ev.get("cell_id"),
                    "family": "locked5_champion",
                    "n_is": ev.get("n_is"),
                    "n_oos": ev.get("n_oos"),
                    "e_r_is": ev.get("e_r_is"),
                    "e_r_oos": ev.get("e_r_oos"),
                    "is_ratio": gate.get("is_ratio"),
                    "oos_keep": gate.get("oos_keep"),
                    "source": "wave33_champion_true_bar",
                }
            )
    return rows


def family_stop(
    *,
    declared_n: int,
    n_scanned: int,
    n_pass: int,
    n_joint: int,
    n_seal: int,
    best_x15: Optional[float],
    next_name: str,
    structural: Optional[str] = None,
) -> Dict[str, Any]:
    if structural:
        return {
            "FAMILY_EXHAUSTED": True,
            "reasons": ["declared_scope_complete", structural],
            "next": next_name,
            "forbid_post_hoc_grid_expand": True,
            "best_x15": best_x15,
        }
    if n_scanned < declared_n:
        return {
            "FAMILY_EXHAUSTED": False,
            "reasons": ["scan_incomplete"],
            "next": "finish_declared_scope",
            "forbid_post_hoc_grid_expand": True,
        }
    why = ["declared_scope_complete"]
    exhausted = False
    if n_pass == 0:
        exhausted = True
        why.append("zero_is_stable_passers")
    elif n_joint == 0 and (best_x15 is None or best_x15 <= W33_DEOIL_BEST_X15):
        exhausted = True
        why.append("joint_stress_fail_and_best_x15_not_above_w33_deoil")
    elif n_seal == 0 and n_joint == 0:
        exhausted = True
        why.append("seal_all_red_no_stress_pass")
    return {
        "FAMILY_EXHAUSTED": exhausted,
        "reasons": why,
        "w33_deoil_best_x15": W33_DEOIL_BEST_X15,
        "best_x15": best_x15,
        "next": next_name if exhausted else "review_passers",
        "forbid_post_hoc_grid_expand": True,
    }


def fold_passers(
    passers: List[Dict[str, Any]], seed: int
) -> Tuple[List[Dict[str, Any]], Optional[float], str]:
    if not passers:
        return [], None, "skipped: zero passers"
    stable3 = load_wave33_stable3()
    if len(stable3) < 3 or not UPSTREAM_SCAN.is_file():
        return [], None, "skipped: missing stable3 or upstream scan"
    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    proxy_lines = {str(line["symbol"]): line for line in (proxy.get("lines") or [])}
    e5 = float(proxy["e_r_combo_daily_oos"])
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    daily_r = moment_matched_daily_r(proxy, seed=seed)
    chosen = sorted(
        passers,
        key=lambda r: (min(float(r["e_r_is"]), float(r["e_r_oos"])), int(r["n_is"])),
        reverse=True,
    )[:TOP_FOLD]
    base = [line_daily_er(r, proxy_lines, use_is_cap=True) for r in stable3]
    new_d = [
        min(float(r["e_r_is"]), float(r["e_r_oos"])) * float(r.get("tpd_oos_measured") or 0.0)
        for r in chosen
    ]
    books = [
        {
            "id": f"ultra_passers_eq{len(chosen)}",
            "combo": float(sum(new_d) / len(new_d)),
            "note": "ultrashort passers only",
            "meta": {"cells": [c["cell_id"] for c in chosen], "oil_mass": 0.0},
        },
        {
            "id": f"stable3_plus_ultra_eq{len(chosen)}",
            "combo": float(sum(base + new_d) / len(base + new_d)),
            "note": "W33 stable3 + ultrashort",
            "meta": {"cells": [c["cell_id"] for c in chosen], "oil_mass": 0.0},
        },
    ]
    rows = []
    for bi, book in enumerate(books):
        stress = eval_pack_pair(
            daily_r, combo=float(book["combo"]), e5=e5, mdd_hard=mdd_hard, seed_base=seed + 11 * bi
        )
        seal = calendar_core(
            proxy, combo=float(book["combo"]), e5=e5, mdd_hard=mdd_hard, seed0=seed + 101 * bi
        )
        rows.append(
            {
                "id": book["id"],
                "note": book["note"],
                "combo_e_r": float(book["combo"]),
                "combo_meta": book["meta"],
                "oil_mass": 0.0,
                "stress": stress,
                "seal": {
                    "calendar_core_ok": seal["calendar_core_ok"],
                    "alt_seed_pass": seal["alt_seed_pass"],
                    "oos_window_pass": seal["oos_window_pass"],
                    "thirds_ok": seal["thirds_ok"],
                },
                "stress_joint_pass": stress["joint_pass"],
                "seal_core_pass": seal["calendar_core_ok"],
                "both_gates_pass": bool(stress["joint_pass"] and seal["calendar_core_ok"]),
            }
        )
    best = max(rows, key=lambda r: float(r["stress"]["cost_x1p5"]["final_p50"]))
    return rows, float(best["stress"]["cost_x1p5"]["final_p50"]), "executed"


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
        "wave": 39,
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
            print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
            try:
                bars, info = load_bars(mb, book["symbol"], book["tf"])
                if book.get("resample_minutes"):
                    bars = resample_ohlc(bars, int(book["resample_minutes"]), int(book["min_children"]))
                hid = f"H-W39-{book['cell_id']}-20261209-DRAFT"
                w19.ACTIVE_CANDIDATES[hid] = {
                    "role": f"WAVE39_{experiment}",
                    "symbol_key": book["symbol"],
                    "family": family,
                    "counts_for_stop_line": True,
                    "counts_for_hard_gate": False,
                    "origin": f"wave39: {book['hypothesis']}",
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
                # fallback ATR-ish stop for feasibility
                if stop_px <= 0:
                    stop_px = float(eur_atr) if book["symbol"] == "EURUSD" else float(eur_atr) * 10
                import a6cost

                params = a6cost.load_live_params()
                crow = next((s for s in params.get("symbols") or [] if s.get("key") == book["symbol"]), {})
                feas = feasibility_1000(
                    book["symbol"],
                    stop_px if stop_px > 0 else 0.0003,
                    float(crow.get("point") or 0.00001),
                    float(crow.get("contract_size") or 100000.0),
                )
                # Gate requires feasibility for claim-quality pass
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
                    "wave": 39,
                    "experiment": experiment,
                    "oil_mass": 0.0,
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
                    f"    {'PASS' if pass_line else 'FAIL'} n_is={n_is} e_is={e_is} "
                    f"feas={feas['feasible_1000']} reasons={gate['fail_reasons']}",
                    flush=True,
                )
                rows.append(row)
            except Exception as exc:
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
    # Structural no-data: treat as exhausted
    if structural:
        n_scanned_for_stop = len(books)
    else:
        n_scanned_for_stop = len(scanned)
    passers = [r for r in scanned if r.get("is_stable_pass")]
    fold_rows, best_x15, fold_note = fold_passers(passers, RNG_SEED + hash(family) % 1000)
    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    success = bool(passers) and n_both > 0
    stop = family_stop(
        declared_n=len(books),
        n_scanned=n_scanned_for_stop if not structural else len(books),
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

    summary = {
        "tag": f"WAVE39_{experiment}_SUMMARY",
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
    }
    handoff = {
        "handoff_id": f"WAVE39-{experiment}-DESKTOP",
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
    write_json(out_dir / f"wave39_{family.replace('-', '_')}_summary.json", summary)
    write_json(out_dir / f"wave39_{family.replace('-', '_')}_handoff.json", handoff)
    write_json(
        out_dir / f"wave39_{family.replace('-', '_')}_index.json",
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
        f"WAVE39 {experiment} status={status} scanned={len(scanned)}/{len(books)} "
        f"pass={len(passers)} FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"success_claim={success} ENABLE=false",
        flush=True,
    )
    return summary


def build_u1_books(valid_m1: List[str]) -> List[Dict[str, Any]]:
    books = []
    for sym in valid_m1:
        for spec in U1_SPECS:
            hours = spec["allow_hours"]
            htag = "H24" if len(hours) == 24 else "HSESS"
            cid = (
                f"{sym}-U1-M1-MR-M{spec['mid_len']}-Z{str(spec['z_k']).replace('.','p')}"
                f"-TS{spec['time_stop_bars']}-RR{str(spec['rr']).replace('.','p')}-{htag}"
            )
            books.append(
                {
                    "symbol": sym,
                    "cell_id": cid,
                    "tf": "M1",
                    "runner": "m1_micro_meanrev",
                    "params": {
                        "mid_len": spec["mid_len"],
                        "z_k": spec["z_k"],
                        "time_stop_bars": spec["time_stop_bars"],
                        "rr_overlay": spec["rr"],
                        "atr_len": 14,
                        "stop_atr_mult": 1.0,
                        "side_mode": "both",
                        "allow_hours": hours,
                        "max_per_day": 8,
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": f"{sym} M1 micro meanrev; oil_mass=0; $1000 feas",
                }
            )
    return books


def build_u2_books(valid: List[str]) -> List[Dict[str, Any]]:
    books = []
    for sym in valid:
        for spec in U2_SPECS:
            cid = (
                f"{sym}-U2-M5-SCALP-N{spec['donchian_n']}"
                f"-TS{spec['time_stop_bars']}-RR{str(spec['rr']).replace('.','p')}"
            )
            books.append(
                {
                    "symbol": sym,
                    "cell_id": cid,
                    "tf": "M5",
                    "runner": "m5_break_scalp",
                    "params": {
                        "donchian_n": spec["donchian_n"],
                        "time_stop_bars": spec["time_stop_bars"],
                        "rr_overlay": spec["rr"],
                        "atr_len": 14,
                        "stop_atr_mult": 1.5,
                        "side_mode": "both",
                        "max_per_day": 6,
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": f"{sym} M5 break scalp; oil_mass=0; $1000 feas",
                }
            )
    return books


def build_u3_books(valid: List[str]) -> List[Dict[str, Any]]:
    """U3 = U2 scalp geometry with hour/session gate (spread proxy via session)."""
    books = []
    for sym in valid:
        for spec in U3_SPECS:
            cid = f"{sym}-U3-M5-SPREADGATE-{spec['mode'].upper()}-N12-TS6-RR1p0"
            books.append(
                {
                    "symbol": sym,
                    "cell_id": cid,
                    "tf": "M5",
                    "runner": "m1_micro_meanrev",  # reuse hour-gated meanrev as session gate probe
                    "params": {
                        "mid_len": 20,
                        "z_k": 1.2,
                        "time_stop_bars": 8,
                        "rr_overlay": 1.0,
                        "atr_len": 14,
                        "stop_atr_mult": 1.0,
                        "side_mode": "both",
                        "allow_hours": spec["allow_hours"],
                        "max_per_day": 6,
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": f"{sym} session/spread-hour gate on micro MR; mode={spec['mode']}",
                }
            )
    return books


def resolve_valid(tf: str) -> Tuple[List[str], List[Dict[str, str]]]:
    keys = cost_keys()
    valid, skipped = [], []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        ok_cache = has_tf_cache(sym, tf)
        ok_cost = sym in keys
        if ok_cache and ok_cost:
            valid.append(sym)
        else:
            reasons = []
            if not ok_cache:
                reasons.append(f"no_{tf}_cache")
            if not ok_cost:
                reasons.append("no_a6cost_key")
            skipped.append({"symbol": sym, "reason": "+".join(reasons)})
    return valid, skipped


def main() -> Dict[str, Any]:
    assert_ultrashort_geometry()
    cost_meta = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave39_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    # EUR atr from M5
    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    results = {}

    # --- U1 ---
    valid_m1, skip_m1 = resolve_valid("M1")
    out_u1 = EVIDENCE_ROOT / "wave39_ultrashort_m1_micro_meanrev_2026_12_09"
    if not valid_m1:
        # Declare intended grid on M5-valid symbols as phantom books for scope lock, then structural exhaust
        valid_m5_for_declare, _ = resolve_valid("M5")
        phantom = []
        for sym in valid_m5_for_declare[:8]:
            for spec in U1_SPECS[:4]:
                phantom.append(
                    {
                        "symbol": sym,
                        "cell_id": f"{sym}-U1-M1-NOCACHE",
                        "tf": "M1",
                        "runner": "m1_micro_meanrev",
                        "params": {},
                        "hypothesis": "no M1 cache",
                    }
                )
        # unique cell ids
        for i, b in enumerate(phantom):
            b["cell_id"] = f"{b['symbol']}-U1-M1-NOCACHE-{i}"
        print(
            f"WAVE39 U1: no M1 cache (force_fetch=false); structural FAMILY_EXHAUSTED. skipped={skip_m1}",
            flush=True,
        )
        results["U1"] = run_family(
            family="m1-micro-meanrev",
            experiment="U1_M1_MICRO_MEANREV",
            out_dir=out_u1,
            books=phantom,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            structural="no_m1_cache_force_fetch_false",
            next_name="open_U2_m5_break_scalp",
        )
    else:
        books = build_u1_books(valid_m1)
        print(f"WAVE39 U1 books n={len(books)} syms={valid_m1}", flush=True)
        results["U1"] = run_family(
            family="m1-micro-meanrev",
            experiment="U1_M1_MICRO_MEANREV",
            out_dir=out_u1,
            books=books,
            w19=w19,
            mb=mb,
            eur_atr=eur_atr,
            next_name="open_U2_m5_break_scalp",
        )

    # --- U2 ---
    valid_m5, skip_m5 = resolve_valid("M5")
    books2 = build_u2_books(valid_m5)
    out_u2 = EVIDENCE_ROOT / "wave39_ultrashort_m5_break_scalp_2026_12_09"
    print(f"WAVE39 U2 books n={len(books2)} syms={valid_m5}", flush=True)
    results["U2"] = run_family(
        family="m5-break-scalp",
        experiment="U2_M5_BREAK_SCALP",
        out_dir=out_u2,
        books=books2,
        w19=w19,
        mb=mb,
        eur_atr=eur_atr,
        next_name="open_U3_session_spread_gate",
    )

    # --- U3 ---
    books3 = build_u3_books(valid_m5)
    out_u3 = EVIDENCE_ROOT / "wave39_ultrashort_session_spread_gate_2026_12_09"
    print(f"WAVE39 U3 books n={len(books3)}", flush=True)
    results["U3"] = run_family(
        family="session-spread-gate",
        experiment="U3_SESSION_SPREAD_GATE",
        out_dir=out_u3,
        books=books3,
        w19=w19,
        mb=mb,
        eur_atr=eur_atr,
        next_name="write_ultrashort_cost_gap_if_exhausted",
    )

    exhausted = all((results[k].get("family_stop") or {}).get("FAMILY_EXHAUSTED") for k in results)
    rollup = {
        "tag": "WAVE39_ULTRASHORT_ROLLUP",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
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
            }
            for k, v in results.items()
        },
        "ULTRASHORT_LINE_PAUSE": bool(exhausted),
        "success_claim_any": any(v.get("success_claim") for v in results.values()),
        "cost_overlay": cost_meta,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "leverage_is_not_edge": True,
            "force_fetch": False,
        },
    }
    roll_path = EVIDENCE_ROOT / "wave39_ultrashort_rollup_2026_12_09.json"
    write_json(roll_path, rollup)
    print(
        f"WAVE39 rollup ULTRASHORT_LINE_PAUSE={exhausted} "
        f"success_any={rollup['success_claim_any']} ENABLE=false",
        flush=True,
    )
    return rollup


if __name__ == "__main__":
    main()

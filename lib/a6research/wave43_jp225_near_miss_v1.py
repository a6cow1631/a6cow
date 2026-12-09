"""
RESEARCH_ONLY — Wave43 JP225 U1 near-miss sealed neighborhood.

Center (Wave42 calib knife): JP225-U1-M1-MR-M20-Z1p0-TS12-RR1p2-H24
  e_is≈0.0273 under Demo-calibrated floor; gate e_is≥0.03 unchanged.

Sealed spirit:
  - JP225 + U1/M1 only; force_fetch=false; oil_mass=0
  - Lock declared_n BEFORE any WF run; no post-hoc grid expand
  - One-factor-at-a-time ± around center (params / session / stop-TP)
  - Two cost columns: Demo calib floor (primary) AND a6cost×1.5 (contrast)
  - ENABLE=false; AllowSend=false; no EVENTS; prod 8% untouched

Gate: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50
"""
from __future__ import annotations

import json
import sys
import traceback
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import sha256_file, write_json  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # noqa: E402
    E_IS_FLOOR,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
)
from a6research.wave39_ultrashort_v1 import (  # noqa: E402
    ACCOUNT_USD,
    HARD_N_IS_ULTRA,
    feasibility_1000,
    fold_passers,
    load_bars,
    ultra_gate,
)
from a6research.wave40_ultrashort_strats_v1 import register_wave40_ultrashort_runners  # noqa: E402
from a6research.wave41_ultrashort_v1 import three_day_path_sim  # noqa: E402

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4343
SYMBOL = "JP225"
TF = "M1"
CENTER_CELL_ID = "JP225-U1-M1-MR-M20-Z1p0-TS12-RR1p2-H24"
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave43_jp225_u1_near_miss_2026_12_09"
W42_REEVAL = EVIDENCE_ROOT / "wave42_ultrashort_demo_cost_calib_2026_12_09" / "reeval_summary.json"
W42_ROLLUP = EVIDENCE_ROOT / "wave42_ultrashort_demo_cost_calib_2026_12_09" / "wave42_rollup.json"

SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "trading_days": 3,
    "clock_hours_alt": 72,
    "primary_eval": "calib_demo_floor_path_median_mdd",
    "contrast_eval": "a6cost_x1p5_path_median_mdd",
    "leverage_is_not_edge": True,
    "note": "Do not fabricate 3-day terminal via all-in leverage / VS<1",
}

# --- Sealed neighborhood (declared BEFORE run) ---
H24 = list(range(24))
ASIA = [0, 1, 2, 3, 4, 5, 6, 7, 8]
TOKYO_EXT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
LONDON_NY = [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]

CENTER_PARAMS = {
    "mid_len": 20,
    "z_k": 1.0,
    "time_stop_bars": 12,
    "rr_overlay": 1.2,
    "atr_len": 14,
    "stop_atr_mult": 1.0,
    "side_mode": "both",
    "allow_hours": H24,
    "max_per_day": 8,
    "stop_distance_price": None,
    "take_distance_price": None,
    "session_tag": "H24",
}


def now_hk() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")


def _tag(v: float | int) -> str:
    return str(v).replace(".", "p")


def cell_id_from(params: Dict[str, Any]) -> str:
    sess = params.get("session_tag") or (
        "H24" if len(params.get("allow_hours") or []) == 24 else "HSESS"
    )
    return (
        f"{SYMBOL}-U1-M1-MR-M{params['mid_len']}-Z{_tag(params['z_k'])}"
        f"-TS{params['time_stop_bars']}-RR{_tag(params['rr_overlay'])}"
        f"-SA{_tag(params['stop_atr_mult'])}-{sess}"
    )


def make_book(params: Dict[str, Any], axis: str, note: str) -> Dict[str, Any]:
    p = deepcopy(params)
    cid = cell_id_from(p) if axis != "center" else CENTER_CELL_ID
    # Center keeps Wave40/42 id (no SA tag) for continuity; neighbors get SA tag.
    if axis == "center":
        cid = CENTER_CELL_ID
    return {
        "symbol": SYMBOL,
        "cell_id": cid,
        "tf": TF,
        "runner": "m1_micro_meanrev",
        "axis": axis,
        "params": p,
        "hypothesis": (
            f"JP225 U1 near-miss sealed; axis={axis}; {note}; oil_mass=0; force_fetch=false"
        ),
    }


def build_sealed_neighborhood() -> List[Dict[str, Any]]:
    """One-factor-at-a-time ± around Wave42 JP225 U1 knife. No city-wide expand."""
    books: List[Dict[str, Any]] = []
    books.append(make_book(CENTER_PARAMS, "center", "Wave42 calib knife e_is≈0.0273"))

    # mid_len ±
    for m in (15, 25):
        p = deepcopy(CENTER_PARAMS)
        p["mid_len"] = m
        books.append(make_book(p, "mid_len", f"mid_len={m}"))

    # z_k ±
    for z in (0.8, 1.2):
        p = deepcopy(CENTER_PARAMS)
        p["z_k"] = z
        books.append(make_book(p, "z_k", f"z_k={z}"))

    # time_stop ±
    for ts in (8, 16):
        p = deepcopy(CENTER_PARAMS)
        p["time_stop_bars"] = ts
        books.append(make_book(p, "time_stop_bars", f"TS={ts}"))

    # rr (take/stop) ±
    for rr in (1.0, 1.5):
        p = deepcopy(CENTER_PARAMS)
        p["rr_overlay"] = rr
        books.append(make_book(p, "rr_overlay", f"RR={rr}"))

    # stop_atr_mult ± (止損距離)
    for sa in (0.75, 1.25):
        p = deepcopy(CENTER_PARAMS)
        p["stop_atr_mult"] = sa
        books.append(make_book(p, "stop_atr_mult", f"stop_atr={sa}"))

    # session variants (時段) — keep other params at center
    for sess_name, hours in (
        ("ASIA", ASIA),
        ("TOKYO_EXT", TOKYO_EXT),
        ("LONDON_NY", LONDON_NY),
    ):
        p = deepcopy(CENTER_PARAMS)
        p["allow_hours"] = list(hours)
        p["session_tag"] = sess_name
        books.append(make_book(p, "session", f"session={sess_name}"))

    # Dedup by cell_id (center vs accidental collision)
    seen: set[str] = set()
    out: List[Dict[str, Any]] = []
    for b in books:
        if b["cell_id"] in seen:
            continue
        seen.add(b["cell_id"])
        out.append(b)
    return out


def load_wave42_calib_rows() -> Dict[str, Any]:
    if not W42_REEVAL.is_file():
        raise FileNotFoundError(f"missing Wave42 reeval: {W42_REEVAL}")
    d = json.loads(W42_REEVAL.read_text(encoding="utf-8"))
    return dict(d.get("calib_rows") or {})


def patch_a6cost_calib(calib: Dict[str, Any]) -> Dict[str, Any]:
    """Pin Demo-calibrated floor into a6cost live params (Wave42 method)."""
    import a6cost

    base = deepcopy(a6cost.load_live_params())
    before: Dict[str, Any] = {}
    after: Dict[str, Any] = {}
    by = {s["key"]: s for s in (base.get("symbols") or [])}
    for k, c in calib.items():
        if k in by:
            s = by[k]
            before[k] = {
                "spread_med_overall": s.get("spread_med_overall"),
                "slippage_floor_per_side": s.get("slippage_floor_per_side"),
            }
            sp = float(c["spread_med_overall"])
            slip = float(c["slippage_floor_per_side"])
            s["spread_med_overall"] = sp
            s["spread_p90_overall"] = sp
            s["slippage_floor_per_side"] = slip
            s["commission_standard"] = float(c.get("commission_standard") or 0.0)
            s["slippage_measured"] = {"adverse_price_med": slip}
            s["wave43_calib_source"] = c.get("source")
            s["slippage_is_assumption"] = str(c.get("source") or "").startswith("live_tick")
            after[k] = {
                "spread_med_overall": sp,
                "spread_p90_overall": sp,
                "slippage_floor_per_side": slip,
                "wave43_calib_source": c.get("source"),
            }
        else:
            from a6research.wave33_is_stable_v1 import W32_COST

            w32 = {}
            if W32_COST.is_file():
                w32 = json.loads(W32_COST.read_text(encoding="utf-8"))
            row = (w32.get("cost_rows") or {}).get(k) or {}
            by[k] = {
                "key": k,
                "broker_symbol": row.get("broker_symbol") or f"{k}m",
                "spread_med_overall": float(c["spread_med_overall"]),
                "spread_p90_overall": float(c["spread_med_overall"]),
                "slippage_floor_per_side": float(c["slippage_floor_per_side"]),
                "slippage_measured": {
                    "adverse_price_med": float(c["slippage_floor_per_side"])
                },
                "commission_standard": 0.0,
                "point": float(
                    row.get("point")
                    or (0.01 if k in ("US30", "USTEC", "US500", "JP225") else 1e-5)
                ),
                "contract_size": float(row.get("contract_size") or 1.0),
                "digits": int(row.get("digits") or 2),
                "wave43_calib_source": c.get("source"),
                "slippage_is_assumption": str(c.get("source") or "").startswith("live_tick"),
            }
            after[k] = {
                "spread_med_overall": by[k]["spread_med_overall"],
                "slippage_floor_per_side": by[k]["slippage_floor_per_side"],
                "wave43_calib_source": c.get("source"),
            }
    base["symbols"] = list(by.values())
    base["wave43_note"] = "Demo-calibrated cost floor overlay; RESEARCH_ONLY Wave43"
    a6cost.load_live_params = lambda: base  # type: ignore
    return {"before": before, "after": after}


def a6cost_row(symbol: str) -> Dict[str, Any]:
    import a6cost

    params = a6cost.load_live_params()
    return next((s for s in (params.get("symbols") or []) if s.get("key") == symbol), {})


def run_cell_under_cost(
    *,
    book: Dict[str, Any],
    bars: np.ndarray,
    info: Dict[str, Any],
    w19: Any,
    eur_atr: float,
    cost_label: str,
    cost_stress_mult: float,
) -> Dict[str, Any]:
    hid = f"H-W43-{book['cell_id']}-{cost_label}-20261209-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "WAVE43_JP225_NEAR_MISS",
        "symbol_key": book["symbol"],
        "family": "m1-micro-meanrev",
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": book["hypothesis"],
        "runner": book["runner"],
        "params": deepcopy(book["params"]),
        "mechanism": book["hypothesis"],
        "cost_label": cost_label,
    }
    res = w19.run_simple_wf(
        bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=float(cost_stress_mult)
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
        stop_px = float(eur_atr) * 10
    crow = a6cost_row(book["symbol"])
    feas = feasibility_1000(
        book["symbol"],
        stop_px,
        float(crow.get("point") or 0.01),
        float(crow.get("contract_size") or 1.0),
    )
    pass_line = bool(gate["pass"] and feas["feasible_1000"])
    fail_reasons = list(gate["fail_reasons"])
    if gate["pass"] and not feas["feasible_1000"]:
        pass_line = False
        fail_reasons = fail_reasons + ["feasibility_1000_fail"]
    return {
        "cost_label": cost_label,
        "cost_stress_mult": float(cost_stress_mult),
        "n_is": n_is,
        "n_oos": n_oos,
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "gate_pass": pass_line,
        "is_ratio": gate.get("is_ratio"),
        "oos_keep": gate.get("oos_keep"),
        "fail_reasons": fail_reasons,
        "e_is_ge_0p03": e_is >= E_IS_FLOOR,
        "tpd_oos_measured": tpd,
        "feasibility_1000": feas,
        "bars_n": info.get("n"),
        "bars_sha256": info.get("bars_sha256"),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines_dir = OUT_DIR / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)

    books = build_sealed_neighborhood()
    declared_n = len(books)
    scope = {
        "tag": "WAVE43_JP225_U1_NEAR_MISS_DECLARED_SCOPE",
        "ts_hk_declared": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "symbol": SYMBOL,
        "tf": TF,
        "family": "m1-micro-meanrev",
        "center_cell_id": CENTER_CELL_ID,
        "center_params": CENTER_PARAMS,
        "wave42_knife_e_is_calib": 0.0273,
        "declared_n": declared_n,
        "cell_ids": [b["cell_id"] for b in books],
        "axes": sorted({b["axis"] for b in books}),
        "method": (
            "one-factor-at-a-time ± around Wave42 JP225 U1 knife; "
            "sessions ASIA/TOKYO_EXT/LONDON_NY; no city-wide expand; "
            "e_is floor 0.03 unchanged; forbid_post_hoc_grid_expand"
        ),
        "cost_columns": [
            {
                "label": "calib_demo_floor",
                "primary": True,
                "description": "Wave42 Demo-calibrated a6cost rows; stress_mult=1.0",
            },
            {
                "label": "a6cost_x1p5",
                "primary": False,
                "description": "archived a6cost install; stress_mult=1.5 (Wave40 baseline)",
            },
        ],
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "force_fetch": False,
        "forbid_post_hoc_grid_expand": True,
        "success_horizon": SUCCESS_HORIZON,
        "account_usd_target": ACCOUNT_USD,
    }
    scope_path = OUT_DIR / "declared_scope.json"
    write_json(scope_path, scope)
    print(
        f"WAVE43 DECLARED_N={declared_n} locked BEFORE run; "
        f"sha256={sha256_file(scope_path)}",
        flush=True,
    )
    for i, b in enumerate(books):
        print(f"  scope[{i+1}/{declared_n}] {b['cell_id']} axis={b['axis']}", flush=True)

    # --- Cost installs ---
    cost_meta_a6 = install_a6cost()
    calib = load_wave42_calib_rows()

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave40_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])

    # Load bars once (force_fetch=false)
    bars, info = load_bars(mb, SYMBOL, TF)
    if not info.get("n"):
        raise RuntimeError(f"JP225 M1 cache missing / empty: {info}")
    print(
        f"WAVE43 bars n={info.get('n')} sha={info.get('bars_sha256')} "
        f"cache={info.get('cache_dir')} force_fetch=false",
        flush=True,
    )
    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    rows: List[Dict[str, Any]] = []

    # Column A: a6cost×1.5 (archived install still active)
    print("WAVE43 COL a6cost_x1p5 …", flush=True)
    for i, book in enumerate(books):
        print(f"  [a6x1.5 {i+1}/{declared_n}] {book['cell_id']}", flush=True)
        try:
            col_a6 = run_cell_under_cost(
                book=book,
                bars=bars,
                info=info,
                w19=w19,
                eur_atr=eur_atr,
                cost_label="a6cost_x1p5",
                cost_stress_mult=1.5,
            )
        except Exception as exc:  # noqa: BLE001
            col_a6 = {
                "cost_label": "a6cost_x1p5",
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc()[-1500:],
                "gate_pass": False,
            }
            print(f"    SKIP a6 {exc}", flush=True)
        # stash; calib column filled next
        rows.append(
            {
                "symbol": SYMBOL,
                "cell_id": book["cell_id"],
                "axis": book["axis"],
                "family": "m1-micro-meanrev",
                "params": book["params"],
                "a6cost_x1p5": col_a6,
                "calib_demo_floor": None,
                "scanned": False,
                "oil_mass": 0.0,
            }
        )

    # Column B (primary): Demo calib floor @ stress=1.0
    patch_meta = patch_a6cost_calib(calib)
    print("WAVE43 COL calib_demo_floor (primary) …", flush=True)
    for i, (book, row) in enumerate(zip(books, rows)):
        print(f"  [calib {i+1}/{declared_n}] {book['cell_id']}", flush=True)
        try:
            col_cal = run_cell_under_cost(
                book=book,
                bars=bars,
                info=info,
                w19=w19,
                eur_atr=eur_atr,
                cost_label="calib_demo_floor",
                cost_stress_mult=1.0,
            )
        except Exception as exc:  # noqa: BLE001
            col_cal = {
                "cost_label": "calib_demo_floor",
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc()[-1500:],
                "gate_pass": False,
            }
            print(f"    SKIP calib {exc}", flush=True)
        row["calib_demo_floor"] = col_cal
        row["scanned"] = True
        # Primary metrics = calib column
        primary = col_cal
        row["n_is"] = primary.get("n_is")
        row["n_oos"] = primary.get("n_oos")
        row["e_r_is"] = primary.get("e_r_is")
        row["e_r_oos"] = primary.get("e_r_oos")
        row["is_stable_pass"] = bool(primary.get("gate_pass"))
        row["is_ratio"] = primary.get("is_ratio")
        row["oos_keep"] = primary.get("oos_keep")
        row["fail_reasons"] = primary.get("fail_reasons") or (
            [primary.get("error")] if primary.get("error") else []
        )
        row["tpd_oos_measured"] = primary.get("tpd_oos_measured")
        row["feasibility_1000"] = primary.get("feasibility_1000")
        row["e_is_ge_0p03"] = bool(primary.get("e_is_ge_0p03"))

        evidence = {
            "cell_id": book["cell_id"],
            "symbol": SYMBOL,
            "family": "m1-micro-meanrev",
            "axis": book["axis"],
            "wave": 43,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "params": book["params"],
            "bars": info,
            "cost_columns": {
                "calib_demo_floor": col_cal,
                "a6cost_x1p5": row["a6cost_x1p5"],
            },
            "primary_cost": "calib_demo_floor",
            "gate_primary": {
                "pass": row["is_stable_pass"],
                "fail_reasons": row["fail_reasons"],
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
            },
        }
        ev_path = lines_dir / f"{book['cell_id']}_evidence.json"
        write_json(ev_path, evidence)
        row["evidence_path"] = str(ev_path)
        a6 = row["a6cost_x1p5"] or {}
        print(
            f"    calib e_is={primary.get('e_r_is')} pass={row['is_stable_pass']} "
            f"| a6x1.5 e_is={a6.get('e_r_is')} pass={a6.get('gate_pass')} "
            f"reasons={row['fail_reasons']}",
            flush=True,
        )

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    # also note e_is≥0.03 even if other gate fails (knife lift)
    e_is_ge = [r for r in scanned if r.get("e_is_ge_0p03")]

    fold_rows, best_x15, fold_note = fold_passers(passers, RNG_SEED)
    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])

    path_sims: List[Dict[str, Any]] = []
    if passers:
        for p in passers:
            # primary path under calib metrics
            sim_cal = three_day_path_sim(p, seed=RNG_SEED + 17)
            sim_cal["cost_column"] = "calib_demo_floor"
            # contrast: rebuild passer-like dict from a6 column if present
            a6 = p.get("a6cost_x1p5") or {}
            passer_a6 = {
                "cell_id": p["cell_id"],
                "e_r_is": a6.get("e_r_is") or 0.0,
                "e_r_oos": a6.get("e_r_oos") or 0.0,
                "tpd_oos_measured": a6.get("tpd_oos_measured") or p.get("tpd_oos_measured"),
            }
            sim_a6 = three_day_path_sim(passer_a6, seed=RNG_SEED + 19)
            sim_a6["cost_column"] = "a6cost_x1p5"
            path_sims.append({"cell_id": p["cell_id"], "calib_demo_floor": sim_cal, "a6cost_x1p5": sim_a6})
        write_json(OUT_DIR / "wave43_3day_path_sims.json", {
            "tag": "WAVE43_3DAY_PATH_SIMS",
            "ts_hk": now_hk(),
            "RESEARCH_ONLY": True,
            "ENABLE": False,
            "primary_cost": "calib_demo_floor",
            "contrast_cost": "a6cost_x1p5",
            "sims": path_sims,
            "note": "expectation≠guarantee; sealed passers only",
        })

    success = bool(passers) and n_both > 0
    # Flag: stays true until ≥1 gate pass under measured/calib cost
    any_gate = len(passers) > 0
    flag_infeasible = not any_gate

    best_calib = None
    if scanned:
        best_calib = max(
            scanned,
            key=lambda r: (
                float(r.get("e_r_is") or -999.0),
                int(r.get("n_is") or 0),
            ),
        )

    if success:
        status = "WAVE43_JP225_NEAR_MISS_STRESS_SEAL_PASS"
    elif any_gate and not success:
        status = "WAVE43_JP225_NEAR_MISS_GATE_PASS_FOLD_FAIL"
    else:
        status = "WAVE43_JP225_NEAR_MISS_SEALED_ZERO"

    verdict_zh = (
        "近閘密封後仍唔過；3 日旗維持"
        if flag_infeasible
        else (
            "≥1 本過閘；可談 sealed success_claim"
            if success
            else "≥1 本線閘過但 fold/seal 未齊；success_claim=false"
        )
    )

    summary = {
        "tag": "WAVE43_JP225_U1_NEAR_MISS_SUMMARY",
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
        "success_horizon": SUCCESS_HORIZON,
        "center_cell_id": CENTER_CELL_ID,
        "wave42_knife_e_is_calib": 0.0273,
        "declared_n": declared_n,
        "n_scanned": len(scanned),
        "n_pass_calib_primary": len(passers),
        "n_e_is_ge_0p03_calib": len(e_is_ge),
        "forbid_post_hoc_grid_expand": True,
        "verdict_zh": verdict_zh,
        "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
        "flag_detail": {
            "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
            "reason": (
                "JP225 U1 near-miss sealed neighborhood exhausted under Demo calib floor; "
                "zero gate passes; e_is≥0.03 gate NOT relaxed"
                if flag_infeasible
                else "≥1 sealed neighbor passed line gate under Demo calib floor"
            ),
            "note": "research flag ≠ abandon product line; ≠ ENABLE",
            "e_is_floor_unchanged": E_IS_FLOOR,
            "sealed_only_jp225_u1": True,
        },
        "best_calib_primary": {
            "cell_id": (best_calib or {}).get("cell_id"),
            "axis": (best_calib or {}).get("axis"),
            "e_r_is": (best_calib or {}).get("e_r_is"),
            "e_r_oos": (best_calib or {}).get("e_r_oos"),
            "n_is": (best_calib or {}).get("n_is"),
            "is_ratio": (best_calib or {}).get("is_ratio"),
            "oos_keep": (best_calib or {}).get("oos_keep"),
            "fail_reasons": (best_calib or {}).get("fail_reasons"),
            "gate_pass": (best_calib or {}).get("is_stable_pass"),
            "a6cost_x1p5_e_is": ((best_calib or {}).get("a6cost_x1p5") or {}).get("e_r_is"),
        }
        if best_calib
        else None,
        "screens": {
            "n_declared": declared_n,
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "passers": passers,
            "e_is_ge_0p03": e_is_ge,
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
        "path_sims_n": len(path_sims),
        "a6cost_install": cost_meta_a6,
        "calib_patch": patch_meta,
        "calib_rows_jp225": calib.get("JP225"),
        "bars": info,
        "declared_scope": str(scope_path),
        "sha256_scope": sha256_file(scope_path),
        "gate_line": scope["gate_line"],
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "oil_mass": 0.0,
            "EVENTS_written": False,
            "leverage_is_not_edge": True,
            "force_fetch": False,
            "e_is_floor_unchanged": E_IS_FLOOR,
            "no_citywide_expand": True,
        },
    }
    write_json(OUT_DIR / "wave43_jp225_near_miss_summary.json", summary)
    handoff = {
        "handoff_id": "WAVE43-JP225-NEAR-MISS-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "status": status,
        "success_claim": success,
        "verdict_zh": verdict_zh,
        "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
        "n_declared": declared_n,
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "best_calib_e_is": (best_calib or {}).get("e_r_is"),
        "best_cell_id": (best_calib or {}).get("cell_id"),
        "ENABLE": False,
        "oil_mass": 0.0,
        "forbid_post_hoc_grid_expand": True,
    }
    write_json(OUT_DIR / "wave43_jp225_near_miss_handoff.json", handoff)
    write_json(
        OUT_DIR / "wave43_jp225_near_miss_index.json",
        {
            "status": status,
            "success_claim": success,
            "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "declared_n": declared_n,
            "declared_scope": str(scope_path),
            "sha256_scope": sha256_file(scope_path),
            "verdict_zh": verdict_zh,
        },
    )
    print(
        f"WAVE43 DONE status={status} scanned={len(scanned)}/{declared_n} "
        f"pass={len(passers)} e_is_ge_0p03={len(e_is_ge)} "
        f"flag_infeasible={flag_infeasible} success_claim={success} "
        f"verdict={verdict_zh}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

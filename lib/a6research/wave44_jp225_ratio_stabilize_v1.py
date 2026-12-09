"""
RESEARCH_ONLY — Wave44 JP225 U1 IS/OOS ratio stabilize (3 Wave43 near-miss centers).

Centers (Wave43 calib e_is≥0.03, all failed is_ratio<0.60):
  1) M20-Z0.8-TS12-RR1.2  e_is≈0.0506  is_ratio≈0.327
  2) M20-Z1.0-TS16-RR1.2  e_is≈0.0423  is_ratio≈0.296
  3) M20-Z1.0-TS12-RR1.5  e_is≈0.0401  is_ratio≈0.224

Sealed spirit:
  - ONLY these 3 centers + pre-declared stabilize axes (session / holding / RR /
    entry-exit filter / alt IS·OOS day cuts). No city-wide expand.
  - Lock declared_n BEFORE any WF run; forbid_post_hoc_grid_expand
  - Cost: Demo calib floor (primary) AND a6cost×1.5 (contrast)
  - Gate UNCHANGED: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50
  - ENABLE=false; AllowSend=false; no EVENTS; oil_mass=0; prod 8% untouched
  - No post-hoc is_ratio relaxation; no fake leverage for 3-day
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
from a6research.wave43_jp225_near_miss_v1 import (  # noqa: E402
    a6cost_row,
    load_wave42_calib_rows,
    patch_a6cost_calib,
)

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4444
SYMBOL = "JP225"
TF = "M1"
DEFAULT_IS_FRAC = 2.0 / 3.0
M1_BARS_PER_DAY = 1440
TRIM_DAYS = 10

EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave44_jp225_u1_ratio_stabilize_2026_12_09"
W43_SUMMARY = (
    EVIDENCE_ROOT
    / "wave43_jp225_u1_near_miss_2026_12_09"
    / "wave43_jp225_near_miss_summary.json"
)

SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "trading_days": 3,
    "clock_hours_alt": 72,
    "primary_eval": "calib_demo_floor_path_median_mdd",
    "contrast_eval": "a6cost_x1p5_path_median_mdd",
    "leverage_is_not_edge": True,
    "note": "Do not fabricate 3-day terminal via all-in leverage / VS<1",
}

H24 = list(range(24))
ASIA = [0, 1, 2, 3, 4, 5, 6, 7, 8]
TOKYO_EXT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

# --- Wave43 e_is≥0.03 centers (LOCKED from Wave43 evidence; not re-picked) ---
WAVE43_EIS_CENTERS: List[Dict[str, Any]] = [
    {
        "center_key": "Z0p8",
        "wave43_cell_id": "JP225-U1-M1-MR-M20-Z0p8-TS12-RR1p2-SA1p0-H24",
        "wave43_e_is": 0.05056658480467076,
        "wave43_is_ratio": 0.32660077121059455,
        "params": {
            "mid_len": 20,
            "z_k": 0.8,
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
        },
    },
    {
        "center_key": "TS16",
        "wave43_cell_id": "JP225-U1-M1-MR-M20-Z1p0-TS16-RR1p2-SA1p0-H24",
        "wave43_e_is": 0.04227568697733244,
        "wave43_is_ratio": 0.295568758378171,
        "params": {
            "mid_len": 20,
            "z_k": 1.0,
            "time_stop_bars": 16,
            "rr_overlay": 1.2,
            "atr_len": 14,
            "stop_atr_mult": 1.0,
            "side_mode": "both",
            "allow_hours": H24,
            "max_per_day": 8,
            "stop_distance_price": None,
            "take_distance_price": None,
            "session_tag": "H24",
        },
    },
    {
        "center_key": "RR1p5",
        "wave43_cell_id": "JP225-U1-M1-MR-M20-Z1p0-TS12-RR1p5-SA1p0-H24",
        "wave43_e_is": 0.04008759237136539,
        "wave43_is_ratio": 0.22372132895491575,
        "params": {
            "mid_len": 20,
            "z_k": 1.0,
            "time_stop_bars": 12,
            "rr_overlay": 1.5,
            "atr_len": 14,
            "stop_atr_mult": 1.0,
            "side_mode": "both",
            "allow_hours": H24,
            "max_per_day": 8,
            "stop_distance_price": None,
            "take_distance_price": None,
            "session_tag": "H24",
        },
    },
]

# Pre-declared stabilize axes (locked BEFORE run; no peek-then-edit)
HOLDING_DELTA = (-4, +4)  # time_stop neighbors
RR_DELTA = (-0.2, +0.3)  # rr neighbors (asymmetric to hit discrete grid)
ALT_IS_FRACS = (0.55, 0.70, 0.75)  # alt calendar fraction cuts
# bar-trim modes (calendar day cuts) applied on center baseline only
ALT_TRIM_MODES = ("trim_head_10d", "trim_tail_10d")


def now_hk() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")


def _tag(v: float | int) -> str:
    return str(v).replace(".", "p")


def cell_id_from(
    params: Dict[str, Any],
    *,
    is_frac: float,
    trim_mode: str = "none",
) -> str:
    sess = params.get("session_tag") or (
        "H24" if len(params.get("allow_hours") or []) == 24 else "HSESS"
    )
    side = str(params.get("side_mode") or "both")
    mpd = int(params.get("max_per_day") or 8)
    base = (
        f"{SYMBOL}-U1-M1-MR-M{params['mid_len']}-Z{_tag(params['z_k'])}"
        f"-TS{params['time_stop_bars']}-RR{_tag(params['rr_overlay'])}"
        f"-SA{_tag(params['stop_atr_mult'])}-{sess}"
    )
    filt = ""
    if side != "both" or mpd != 8:
        filt = f"-F{side[0].upper()}{mpd}"
    split = ""
    if abs(float(is_frac) - DEFAULT_IS_FRAC) > 1e-9:
        split = f"-IS{_tag(round(float(is_frac), 2))}"
    if trim_mode and trim_mode != "none":
        split = f"{split}-TR{trim_mode.replace('trim_', '').replace('_', '')}"
    return f"{base}{filt}{split}"


def make_book(
    *,
    center_key: str,
    params: Dict[str, Any],
    axis: str,
    note: str,
    is_frac: float = DEFAULT_IS_FRAC,
    trim_mode: str = "none",
) -> Dict[str, Any]:
    p = deepcopy(params)
    return {
        "symbol": SYMBOL,
        "cell_id": cell_id_from(p, is_frac=is_frac, trim_mode=trim_mode),
        "tf": TF,
        "runner": "m1_micro_meanrev",
        "axis": axis,
        "center_key": center_key,
        "is_frac": float(is_frac),
        "trim_mode": trim_mode,
        "params": p,
        "hypothesis": (
            f"Wave44 JP225 ratio-stabilize; center={center_key}; axis={axis}; "
            f"{note}; is_frac={is_frac}; trim={trim_mode}; oil_mass=0"
        ),
    }


def _rr_neighbors(rr: float) -> List[float]:
    out = []
    for d in RR_DELTA:
        v = round(float(rr) + float(d), 2)
        if v >= 0.8 and abs(v - rr) > 1e-9:
            out.append(v)
    # discrete familiar grid points near center
    for v in (1.0, 1.2, 1.5, 1.8):
        if abs(v - rr) > 1e-9 and v not in out:
            # only keep if within ±0.35 of center
            if abs(v - rr) <= 0.35:
                out.append(v)
    return sorted(set(out))[:2]


def _ts_neighbors(ts: int) -> List[int]:
    out = []
    for d in HOLDING_DELTA:
        v = int(ts) + int(d)
        if v >= 6 and v != ts:
            out.append(v)
    return out[:2]


def build_stabilize_neighborhood() -> List[Dict[str, Any]]:
    """Small sealed grid around 3 Wave43 e_is≥0.03 centers. Declared before run."""
    books: List[Dict[str, Any]] = []
    for cen in WAVE43_EIS_CENTERS:
        ck = cen["center_key"]
        base = deepcopy(cen["params"])

        # 1) center replay (default 2/3 split, no trim)
        books.append(
            make_book(
                center_key=ck,
                params=base,
                axis="center_replay",
                note=f"Wave43 replay e_is≈{cen['wave43_e_is']:.4f} "
                f"is_ratio≈{cen['wave43_is_ratio']:.3f}",
            )
        )

        # 2) session slices (JP-relevant)
        for sess_name, hours in (("ASIA", ASIA), ("TOKYO_EXT", TOKYO_EXT)):
            p = deepcopy(base)
            p["allow_hours"] = list(hours)
            p["session_tag"] = sess_name
            books.append(
                make_book(
                    center_key=ck,
                    params=p,
                    axis="session",
                    note=f"session={sess_name}",
                )
            )

        # 3) holding (time_stop) neighbors
        for ts in _ts_neighbors(int(base["time_stop_bars"])):
            p = deepcopy(base)
            p["time_stop_bars"] = ts
            books.append(
                make_book(
                    center_key=ck,
                    params=p,
                    axis="holding",
                    note=f"TS={ts}",
                )
            )

        # 4) RR neighbors
        for rr in _rr_neighbors(float(base["rr_overlay"])):
            p = deepcopy(base)
            p["rr_overlay"] = rr
            books.append(
                make_book(
                    center_key=ck,
                    params=p,
                    axis="rr",
                    note=f"RR={rr}",
                )
            )

        # 5) entry/exit filters (side / max_per_day)
        p = deepcopy(base)
        p["max_per_day"] = 4
        books.append(
            make_book(
                center_key=ck,
                params=p,
                axis="filter",
                note="max_per_day=4",
            )
        )
        for side in ("long", "short"):
            p = deepcopy(base)
            p["side_mode"] = side
            books.append(
                make_book(
                    center_key=ck,
                    params=p,
                    axis="filter",
                    note=f"side_mode={side}",
                )
            )

        # 6) alt IS/OOS fraction cuts (baseline params only)
        for frac in ALT_IS_FRACS:
            books.append(
                make_book(
                    center_key=ck,
                    params=base,
                    axis="split_frac",
                    note=f"is_frac={frac} (pre-declared alt cut)",
                    is_frac=float(frac),
                )
            )

        # 7) alt calendar day trims (baseline params + default frac)
        for tm in ALT_TRIM_MODES:
            books.append(
                make_book(
                    center_key=ck,
                    params=base,
                    axis="split_trim",
                    note=f"trim={tm} then is_frac={DEFAULT_IS_FRAC}",
                    is_frac=DEFAULT_IS_FRAC,
                    trim_mode=tm,
                )
            )

    # Dedup by (cell_id, is_frac, trim_mode)
    seen: set[Tuple[str, float, str]] = set()
    out: List[Dict[str, Any]] = []
    for b in books:
        key = (b["cell_id"], float(b["is_frac"]), str(b["trim_mode"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(b)
    return out


def apply_trim(bars: np.ndarray, trim_mode: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Pre-declared calendar day trim; does not peek at trade outcomes."""
    n = len(bars)
    cut = int(TRIM_DAYS * M1_BARS_PER_DAY)
    meta: Dict[str, Any] = {
        "trim_mode": trim_mode,
        "trim_days": TRIM_DAYS,
        "bars_before": n,
    }
    if trim_mode == "none" or not trim_mode:
        meta["bars_after"] = n
        return bars, meta
    if n <= cut + 5000:
        meta["bars_after"] = n
        meta["note"] = "trim skipped: bars too short"
        return bars, meta
    if trim_mode == "trim_head_10d":
        out = bars[cut:]
    elif trim_mode == "trim_tail_10d":
        out = bars[: n - cut]
    else:
        raise ValueError(f"unknown trim_mode={trim_mode}")
    meta["bars_after"] = len(out)
    return out, meta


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
    trim_mode = str(book.get("trim_mode") or "none")
    bars_use, trim_meta = apply_trim(bars, trim_mode)
    is_frac = float(book.get("is_frac") or DEFAULT_IS_FRAC)
    hid = f"H-W44-{book['cell_id']}-{cost_label}-20261209-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "WAVE44_JP225_RATIO_STABILIZE",
        "symbol_key": book["symbol"],
        "family": "m1-micro-meanrev",
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": book["hypothesis"],
        "runner": book["runner"],
        "params": deepcopy(book["params"]),
        "mechanism": book["hypothesis"],
        "cost_label": cost_label,
        "is_frac": is_frac,
        "trim_mode": trim_mode,
    }
    res = w19.run_simple_wf(
        bars_use,
        hypothesis_id=hid,
        eur_atr_med=eur_atr,
        is_frac=is_frac,
        cost_stress_mult=float(cost_stress_mult),
    )
    n_is = int(res.is_fold.n_trades)
    n_oos = int(res.oos_fold.n_trades)
    e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
    e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
    gate = ultra_gate(e_is, e_oos, n_is)
    span = max((int(bars_use["time"][-1]) - int(bars_use["time"][0])) / 86400.0, 1e-9)
    tpd = float(n_oos) / (span * max(1.0 - is_frac, 1e-6))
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
        "is_ratio_ge_0p60": (
            gate.get("is_ratio") is not None and float(gate["is_ratio"]) >= IS_RATIO_MIN
        ),
        "tpd_oos_measured": tpd,
        "feasibility_1000": feas,
        "is_frac": is_frac,
        "trim_meta": trim_meta,
        "bars_n": info.get("n"),
        "bars_sha256": info.get("bars_sha256"),
        "bars_used_n": int(len(bars_use)),
    }


def _gap_note(scanned: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Where e_is appears in-sample but fails across-segment stability."""
    rows = []
    for r in scanned:
        e_is = float(r.get("e_r_is") or 0.0)
        ratio = r.get("is_ratio")
        if e_is >= E_IS_FLOOR:
            rows.append(
                {
                    "cell_id": r.get("cell_id"),
                    "center_key": r.get("center_key"),
                    "axis": r.get("axis"),
                    "e_r_is": e_is,
                    "e_r_oos": r.get("e_r_oos"),
                    "is_ratio": ratio,
                    "oos_keep": r.get("oos_keep"),
                    "n_is": r.get("n_is"),
                    "is_frac": r.get("is_frac"),
                    "trim_mode": r.get("trim_mode"),
                    "fail_reasons": r.get("fail_reasons"),
                    "gap": (
                        "IS edge present (e_is≥0.03) but cross-segment unstable "
                        f"(is_ratio={None if ratio is None else round(float(ratio), 3)}<0.60)"
                        if (ratio is None or float(ratio) < IS_RATIO_MIN)
                        else "e_is≥0.03 and is_ratio ok — check other gate"
                    ),
                }
            )
    best_ratio = None
    if scanned:
        with_ratio = [r for r in scanned if r.get("is_ratio") is not None]
        if with_ratio:
            best_ratio = max(with_ratio, key=lambda r: float(r.get("is_ratio") or -999))
    return {
        "n_e_is_ge_0p03_still_unstable": len(rows),
        "unstable_rows": rows,
        "best_is_ratio_cell": {
            "cell_id": (best_ratio or {}).get("cell_id"),
            "is_ratio": (best_ratio or {}).get("is_ratio"),
            "e_r_is": (best_ratio or {}).get("e_r_is"),
            "axis": (best_ratio or {}).get("axis"),
            "center_key": (best_ratio or {}).get("center_key"),
        }
        if best_ratio
        else None,
        "verdict_gap_zh": (
            "樣本內（IS）可出現 e_is≥0.03，但跨段（IS vs OOS）比值不穩："
            "is_ratio 持續 <0.60；閘不放寬。"
        ),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines_dir = OUT_DIR / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)

    books = build_stabilize_neighborhood()
    declared_n = len(books)
    scope = {
        "tag": "WAVE44_JP225_U1_RATIO_STABILIZE_DECLARED_SCOPE",
        "ts_hk_declared": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "symbol": SYMBOL,
        "tf": TF,
        "family": "m1-micro-meanrev",
        "wave43_centers": [
            {
                "center_key": c["center_key"],
                "wave43_cell_id": c["wave43_cell_id"],
                "wave43_e_is": c["wave43_e_is"],
                "wave43_is_ratio": c["wave43_is_ratio"],
                "params": c["params"],
            }
            for c in WAVE43_EIS_CENTERS
        ],
        "declared_n": declared_n,
        "cell_ids": [b["cell_id"] for b in books],
        "axes": sorted({b["axis"] for b in books}),
        "method": (
            "Stabilize IS/OOS around 3 Wave43 e_is≥0.03 cells only; "
            "axes=session/holding/RR/filter/split_frac/split_trim; "
            "e_is floor 0.03 + is_ratio 0.60 UNCHANGED; forbid_post_hoc_grid_expand; "
            "alt cuts pre-declared (no peek-then-edit)"
        ),
        "stabilize_axes_locked": {
            "session": ["ASIA", "TOKYO_EXT"],
            "holding_delta": list(HOLDING_DELTA),
            "rr_delta": list(RR_DELTA),
            "filters": ["max_per_day=4", "side_mode=long", "side_mode=short"],
            "alt_is_fracs": list(ALT_IS_FRACS),
            "alt_trim_modes": list(ALT_TRIM_MODES),
            "default_is_frac": DEFAULT_IS_FRAC,
        },
        "cost_columns": [
            {
                "label": "calib_demo_floor",
                "primary": True,
                "description": "Wave42 Demo-calibrated a6cost rows; stress_mult=1.0",
            },
            {
                "label": "a6cost_x1p5",
                "primary": False,
                "description": "archived a6cost install; stress_mult=1.5",
            },
        ],
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "note": "gates NOT relaxed vs Wave43",
        },
        "force_fetch": False,
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_is_ratio_relax": True,
        "success_horizon": SUCCESS_HORIZON,
        "account_usd_target": ACCOUNT_USD,
        "wave43_summary": str(W43_SUMMARY),
    }
    scope_path = OUT_DIR / "declared_scope.json"
    write_json(scope_path, scope)
    print(
        f"WAVE44 DECLARED_N={declared_n} locked BEFORE run; "
        f"sha256={sha256_file(scope_path)}",
        flush=True,
    )
    for i, b in enumerate(books):
        print(
            f"  scope[{i+1}/{declared_n}] {b['cell_id']} "
            f"center={b['center_key']} axis={b['axis']} "
            f"is_frac={b['is_frac']} trim={b['trim_mode']}",
            flush=True,
        )

    cost_meta_a6 = install_a6cost()
    calib = load_wave42_calib_rows()

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave40_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])

    bars, info = load_bars(mb, SYMBOL, TF)
    if not info.get("n"):
        raise RuntimeError(f"JP225 M1 cache missing / empty: {info}")
    print(
        f"WAVE44 bars n={info.get('n')} sha={info.get('bars_sha256')} "
        f"cache={info.get('cache_dir')} force_fetch=false",
        flush=True,
    )
    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    rows: List[Dict[str, Any]] = []

    print("WAVE44 COL a6cost_x1p5 …", flush=True)
    for i, book in enumerate(books):
        print(
            f"  [a6x1.5 {i+1}/{declared_n}] {book['cell_id']}",
            flush=True,
        )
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
        rows.append(
            {
                "symbol": SYMBOL,
                "cell_id": book["cell_id"],
                "axis": book["axis"],
                "center_key": book["center_key"],
                "is_frac": book["is_frac"],
                "trim_mode": book["trim_mode"],
                "family": "m1-micro-meanrev",
                "params": book["params"],
                "a6cost_x1p5": col_a6,
                "calib_demo_floor": None,
                "scanned": False,
                "oil_mass": 0.0,
            }
        )

    patch_meta = patch_a6cost_calib(calib)
    # retag patch note for wave44
    print("WAVE44 COL calib_demo_floor (primary) …", flush=True)
    for i, (book, row) in enumerate(zip(books, rows)):
        print(
            f"  [calib {i+1}/{declared_n}] {book['cell_id']}",
            flush=True,
        )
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
        row["is_ratio_ge_0p60"] = bool(primary.get("is_ratio_ge_0p60"))

        evidence = {
            "cell_id": book["cell_id"],
            "symbol": SYMBOL,
            "family": "m1-micro-meanrev",
            "axis": book["axis"],
            "center_key": book["center_key"],
            "is_frac": book["is_frac"],
            "trim_mode": book["trim_mode"],
            "wave": 44,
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
                "is_ratio": row["is_ratio"],
                "oos_keep": row["oos_keep"],
            },
        }
        safe_name = book["cell_id"].replace("/", "_")
        ev_path = lines_dir / f"{safe_name}_evidence.json"
        write_json(ev_path, evidence)
        row["evidence_path"] = str(ev_path)
        a6 = row["a6cost_x1p5"] or {}
        print(
            f"    calib e_is={primary.get('e_r_is')} ratio={primary.get('is_ratio')} "
            f"pass={row['is_stable_pass']} | a6x1.5 e_is={a6.get('e_r_is')} "
            f"reasons={row['fail_reasons']}",
            flush=True,
        )

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    e_is_ge = [r for r in scanned if r.get("e_is_ge_0p03")]
    ratio_ge = [r for r in scanned if r.get("is_ratio_ge_0p60")]

    fold_rows, best_x15, fold_note = fold_passers(passers, RNG_SEED)
    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])

    path_sims: List[Dict[str, Any]] = []
    if passers:
        for p in passers:
            sim_cal = three_day_path_sim(p, seed=RNG_SEED + 17)
            sim_cal["cost_column"] = "calib_demo_floor"
            a6 = p.get("a6cost_x1p5") or {}
            passer_a6 = {
                "cell_id": p["cell_id"],
                "e_r_is": a6.get("e_r_is") or 0.0,
                "e_r_oos": a6.get("e_r_oos") or 0.0,
                "tpd_oos_measured": a6.get("tpd_oos_measured") or p.get("tpd_oos_measured"),
            }
            sim_a6 = three_day_path_sim(passer_a6, seed=RNG_SEED + 19)
            sim_a6["cost_column"] = "a6cost_x1p5"
            path_sims.append(
                {
                    "cell_id": p["cell_id"],
                    "calib_demo_floor": sim_cal,
                    "a6cost_x1p5": sim_a6,
                }
            )
        write_json(
            OUT_DIR / "wave44_3day_path_sims.json",
            {
                "tag": "WAVE44_3DAY_PATH_SIMS",
                "ts_hk": now_hk(),
                "RESEARCH_ONLY": True,
                "ENABLE": False,
                "primary_cost": "calib_demo_floor",
                "contrast_cost": "a6cost_x1p5",
                "sims": path_sims,
                "note": "expectation≠guarantee; sealed passers only",
            },
        )

    success = bool(passers) and n_both > 0
    any_gate = len(passers) > 0
    flag_infeasible = not any_gate
    gap = _gap_note(scanned)

    best_calib = None
    if scanned:
        best_calib = max(
            scanned,
            key=lambda r: (
                float(r.get("e_r_is") or -999.0),
                float(r.get("is_ratio") or -999.0),
                int(r.get("n_is") or 0),
            ),
        )
    best_ratio_row = None
    with_ratio = [r for r in scanned if r.get("is_ratio") is not None]
    if with_ratio:
        best_ratio_row = max(with_ratio, key=lambda r: float(r.get("is_ratio") or -999.0))

    if success:
        status = "WAVE44_JP225_RATIO_STABILIZE_STRESS_SEAL_PASS"
    elif any_gate and not success:
        status = "WAVE44_JP225_RATIO_STABILIZE_GATE_PASS_FOLD_FAIL"
    else:
        status = "WAVE44_JP225_RATIO_STABILIZE_SEALED_ZERO"

    verdict_zh = (
        "3 中心穩定化網掃完仍 0 過閘；IS 有邊但跨段不穩；3 日旗維持"
        if flag_infeasible
        else (
            "≥1 本過閘；可談 sealed success_claim"
            if success
            else "≥1 本線閘過但 fold/seal 未齊；success_claim=false"
        )
    )

    summary = {
        "tag": "WAVE44_JP225_U1_RATIO_STABILIZE_SUMMARY",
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
        "wave43_centers": [
            {
                "center_key": c["center_key"],
                "wave43_cell_id": c["wave43_cell_id"],
                "wave43_e_is": c["wave43_e_is"],
                "wave43_is_ratio": c["wave43_is_ratio"],
            }
            for c in WAVE43_EIS_CENTERS
        ],
        "declared_n": declared_n,
        "n_scanned": len(scanned),
        "n_pass_calib_primary": len(passers),
        "n_e_is_ge_0p03_calib": len(e_is_ge),
        "n_is_ratio_ge_0p60_calib": len(ratio_ge),
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_is_ratio_relax": True,
        "verdict_zh": verdict_zh,
        "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
        "flag_detail": {
            "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
            "reason": (
                "JP225 U1 ratio-stabilize sealed grid exhausted under Demo calib floor; "
                "zero gate passes; e_is≥0.03 and is_ratio≥0.60 NOT relaxed"
                if flag_infeasible
                else "≥1 stabilize neighbor passed line gate under Demo calib floor"
            ),
            "note": "research flag ≠ abandon product line; ≠ ENABLE",
            "e_is_floor_unchanged": E_IS_FLOOR,
            "is_ratio_min_unchanged": IS_RATIO_MIN,
            "sealed_only_3_wave43_centers": True,
        },
        "gap_analysis": gap,
        "best_calib_primary": {
            "cell_id": (best_calib or {}).get("cell_id"),
            "center_key": (best_calib or {}).get("center_key"),
            "axis": (best_calib or {}).get("axis"),
            "e_r_is": (best_calib or {}).get("e_r_is"),
            "e_r_oos": (best_calib or {}).get("e_r_oos"),
            "n_is": (best_calib or {}).get("n_is"),
            "is_ratio": (best_calib or {}).get("is_ratio"),
            "oos_keep": (best_calib or {}).get("oos_keep"),
            "is_frac": (best_calib or {}).get("is_frac"),
            "trim_mode": (best_calib or {}).get("trim_mode"),
            "fail_reasons": (best_calib or {}).get("fail_reasons"),
            "gate_pass": (best_calib or {}).get("is_stable_pass"),
            "a6cost_x1p5_e_is": ((best_calib or {}).get("a6cost_x1p5") or {}).get(
                "e_r_is"
            ),
        }
        if best_calib
        else None,
        "best_is_ratio_primary": {
            "cell_id": (best_ratio_row or {}).get("cell_id"),
            "is_ratio": (best_ratio_row or {}).get("is_ratio"),
            "e_r_is": (best_ratio_row or {}).get("e_r_is"),
            "axis": (best_ratio_row or {}).get("axis"),
            "center_key": (best_ratio_row or {}).get("center_key"),
        }
        if best_ratio_row
        else None,
        "screens": {
            "n_declared": declared_n,
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "passers": passers,
            "e_is_ge_0p03": e_is_ge,
            "is_ratio_ge_0p60": ratio_ge,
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
            "is_ratio_min_unchanged": IS_RATIO_MIN,
            "no_citywide_expand": True,
            "forbid_post_hoc_is_ratio_relax": True,
        },
    }
    write_json(OUT_DIR / "wave44_jp225_ratio_stabilize_summary.json", summary)
    handoff = {
        "handoff_id": "WAVE44-JP225-RATIO-STABILIZE-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "status": status,
        "success_claim": success,
        "verdict_zh": verdict_zh,
        "ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST": flag_infeasible,
        "n_declared": declared_n,
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "n_e_is_ge_0p03": len(e_is_ge),
        "best_calib_e_is": (best_calib or {}).get("e_r_is"),
        "best_is_ratio": (best_ratio_row or {}).get("is_ratio"),
        "best_cell_id": (best_calib or {}).get("cell_id"),
        "ENABLE": False,
        "oil_mass": 0.0,
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_is_ratio_relax": True,
        "gap_verdict_zh": gap.get("verdict_gap_zh"),
    }
    write_json(OUT_DIR / "wave44_jp225_ratio_stabilize_handoff.json", handoff)
    write_json(
        OUT_DIR / "wave44_jp225_ratio_stabilize_index.json",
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
            "gap_verdict_zh": gap.get("verdict_gap_zh"),
        },
    )
    write_json(OUT_DIR / "wave44_gap_analysis.json", gap)
    print(
        f"WAVE44 DONE status={status} scanned={len(scanned)}/{declared_n} "
        f"pass={len(passers)} e_is_ge_0p03={len(e_is_ge)} "
        f"is_ratio_ge_0p60={len(ratio_ge)} "
        f"flag_infeasible={flag_infeasible} success_claim={success} "
        f"verdict={verdict_zh}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

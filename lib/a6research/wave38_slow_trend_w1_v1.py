"""
RESEARCH_ONLY — Wave38 Family K slow-trend-w1 (W1 Donchian + D1 MA pullback) true-bar scan.

Upstream: G/H/I FAMILY_EXHAUSTED; geometric-gap-update-ghi; Wave38 pivot (AC-138).

Question: can slow W1 Donchian / D1 MA-pullback (≠ E1 H4/D1 Donchian grid)
mint IS-stable lines and lift the de-oil fold floor above ~19k?

Family K: slow-trend-w1. Oil mass = 0. No oil tilt / scale micro-search.
ENABLE=false. AllowSend=false. Production Portfolio MDD 8% untouched.
Expectation ≠ guarantee. success_claim only if IS-stable ∧ joint stress ∧ seal.
No post-hoc grid expand on G/H/I or E1 Donchian same cells.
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

from a6research.wave23_er_push_v1 import (  # type: ignore  # noqa: E402
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    EXPLOSIVE,
    HARD_N_IS,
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
from a6research.wave34_family_strats_v1 import (  # type: ignore  # noqa: E402
    resample_ohlc,
)
from a6research.wave38_slow_trend_strats_v1 import (  # type: ignore  # noqa: E402
    assert_slow_trend_geometry,
    register_wave38_slow_trend_runners,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3839
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave38_slow_trend_w1_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

SYMBOLS_CANDIDATE: List[str] = [
    "EURUSD",
    "GBPUSD",
    "AUDUSD",
    "NZDUSD",
    "USDCAD",
    "USDCHF",
    "EURJPY",
    "EURGBP",
    "EURCHF",
    "AUDJPY",
    "XAUUSD",
    "XAGUSD",
    "XCUUSD",
    "US30",
    "USTEC",
    "US500",
    "JP225",
    "UK100",
    "HK50",
    "AUS200",
    "BTCUSD",
    "ETHUSD",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# Locked constants (NOT searched). Distinct from E1 H4/D1 Donchian N∈{20,55,100}.
ATR_LEN = 14
STOP_ATR_MULT = 2.0
RR = 2.0

# W1 Donchian: N in weeks ∈ {8,13,20,26}; D1 MA pullback: MA∈{50,100,200} × pb∈{0.5,1.0}
_SPECS_BUILD: List[Dict[str, Any]] = []
for _n in (8, 13, 20, 26):
    _SPECS_BUILD.append(
        {
            "variant": "w1_donchian",
            "runner": "w1_donchian",
            "tf": "W1",
            "minutes": 10080,
            "min_children": 100,
            "donchian_n": int(_n),
            "ma_len": None,
            "pb_atr": None,
            "atr_len": ATR_LEN,
            "time_stop_bars": max(int(_n), 8),
            "rr": RR,
        }
    )
for _ma in (50, 100, 200):
    for _pb in (0.5, 1.0):
        _SPECS_BUILD.append(
            {
                "variant": "d1_ma_pullback",
                "runner": "d1_ma_pullback",
                "tf": "D1",
                "minutes": 1440,
                "min_children": 48,
                "donchian_n": None,
                "ma_len": int(_ma),
                "pb_atr": float(_pb),
                "atr_len": ATR_LEN,
                "time_stop_bars": max(int(_ma) // 4, 10),
                "rr": RR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def _rr_tag(rr: float) -> str:
    return f"{rr:.1f}".replace(".", "p")


def _pb_tag(pb: float) -> str:
    return f"{pb:.1f}".replace(".", "p")


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    if spec["variant"] == "w1_donchian":
        return (
            f"{symbol}-SLOW-W1-DON-N{int(spec['donchian_n'])}"
            f"-TS{int(spec['time_stop_bars'])}-RR{_rr_tag(float(spec['rr']))}"
        )
    return (
        f"{symbol}-SLOW-D1-MAPB-MA{int(spec['ma_len'])}"
        f"-PB{_pb_tag(float(spec['pb_atr']))}"
        f"-TS{int(spec['time_stop_bars'])}-RR{_rr_tag(float(spec['rr']))}"
    )


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


def cost_keys() -> set[str]:
    import a6cost  # installed by install_a6cost()

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        cache_ok = has_m5_cache(sym)
        cost_ok = sym in keys
        if cache_ok and cost_ok:
            valid.append(sym)
        else:
            reasons = []
            if not cache_ok:
                reasons.append("no_m5_cache")
            if not cost_ok:
                reasons.append("no_a6cost_key")
            skipped.append({"symbol": sym, "reason": "+".join(reasons)})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    if set(valid_symbols) & set(OIL_EXCLUDED):
        raise RuntimeError("oil symbol leaked into Wave38 K scan list")
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            cid = cell_id(symbol, spec)
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cid,
                    "family": "slow-trend-w1",
                    "runner": spec["runner"],
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": (
                        {
                            "donchian_n": int(spec["donchian_n"]),
                            "time_stop_bars": int(spec["time_stop_bars"]),
                            "rr_overlay": float(spec["rr"]),
                            "atr_len": int(spec["atr_len"]),
                            "stop_atr_mult": STOP_ATR_MULT,
                            "side_mode": "both",
                            "stop_distance_price": None,
                            "take_distance_price": None,
                        }
                        if spec["variant"] == "w1_donchian"
                        else {
                            "ma_len": int(spec["ma_len"]),
                            "pb_atr": float(spec["pb_atr"]),
                            "time_stop_bars": int(spec["time_stop_bars"]),
                            "rr_overlay": float(spec["rr"]),
                            "atr_len": int(spec["atr_len"]),
                            "stop_atr_mult": STOP_ATR_MULT,
                            "side_mode": "both",
                            "stop_distance_price": None,
                            "take_distance_price": None,
                        }
                    ),
                    "hypothesis": (
                        f"{symbol} W1 Donchian N={spec['donchian_n']}; IS-stable; oil_mass=0"
                        if spec["variant"] == "w1_donchian"
                        else (
                            f"{symbol} D1 MA({spec['ma_len']}) pullback±{spec['pb_atr']}ATR; "
                            "≠E1 Donchian; IS-stable; oil_mass=0"
                        )
                    ),
                }
            )
    return books


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def reason_tags(reasons: List[str]) -> List[str]:
    tags = []
    for reason in reasons:
        if reason.startswith("n_is<"):
            tags.append("n_is")
        elif reason.startswith("e_is<=0"):
            tags.append("e_is_nonpos")
        elif reason.startswith("e_is_knife"):
            tags.append("e_is_knife")
        elif reason.startswith("e_oos<=0"):
            tags.append("e_oos_nonpos")
        elif reason.startswith("IS≪OOS") or reason.startswith("IS<<OOS"):
            tags.append("is_ratio")
        elif reason.startswith("OOS_decay"):
            tags.append("oos_keep")
        else:
            tags.append("other")
    return tags


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
    bars, meta = mb.get_bars(
        symbol,
        cache_dir=cache,
        prefer_cache=True,
        force_fetch=False,
        count=BAR_COUNT,
        timeframe="M5",
        chunked=True,
    )
    info = {
        "cache_dir": str(cache),
        "bars_sha256": getattr(meta, "bars_sha256", None),
        "m5_n": int(len(bars)),
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
    }
    return bars, info


def run_book(w19: Any, mb: Any, book: Dict[str, Any], hid: str, eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    spec = book["spec"]
    try:
        m5, info = load_m5(mb, sym)
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = max(int(spec.get("donchian_n") or 0), int(spec.get("ma_len") or 0), int(spec["atr_len"])) + 40
        if len(bars) < need:
            # Structural TF-history fail: count as scanned (no post-hoc drop / no fetch).
            gate = is_stable_gate(0.0, 0.0, 0)
            evidence = {
                "hypothesis_id": hid,
                "symbol": sym,
                "cell_id": book["cell_id"],
                "family": book["family"],
                "runner": book["runner"],
                "timeframe": book["timeframe"],
                "spec": spec,
                "n_is": 0,
                "n_oos": 0,
                "e_r_is": 0.0,
                "e_r_oos": 0.0,
                "is_stable": gate,
                "bars_n_resampled": int(len(bars)),
                "fail_structural": f"resampled_bars_too_short:{len(bars)}<{need}",
                "cost_stress_mult": 1.5,
                "ENABLE": False,
                "AllowSend": False,
                "kind": "COARSE_WF_SLOW_TREND_W1_IS_STABLE_GATE_NOT_SEALED",
                "wave": 38,
                "experiment": "K_slow_trend_w1",
                "oil_mass": 0.0,
            }
            ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
            ev_sha = write_json(ev_path, evidence)
            return {
                "symbol": sym,
                "cell_id": book["cell_id"],
                "family": book["family"],
                "timeframe": book["timeframe"],
                "variant": spec["variant"],
                "tf_label": spec["tf"],
                "n_is": 0,
                "n_oos": 0,
                "e_r_is": 0.0,
                "e_r_oos": 0.0,
                "is_stable_pass": False,
                "is_ratio": gate["is_ratio"],
                "oos_keep": gate["oos_keep"],
                "fail_reasons": gate["fail_reasons"] + [f"resampled_bars_too_short:{len(bars)}<{need}"],
                "reason_tags": reason_tags(gate["fail_reasons"]) + ["tf_history_short"],
                "bars_n_resampled": int(len(bars)),
                "evidence_path": str(ev_path),
                "evidence_sha256": ev_sha,
                "scanned": True,
                "oil": False,
                "oil_mass": 0.0,
                "source": "wave38_slow_trend_w1_resample_wf",
            }
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=1.5,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        is_frac = float(getattr(res, "is_frac", 2.0 / 3.0))
        span_days = max(
            (int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0,
            1e-9,
        )
        oos_days = span_days * max(1.0 - is_frac, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        evidence = {
            "hypothesis_id": hid,
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": book["timeframe"],
                        "spec": spec,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "bars_n_resampled": int(len(bars)),
            "span_days": span_days,
            "is_frac": is_frac,
            "tpd_oos_measured": tpd_oos,
            "m5": info,
            "cost_stress_mult": 1.5,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "kind": "COARSE_WF_SLOW_TREND_W1_IS_STABLE_GATE_NOT_SEALED",
            "wave": 38,
            "experiment": "K_slow_trend_w1",
            "oil_mass": 0.0,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "variant": spec["variant"],
            "tf_label": spec["tf"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "bars_n_resampled": int(len(bars)),
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave38_slow_trend_w1_resample_wf",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "variant": spec["variant"],
            "tf_label": spec["tf"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave38_slow_trend_w1_resample_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def load_wave33_stable3() -> List[Dict[str, Any]]:
    rows = []
    for sym in ("EURUSD", "XAUUSD", "XAGUSD"):
        path = W33_LINES / f"champ_{sym}_evidence.json"
        ev = load_json(path)
        gate = ev.get("is_stable") or {}
        if not gate.get("pass"):
            continue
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
                "evidence_path": str(path),
                "source": "wave33_champion_true_bar",
            }
        )
    return rows


def fold_rank_key(row: Dict[str, Any]) -> Tuple[float, int]:
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    return (min(e_is, e_oos), int(row.get("n_is") or 0))


def new_daily(row: Dict[str, Any]) -> float:
    e_cap = min(float(row["e_r_is"]), float(row["e_r_oos"]))
    tpd = float(row.get("tpd_oos_measured") or 0.0)
    return e_cap * tpd


def build_fold_books(
    stable3: List[Dict[str, Any]],
    passers: List[Dict[str, Any]],
    proxy_lines: Dict[str, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    base_dailies = [line_daily_er(r, proxy_lines, use_is_cap=True) for r in stable3]
    chosen = sorted(passers, key=fold_rank_key, reverse=True)[:TOP_FOLD]
    books: List[Dict[str, Any]] = []
    new_dailies = [new_daily(r) for r in chosen]
    books.append(
        {
            "id": f"slow_trend_w1_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)),
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "daily_ers": new_dailies,
                "scale": "min(e_is,e_oos)*measured_tpd_oos",
            },
            "note": "IS-capped slow-trend-w1 passers only",
        }
    )
    slot_vals = base_dailies + new_dailies
    books.append(
        {
            "id": f"stable3_plus_slow_trend_w1_eq{len(chosen)}",
            "combo": float(sum(slot_vals) / len(slot_vals)),
            "meta": {
                "kind": "stable3_plus_slow_trend_w1_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
                "scale": "IS-cap daily equal slot",
            },
            "note": "Wave33 stable3 IS-cap plus slow-trend-w1 passers; oil mass 0",
        }
    )
    return books


def disclosure_nonpassers(rows: List[Dict[str, Any]], limit: int = 8) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        if int(row.get("n_is") or 0) < HARD_N_IS:
            continue
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        if e_is <= 0 or e_oos <= 0:
            continue
        is_ratio = float(row.get("is_ratio") or 0.0)
        oos_keep = float(row.get("oos_keep") or 0.0)
        score = min(e_is / E_IS_FLOOR, is_ratio / IS_RATIO_MIN, oos_keep / OOS_KEEP_MIN)
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "symbol": row["symbol"],
                "timeframe": row["timeframe"],
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "fail_reasons": row.get("fail_reasons"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def family_stop(
    *,
    declared_n: int,
    n_scanned: int,
    n_pass: int,
    n_joint: int,
    n_seal: int,
    best_x15: Optional[float],
) -> Dict[str, Any]:
    """§6.1 single-family stop. Declared before run; evaluated after."""
    if n_scanned < declared_n:
        return {
            "FAMILY_EXHAUSTED": False,
            "reasons": ["scan_incomplete"],
            "next": "finish_declared_scope",
            "forbid_post_hoc_grid_expand": True,
        }
    why: List[str] = ["declared_scope_complete"]
    exhausted = False
    if n_pass == 0:
        exhausted = True
        why.append("zero_is_stable_passers")
    elif n_joint == 0 and (best_x15 is None or best_x15 <= W33_DEOIL_BEST_X15):
        exhausted = True
        why.append(
            "joint_stress_fail_and_best_x15_not_above_w33_deoil"
            f"({None if best_x15 is None else round(best_x15, 1)}<={W33_DEOIL_BEST_X15})"
        )
    elif n_seal == 0 and n_joint == 0:
        exhausted = True
        why.append("seal_all_red_no_stress_pass")
    return {
        "FAMILY_EXHAUSTED": exhausted,
        "reasons": why,
        "w33_deoil_best_x15": W33_DEOIL_BEST_X15,
        "best_x15": best_x15,
        "n_seal": n_seal,
        "next": "open_L_edge_landscape_diag" if exhausted else "review_passers_before_next_family",
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_ghi_e1_grid_expand": True,
    }


def write_declared_scope(universe: Dict[str, Any], books: List[Dict[str, Any]]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "K_slow_trend_w1",
        "family": "slow-trend-w1",
        "wave": 38,
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "source_bars": "cached M5 resample W1/D1; force_fetch=false; ≠ E1 H4/D1 Donchian grid",
        "RESEARCH_LINE_PAUSE_lifted": True,
        "upstream_pause_context": {
            "g": "G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO",
            "h": "H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO",
            "i": "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO",
            "geometric_gap": "docs/research-line-geometric-gap-update-ghi-2026-12-09.md",
            "tracker": "AC-138",
        },
        "symbols_candidate_w34_nonoil": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "locked_constants_not_searched": {
            "atr_len": ATR_LEN,
            "stop_atr_mult": STOP_ATR_MULT,
            "rr": RR,
            "not_e1_donchian_h4_d1_n20_55_100": True,
            "w1_donchian_n": [8, 13, 20, 26],
            "d1_ma_pullback": {"ma": [50, 100, 200], "pb_atr": [0.5, 1.0]},
        },
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "n_specs": len(SPECS),
        "gate_line": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "non_oil_primary": True,
        },
        "fold": {
            "rank": "min(e_is,e_oos) then n_is; top 3",
            "plus_w33_stable3": True,
            "process_frozen_w30": {
                "deg": PACK_DEG,
                "tap": PACK_TAP,
                "floor": PACK_FLOOR,
                "risk": PACK_RISK,
                "scale": PACK_SCALE,
                "vol_shrink": PACK_VS,
            },
            "oil_mass": 0.0,
            "no_process_micro_search": True,
        },
        "success_claim_requires": [
            "line_pass",
            "joint_stress_pass",
            "seal_core_pass",
            "oil_mass=0",
        ],
        "family_stop": "plan §6.1; no post-hoc N/MA/pb/symbol add; no G/H/I or E1 same-grid reopen",
        "cell_ids": [b["cell_id"] for b in books],
        "missing_cost_key_means": "not_scanned",
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    assert_slow_trend_geometry()
    if len(SPECS) != 10:
        raise RuntimeError(f"K locked grid must be 10 specs, got {len(SPECS)}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])
    if len(books) != universe["declared_n"]:
        raise RuntimeError("book count != declared_n")
    scope_path = write_declared_scope(universe, books)

    scope = {
        "experiment": "K_slow_trend_w1",
        "family": "slow-trend-w1",
        "not_families": [
            "pullback-trend",
            "donchian-trend-htf-e1",
            "champ-sister",
            "oil-tilt",
        ],
        "timeframes": ["W1", "D1"],
        "source_bars": "cached M5 resample W1/D1; force_fetch=false; distinct from E1 Donchian grid",
        "symbols_valid": list(universe["valid_symbols"]),
        "symbols_skipped": universe["skipped_symbols"],
        "oil_excluded": list(OIL_EXCLUDED),
        "specs": SPECS,
        "n_books_declared": universe["declared_n"],
        "declared_scope_path": str(scope_path),
        "locked_constants_not_searched": {
            "atr_len": ATR_LEN,
            "stop_atr_mult": STOP_ATR_MULT,
            "rr": RR,
            "not_e1_donchian_same_grid": True,
        },
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "stop_rule": "max(2*ATR, atr-matched cost floor)",
        "take_rule": "RR=2.0 * stop",
        "one_trade_per_utc_day": True,
        "side_mode": "both",
        "oil_mass": 0.0,
        "oil_tilt_scale_search": False,
        "process_micro_search": False,
        "fold_only_if_gate_pass": True,
        "fold_rank": "min(e_is,e_oos) then n_is; top 3",
        "forbid_post_hoc_ghi_e1_grid_expand": True,
        "RESEARCH_LINE_PAUSE_lifted": True,
    }

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave38_slow_trend_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_bars = resample_ohlc(eur_m5, 1440, 48)
    eur_atr = float(w19.atr_median(eur_bars))
    print(
        f"EURUSD D1 bars={len(eur_bars)} atr_med={eur_atr:.6g} "
        f"m5_sha={eur_info.get('bars_sha256')}",
        flush=True,
    )

    print(
        f"WAVE38 K slow-trend-w1 books n={len(books)} "
        f"valid_syms={len(universe['valid_symbols'])} skipped={universe['skipped_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        hid = f"H-W38-K-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "WAVE38_K_SLOW_TREND_W1",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave38-k: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, hid, eur_atr)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped = [r for r in rows if not r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_nonpassers(scanned)

    fold_rows: List[Dict[str, Any]] = []
    fold_note = "skipped: zero IS-stable new books"
    stable3: List[Dict[str, Any]] = []
    if passers:
        stable3 = load_wave33_stable3()
        if len(stable3) < 3:
            fold_note = (
                f"skipped: expected 3 Wave33 stable champions, found {len(stable3)}"
            )
        elif not UPSTREAM_SCAN.is_file():
            fold_note = f"skipped: missing upstream scan {UPSTREAM_SCAN}"
        else:
            scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
            proxy = scan["proxy"]
            proxy_lines = {str(line["symbol"]): line for line in (proxy.get("lines") or [])}
            e5 = float(proxy["e_r_combo_daily_oos"])
            mdd_hard = float(EXPLOSIVE["mdd_hard"])
            daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
            fold_books = build_fold_books(stable3, passers, proxy_lines)
            print(f"WAVE38 K fold books n={len(fold_books)}", flush=True)
            for bi, book in enumerate(fold_books):
                stress = eval_pack_pair(
                    daily_r,
                    combo=float(book["combo"]),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed_base=RNG_SEED + 50 + 13 * bi,
                )
                seal = calendar_core(
                    proxy,
                    combo=float(book["combo"]),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed0=RNG_SEED + 700 + 29 * bi,
                )
                both = bool(stress["joint_pass"] and seal["calendar_core_ok"])
                fold_rows.append(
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
                            "thirds_pass_n": seal["thirds_pass_n"],
                            "thirds_ok": seal["thirds_ok"],
                            "discovery_joint": seal["discovery_joint"],
                            "discovery_c15_p50": seal["discovery_c15_p50"],
                            "discovery_gap": seal["discovery_gap"],
                        },
                        "stress_joint_pass": stress["joint_pass"],
                        "seal_core_pass": seal["calendar_core_ok"],
                        "both_gates_pass": both,
                        "process_layer": "frozen_w30_no_micro",
                    }
                )
            fold_note = "executed: frozen W30 process; oil_mass=0; no scale micro-search"

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    success_claim = bool(passers) and n_both > 0
    upgrade_shiwan = bool(success_claim)

    best_fold = None
    best_x15: Optional[float] = None
    if fold_rows:
        best_fold = max(
            fold_rows,
            key=lambda r: (
                1 if r["both_gates_pass"] else 0,
                1 if r["stress_joint_pass"] else 0,
                1 if r["seal_core_pass"] else 0,
                float(r["stress"]["cost_x1p5"]["final_p50"]),
            ),
        )
        best_x15 = float(best_fold["stress"]["cost_x1p5"]["final_p50"])

    stop = family_stop(
        declared_n=universe["declared_n"],
        n_scanned=len(scanned),
        n_pass=len(passers),
        n_joint=n_joint,
        n_seal=n_seal,
        best_x15=best_x15,
    )

    if success_claim:
        status = "K_SLOW_TREND_W1_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = "K_SLOW_TREND_W1_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif passers:
        status = "K_SLOW_TREND_W1_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "K_SLOW_TREND_W1_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "K_SLOW_TREND_W1_SCAN_INCOMPLETE"

    by_spec: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        key = f"{row.get('variant')}-{row.get('tf_label')}"
        bucket = by_spec.setdefault(key, {"scanned": 0, "pass": 0})
        bucket["scanned"] += 1
        if row.get("is_stable_pass"):
            bucket["pass"] += 1

    if passers and best_fold is not None:
        distance_zh = (
            f"slow-trend-w1 穩態新書 {len(passers)}／{len(scanned)}。"
            f"摺入聯合={n_joint} 密封={n_seal} 雙過={n_both}。"
            f"最佳×1.5≈{best_x15:.0f}。"
            + (
                "三閘同時過 → success_claim。"
                if success_claim
                else "未同時過閘 → success_claim=false。唔報十萬。"
            )
        )
    else:
        distance_zh = (
            f"宣告範圍掃完：已掃 {len(scanned)}／宣告 {universe['declared_n']}；"
            f"跑時跳過 {len(skipped)}；IS 穩態新書=0。"
            "冇穩態 passer，所以冇摺入、冇聯合抗壓、冇日曆密封。"
            "success_claim=false。唔報十萬。唔造槓桿數字。"
        )

    summary = {
        "tag": "WAVE38_K_SLOW_TREND_W1_SUMMARY",
        "claim_id": "WAVE38-K-SLOW-TREND-W1-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "six_digit_claim": False,
        "oil_mass": 0.0,
        "n_paths_note": N_PATHS_NOTE,
        "search_scope": scope,
        "family_stop": stop,
        "eur_atr_d1": eur_atr,
        "eur_m5": eur_info,
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
            "by_spec": by_spec,
            "reason_tag_counts": tag_counts,
            "passers": passers,
            "closest_nonpassers_not_admitted": closest,
            "rows": rows,
        },
        "fold": {
            "executed": bool(fold_rows),
            "note": fold_note,
            "stable3_loaded": stable3,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both_gates": n_both,
            "rows": fold_rows,
            "best": best_fold,
        },
        "upstream": {
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §3; Wave38 Family K",
            "tracker": "AC-138",
            "g": {"status": "G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO", "declared_n": 252, "n_pass": 0},
            "h": {"status": "H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO", "declared_n": 168, "n_pass": 0},
            "i": {"status": "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO", "declared_n": 6, "n_pass": 0},
            "wave33": {
                "status": "IS_STABLE_LINES_FOLD_FAIL",
                "deoil_best_x1p5": W33_DEOIL_BEST_X15,
            },
            "RESEARCH_LINE_PAUSE_lifted": True,
        },
        "cost_overlay": cost_meta,
        "headline": {
            "status": status,
            "success_claim": success_claim,
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "n_skipped": len(skipped),
            "fold_executed": bool(fold_rows),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "best_x15": best_x15,
            "distance_summary_zh": distance_zh,
        },
        "gates": {
            "line_pass": bool(passers),
            "joint_stress_pass": n_joint > 0,
            "seal_core_pass": n_seal > 0,
            "oil_mass_zero": True,
            "success_claim": success_claim,
            "upgrade_shiwan_claim": upgrade_shiwan,
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "oil_mass": 0.0,
            "no_oil_tilt_or_scale_search": True,
            "no_fabricated_leverage": True,
            "no_shiwan_without_line_stress_and_seal": True,
            "no_post_hoc_prior_family_grid_expand": True,
        },
        "rng_seed": RNG_SEED,
        "g_demo_snapshot": {
            "note": "status only; research does not ENABLE",
            "account_login": 277892818,
            "server": "Exness-MT5Trial5",
            "planned_end_ts_hk": "2026-12-23 01:37:33",
            "ENABLE": False,
            "AllowSend": False,
        },
    }

    handoff = {
        "handoff_id": "WAVE38-K-SLOW-TREND-W1-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "oil_mass": 0.0,
        "search_scope": scope,
        "family_stop": stop,
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "n_skipped": len(skipped),
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "n_is": r["n_is"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
            }
            for r in passers
        ],
        "closest_nonpassers_not_admitted": closest,
        "fold": {
            "executed": bool(fold_rows),
            "note": fold_note,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_id": None if best_fold is None else best_fold["id"],
            "best_x15": best_x15,
        },
        "distance_summary_zh": distance_zh,
        "gates": summary["gates"],
        "next_experiment": stop.get("next"),
    }

    cal = {
        "tag": "WAVE38_K_SLOW_TREND_W1_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "search_scope": scope,
        "eur_atr_d1": eur_atr,
        "pack_process_frozen": {
            "deg": PACK_DEG,
            "tap": PACK_TAP,
            "floor": PACK_FLOOR,
            "risk": PACK_RISK,
            "scale": PACK_SCALE,
            "vol_shrink": PACK_VS,
            "micro_search": False,
        },
        "rows": rows,
        "closest_nonpassers_not_admitted": closest,
        "fold_rows": fold_rows,
        "cost_overlay": cost_meta,
        "family_stop": stop,
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave38_slow_trend_w1_summary.json"
    hand_path = OUT_DIR / "wave38_slow_trend_w1_handoff.json"
    cal_path = OUT_DIR / "wave38_slow_trend_w1_calibration.json"
    idx_path = OUT_DIR / "wave38_slow_trend_w1_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE38_K_SLOW_TREND_W1_INDEX",
            "ts_hk": summary["ts_hk"],
            "files": {
                "declared_scope": str(scope_path),
                "calibration": str(cal_path),
                "summary": str(sum_path),
                "handoff": str(hand_path),
            },
            "sha256": {
                "declared_scope": sha256_file(scope_path),
                "calibration": sha256_file(cal_path),
                "summary": sha256_file(sum_path),
                "handoff": sha256_file(hand_path),
            },
            "status": status,
            "success_claim": success_claim,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "ENABLE": False,
            "oil_mass": 0.0,
        },
    )
    print(
        f"WAVE38 K status={status} scanned={len(scanned)} pass={len(passers)} "
        f"skipped={len(skipped)} joint={n_joint} seal={n_seal} both={n_both} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"success_claim={success_claim} ENABLE=false oil_mass=0",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

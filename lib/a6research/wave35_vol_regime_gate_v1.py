"""
RESEARCH_ONLY — Wave36 Family F vol-regime-gate on W33 stable3 champions.

Upstream: plan §5 Family F; D fold-fail; E zero IS-stable. AC-136 deep continuation.

Mechanism (frozen before any Family F result):
  - Re-run EURUSD / XAUUSD / XAGUSD W33 stable champions on cached M5 (force_fetch=false).
  - Compute D1 ATR(14) percentile rank vs prior K days (signal day excluded).
  - Keep only trades whose entry day is in the declared regime band.
  - Recompute IS/OOS E_R from filtered trade R stream; same IS-stable gate.
  - Oil mass = 0. No new entry logic. No oil tilt. No scale micro-search.

ENABLE=false. AllowSend=false. success_claim only if line∧stress∧seal.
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
    LOCKED5_HIDS,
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
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3638
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0
IS_FRAC = 2.0 / 3.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave36_vol_regime_gate_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

STABLE3 = ["EURUSD", "XAUUSD", "XAGUSD"]
ATR_LEN = 14

# Locked grid: K ∈ {20,60}; mode ∈ {high_q50, high_q70, low_q30, low_q50}
REGIME_MODES = [
    {"mode": "high_q50", "side": "high", "q": 0.50},
    {"mode": "high_q70", "side": "high", "q": 0.70},
    {"mode": "low_q30", "side": "low", "q": 0.30},
    {"mode": "low_q50", "side": "low", "q": 0.50},
]
K_DAYS = (20, 60)

_SPECS_BUILD: List[Dict[str, Any]] = []
for _k in K_DAYS:
    for _m in REGIME_MODES:
        _SPECS_BUILD.append(
            {
                "k_days": int(_k),
                "mode": _m["mode"],
                "side": _m["side"],
                "q": float(_m["q"]),
                "atr_len": ATR_LEN,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return f"{symbol}-VOLGATE-K{int(spec['k_days'])}-{str(spec['mode']).upper()}"


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir())


def cost_keys() -> set[str]:
    import a6cost

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in STABLE3:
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
            skipped.append({"symbol": sym, "reason": "+".join(reasons) or "unknown"})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cell_id(symbol, spec),
                    "family": "vol-regime-gate",
                    "runner": "vol_regime_gate_champion",
                    "timeframe": "M5",
                    "spec": dict(spec),
                    "hypothesis": (
                        f"{symbol} W33 champ gated by D1 ATR%{spec['mode']} K={spec['k_days']}; "
                        "oil_mass=0"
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
        symbol, cache_dir=cache, prefer_cache=True, force_fetch=False,
        count=BAR_COUNT, timeframe="M5", chunked=True,
    )
    info = {
        "cache_dir": str(cache),
        "bars_sha256": getattr(meta, "bars_sha256", None),
        "m5_n": int(len(bars)),
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
    }
    return bars, info


def _sma(arr: np.ndarray, n: int) -> np.ndarray:
    out = np.full(len(arr), np.nan, dtype=np.float64)
    if n < 1 or len(arr) < n:
        return out
    c = np.cumsum(np.asarray(arr, dtype=np.float64))
    out[n - 1 :] = (c[n - 1 :] - np.concatenate(([0.0], c[:-n]))) / n
    return out


def daily_atr_percentile_on_m5(m5: np.ndarray, atr_len: int, k_days: int) -> np.ndarray:
    """Map each M5 bar → D1 ATR percentile vs prior K days (0..1); NaN if unknown."""
    d1 = resample_ohlc(m5, 1440, 12)
    if len(d1) < k_days + atr_len + 2:
        return np.full(len(m5), np.nan, dtype=np.float64)
    hi, lo, cl = d1["high"], d1["low"], d1["close"]
    prev_c = np.roll(cl, 1)
    prev_c[0] = cl[0]
    tr = np.maximum(hi - lo, np.maximum(np.abs(hi - prev_c), np.abs(lo - prev_c)))
    atr = _sma(tr, atr_len)
    pct = np.full(len(d1), np.nan, dtype=np.float64)
    for i in range(k_days, len(d1)):
        window = atr[i - k_days : i]
        a = atr[i]
        if not np.isfinite(a) or np.any(~np.isfinite(window)):
            continue
        pct[i] = float(np.mean(window <= a))
    # map D1 pct onto M5 by day key
    day_key_d1 = (d1["time"].astype(np.int64) // 86400) * 86400
    pct_by_day = {int(day_key_d1[i]): float(pct[i]) for i in range(len(d1)) if np.isfinite(pct[i])}
    out = np.full(len(m5), np.nan, dtype=np.float64)
    day_key_m5 = (m5["time"].astype(np.int64) // 86400) * 86400
    for i in range(len(m5)):
        v = pct_by_day.get(int(day_key_m5[i]))
        if v is not None:
            out[i] = v
    return out


def regime_mask(pct: np.ndarray, side: str, q: float) -> np.ndarray:
    ok = np.isfinite(pct)
    if side == "high":
        return ok & (pct >= q)
    if side == "low":
        return ok & (pct <= q)
    raise ValueError(f"unknown side {side}")


def trade_stream_champion(w19: Any, bars: np.ndarray, symbol: str, eur_atr: float) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Return list of {entry_i, r_net_stress, entry_ts} plus meta."""
    meta: Dict[str, Any] = {"symbol": symbol}
    if symbol in ("EURUSD", "XAUUSD"):
        lr = w19.run_champion_line(
            bars, symbol_key=symbol, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        meta["method"] = "run_champion_line"
        meta["cell_id"] = (lr.verdict or {}).get("wave15_cell_id")
        meta["ungated_n"] = len(lr.trade_rs or [])
        meta["ungated_e_is"] = float(lr.e_r_is)
        meta["ungated_e_oos"] = float(lr.e_r_oos)
        out = []
        for t in lr.trade_rs or []:
            out.append(
                {
                    "entry_i": int(t.entry_i),
                    "r_net_stress": float(t.r_net_stress),
                    "entry_ts": int(bars["time"][int(t.entry_i)]),
                }
            )
        return out, meta

    # XAGUSD via ACTIVE_CANDIDATES runner + cost-from-params
    hid = LOCKED5_HIDS.get(symbol)
    if not hid or hid not in w19.ACTIVE_CANDIDATES:
        raise KeyError(f"missing ACTIVE_CANDIDATES for {symbol}")
    res = w19.run_simple_wf(
        bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
    )
    params = deepcopy(res.params_used)
    cand = w19.ACTIVE_CANDIDATES[hid]
    runner = w19.RUNNERS[cand["runner"]]
    raw = runner(bars, params)
    pin = params.get("_wave19_cost_pin") or {}
    cost_stress = float(pin.get("cost_rt_stress_scaled") or 0.0)
    out = []
    for t in raw:
        stop = float(t.stop_distance) if float(t.stop_distance) > 0 else 1e-12
        r_gross = float(t.side) * (float(t.exit_px) - float(t.entry_px)) / stop
        r_net = r_gross - (cost_stress / stop)
        out.append(
            {
                "entry_i": int(t.entry_i),
                "r_net_stress": float(r_net),
                "entry_ts": int(bars["time"][int(t.entry_i)]),
            }
        )
    meta["method"] = "active_candidate_runner_filtered"
    meta["cell_id"] = hid
    meta["ungated_n"] = len(out)
    meta["ungated_e_is"] = float(res.is_fold.metrics.e_r_net_stress or 0.0)
    meta["ungated_e_oos"] = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
    return out, meta


def split_is_oos(trades: List[Dict[str, Any]], bars: np.ndarray, is_frac: float = IS_FRAC):
    if not len(bars):
        return [], []
    t0 = int(bars["time"][0])
    t1 = int(bars["time"][-1])
    t_cut = t0 + (t1 - t0) * is_frac
    is_t = [t for t in trades if int(t["entry_ts"]) < t_cut]
    oos_t = [t for t in trades if int(t["entry_ts"]) >= t_cut]
    return is_t, oos_t


def mean_r(trades: List[Dict[str, Any]]) -> float:
    if not trades:
        return 0.0
    return float(np.mean([t["r_net_stress"] for t in trades]))


def run_book(w19: Any, mb: Any, book: Dict[str, Any], eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    spec = book["spec"]
    try:
        m5, info = load_m5(mb, sym)
        trades, champ_meta = trade_stream_champion(w19, m5, sym, eur_atr)
        pct = daily_atr_percentile_on_m5(m5, int(spec["atr_len"]), int(spec["k_days"]))
        mask = regime_mask(pct, str(spec["side"]), float(spec["q"]))
        kept = [t for t in trades if 0 <= int(t["entry_i"]) < len(mask) and bool(mask[int(t["entry_i"])])]
        is_t, oos_t = split_is_oos(kept, m5)
        n_is = len(is_t)
        n_oos = len(oos_t)
        e_is = mean_r(is_t)
        e_oos = mean_r(oos_t)
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max((int(m5["time"][-1]) - int(m5["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        evidence = {
            "hypothesis_id": f"H-W36-F-{book['cell_id']}-20261209-DRAFT",
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": "M5",
            "spec": spec,
            "champion_meta": champ_meta,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "ungated_n": champ_meta.get("ungated_n"),
            "kept_n": len(kept),
            "span_days": span_days,
            "is_frac": IS_FRAC,
            "tpd_oos_measured": tpd_oos,
            "m5": info,
            "cost_stress_mult": 1.5,
            "ENABLE": False,
            "AllowSend": False,
            "kind": "VOL_REGIME_GATE_ON_W33_STABLE3_NOT_SEALED",
            "wave": 36,
            "experiment": "F_vol_regime_gate",
            "oil_mass": 0.0,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": "M5",
            "mode": spec["mode"],
            "k_days": int(spec["k_days"]),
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
            "kept_n": len(kept),
            "ungated_n": champ_meta.get("ungated_n"),
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave36_vol_regime_gate_champion",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": "M5",
            "mode": spec["mode"],
            "k_days": int(spec["k_days"]),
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
            "source": "wave36_vol_regime_gate_champion",
            "traceback": traceback.format_exc()[-1500:],
        }


def load_wave33_stable3() -> List[Dict[str, Any]]:
    rows = []
    for sym in STABLE3:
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
    return (
        min(float(row.get("e_r_is") or 0.0), float(row.get("e_r_oos") or 0.0)),
        int(row.get("n_is") or 0),
    )


def new_daily(row: Dict[str, Any]) -> float:
    return min(float(row["e_r_is"]), float(row["e_r_oos"])) * float(row.get("tpd_oos_measured") or 0.0)


def build_fold_books(stable3, passers, proxy_lines) -> List[Dict[str, Any]]:
    base_dailies = [line_daily_er(r, proxy_lines, use_is_cap=True) for r in stable3]
    chosen = sorted(passers, key=fold_rank_key, reverse=True)[:TOP_FOLD]
    new_dailies = [new_daily(r) for r in chosen]
    return [
        {
            "id": f"volgate_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)),
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "daily_ers": new_dailies,
            },
            "note": "IS-capped vol-regime-gate passers only",
        },
        {
            "id": f"stable3_plus_volgate_eq{len(chosen)}",
            "combo": float(sum(base_dailies + new_dailies) / len(base_dailies + new_dailies)),
            "meta": {
                "kind": "stable3_plus_volgate_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
            },
            "note": "Wave33 stable3 IS-cap plus volgate passers; oil mass 0",
        },
    ]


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
        score = min(
            e_is / E_IS_FLOOR,
            float(row.get("is_ratio") or 0.0) / IS_RATIO_MIN,
            float(row.get("oos_keep") or 0.0) / OOS_KEEP_MIN,
        )
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "symbol": row["symbol"],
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


def family_stop(*, declared_n, n_scanned, n_pass, n_joint, n_seal, best_x15) -> Dict[str, Any]:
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
        "next": "research_line_pause_or_geometric_gap_update" if exhausted else "review_passers",
        "forbid_post_hoc_grid_expand": True,
    }


def write_declared_scope(universe, books) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "F_vol_regime_gate",
        "family": "vol-regime-gate",
        "wave": 36,
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "source_bars": "cached M5; D1 ATR percentile; force_fetch=false",
        "upstream_d": {"status": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL", "declared_n": 189, "n_pass": 2},
        "upstream_e": {"status": "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_ZERO", "declared_n": 252, "n_pass": 0},
        "symbols_stable3": list(STABLE3),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "locked_constants_not_searched": {
            "base_lines": "W33 stable3 champions only",
            "atr_len": ATR_LEN,
            "is_frac": IS_FRAC,
            "no_new_entry_logic": True,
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
        },
        "success_claim_requires": ["line_pass", "joint_stress_pass", "seal_core_pass", "oil_mass=0"],
        "family_stop": "plan §6.1; no post-hoc K/mode/symbol add; no D/E reopen",
        "cell_ids": [b["cell_id"] for b in books],
        "missing_cost_key_means": "not_scanned",
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    if len(SPECS) != 8:
        raise RuntimeError(f"F locked grid must be 8 specs, got {len(SPECS)}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])
    if len(books) != universe["declared_n"]:
        raise RuntimeError("book count != declared_n")
    scope_path = write_declared_scope(universe, books)

    scope = {
        "experiment": "F_vol_regime_gate",
        "family": "vol-regime-gate",
        "symbols_valid": list(universe["valid_symbols"]),
        "symbols_skipped": universe["skipped_symbols"],
        "specs": SPECS,
        "n_books_declared": universe["declared_n"],
        "declared_scope_path": str(scope_path),
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "oil_mass": 0.0,
        "forbid_post_hoc_d_e_grid_expand": True,
    }

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_atr = float(w19.atr_median(eur_m5))
    print(f"EURUSD M5 atr_med={eur_atr:.6g} m5_sha={eur_info.get('bars_sha256')}", flush=True)
    print(f"WAVE36 F vol-regime-gate books n={len(books)}", flush=True)

    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, eur_atr)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} kept={row.get('kept_n')} reasons={row.get('fail_reasons')}",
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
        if len(stable3) >= 3 and UPSTREAM_SCAN.is_file():
            scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
            proxy = scan["proxy"]
            proxy_lines = {str(line["symbol"]): line for line in (proxy.get("lines") or [])}
            e5 = float(proxy["e_r_combo_daily_oos"])
            mdd_hard = float(EXPLOSIVE["mdd_hard"])
            daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
            fold_books = build_fold_books(stable3, passers, proxy_lines)
            for bi, book in enumerate(fold_books):
                stress = eval_pack_pair(
                    daily_r, combo=float(book["combo"]), e5=e5, mdd_hard=mdd_hard,
                    seed_base=RNG_SEED + 50 + 13 * bi,
                )
                seal = calendar_core(
                    proxy, combo=float(book["combo"]), e5=e5, mdd_hard=mdd_hard,
                    seed0=RNG_SEED + 700 + 29 * bi,
                )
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
                        "both_gates_pass": bool(stress["joint_pass"] and seal["calendar_core_ok"]),
                        "process_layer": "frozen_w30_no_micro",
                    }
                )
            fold_note = "executed: frozen W30 process; oil_mass=0; no scale micro-search"
        else:
            fold_note = f"skipped: stable3={len(stable3)} or missing upstream"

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
        status = "F_VOL_REGIME_GATE_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = "F_VOL_REGIME_GATE_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif passers:
        status = "F_VOL_REGIME_GATE_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "F_VOL_REGIME_GATE_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "F_VOL_REGIME_GATE_SCAN_INCOMPLETE"

    if passers and best_fold is not None:
        distance_zh = (
            f"vol-regime-gate 穩態新書 {len(passers)}／{len(scanned)}。"
            f"摺入聯合={n_joint} 密封={n_seal} 雙過={n_both}。"
            f"最佳×1.5≈{best_x15:.0f}。"
            + ("三閘同時過 → success_claim。" if success_claim else "未同時過閘 → success_claim=false。唔報十萬。")
        )
    else:
        distance_zh = (
            f"宣告範圍掃完：已掃 {len(scanned)}／宣告 {universe['declared_n']}；"
            f"跑時跳過 {len(skipped)}；IS 穩態新書=0。"
            "冇穩態 passer，所以冇摺入、冇聯合抗壓、冇日曆密封。"
            "success_claim=false。唔報十萬。唔造槓桿數字。"
        )

    summary = {
        "tag": "WAVE36_F_VOL_REGIME_GATE_SUMMARY",
        "claim_id": "WAVE36-F-VOL-REGIME-GATE-V1",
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
        "eur_atr_m5": eur_atr,
        "eur_m5": eur_info,
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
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
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §5 Family F",
            "tracker": "AC-136",
            "d": {"status": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL", "declared_n": 189, "n_pass": 2},
            "e": {"status": "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_ZERO", "declared_n": 252, "n_pass": 0},
            "wave33": {"deoil_best_x1p5": W33_DEOIL_BEST_X15},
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
            "no_shiwan_without_line_stress_and_seal": True,
        },
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE36-F-VOL-REGIME-GATE-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "oil_mass": 0.0,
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
        "tag": "WAVE36_F_VOL_REGIME_GATE_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "search_scope": scope,
        "rows": rows,
        "closest_nonpassers_not_admitted": closest,
        "fold_rows": fold_rows,
        "cost_overlay": cost_meta,
        "family_stop": stop,
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave36_vol_regime_gate_summary.json"
    hand_path = OUT_DIR / "wave36_vol_regime_gate_handoff.json"
    cal_path = OUT_DIR / "wave36_vol_regime_gate_calibration.json"
    idx_path = OUT_DIR / "wave36_vol_regime_gate_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE36_F_VOL_REGIME_GATE_INDEX",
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
        f"WAVE36 F status={status} scanned={len(scanned)} pass={len(passers)} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} success_claim={success_claim}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

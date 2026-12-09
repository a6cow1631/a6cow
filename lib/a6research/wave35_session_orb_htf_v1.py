"""
RESEARCH_ONLY — Wave36 Family E session-orb-htf (H1/H4 ORB continuation) true-bar scan.

Upstream: plan §5 Family E; Family D FAMILY_EXHAUSTED_FOLD_FAIL (189/189, pass=2,
fold ×1.5≈14.1k < W33 18.9k). AC-136 deep continuation.

Family E: session-orb-htf. Oil mass = 0. ENABLE=false. AllowSend=false.
success_claim only if IS-stable ∧ joint stress ∧ seal. No post-hoc grid expand.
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
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.wave35_session_orb_htf_strats_v1 import (  # type: ignore  # noqa: E402
    assert_session_orb_htf_geometry,
    register_wave35_orb_htf_runners,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3637
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave36_session_orb_htf_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

SYMBOLS_CANDIDATE: List[str] = [
    "EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDCAD", "USDCHF",
    "EURJPY", "EURGBP", "EURCHF", "AUDJPY", "XAUUSD", "XAGUSD", "XCUUSD",
    "US30", "USTEC", "US500", "JP225", "UK100", "HK50", "AUS200", "BTCUSD", "ETHUSD",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

ATR_LEN = 14
RR = 2.0
ORB_BARS = 1

SESSION_PACKS = {
    "london": {
        "H1": {"orb_hours": [7], "entry_hours": [8, 9, 10, 11, 12], "time_stop_bars": 12},
        "H4": {"orb_hours": [8], "entry_hours": [12, 16], "time_stop_bars": 6},
    },
    "ny": {
        "H1": {"orb_hours": [13], "entry_hours": [14, 15, 16, 17, 18], "time_stop_bars": 12},
        "H4": {"orb_hours": [12], "entry_hours": [16, 20], "time_stop_bars": 6},
    },
    "asia": {
        "H1": {"orb_hours": [0], "entry_hours": [1, 2, 3, 4, 5], "time_stop_bars": 12},
        "H4": {"orb_hours": [0], "entry_hours": [4, 8], "time_stop_bars": 6},
    },
}

_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf, _minutes, _min_children in (("H1", 60, 4), ("H4", 240, 8)):
    for _sess, packs in SESSION_PACKS.items():
        pack = packs[_tf]
        for _k in (0.0, 0.25):
            _SPECS_BUILD.append(
                {
                    "tf": _tf,
                    "minutes": _minutes,
                    "min_children": _min_children,
                    "session": _sess,
                    "orb_hours": list(pack["orb_hours"]),
                    "entry_hours": list(pack["entry_hours"]),
                    "orb_bars": ORB_BARS,
                    "k_beyond_atr": float(_k),
                    "atr_len": ATR_LEN,
                    "time_stop_bars": int(pack["time_stop_bars"]),
                    "rr": RR,
                }
            )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def _k_tag(k: float) -> str:
    return f"{k:.2f}".replace(".", "p")


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-ORBHTF-{spec['tf']}-{str(spec['session']).upper()}"
        f"-K{_k_tag(float(spec['k_beyond_atr']))}-RR{str(spec['rr']).replace('.', 'p')}"
    )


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
        raise RuntimeError("oil symbol leaked into Wave36 E scan list")
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            cid = cell_id(symbol, spec)
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cid,
                    "family": "session-orb-htf",
                    "runner": "session_orb_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "orb_hours": list(spec["orb_hours"]),
                        "entry_hours": list(spec["entry_hours"]),
                        "orb_bars": int(spec["orb_bars"]),
                        "k_beyond_atr": float(spec["k_beyond_atr"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "atr_len": int(spec["atr_len"]),
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} session-ORB {spec['session']} "
                        f"k={spec['k_beyond_atr']}; IS-stable; oil_mass=0"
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


def run_book(w19: Any, mb: Any, book: Dict[str, Any], hid: str, eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    spec = book["spec"]
    try:
        m5, info = load_m5(mb, sym)
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = max(int(spec["atr_len"]), int(spec["orb_bars"])) + 40
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} < {need}")
        res = w19.run_simple_wf(
            bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        is_frac = float(getattr(res, "is_frac", 2.0 / 3.0))
        span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - is_frac, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        evidence = {
            "hypothesis_id": hid, "symbol": sym, "cell_id": book["cell_id"],
            "family": book["family"], "runner": book["runner"],
            "timeframe": book["timeframe"], "spec": spec,
            "n_is": n_is, "n_oos": n_oos, "e_r_is": e_is, "e_r_oos": e_oos,
            "is_stable": gate, "bars_n_resampled": int(len(bars)),
            "span_days": span_days, "is_frac": is_frac, "tpd_oos_measured": tpd_oos,
            "m5": info, "cost_stress_mult": 1.5,
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False, "AllowSend": False,
            "kind": "COARSE_WF_SESSION_ORB_HTF_IS_STABLE_GATE_NOT_SEALED",
            "wave": 36, "experiment": "E_session_orb_htf", "oil_mass": 0.0,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym, "cell_id": book["cell_id"], "family": book["family"],
            "timeframe": book["timeframe"], "session": spec["session"],
            "k_beyond_atr": float(spec["k_beyond_atr"]),
            "n_is": n_is, "n_oos": n_oos, "e_r_is": e_is, "e_r_oos": e_oos,
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"], "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days, "tpd_oos_measured": tpd_oos,
            "bars_n_resampled": int(len(bars)),
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path), "evidence_sha256": ev_sha,
            "scanned": True, "oil": False, "oil_mass": 0.0,
            "source": "wave36_session_orb_htf_resample_wf",
        }
    except Exception as exc:
        return {
            "symbol": sym, "cell_id": book["cell_id"], "family": book["family"],
            "timeframe": book["timeframe"], "session": spec["session"],
            "k_beyond_atr": float(spec["k_beyond_atr"]),
            "n_is": 0, "n_oos": 0, "e_r_is": 0.0, "e_r_oos": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"], "scanned": False,
            "oil": False, "oil_mass": 0.0,
            "source": "wave36_session_orb_htf_resample_wf",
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
        rows.append({
            "symbol": sym, "cell_id": ev.get("cell_id"), "family": "locked5_champion",
            "n_is": ev.get("n_is"), "n_oos": ev.get("n_oos"),
            "e_r_is": ev.get("e_r_is"), "e_r_oos": ev.get("e_r_oos"),
            "is_ratio": gate.get("is_ratio"), "oos_keep": gate.get("oos_keep"),
            "evidence_path": str(path), "source": "wave33_champion_true_bar",
        })
    return rows


def fold_rank_key(row: Dict[str, Any]) -> Tuple[float, int]:
    return (min(float(row.get("e_r_is") or 0.0), float(row.get("e_r_oos") or 0.0)), int(row.get("n_is") or 0))


def new_daily(row: Dict[str, Any]) -> float:
    return min(float(row["e_r_is"]), float(row["e_r_oos"])) * float(row.get("tpd_oos_measured") or 0.0)


def build_fold_books(stable3, passers, proxy_lines) -> List[Dict[str, Any]]:
    base_dailies = [line_daily_er(r, proxy_lines, use_is_cap=True) for r in stable3]
    chosen = sorted(passers, key=fold_rank_key, reverse=True)[:TOP_FOLD]
    new_dailies = [new_daily(r) for r in chosen]
    return [
        {
            "id": f"orb_htf_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)),
            "meta": {
                "kind": "new_passers_only_iscap_daily", "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen], "daily_ers": new_dailies,
            },
            "note": "IS-capped session-orb-htf passers only",
        },
        {
            "id": f"stable3_plus_orb_htf_eq{len(chosen)}",
            "combo": float(sum(base_dailies + new_dailies) / len(base_dailies + new_dailies)),
            "meta": {
                "kind": "stable3_plus_orb_htf_iscap_daily", "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen], "new_daily_ers": new_dailies,
            },
            "note": "Wave33 stable3 IS-cap plus orb-htf passers; oil mass 0",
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
        out.append({
            "cell_id": row["cell_id"], "symbol": row["symbol"], "timeframe": row["timeframe"],
            "n_is": row["n_is"], "e_r_is": row["e_r_is"], "e_r_oos": row["e_r_oos"],
            "is_ratio": row.get("is_ratio"), "oos_keep": row.get("oos_keep"),
            "fail_reasons": row.get("fail_reasons"), "closeness_score": score, "admitted": False,
        })
    return out


def family_stop(*, declared_n, n_scanned, n_pass, n_joint, n_seal, best_x15) -> Dict[str, Any]:
    if n_scanned < declared_n:
        return {
            "FAMILY_EXHAUSTED": False, "reasons": ["scan_incomplete"],
            "next": "finish_declared_scope", "forbid_post_hoc_grid_expand": True,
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
        "FAMILY_EXHAUSTED": exhausted, "reasons": why,
        "w33_deoil_best_x15": W33_DEOIL_BEST_X15, "best_x15": best_x15, "n_seal": n_seal,
        "next": "open_F_vol_regime_gate" if exhausted else "review_passers_before_next_family",
        "forbid_post_hoc_grid_expand": True,
    }


def write_declared_scope(universe, books) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "E_session_orb_htf", "family": "session-orb-htf", "wave": 36,
        "ts_hk_declared": now_hk(), "RESEARCH_ONLY": True,
        "ENABLE": False, "AllowSend": False, "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08, "expectation_ne_guarantee": True,
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "upstream_d": {
            "status": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL",
            "declared_n": 189, "n_pass": 2, "best_x15": 14087.9,
        },
        "symbols_candidate_w34_nonoil": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "locked_constants_not_searched": {
            "orb_bars": ORB_BARS, "atr_len": ATR_LEN, "rr": RR,
            "stop": "max(OR_width, cost_floor, 0.5*ATR)",
        },
        "specs": SPECS, "declared_n": universe["declared_n"],
        "n_books_built": len(books), "n_specs": len(SPECS),
        "gate_line": {
            "n_is_min": HARD_N_IS, "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN, "oos_keep_min": OOS_KEEP_MIN,
            "non_oil_primary": True,
        },
        "fold": {
            "rank": "min(e_is,e_oos) then n_is; top 3", "plus_w33_stable3": True,
            "process_frozen_w30": {
                "deg": PACK_DEG, "tap": PACK_TAP, "floor": PACK_FLOOR,
                "risk": PACK_RISK, "scale": PACK_SCALE, "vol_shrink": PACK_VS,
            },
            "oil_mass": 0.0, "no_process_micro_search": True,
        },
        "success_claim_requires": ["line_pass", "joint_stress_pass", "seal_core_pass", "oil_mass=0"],
        "family_stop": "plan §6.1; no post-hoc session/tf/k add; no D reopen",
        "cell_ids": [b["cell_id"] for b in books],
        "missing_cost_key_means": "not_scanned",
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    assert_session_orb_htf_geometry()
    if len(SPECS) != 12:
        raise RuntimeError(f"E locked grid must be 12 specs, got {len(SPECS)}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])
    if len(books) != universe["declared_n"]:
        raise RuntimeError("book count != declared_n")
    scope_path = write_declared_scope(universe, books)

    scope = {
        "experiment": "E_session_orb_htf", "family": "session-orb-htf",
        "timeframes": ["H1", "H4"], "sessions": list(SESSION_PACKS.keys()),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "symbols_valid": list(universe["valid_symbols"]),
        "symbols_skipped": universe["skipped_symbols"],
        "oil_excluded": list(OIL_EXCLUDED), "specs": SPECS,
        "n_books_declared": universe["declared_n"],
        "declared_scope_path": str(scope_path),
        "gate": {
            "n_is_min": HARD_N_IS, "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN, "oos_keep_min": OOS_KEEP_MIN,
        },
        "oil_mass": 0.0, "fold_only_if_gate_pass": True,
        "forbid_post_hoc_d_grid_expand": True,
    }

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave35_orb_htf_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for spec in SPECS:
        key = spec["tf"]
        if key in eur_atr_by_tf:
            continue
        eur_bars = resample_ohlc(eur_m5, int(spec["minutes"]), int(spec["min_children"]))
        eur_atr_by_tf[key] = float(w19.atr_median(eur_bars))
        print(f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}", flush=True)

    print(
        f"WAVE36 E session-orb-htf books n={len(books)} "
        f"valid_syms={len(universe['valid_symbols'])}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        hid = f"H-W36-E-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "WAVE36_E_SESSION_ORB_HTF",
            "symbol_key": book["symbol"], "family": book["family"],
            "counts_for_stop_line": True, "counts_for_hard_gate": False,
            "origin": f"wave36-e: {book['hypothesis']}",
            "runner": book["runner"], "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, hid, eur_atr_by_tf[book["timeframe"]])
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
                fold_rows.append({
                    "id": book["id"], "note": book["note"],
                    "combo_e_r": float(book["combo"]), "combo_meta": book["meta"],
                    "oil_mass": 0.0, "stress": stress,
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
                })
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
        declared_n=universe["declared_n"], n_scanned=len(scanned), n_pass=len(passers),
        n_joint=n_joint, n_seal=n_seal, best_x15=best_x15,
    )

    if success_claim:
        status = "E_SESSION_ORB_HTF_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif passers:
        status = "E_SESSION_ORB_HTF_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "E_SESSION_ORB_HTF_SCAN_INCOMPLETE"

    if passers and best_fold is not None:
        distance_zh = (
            f"session-orb-htf 穩態新書 {len(passers)}／{len(scanned)}。"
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
        "tag": "WAVE36_E_SESSION_ORB_HTF_SUMMARY",
        "claim_id": "WAVE36-E-SESSION-ORB-HTF-V1",
        "ts_hk": now_hk(), "tz": HK_NOTE, "RESEARCH_ONLY": True,
        "ENABLE": False, "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08, "expectation_ne_guarantee": True,
        "status": status, "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan, "six_digit_claim": False,
        "oil_mass": 0.0, "n_paths_note": N_PATHS_NOTE,
        "search_scope": scope, "family_stop": stop,
        "eur_atr_by_tf": eur_atr_by_tf, "eur_m5": eur_info,
        "screens": {
            "n_declared": universe["declared_n"], "n_scanned": len(scanned),
            "n_skipped": len(skipped), "n_pass": len(passers),
            "reason_tag_counts": tag_counts, "passers": passers,
            "closest_nonpassers_not_admitted": closest, "rows": rows,
        },
        "fold": {
            "executed": bool(fold_rows), "note": fold_note,
            "stable3_loaded": stable3, "n_stress_joint": n_joint,
            "n_seal_core": n_seal, "n_both_gates": n_both,
            "rows": fold_rows, "best": best_fold,
        },
        "upstream": {
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §5 Family E",
            "tracker": "AC-136",
            "d": {
                "status": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL",
                "declared_n": 189, "n_pass": 2, "best_x15": 14087.9,
            },
            "wave33": {"deoil_best_x1p5": W33_DEOIL_BEST_X15},
        },
        "cost_overlay": cost_meta,
        "headline": {
            "status": status, "success_claim": success_claim,
            "n_scanned": len(scanned), "n_pass": len(passers), "n_skipped": len(skipped),
            "fold_executed": bool(fold_rows), "n_stress_joint": n_joint,
            "n_seal_core": n_seal, "n_both": n_both,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "best_x15": best_x15, "distance_summary_zh": distance_zh,
        },
        "gates": {
            "line_pass": bool(passers), "joint_stress_pass": n_joint > 0,
            "seal_core_pass": n_seal > 0, "oil_mass_zero": True,
            "success_claim": success_claim, "upgrade_shiwan_claim": upgrade_shiwan,
        },
        "red_lines": {
            "ENABLE": False, "AllowSend": False, "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True, "oil_mass": 0.0,
            "no_shiwan_without_line_stress_and_seal": True,
        },
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE36-E-SESSION-ORB-HTF-DESKTOP",
        "ts_hk": summary["ts_hk"], "RESEARCH_ONLY": True,
        "ENABLE": False, "AllowSend": False,
        "status": status, "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan, "oil_mass": 0.0,
        "family_stop": stop, "n_scanned": len(scanned), "n_pass": len(passers),
        "n_skipped": len(skipped), "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"], "e_r_is": r["e_r_is"], "e_r_oos": r["e_r_oos"],
                "n_is": r["n_is"], "is_ratio": r.get("is_ratio"), "oos_keep": r.get("oos_keep"),
            }
            for r in passers
        ],
        "closest_nonpassers_not_admitted": closest,
        "fold": {
            "executed": bool(fold_rows), "note": fold_note,
            "n_stress_joint": n_joint, "n_seal_core": n_seal, "n_both": n_both,
            "best_id": None if best_fold is None else best_fold["id"], "best_x15": best_x15,
        },
        "distance_summary_zh": distance_zh, "gates": summary["gates"],
        "next_experiment": stop.get("next"),
    }

    cal = {
        "tag": "WAVE36_E_SESSION_ORB_HTF_CALIBRATION", "ts_hk": summary["ts_hk"],
        "search_scope": scope, "eur_atr_by_tf": eur_atr_by_tf, "rows": rows,
        "closest_nonpassers_not_admitted": closest, "fold_rows": fold_rows,
        "cost_overlay": cost_meta, "family_stop": stop, "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave36_session_orb_htf_summary.json"
    hand_path = OUT_DIR / "wave36_session_orb_htf_handoff.json"
    cal_path = OUT_DIR / "wave36_session_orb_htf_calibration.json"
    idx_path = OUT_DIR / "wave36_session_orb_htf_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(idx_path, {
        "tag": "WAVE36_E_SESSION_ORB_HTF_INDEX", "ts_hk": summary["ts_hk"],
        "files": {
            "declared_scope": str(scope_path), "calibration": str(cal_path),
            "summary": str(sum_path), "handoff": str(hand_path),
        },
        "sha256": {
            "declared_scope": sha256_file(scope_path), "calibration": sha256_file(cal_path),
            "summary": sha256_file(sum_path), "handoff": sha256_file(hand_path),
        },
        "status": status, "success_claim": success_claim,
        "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
        "n_scanned": len(scanned), "n_pass": len(passers),
        "ENABLE": False, "oil_mass": 0.0,
    })
    print(
        f"WAVE36 E status={status} scanned={len(scanned)} pass={len(passers)} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} success_claim={success_claim}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

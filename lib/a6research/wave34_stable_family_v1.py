"""
RESEARCH_ONLY — Wave34 stable-family scan (AC follow-on to Wave33).

Upstream Wave33 status IS_STABLE_LINES_FOLD_FAIL:
  Gate: n_is>=100 AND e_is>=0.03 AND is_ratio>=0.60 AND oos_keep>=0.50
  Locked true-bar stable 3/5 (EURUSD / XAUUSD / XAGUSD). Oil stable = 0.
  De-oil stable book x1.5 ~= 18.9k. Joint = 0. Seal = 0.
  Full-oil contrast ~= 100.4k with hard-stop ~= 25.4% is an oil OOS premium,
  not a primary claim.

This wave changes family AND timeframe. It does not retune oil tilt or scale.
  Family: donchian-trend (rolling channel breakout).
  Timeframes: M15 and H1, resampled from cached M5.
  A new book enters the portfolio only if it passes the Wave33 IS-stable gate.
  Joint stress + calendar seal run only when at least one new book passes.
  If the declared scan has zero stable new books: success_claim=false.
  No fabricated leverage.

Red lines: ENABLE=false. AllowSend=false. Production Portfolio MDD 8% untouched.
Expectation is not a guarantee. Coarse WF is not a sealed bar.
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
    assert_channel_geometry,
    register_wave34_runners,
    resample_ohlc,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3434
TOP_FOLD = 3

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave34_stable_family_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

# Declared before the scan. Not expanded after seeing edges.
# USDJPY has no local M5 cache in the research bar dirs, so it is outside scope.
SYMBOLS: List[str] = [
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

# Two channel lengths per timeframe. Both are precommitted twins, not a search.
SPECS: List[Dict[str, Any]] = [
    {
        "tf": "M15",
        "minutes": 15,
        "min_children": 2,
        "donchian_n": 48,
        "time_stop_bars": 32,
        "rr": 2.0,
    },
    {
        "tf": "M15",
        "minutes": 15,
        "min_children": 2,
        "donchian_n": 96,
        "time_stop_bars": 48,
        "rr": 2.0,
    },
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "donchian_n": 24,
        "time_stop_bars": 24,
        "rr": 2.0,
    },
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "donchian_n": 55,
        "time_stop_bars": 36,
        "rr": 2.0,
    },
]


def _rr_tag(rr: float) -> str:
    text = f"{rr:.1f}".replace(".", "p")
    return text


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-DONCHIAN-{spec['tf']}-N{int(spec['donchian_n'])}"
        f"-TS{int(spec['time_stop_bars'])}-RR{_rr_tag(float(spec['rr']))}"
    )


def build_books() -> List[Dict[str, Any]]:
    if set(SYMBOLS) & set(OIL_EXCLUDED):
        raise RuntimeError("oil symbol leaked into the Wave34 scan list")
    books = []
    for symbol in SYMBOLS:
        for spec in SPECS:
            cid = cell_id(symbol, spec)
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cid,
                    "family": "donchian-trend",
                    "runner": "donchian_trend",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "donchian_n": int(spec["donchian_n"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "atr_len": 14,
                        "stop_atr_mult": 2.0,
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} Donchian N={spec['donchian_n']} "
                        "trend continuation; IS-stable gate; not oil"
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
    has = cache.is_dir() and any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )
    if not has:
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
        if len(bars) < int(spec["donchian_n"]) + 30:
            raise RuntimeError(f"resampled bars too short: {len(bars)}")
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
            "kind": "COARSE_WF_DONCHIAN_IS_STABLE_GATE_NOT_SEALED",
            "wave": 34,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "donchian_n": int(spec["donchian_n"]),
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
            "source": "wave34_donchian_resample_wf",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "donchian_n": int(spec["donchian_n"]),
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "source": "wave34_donchian_resample_wf",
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
    """Precommitted: IS-capped edge, then sample size. Not an OOS-only sort."""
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
    base = float(sum(base_dailies) / len(base_dailies))
    chosen = sorted(passers, key=fold_rank_key, reverse=True)[:TOP_FOLD]
    books: List[Dict[str, Any]] = []
    new_dailies = [new_daily(r) for r in chosen]
    # New books alone. Still only gate passers.
    books.append(
        {
            "id": f"donchian_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)),
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "daily_ers": new_dailies,
                "scale": "min(e_is,e_oos)*measured_tpd_oos",
            },
            "note": "IS-capped Donchian passers only",
        }
    )
    # Stable-3 IS-cap daily plus the same passers, equal slot.
    slot_vals = base_dailies + new_dailies
    books.append(
        {
            "id": f"stable3_plus_donchian_eq{len(chosen)}",
            "combo": float(sum(slot_vals) / len(slot_vals)),
            "meta": {
                "kind": "stable3_plus_donchian_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
                "scale": "IS-cap daily equal slot",
            },
            "note": "Wave33 stable3 IS-cap plus Donchian passers; oil mass 0",
        }
    )
    return books


def disclosure_nonpassers(rows: List[Dict[str, Any]], limit: int = 8) -> List[Dict[str, Any]]:
    """Closest scanned misses. Disclosure only — none of these enter the book."""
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


def main() -> Dict[str, Any]:
    assert_channel_geometry()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    books = build_books()
    scope = {
        "family": "donchian-trend",
        "not_families": ["atr-band-meanrev", "session-orb-continuation", "oil-tilt"],
        "timeframes": ["M15", "H1"],
        "source_bars": "cached M5 resample; force_fetch=false",
        "symbols": list(SYMBOLS),
        "oil_excluded": list(OIL_EXCLUDED),
        "usd_jpy": "out_of_scope_no_local_m5_cache",
        "specs": SPECS,
        "n_books_declared": len(books),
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
        "oil_tilt_scale_search": False,
        "process_micro_search": False,
        "fold_only_if_gate_pass": True,
        "fold_rank": "min(e_is,e_oos) then n_is; top 3",
    }

    cost_meta = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave34_runners(w19, mods["wave2_coarse_bt_v1"])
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
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g} "
            f"m5_sha={eur_info.get('bars_sha256')}",
            flush=True,
        )

    print(f"WAVE34 Donchian books n={len(books)}", flush=True)
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        hid = f"H-W34-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "WAVE34_DONCHIAN_STABLE_FAMILY",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave34: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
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
    single_reason = [
        r["cell_id"]
        for r in scanned
        if not r.get("is_stable_pass") and len(r.get("reason_tags") or []) == 1
    ]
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
            print(f"WAVE34 fold books n={len(fold_books)}", flush=True)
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
            fold_note = "executed: frozen W30 process; no oil tilt; no scale micro-search"

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    success_claim = bool(passers) and n_both > 0
    if success_claim:
        status = "STABLE_FAMILY_STRESS_SEAL_PASS"
    elif passers:
        status = "STABLE_FAMILY_FOLD_FAIL"
    else:
        status = "STABLE_FAMILY_SCAN_ZERO"

    by_tf: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        bucket = by_tf.setdefault(row["timeframe"], {"scanned": 0, "pass": 0})
        bucket["scanned"] += 1
        if row.get("is_stable_pass"):
            bucket["pass"] += 1

    best_fold = None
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

    if passers and best_fold is not None:
        distance_zh = (
            f"Donchian 穩態新書 {len(passers)}／{len(scanned)}。"
            f"摺入聯合={n_joint} 密封={n_seal} 雙過={n_both}。"
            f"最佳×1.5≈{float(best_fold['stress']['cost_x1p5']['final_p50']):.0f}。"
            + (
                "兩閘同時過 → success_claim。"
                if success_claim
                else "兩閘未同時過 → success_claim=false。"
            )
        )
    else:
        distance_zh = (
            f"宣告範圍掃完：已掃 {len(scanned)}／宣告 {len(books)}；"
            f"跳過 {len(skipped)}；IS 穩態新書=0。"
            "冇穩態 passer，所以冇摺入、冇聯合抗壓、冇日曆密封。"
            "success_claim=false。唔造槓桿數字。"
        )

    summary = {
        "tag": "WAVE34_STABLE_FAMILY_SUMMARY",
        "claim_id": "WAVE34-STABLE-FAMILY-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": False,
        "six_digit_claim": False,
        "n_paths_note": N_PATHS_NOTE,
        "search_scope": scope,
        "eur_atr_by_tf": eur_atr_by_tf,
        "eur_m5": eur_info,
        "screens": {
            "n_declared": len(books),
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
            "by_timeframe": by_tf,
            "reason_tag_counts": tag_counts,
            "single_reason_cell_ids": single_reason,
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
        "upstream_wave33": {
            "status": "IS_STABLE_LINES_FOLD_FAIL",
            "stable_true_bar": "3/5 EURUSD XAUUSD XAGUSD",
            "oil_stable": 0,
            "deoil_best_x1p5": 18900,
            "joint": 0,
            "seal": 0,
            "full_oil_contrast_x1p5": 100400,
            "full_oil_base_hard_stop": 0.254,
            "full_oil_is_not_primary_claim": True,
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
            "distance_summary_zh": distance_zh,
        },
        "gates": {
            "new_book_is_stable_any": bool(passers),
            "fold_ran": bool(fold_rows),
            "stress_joint_any": n_joint > 0,
            "seal_core_any": n_seal > 0,
            "both_any": n_both > 0,
            "success_claim": success_claim,
            "upgrade_shiwan_claim": False,
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_oil_tilt_or_scale_search": True,
            "no_fabricated_leverage": True,
            "no_shiwan_without_stress_and_seal": True,
        },
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE34-STABLE-FAMILY-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": False,
        "search_scope": scope,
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
        },
        "distance_summary_zh": distance_zh,
        "gates": summary["gates"],
    }

    cal = {
        "tag": "WAVE34_STABLE_FAMILY_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "search_scope": scope,
        "eur_atr_by_tf": eur_atr_by_tf,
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
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave34_stable_family_summary.json"
    hand_path = OUT_DIR / "wave34_stable_family_handoff.json"
    cal_path = OUT_DIR / "wave34_stable_family_calibration.json"
    idx_path = OUT_DIR / "wave34_stable_family_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE34_STABLE_FAMILY_INDEX",
            "ts_hk": summary["ts_hk"],
            "files": {
                "calibration": str(cal_path),
                "summary": str(sum_path),
                "handoff": str(hand_path),
            },
            "sha256": {
                "calibration": sha256_file(cal_path),
                "summary": sha256_file(sum_path),
                "handoff": sha256_file(hand_path),
            },
            "status": status,
            "success_claim": success_claim,
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "ENABLE": False,
        },
    )
    print(
        f"WAVE34 status={status} scanned={len(scanned)} pass={len(passers)} "
        f"skipped={len(skipped)} joint={n_joint} seal={n_seal} both={n_both} "
        f"success_claim={success_claim} ENABLE=false",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

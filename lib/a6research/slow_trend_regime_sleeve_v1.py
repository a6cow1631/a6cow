"""
RESEARCH_ONLY — Slow-trend / vol-regime independent sleeve seal scan.

Upstream:
  - FINAL_FORM_LOCKED §封印 B 下一步：獨立慢趨勢／regime 持倉網
  - Seal B = SEAL_B_NO_LIFT_WRITEOUT（W33 FAILFADE 唔入 HTF 慢袖）
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused

Declared before results (no post-hoc expand / no gate relax):
  Family: ema-trend-vol-regime (independent signal; ≠ FAILFADE knobs)
  Symbols: EURUSD / XAUUSD / XAGUSD + US30 / USTEC / US500 / JP225
  TF: H1 (TS=72 → ~72h) / H4 (TS=24 → ~96h)
  EMA: (20,50) / (50,200); regime: high_q50 / mid_q20_80; K=100
  Success: ≥1 IS-stable passer under cost×1.5
  Consecutive fail after Seal B → EDGE_LIFT_PAUSE (form lock not dissolved)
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
    HARD_N_IS,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.slow_trend_regime_strats_v1 import (  # type: ignore  # noqa: E402
    assert_slow_trend_regime_geometry,
    register_slow_trend_regime_runners,
)

HK_NOTE = "Asia/Hong_Kong"
COST_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
REGIME_K = 100
RR = 2.0
STOP_ATR = 2.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "slow_trend_regime_sleeve_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

# Priority core + indices (pipeline has cache+cost). Oil excluded.
SYMBOLS_CANDIDATE: List[str] = [
    "EURUSD",
    "XAUUSD",
    "XAGUSD",
    "US30",
    "USTEC",
    "US500",
    "JP225",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# Locked before first result. H1×2 EMA×2 regime + H4×2×2 = 8 books / symbol.
TF_SPECS: List[Dict[str, Any]] = [
    {"tf": "H1", "minutes": 60, "min_children": 4, "time_stop_bars": 72},
    {"tf": "H4", "minutes": 240, "min_children": 8, "time_stop_bars": 24},
]
EMA_PAIRS: List[Tuple[int, int]] = [(20, 50), (50, 200)]
REGIME_MODES: List[str] = ["high_q50", "mid_q20_80"]

_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _fast, _slow in EMA_PAIRS:
        for _mode in REGIME_MODES:
            _SPECS_BUILD.append(
                {
                    **dict(_tf),
                    "ema_fast": int(_fast),
                    "ema_slow": int(_slow),
                    "regime_mode": str(_mode),
                    "regime_k_bars": REGIME_K,
                    "atr_len": ATR_LEN,
                    "rr": RR,
                    "stop_atr_mult": STOP_ATR,
                }
            )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-STR-{spec['tf']}-EMA{int(spec['ema_fast'])}x{int(spec['ema_slow'])}"
        f"-{str(spec['regime_mode']).upper()}-TS{int(spec['time_stop_bars'])}"
    )


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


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
                    "family": "ema-trend-vol-regime",
                    "runner": "ema_trend_vol_regime",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "ema_fast": int(spec["ema_fast"]),
                        "ema_slow": int(spec["ema_slow"]),
                        "regime_mode": str(spec["regime_mode"]),
                        "regime_k_bars": int(spec["regime_k_bars"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} EMA{spec['ema_fast']}/{spec['ema_slow']} "
                        f"+ regime {spec['regime_mode']}; clock hold≈"
                        f"{int(spec['time_stop_bars']) * int(spec['minutes']) / 60.0:.0f}h; "
                        "oil_mass=0; independent of W33 FAILFADE"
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


def net_cap(e_is: float, e_oos: float) -> float:
    return float(min(float(e_is or 0.0), float(e_oos or 0.0)))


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


def clock_hold_hours(spec: Dict[str, Any]) -> float:
    return float(int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0)


def gap_vs_gate(row: Dict[str, Any]) -> Dict[str, Any]:
    """Honest distance to IS-stable (never used to admit)."""
    n_is = int(row.get("n_is") or 0)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    is_ratio = float(row.get("is_ratio") or 0.0)
    oos_keep = float(row.get("oos_keep") or 0.0)
    return {
        "n_is_gap": max(HARD_N_IS - n_is, 0),
        "e_is_gap": max(E_IS_FLOOR - e_is, 0.0) if e_is > 0 else None,
        "e_oos_nonpos": e_oos <= 0,
        "is_ratio_gap": max(IS_RATIO_MIN - is_ratio, 0.0) if e_oos > 0 else None,
        "oos_keep_gap": max(OOS_KEEP_MIN - oos_keep, 0.0) if e_is > 0 else None,
    }


def run_book(w19: Any, mb: Any, book: Dict[str, Any], hid: str, eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    spec = book["spec"]
    try:
        m5, info = load_m5(mb, sym)
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = int(spec["ema_slow"]) + int(spec["regime_k_bars"]) + 30
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} < {need}")
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_MULT,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_h = clock_hold_hours(spec)
        evidence = {
            "kind": "SLOW_TREND_REGIME_SLEEVE_COARSE_WF",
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
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "bars_n_resampled": int(len(bars)),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "m5": info,
            "cost_stress_mult": COST_MULT,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "SLOW_TREND_REGIME_SLEEVE",
            "independent_of_w33_failfade": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "ema_fast": int(spec["ema_fast"]),
            "ema_slow": int(spec["ema_slow"]),
            "regime_mode": str(spec["regime_mode"]),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "bars_n_resampled": int(len(bars)),
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "source": "slow_trend_regime_sleeve_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "ema_fast": int(spec["ema_fast"]),
            "ema_slow": int(spec["ema_slow"]),
            "regime_mode": str(spec["regime_mode"]),
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "net_cap": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "slow_trend_regime_sleeve_resample_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def disclosure_closest(rows: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        n_is = int(row.get("n_is") or 0)
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        # Prefer positive both-side near-misses with decent n_is.
        score = 0.0
        score += min(n_is / float(HARD_N_IS), 1.0)
        if e_is > 0:
            score += min(e_is / E_IS_FLOOR, 2.0)
        if e_oos > 0:
            score += min(e_oos / E_IS_FLOOR, 2.0)
            score += min(float(row.get("is_ratio") or 0.0) / IS_RATIO_MIN, 1.5)
            score += min(float(row.get("oos_keep") or 0.0) / OOS_KEEP_MIN, 1.5)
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
                "net_cap": row.get("net_cap"),
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "clock_hold_hours": row.get("clock_hold_hours"),
                "fail_reasons": row.get("fail_reasons"),
                "gap_vs_gate": row.get("gap_vs_gate"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    assert_slow_trend_regime_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])

    scope = {
        "seal": "SLOW_TREND_REGIME_SLEEVE",
        "title": "independent slow-trend / vol-regime sleeve (≠ W33 FAILFADE)",
        "family": "ema-trend-vol-regime",
        "symbols_candidate": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "hold_definition": (
            "H1 TS=72 → 72h clock; H4 TS=24 → 96h clock; mid/low frequency over cost wall"
        ),
        "success_rule": "≥1 cell passes IS-stable under cost×1.5; no gate relaxation",
        "consecutive_fail_flag": "EDGE_LIFT_PAUSE after Seal B write-out + this zero",
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "independent_of_w33_failfade": True,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "slow_trend_regime_sleeve_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_slow_trend_regime_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SPECS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(w19.atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    print(
        f"SLOW_TREND_REGIME books n={len(books)} "
        f"valid_syms={universe['valid_symbols']} skipped={universe['skipped_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        hid = f"H-STR-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "SLOW_TREND_REGIME_SLEEVE",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"slow-trend-regime: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, hid, eur_atr_by_tf[book["timeframe"]])
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} net_cap={row.get('net_cap')} "
            f"hold_h={row.get('clock_hold_hours')} "
            f"reasons={row.get('fail_reasons')}",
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
    closest = disclosure_closest(scanned)

    by_tf: Dict[str, Dict[str, int]] = {}
    by_sym: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        tb = by_tf.setdefault(row["timeframe"], {"scanned": 0, "pass": 0})
        tb["scanned"] += 1
        if row.get("is_stable_pass"):
            tb["pass"] += 1
        sb = by_sym.setdefault(row["symbol"], {"scanned": 0, "pass": 0})
        sb["scanned"] += 1
        if row.get("is_stable_pass"):
            sb["pass"] += 1

    sleeve_pass = len(passers) >= 1
    # Seal B already failed → this zero is consecutive → EDGE_LIFT_PAUSE.
    edge_lift_pause = not sleeve_pass
    if sleeve_pass:
        status = "SLOW_SLEEVE_IS_STABLE_PASS"
        next_step = (
            "封印 C：預先宣告雙異質袖（W33 M5 核＋本慢袖過閘線）＋session 順序風險令牌；"
            "唔放寬閘；ENABLE 仍 false"
        )
        write_out = False
    else:
        status = "SLOW_SLEEVE_ZERO_EDGE_LIFT_PAUSE"
        next_step = (
            "EDGE_LIFT_PAUSE：形態鎖不解散；產品 M5 核保留；封印 C 暫停至有過閘第二袖；"
            "唔放寬閘、唔開超短、唔再扭已耗盡族 knobs；下一最短步＝等新異質機制宣告或本金幾何／執行層紙倉"
        )
        write_out = True

    # Sleeve admission ≠ 日賺／十萬 claim.
    success_claim = False

    headline = {
        "status": status,
        "sleeve_is_stable_pass": sleeve_pass,
        "edge_lift_pause": edge_lift_pause,
        "write_out_slow_sleeve": write_out,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "n_skipped_runtime": len(skipped),
        "next_shortest_step": next_step,
    }

    distance_zh = (
        f"獨立慢趨勢／regime 袖：IS-stable 過閘 {len(passers)}／已掃 {len(scanned)}"
        f"（宣告 {universe['declared_n']}）。"
        + (
            f"有 {len(passers)} 線過閘 → 可作封印 C 第二袖候選。"
            if sleeve_pass
            else (
                "0 線過閘。封印 B 已寫死 FAILFADE HTF＋本輪慢袖亦零 → EDGE_LIFT_PAUSE。"
                "形態鎖不解散；產品 M5 核保留；封印 C 不開。"
            )
        )
        + " success_claim=false。ENABLE=false。"
    )

    summary = {
        "tag": "SLOW_TREND_REGIME_SLEEVE_SUMMARY",
        "claim_id": "SLOW-TREND-REGIME-SLEEVE-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "status": status,
        "sleeve_is_stable_pass": sleeve_pass,
        "edge_lift_pause": edge_lift_pause,
        "success_claim": success_claim,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "sealed_experiment": True,
        "gate_definition": scope["gate"],
        "scope": scope,
        "headline": headline,
        "distance_zh": distance_zh,
        "cost_meta": cost_meta,
        "eur_atr_by_tf": eur_atr_by_tf,
        "eur_m5_sha256": eur_info.get("bars_sha256"),
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
            "by_timeframe": by_tf,
            "by_symbol": by_sym,
            "reason_tag_counts": tag_counts,
            "passers": passers,
            "closest_nonpassers_not_admitted": closest,
            "rows": rows,
        },
        "upstream": {
            "final_form_lock": "docs/final-evolution-form-lock-2026-12-10.md",
            "seal_b": "docs/seal-b-hold-period-lift-2026-12-10.md",
            "seal_b_status": "SEAL_B_NO_LIFT_WRITEOUT",
            "product_core_kept": ["EURUSD", "XAUUSD", "XAGUSD"],
        },
        "red_lines": {
            "no_ultrashort_restart": True,
            "no_gate_relaxation": True,
            "no_oil_mass": True,
            "no_w33_knob_twist": True,
            "expectation_ne_guarantee": True,
            "form_lock_not_dissolved": True,
        },
    }

    handoff = {
        "handoff_id": "SLOW-TREND-REGIME-SLEEVE-V1",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "sleeve_is_stable_pass": sleeve_pass,
        "edge_lift_pause": edge_lift_pause,
        "success_claim": success_claim,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "passers_cell_ids": [p["cell_id"] for p in passers],
        "closest_not_admitted": closest[:5],
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "evidence_dir": str(OUT_DIR),
        "form_lock": "FINAL_FORM_LOCKED (not dissolved)",
        "seal_c_blocked": (not sleeve_pass),
    }

    index = {
        "tag": "SLOW_TREND_REGIME_SLEEVE_INDEX",
        "ts_hk": summary["ts_hk"],
        "status": status,
        "edge_lift_pause": edge_lift_pause,
        "n_pass": len(passers),
        "files": {},
    }

    sum_path = OUT_DIR / "slow_trend_regime_sleeve_summary.json"
    hand_path = OUT_DIR / "slow_trend_regime_sleeve_handoff.json"
    idx_path = OUT_DIR / "slow_trend_regime_sleeve_index.json"

    sum_sha = write_json(sum_path, summary)
    hand_sha = write_json(hand_path, handoff)
    index["files"] = {
        "scope": {"path": str(scope_path), "sha256": sha256_file(scope_path)},
        "summary": {"path": str(sum_path), "sha256": sum_sha},
        "handoff": {"path": str(hand_path), "sha256": hand_sha},
        "lines_dir": str(LINES_DIR),
    }
    write_json(idx_path, index)

    print(
        f"SLOW_SLEEVE status={status} n_pass={len(passers)}/{len(scanned)} "
        f"edge_lift_pause={edge_lift_pause} success_claim=false ENABLE=false",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

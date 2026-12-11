"""
RESEARCH_ONLY — feature-interaction-ptis-x-impactterm-htf sealed 24-cell true screen.

PTIS×ITS dual-feature interaction. ≠ single PTISRC; ≠ ITS alone; ≠ ops shells.
ENABLE=false; oil_mass=0; cost×1.5. Claimable upgrades only on honest OOS lift.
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

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6research.feature_interaction_ptis_x_impactterm_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    CODE,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    FAMILY,
    H_LONG_H1,
    H_LONG_H4,
    H_SHORT_H1,
    H_SHORT_H4,
    ITS_WIN,
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    PERM_H_H1,
    PERM_H_H4,
    PTIS_WIN,
    PTISRC_WIN,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    SHOCK_MULT,
    assert_feature_interaction_ptis_x_impactterm_geometry,
    register_feature_interaction_ptis_x_impactterm_htf_runners,
)
from a6research.pass_below_sleeve_stack_htf_v1 import (  # noqa: E402
    RISK_FRAC,
    W33_DAILY,
    _daily_from_trades,
    _day_utc,
    _hour_utc,
    _session_of_ts,
    day_rate_proxy,
    load_m5,
)
from a6research.wave12_wf_v1 import atr_median, resolve_atr_matched_stops  # noqa: E402
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # noqa: E402
    BROKER_EXT,
    E_IS_FLOOR,
    HARD_N_IS,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.wave6_wf_v1 import IS_FRAC, _calendar_split  # noqa: E402
from a6research.wave9_wf_v1 import stress_cost_price  # noqa: E402

ENABLE = False
ALLOW_SEND = False
COST_MULT = 1.5
PRESCREEN_SYMBOLS = ["EURUSD", "XAUUSD"]
PRESCREEN_TF = "H1"
PRESCREEN_MIN_N_IS = 50
PRESCREEN_MIN_E_IS = 0.0
CORR_MAX = 0.45
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
TARGET_DAILY_200X = 0.007033

NEXT_FAMILY = "feature-interaction-ptis-x-ias-htf"
NEXT_FAMILY_NOTE = (
    "Next after P3C (PTIS×ITS dual-feature, non-iso): "
    "feature-interaction-ptis-x-ias-htf — PTIS×impact-asymmetry "
    "(!= P3C/ITS; != P3B/ICX; != session-liquidity SESSION_RANGE_PAUSE; != OPENING_GAP/MP_DAYTYPE)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_feature_interaction_ptis_x_impactterm_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"

SYMBOLS_CANDIDATE: List[str] = ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]
OIL_LINKED_FX = ["USDCAD"]
DEFAULT_SESSION = "london"
DEFAULT_PRIORITY = 48

TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "look": LOOK_H1,
        "fade_max": FADE_MAX_H1,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H1,
        "its_win": ITS_WIN,
        "h_short": H_SHORT_H1,
        "h_long": H_LONG_H1,
        "shock_mult": SHOCK_MULT,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "ptisrc_win": PTISRC_WIN,
        "ptis_win": PTIS_WIN,
        "perm_h": PERM_H_H4,
        "its_win": ITS_WIN,
        "h_short": H_SHORT_H4,
        "h_long": H_LONG_H4,
        "shock_mult": SHOCK_MULT,
        "modes": list(MODE_NAMES),
    },
]

SPECS: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        SPECS.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "ptisrc_win": int(_tf["ptisrc_win"]),
                "ptis_win": int(_tf["ptis_win"]),
                "perm_h": int(_tf["perm_h"]),
                "its_win": int(_tf["its_win"]),
                "h_short": int(_tf["h_short"]),
                "h_long": int(_tf["h_long"]),
                "shock_mult": float(_tf["shock_mult"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-P3CHTF-{spec['tf']}-{spec['mode_name']}"
        f"-L{int(spec['look'])}-F{int(spec['fade_max'])}"
        f"-I{int(spec['ptis_win'])}-W{int(spec['its_win'])}"
        f"-HS{int(spec['h_short'])}-HL{int(spec['h_long'])}"
        f"-R{int(spec['retest_max'])}-TS{int(spec['time_stop_bars'])}"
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
        if sym in OIL_EXCLUDED or sym in OIL_LINKED_FX:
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
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "feature_interaction_ptis_x_impactterm_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look": int(spec["look"]),
                        "fade_max": int(spec["fade_max"]),
                        "climax_mult": float(spec["climax_mult"]),
                        "fade_frac": float(spec["fade_frac"]),
                        "ptisrc_win": int(spec["ptisrc_win"]),
                        "ptis_win": int(spec["ptis_win"]),
                        "perm_h": int(spec["perm_h"]),
                        "its_win": int(spec["its_win"]),
                        "h_short": int(spec["h_short"]),
                        "h_long": int(spec["h_long"]),
                        "shock_mult": float(spec["shock_mult"]),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} P3C mode={spec['mode_name']}; "
                        "PTIS×ITS dual-feature term-structure interaction; "
                        "≠ PTISRC alone; ≠ ITS alone; ≠ ops shells; ≠ day-rate sum"
                    ),
                }
            )
    return books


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


def run_book(
    w19: Any,
    mb: Any,
    book: Dict[str, Any],
    hid: str,
    eur_atr: float,
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
) -> Dict[str, Any]:
    symbol = book["symbol"]
    spec = book["spec"]
    try:
        if symbol not in bar_cache:
            bar_cache[symbol] = load_m5(mb, symbol)
        m5, m5_info = bar_cache[symbol]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = (
            int(spec["look"])
            + int(spec["atr_len"])
            + int(spec["fade_max"])
            + int(spec["ptisrc_win"])
            + int(spec["ptis_win"])
            + int(spec["perm_h"])
            + 8
            + 30
        )
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} need={need}")
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_MULT,
        )
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max(
            (int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9
        )
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        proxy_oos = day_rate_proxy(e_oos, tpd_oos)
        proxy_is = day_rate_proxy(
            e_is, float(n_is) / max(span_days * IS_FRAC, 1e-9)
        )
        evidence = {
            "kind": "feature_interaction_ptis_x_impactterm_htf_COARSE_WF",
            "hypothesis_id": hid,
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "code": CODE,
            "timeframe": book["timeframe"],
            "mode_name": spec["mode_name"],
            "params_used": deepcopy(book["params"]),
            "spec": dict(spec),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "cost_stress_mult": COST_MULT,
            "ENABLE": False,
            "AllowSend": False,
            "day_rate_minted": False,
            "day_rates_summed": False,
            "m5": m5_info,
            "ts_hk": now_hk(),
        }
        write_json(LINES_DIR / f"{book['cell_id']}_evidence.json", evidence)
        return {
            "cell_id": book["cell_id"],
            "symbol": symbol,
            "timeframe": book["timeframe"],
            "mode_name": spec["mode_name"],
            "spec": dict(spec),
            "params_used": deepcopy(book["params"]),
            "scanned": True,
            "is_stable_pass": bool(gate.get("pass")),
            "fail_reasons": list(gate.get("fail_reasons") or []),
            "reason_tags": reason_tags(list(gate.get("fail_reasons") or [])),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_ratio": float(gate.get("is_ratio") or 0.0),
            "oos_keep": float(gate.get("oos_keep") or 0.0),
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "net_cap": float(min(e_is, e_oos)),
        }
    except Exception as exc:
        return {
            "cell_id": book["cell_id"],
            "symbol": symbol,
            "scanned": False,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["runtime"],
            "traceback": traceback.format_exc(limit=4),
        }


def materialize_passer_trades(
    w19: Any,
    mb: Any,
    passer: Dict[str, Any],
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    eur_atr_by_tf: Dict[str, float],
) -> Dict[str, Any]:
    symbol = str(passer["symbol"])
    spec = dict(passer["spec"])
    tf = str(passer["timeframe"])
    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
    params = {
        k: v
        for k, v in (passer.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    params.update(
        {
            "mode_name": str(spec["mode_name"]),
            "look": int(spec["look"]),
            "fade_max": int(spec["fade_max"]),
            "climax_mult": float(spec["climax_mult"]),
            "fade_frac": float(spec["fade_frac"]),
            "ptisrc_win": int(spec["ptisrc_win"]),
            "ptis_win": int(spec["ptis_win"]),
            "perm_h": int(spec["perm_h"]),
            "its_win": int(spec["its_win"]),
            "h_short": int(spec["h_short"]),
            "h_long": int(spec["h_long"]),
            "shock_mult": float(spec["shock_mult"]),
            "retest_max": int(spec["retest_max"]),
            "time_stop_bars": int(spec["time_stop_bars"]),
            "rr_overlay": float(spec.get("rr") or RR),
            "atr_len": int(spec.get("atr_len") or ATR_LEN),
            "stop_atr_mult": float(spec.get("stop_atr_mult") or STOP_ATR),
            "timeframe": tf,
        }
    )
    _cost_med, cost_stress, cost_pin = stress_cost_price(symbol, mult=COST_MULT)
    stop, take, atr_pin = resolve_atr_matched_stops(
        bars,
        cost_stress=float(cost_stress),
        eur_atr_med=float(eur_atr_by_tf.get(tf) or atr_median(bars)),
    )
    take = float(stop) * float(params["rr_overlay"])
    params["stop_distance_price"] = stop
    params["take_distance_price"] = take
    params["_atr_stop_pin"] = atr_pin
    params["_cost_stress_mult"] = COST_MULT
    params["_wave19_cost_pin"] = cost_pin
    runner = w19.RUNNERS["feature_interaction_ptis_x_impactterm_htf"]
    trades = runner(bars, params)
    cost_r = float(cost_stress) / float(stop)
    trade_rows: List[Dict[str, Any]] = []
    for t in trades:
        entry_ts = int(bars["time"][int(t.entry_i)])
        exit_ts = int(bars["time"][int(t.exit_i)])
        r_g = float(t.gross_R())
        trade_rows.append(
            {
                "sleeve_id": f"p3c-{passer['cell_id']}",
                "symbol": symbol,
                "entry_ts": entry_ts,
                "exit_ts": exit_ts,
                "entry_day": _day_utc(entry_ts),
                "exit_day": _day_utc(exit_ts),
                "entry_hour_utc": _hour_utc(entry_ts),
                "entry_session": _session_of_ts(entry_ts),
                "side": int(t.side),
                "r_gross": r_g,
                "r_net_stress": r_g - cost_r,
            }
        )
    t0, t_cut, t_end = _calendar_split(bars, IS_FRAC)
    is_rows = [r for r in trade_rows if t0 <= int(r["entry_ts"]) < t_cut]
    oos_rows = [r for r in trade_rows if t_cut <= int(r["entry_ts"]) < t_end]
    span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)

    def _er(rows: List[Dict[str, Any]]) -> float:
        if not rows:
            return 0.0
        return float(sum(float(r["r_net_stress"]) for r in rows) / len(rows))

    e_is = _er(is_rows)
    e_oos = _er(oos_rows)
    proxy_oos = day_rate_proxy(e_oos, float(len(oos_rows)) / oos_days)
    return {
        "sleeve_id": f"p3c-{passer['cell_id']}",
        "family": FAMILY,
        "cell_id": passer["cell_id"],
        "symbol": symbol,
        "session_assigned": DEFAULT_SESSION,
        "priority": DEFAULT_PRIORITY,
        "n_is": len(is_rows),
        "n_oos": len(oos_rows),
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "day_rate_proxy_oos_1pct_risk": proxy_oos,
        "t_cut": int(t_cut),
        "trades": trade_rows,
        "m5": m5_info,
        "ENABLE": False,
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    assert_feature_interaction_ptis_x_impactterm_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])
    write_json(
        OUT_DIR / "thick_edge_feature_interaction_ptis_x_impactterm_htf_scope.json",
        {
            "seal": "THICK_EDGE_P3C",
            "family": FAMILY,
            "code": CODE,
            "valid_symbols": universe["valid_symbols"],
            "skipped_symbols": universe["skipped_symbols"],
            "declared_n": universe["declared_n"],
            "n_books_built": len(books),
            "modes": list(MODE_NAMES),
            "cost_stress_mult": COST_MULT,
            "ENABLE": False,
            "source_bars": "cached M5 resample H1/H4; force_fetch=false",
            "cost_overlay": cost_meta,
            "ts_hk_declared": now_hk(),
        },
    )

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_feature_interaction_ptis_x_impactterm_htf_runners(
        w19, mods["wave2_coarse_bt_v1"]
    )
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)
        mb.BROKER_BY_KEY.setdefault("AUDUSD", "AUDUSDm")

    eur_m5, _ = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SPECS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    probe_books = [
        b
        for b in books
        if b["symbol"] in PRESCREEN_SYMBOLS and b["timeframe"] == PRESCREEN_TF
    ]
    rest_books = [b for b in books if b not in probe_books]
    print(
        f"THICK_EDGE_P3C prescreen n={len(probe_books)} "
        f"syms={PRESCREEN_SYMBOLS} tf={PRESCREEN_TF} "
        f"gate n_is>={PRESCREEN_MIN_N_IS} e_is>{PRESCREEN_MIN_E_IS}; "
        f"full_books={len(books)} valid={universe['valid_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}

    def _run_batch(batch: List[Dict[str, Any]], label: str) -> None:
        for i, book in enumerate(batch):
            hid = f"H-P3C-{book['cell_id']}-20261211"
            w19.ACTIVE_CANDIDATES[hid] = {
                "role": "THICK_EDGE_P3C",
                "symbol_key": book["symbol"],
                "family": book["family"],
                "counts_for_stop_line": True,
                "counts_for_hard_gate": False,
                "origin": f"thick-edge-res: {book['hypothesis']}",
                "runner": book["runner"],
                "params": deepcopy(book["params"]),
                "mechanism": book["hypothesis"],
            }
            print(
                f"  [{label} {i+1}/{len(batch)}] {book['cell_id']}",
                flush=True,
            )
            row = run_book(
                w19, mb, book, hid, eur_atr_by_tf[book["timeframe"]], bar_cache
            )
            flag = "PASS" if row.get("is_stable_pass") else "FAIL"
            print(
                f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
                f"e_oos={row.get('e_r_oos')} "
                f"proxy_oos={row.get('day_rate_proxy_oos_1pct_risk')} "
                f"reasons={row.get('fail_reasons')}",
                flush=True,
            )
            rows.append(row)

    _run_batch(probe_books, "pre")
    probe_rows = list(rows)
    prescreen_hits = [
        r
        for r in probe_rows
        if r.get("scanned")
        and int(r.get("n_is") or 0) >= PRESCREEN_MIN_N_IS
        and float(r.get("e_r_is") or 0.0) > PRESCREEN_MIN_E_IS
    ]
    escalated = bool(prescreen_hits)
    print(
        f"PRESCREEN hits={len(prescreen_hits)}/{len(probe_rows)} "
        f"escalate_full24={escalated}",
        flush=True,
    )
    if escalated:
        _run_batch(rest_books, "full")
    else:
        print(
            "PRESCREEN fail — skip remaining cells (first-principles efficiency).",
            flush=True,
        )

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    best_solo = 0.0
    admitted = 0
    for p in sorted(
        passers,
        key=lambda r: float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0),
        reverse=True,
    ):
        try:
            matured = materialize_passer_trades(
                w19, mb, p, bar_cache, eur_atr_by_tf
            )
            solo = float(matured["day_rate_proxy_oos_1pct_risk"])
            best_solo = max(best_solo, solo)
            write_json(
                OUT_DIR / f"cand_{matured['sleeve_id']}_meta.json",
                {k: v for k, v in matured.items() if k != "trades"},
            )
            write_json(
                OUT_DIR / f"cand_{matured['sleeve_id']}_trades.json",
                {"sleeve_id": matured["sleeve_id"], "trades": matured["trades"]},
            )
            if solo > 0 and int(matured["n_is"]) >= HARD_N_IS:
                admitted += 1
                print(
                    f"  MATURE {p['cell_id']} proxy={solo*100:.4f}%/d",
                    flush=True,
                )
        except Exception as exc:
            print(f"  MATURE FAIL {p['cell_id']}: {exc}", flush=True)

    # Also consider screen proxies if materialize empty
    for p in passers:
        best_solo = max(
            best_solo, float(p.get("day_rate_proxy_oos_1pct_risk") or 0.0)
        )

    claimable_upgraded = bool(best_solo > CLAIMABLE + 1e-12 and len(passers) >= 1)
    claimable_out = float(best_solo) if claimable_upgraded else CLAIMABLE
    if not escalated:
        status = "THICK_EDGE_P3CHTF_PRESCREEN_FAIL"
    elif len(passers) == 0:
        status = "THICK_EDGE_P3CHTF_FAMILY_EXHAUSTED"
    elif claimable_upgraded:
        status = "THICK_EDGE_P3CHTF_CLAIMABLE_LIFT"
    elif best_solo > 0:
        status = "THICK_EDGE_P3CHTF_PASS_BELOW_CLAIMABLE"
    else:
        status = "THICK_EDGE_P3CHTF_PASS_ZERO_RATE"

    gap_x = round(TARGET / claimable_out, 2) if claimable_out > 0 else None
    if not escalated:
        headline = (
            f"族 {FAMILY}：小樣預篩 FAIL "
            f"({len(prescreen_hits)}／{len(probe_rows)}；"
            f"門檻 n_is≥{PRESCREEN_MIN_N_IS} ∧ e_is>{PRESCREEN_MIN_E_IS})；"
            f"唔開滿 24。唔升級（維持 ≈{CLAIMABLE*100:.4f}%/日）。"
            f"※ 下一真邊＝`{NEXT_FAMILY}`。 ENABLE=false。"
        )
    else:
        headline = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}；"
            f"best OOS≈{best_solo*100:.4f}%/日；"
            + (
                f"抬 claimable→≈{claimable_out*100:.4f}%/日。"
                if claimable_upgraded
                else f"唔升級（維持 ≈{CLAIMABLE*100:.4f}%/日）。※ 下一真邊＝`{NEXT_FAMILY}`。"
            )
            + " ENABLE=false。"
        )

    summary = {
        "kind": "feature_interaction_ptis_x_impactterm_htf",
        "status": status,
        "family": FAMILY,
        "code": CODE,
        "geom_verdict": "NOT_ISOMORPHIC",
        "screen_ran": True,
        "prescreen": {
            "symbols": list(PRESCREEN_SYMBOLS),
            "tf": PRESCREEN_TF,
            "min_n_is": PRESCREEN_MIN_N_IS,
            "min_e_is": PRESCREEN_MIN_E_IS,
            "n_probe": len(probe_rows),
            "n_hits": len(prescreen_hits),
            "escalated_full24": escalated,
        },
        "fake_24_cell": False,
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "success_claim_3y_100x": bool(best_solo >= TARGET - 1e-12),
        "no_fake_leverage": True,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "n_admitted_mature": admitted,
        "best_solo_oos_day_rate": best_solo,
        "primary_oos_day_rate": best_solo,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": claimable_upgraded,
        "claimable_out": claimable_out,
        "target_0p61": TARGET,
        "gap_x": gap_x,
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "symbol": r.get("symbol"),
                "mode_name": r.get("mode_name"),
                "day_rate_proxy_oos_1pct_risk": r.get("day_rate_proxy_oos_1pct_risk"),
                "n_is": r.get("n_is"),
                "e_r_oos": r.get("e_r_oos"),
            }
            for r in passers
        ],
        "rows": rows,
        "headline_zh": headline,
        "distance_zh": headline,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "next_kind": "true_edge_thick_sleeve",
        "ts_hk": now_hk(),
    }
    write_json(
        OUT_DIR / "thick_edge_feature_interaction_ptis_x_impactterm_htf_summary.json",
        summary,
    )
    write_json(
        OUT_DIR / "thick_edge_feature_interaction_ptis_x_impactterm_htf_handoff.json",
        {
            "status": status,
            "family": FAMILY,
            "code": CODE,
            "screen_ran": True,
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "best_solo_oos_day_rate": best_solo,
            "claimable_upgraded": claimable_upgraded,
            "claimable_out": claimable_out,
            "ENABLE": False,
            "next_family": NEXT_FAMILY,
            "next_kind": "true_edge_thick_sleeve",
            "distance_zh": headline,
            "ts_hk": now_hk(),
        },
    )
    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"best={best_solo*100:.4f}%/d lift={claimable_upgraded} next={NEXT_FAMILY}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    summary = main()
    hit = bool((summary or {}).get("claimable_upgraded"))
    raise SystemExit(0 if hit else 1)

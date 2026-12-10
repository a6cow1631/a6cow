"""
RESEARCH_ONLY — pass-below-sleeve-stack-htf

Mechanism layer after CROSS_RESIDUAL_ISO_PAUSE (cross-idio 0/24 ≪0.61%/day;
no more isomorphic cross-* residual micro-variants incl. cross-rank).

Stack already IS-stable but PASS_BELOW_0P61 sleeves under session-order risk
(Asia→London→NY token), optionally with frozen W33 product-core day-rate.
cost×1.5; oil_mass=0; ENABLE=false; no fake leverage / ultrashort / gate relax /
paused-family reopen.

Declared frozen book (best passer per family; a priori session assignment):
  Asia 00–07 UTC : overnight-inventory, unfinished-auction
  London 07–13 UTC: bracketed-auction, holding-cost-wall, one-time-framing,
                    excess-reclaim, acceptance-rejection
  NY 13–21 UTC    : volume-imbalance, cross-beta-shock, smt-divergence

Schemes (all disclosed; success only if measured session-order ≈0.61%/day):
  1) solo_sleeve — each sleeve day-rate proxy at 1% risk
  2) eqw_concurrent — equal-weight daily R across sleeves (1/N risk each)
  3) session_order_token — one 1% risk token per non-overlap session window;
     within session, priority by prior solo day-rate (declared)
  4) naive_sum_ub — Σ solo day-rates (UPPER BOUND only if zero overlap; NOT a claim)
  5) w33_plus_session_order — W33 sealed 0.0846%/day + session_order (disclosure:
     additive only as portfolio proxy; ≠ sealed product ENABLE)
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

from a6research.wave23_er_push_v1 import now_hk, sha256_file, write_json  # type: ignore  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BROKER_EXT,
    install_a6cost,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402
from a6research.wave12_wf_v1 import atr_median, resolve_atr_matched_stops  # type: ignore  # noqa: E402
from a6research.wave6_wf_v1 import IS_FRAC, _calendar_split  # type: ignore  # noqa: E402
from a6research.wave2_coarse_bt_v1 import _mdd_r  # type: ignore  # noqa: E402

ENABLE = False
ALLOW_SEND = False
FAMILY = "pass-below-sleeve-stack-htf"
COST_MULT = 1.5
RISK_FRAC = 0.01
TARGET_DAILY_100X = 0.006110
TARGET_DAILY_200X = 0.007033
W33_DAILY = 0.000846
OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"

# Non-overlapping session windows (UTC) — declared before results.
SESSION_WINDOWS: Dict[str, Tuple[int, int]] = {
    "asia": (0, 7),
    "london": (7, 13),
    "ny": (13, 21),
}

# Frozen PASS_BELOW IS-stable passers (best day-rate per family).
# session + priority declared a priori by mechanism nature / prior published rate.
FROZEN_SLEEVES: Tuple[Dict[str, Any], ...] = (
    {
        "sleeve_id": "overnight-inventory",
        "family": "overnight-inventory-htf",
        "evidence_dir": "thick_edge_overnight_inventory_htf_2026_12_10",
        "cell_id": "XAUUSD-OVNINVHTF-H1-InvWith-RT48-Ready4-B0.10-I0.35-D0.50-TS48",
        "session": "asia",
        "priority": 10,
        "register": "register_overnight_inventory_htf_runners",
        "strats_mod": "overnight_inventory_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "unfinished-auction",
        "family": "unfinished-auction-htf",
        "evidence_dir": "thick_edge_unfinished_auction_htf_2026_12_10",
        "cell_id": "XAUUSD-UAHTF-H4-AucBoth-F18-W0.15-TS18",
        "session": "asia",
        "priority": 20,
        "register": "register_unfinished_auction_htf_runners",
        "strats_mod": "unfinished_auction_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "bracketed-auction",
        "family": "bracketed-auction-htf",
        "evidence_dir": "thick_edge_bracketed_auction_htf_2026_12_10",
        "cell_id": "XAUUSD-BRKAUCHTF-H1-BrkBreak-RT48-Ready4-B0.10-LB5-D0.50-TS48",
        "session": "london",
        "priority": 10,
        "register": "register_bracketed_auction_htf_runners",
        "strats_mod": "bracketed_auction_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "holding-cost-wall",
        "family": "holding-cost-wall-htf",
        "evidence_dir": "thick_edge_holding_cost_wall_htf_2026_12_10",
        "cell_id": "XAUUSD-HOLDINGCOSTWALLHTF-H1-HcwBoth-RT48-Hmin3-Look12-W10.00-E0.50-Fade6-TS48",
        "session": "london",
        "priority": 20,
        "register": "register_holding_cost_wall_htf_runners",
        "strats_mod": "holding_cost_wall_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "one-time-framing",
        "family": "one-time-framing-htf",
        "evidence_dir": "thick_edge_one_time_framing_htf_2026_12_10",
        "cell_id": "XAUUSD-OTFHTF-H1-OtfBoth-RT48-Ready4-Run3-B0.10-TS48",
        "session": "london",
        "priority": 30,
        "register": "register_one_time_framing_htf_runners",
        "strats_mod": "one_time_framing_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "excess-reclaim",
        "family": "excess-reclaim-htf",
        "evidence_dir": "thick_edge_excess_reclaim_htf_2026_12_10",
        "cell_id": "EURUSD-EXHTF-H1-ExShort-RT48-BIN0.05-EX2-D0.50-B0.10-TS48",
        "session": "london",
        "priority": 40,
        "register": "register_excess_reclaim_htf_runners",
        "strats_mod": "excess_reclaim_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "acceptance-rejection",
        "family": "acceptance-rejection-htf",
        "evidence_dir": "thick_edge_acceptance_rejection_htf_2026_12_10",
        "cell_id": "XAUUSD-ACCREJHTF-H1-ArAccept-RT48-Ready4-E0.35-A3-TS48",
        "session": "london",
        "priority": 50,
        "register": "register_acceptance_rejection_htf_runners",
        "strats_mod": "acceptance_rejection_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "volume-imbalance",
        "family": "volume-imbalance-htf",
        "evidence_dir": "thick_edge_volume_imbalance_htf_2026_12_10",
        "cell_id": "XAUUSD-VIHTF-H1-ImbBoth-F48-I0.15-TS48",
        "session": "ny",
        "priority": 10,
        "register": "register_volume_imbalance_htf_runners",
        "strats_mod": "volume_imbalance_htf_strats_v1",
        "ref": None,
    },
    {
        "sleeve_id": "cross-beta-shock",
        "family": "cross-beta-shock-htf",
        "evidence_dir": "thick_edge_cross_beta_shock_htf_2026_12_10",
        "cell_id": "XAUUSD-CBSHTF-H1-CbsFail-L24-M2-R48-TS48-REFUSTEC",
        "session": "ny",
        "priority": 20,
        "register": "register_cross_beta_shock_htf_runners",
        "strats_mod": "cross_beta_shock_htf_strats_v1",
        "ref": "USTEC",
        # USTEC M5 may be absent locally → sealed-metrics-only fallback (no trade stack).
        "allow_sealed_only": True,
        "sealed_day_rate_oos": 0.0005933988942807469,
        "sealed_e_r_oos": 0.09574310775908175,
        "sealed_tpd_oos": 0.6197823615397108,
    },
    {
        "sleeve_id": "smt-divergence",
        "family": "smt-divergence-htf",
        "evidence_dir": "thick_edge_smt_divergence_htf_2026_12_10",
        "cell_id": "XAUUSD-SMTHTF-H1-SmtBoth-SW5-E48-S48-TS48-REFXAGUSD",
        "session": "ny",
        "priority": 30,
        "register": "register_smt_divergence_htf_runners",
        "strats_mod": "smt_divergence_htf_strats_v1",
        "ref": "XAGUSD",
    },
)

NEXT_FAMILY = "regime-vol-budget-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic mechanism after sleeve-stack: "
    "regime-conditional volatility budget / risk-parity across markets "
    "(≠ cross residual iso; ≠ session-range; ≠ bar geom; ≠ paused)"
)


def _day_utc(ts: int) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")


def _hour_utc(ts: int) -> int:
    return int(datetime.fromtimestamp(int(ts), tz=timezone.utc).hour)


def _session_of_ts(ts: int) -> Optional[str]:
    h = _hour_utc(ts)
    for name, (lo, hi) in SESSION_WINDOWS.items():
        if lo <= h < hi:
            return name
    return None


def day_rate_proxy(e_r: float, tpd: float, risk_frac: float = RISK_FRAC) -> float:
    return float(risk_frac) * float(e_r) * float(tpd)


def _pick_m5_npz(cache: Path, symbol: str) -> Path:
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(f"no M5 npz for {symbol} in {cache}")
    return matches[0]


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "auto")
    if not any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        for p in (cache.iterdir() if cache.is_dir() else [])
    ):
        cache = resolve_cache(symbol, "wave32")
    npz_path = _pick_m5_npz(cache, symbol)
    try:
        bars, _meta = mb.load_bars_cache(npz_path)
    except Exception:
        packed = np.load(npz_path, allow_pickle=False)
        bars = packed["bars"]
    info = {
        "npz_path": str(npz_path),
        "bars_sha256": sha256_file(npz_path),
        "m5_n": int(len(bars)),
    }
    return bars, info


def load_frozen_evidence(sleeve: Dict[str, Any]) -> Dict[str, Any]:
    path = (
        EVIDENCE_ROOT
        / sleeve["evidence_dir"]
        / "lines"
        / f"{sleeve['cell_id']}_evidence.json"
    )
    if not path.is_file():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def _import_strats(mod_name: str) -> Any:
    return __import__(f"a6research.{mod_name}", fromlist=[mod_name])


def register_all(w19: Any, w2: Any) -> None:
    seen = set()
    for s in FROZEN_SLEEVES:
        key = s["strats_mod"]
        if key in seen:
            continue
        seen.add(key)
        mod = _import_strats(key)
        getattr(mod, s["register"])(w19, w2)


def run_sleeve_trades(
    w19: Any,
    mb: Any,
    sleeve: Dict[str, Any],
    ev: Dict[str, Any],
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    eur_atr_by_tf: Dict[str, float],
) -> Dict[str, Any]:
    symbol = str(ev["symbol"])
    spec = dict(ev["spec"])
    runner_name = str(ev["runner"])
    tf = str(ev.get("timeframe") or spec.get("tf") or "H1")
    ref = sleeve.get("ref") or ev.get("ref_symbol")

    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))

    if ref:
        if ref not in bar_cache:
            bar_cache[ref] = load_m5(mb, ref)
        ref_m5, _ = bar_cache[ref]
        ref_bars = resample_ohlc(
            ref_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        strats = _import_strats(sleeve["strats_mod"])
        strats.clear_ref_cache()
        strats.set_ref_bars(str(ref), tf, ref_bars)

    # Rebuild params from sealed evidence spec (atr-matched stops resolved fresh).
    params = {
        k: v
        for k, v in (ev.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    # Ensure rtc refreshed at cost×1.5
    try:
        params["rtc_price"] = float(stress_cost_price(symbol, mult=COST_MULT)[1])
    except Exception:
        pass
    params["stop_distance_price"] = None
    params["take_distance_price"] = None
    if "rr_overlay" not in params and "rr" in spec:
        params["rr_overlay"] = float(spec["rr"])

    hid = f"H-PBSTACK-{sleeve['sleeve_id']}-{sleeve['cell_id']}-20261210-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "PASS_BELOW_SLEEVE_STACK_HTF",
        "symbol_key": symbol,
        "family": sleeve["family"],
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": f"pass-below-sleeve-stack:{sleeve['sleeve_id']}",
        "runner": runner_name,
        "params": deepcopy(params),
        "stop_mode": "atr_matched",
        "mechanism": sleeve["family"],
    }

    cost_med, cost_stress, cost_pin = stress_cost_price(symbol, mult=COST_MULT)
    stop, take, atr_pin = resolve_atr_matched_stops(
        bars,
        cost_stress=float(cost_stress),
        eur_atr_med=float(eur_atr_by_tf.get(tf) or atr_median(bars)),
    )
    rr = params.get("rr_overlay")
    if rr is not None:
        take = float(stop) * float(rr)
    params["stop_distance_price"] = stop
    params["take_distance_price"] = take
    params["_atr_stop_pin"] = atr_pin
    params["_cost_stress_mult"] = COST_MULT
    params["_wave19_cost_pin"] = cost_pin

    runner = w19.RUNNERS[runner_name]
    trades = runner(bars, params)
    cost_r = float(cost_stress) / float(stop)

    trade_rows: List[Dict[str, Any]] = []
    for t in trades:
        entry_ts = int(bars["time"][int(t.entry_i)])
        exit_ts = int(bars["time"][int(t.exit_i)])
        r_g = float(t.gross_R())
        trade_rows.append(
            {
                "sleeve_id": sleeve["sleeve_id"],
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
    is_days = span_days * IS_FRAC

    def _er(rows: List[Dict[str, Any]]) -> float:
        if not rows:
            return 0.0
        return float(sum(float(r["r_net_stress"]) for r in rows) / len(rows))

    e_is = _er(is_rows)
    e_oos = _er(oos_rows)
    tpd_oos = float(len(oos_rows)) / oos_days
    tpd_is = float(len(is_rows)) / max(is_days, 1e-9)
    proxy_oos = day_rate_proxy(e_oos, tpd_oos)
    proxy_is = day_rate_proxy(e_is, tpd_is)

    # Session histogram on entry (full)
    sess_hist = {"asia": 0, "london": 0, "ny": 0, "other": 0}
    for r in trade_rows:
        s = r.get("entry_session")
        if s in sess_hist:
            sess_hist[s] += 1
        else:
            sess_hist["other"] += 1

    return {
        "sleeve_id": sleeve["sleeve_id"],
        "family": sleeve["family"],
        "cell_id": sleeve["cell_id"],
        "symbol": symbol,
        "ref_symbol": ref,
        "timeframe": tf,
        "session_assigned": sleeve["session"],
        "priority": int(sleeve["priority"]),
        "n_is": len(is_rows),
        "n_oos": len(oos_rows),
        "n_full": len(trade_rows),
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "tpd_oos": tpd_oos,
        "day_rate_proxy_oos_1pct_risk": proxy_oos,
        "day_rate_proxy_is_1pct_risk": proxy_is,
        "span_days": span_days,
        "t_cut": int(t_cut),
        "entry_session_hist": sess_hist,
        "prior_sealed_day_rate": float(ev.get("day_rate_proxy_oos_1pct_risk") or 0.0),
        "m5": m5_info,
        "trades": trade_rows,
        "ENABLE": False,
    }


def _daily_from_trades(
    trades: List[Dict[str, Any]], *, fold: str = "full", t_cut: Optional[int] = None
) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for tr in trades:
        if fold == "is" and t_cut is not None and int(tr["entry_ts"]) >= t_cut:
            continue
        if fold == "oos" and t_cut is not None and int(tr["entry_ts"]) < t_cut:
            continue
        d = str(tr["exit_day"])
        out[d] = out.get(d, 0.0) + float(tr["r_net_stress"])
    return out


def _mean_active(series: List[float]) -> Optional[float]:
    active = [x for x in series if abs(x) > 1e-15]
    if not active:
        return None
    return float(sum(active) / len(active))


def _proxy_from_daily(
    daily: Dict[str, float], days: List[str], risk_frac: float = RISK_FRAC
) -> Dict[str, Any]:
    series = [float(daily.get(d, 0.0)) for d in days]
    e_r_active = _mean_active(series)
    # trades/day proxy: count of non-zero days / calendar days in fold
    n_active = sum(1 for x in series if abs(x) > 1e-15)
    tpd = float(n_active) / max(len(days), 1)
    # Better: sum of daily R / n_days * risk = mean daily equity move
    mean_daily_r = float(sum(series) / max(len(days), 1))
    day_rate = float(risk_frac) * mean_daily_r
    mdd_r, mdd_pct = _mdd_r(series) if series else (None, None)
    return {
        "n_days": len(days),
        "n_active_days": n_active,
        "mean_daily_r_units": mean_daily_r,
        "e_r_active_day": e_r_active,
        "day_rate_proxy_1pct_risk": day_rate,
        "mdd_r_units": mdd_r,
        "mdd_pct_proxy_1pct_risk": mdd_pct,
        "tpd_active": tpd,
    }


def build_eqw_concurrent(sleeve_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(sleeve_results)
    w = 1.0 / float(n)
    # Use shared cut from first sleeve span
    all_days = sorted(
        {tr["exit_day"] for s in sleeve_results for tr in s["trades"]}
    )
    if not all_days:
        return {"error": "no_trades"}
    cut_i = max(1, min(len(all_days) - 1, int(len(all_days) * IS_FRAC)))
    days_is, days_oos = all_days[:cut_i], all_days[cut_i:]
    daily_by = {
        s["sleeve_id"]: _daily_from_trades(s["trades"]) for s in sleeve_results
    }

    def combo(days: List[str]) -> Dict[str, float]:
        out: Dict[str, float] = {}
        for d in days:
            out[d] = sum(w * float(daily_by[sid].get(d, 0.0)) for sid in daily_by)
        return out

    full = combo(all_days)
    return {
        "scheme": "eqw_concurrent",
        "n_sleeves": n,
        "weight_each": w,
        "note": "Equal-weight daily R; total risk≈1% split across sleeves. Honest concurrent.",
        "full": _proxy_from_daily(full, all_days),
        "is": _proxy_from_daily(combo(days_is), days_is),
        "oos": _proxy_from_daily(combo(days_oos), days_oos),
    }


def build_session_order_token(sleeve_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """One 1% risk token per non-overlap session; within session pick highest priority trade day."""
    # Group sleeves by assigned session; sort by priority
    by_sess: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SESSION_WINDOWS}
    for s in sleeve_results:
        by_sess[s["session_assigned"]].append(s)
    for k in by_sess:
        by_sess[k].sort(key=lambda x: int(x["priority"]))

    all_days = sorted(
        {tr["exit_day"] for s in sleeve_results for tr in s["trades"]}
    )
    if not all_days:
        return {"error": "no_trades"}
    cut_i = max(1, min(len(all_days) - 1, int(len(all_days) * IS_FRAC)))
    days_is, days_oos = all_days[:cut_i], all_days[cut_i:]

    # Pre-index trades by (sleeve, entry_day) keeping only trades whose entry_session
    # matches assigned session (session-order honesty: ignore off-session entries).
    indexed: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    collision_days = 0
    off_session_dropped = 0
    selected_counts: Dict[str, int] = {}
    for s in sleeve_results:
        sid = s["sleeve_id"]
        indexed[sid] = {}
        for tr in s["trades"]:
            if tr.get("entry_session") != s["session_assigned"]:
                off_session_dropped += 1
                continue
            d = str(tr["entry_day"])
            indexed[sid].setdefault(d, []).append(tr)

    def day_r(day: str) -> Tuple[float, Dict[str, Any]]:
        """Sum session tokens for this calendar day (up to 3 × 1% risk units)."""
        total = 0.0
        detail: Dict[str, Any] = {}
        for sess, sleeves in by_sess.items():
            # Collect candidate sleeve R for this day (sum of that sleeve's net R that day)
            cands: List[Tuple[int, str, float]] = []
            for s in sleeves:
                sid = s["sleeve_id"]
                rows = indexed.get(sid, {}).get(day, [])
                if not rows:
                    continue
                # One risk unit: take mean R that day for the sleeve (one token)
                r = float(sum(float(x["r_net_stress"]) for x in rows) / len(rows))
                cands.append((int(s["priority"]), sid, r))
            if not cands:
                detail[sess] = None
                continue
            collision = len(cands) > 1
            cands.sort(key=lambda x: x[0])
            _prio, sid, r = cands[0]
            total += r  # full 1% risk token for this session
            detail[sess] = {
                "sleeve_id": sid,
                "r_net_stress": r,
                "n_candidates": len(cands),
                "collision": collision,
            }
            selected_counts[sid] = selected_counts.get(sid, 0) + 1
        return total, detail

    # Build daily maps
    full_daily: Dict[str, float] = {}
    collision_day_n = 0
    for d in all_days:
        r, det = day_r(d)
        full_daily[d] = r
        if any(
            (det.get(s) or {}).get("collision") for s in SESSION_WINDOWS
        ):
            collision_day_n += 1

    def subset(days: List[str]) -> Dict[str, float]:
        return {d: float(full_daily.get(d, 0.0)) for d in days}

    # Fraction of sleeve trades used (in assigned session)
    n_kept = sum(
        len(indexed[s["sleeve_id"]].get(d, []))
        for s in sleeve_results
        for d in indexed[s["sleeve_id"]]
    )

    return {
        "scheme": "session_order_token",
        "session_windows_utc": {k: {"lo": v[0], "hi": v[1]} for k, v in SESSION_WINDOWS.items()},
        "note": (
            "Non-overlap Asia/London/NY windows; each session gets one 1% risk token; "
            "within-session collision → highest priority sleeve (declared). "
            "Day equity move ≈ risk_frac × Σ session R (up to 3 tokens/day). "
            "Off-session entries dropped. NOT fake broker leverage."
        ),
        "off_session_trades_dropped": off_session_dropped,
        "collision_days": collision_day_n,
        "selected_counts": selected_counts,
        "n_in_session_trades_indexed": n_kept,
        "full": _proxy_from_daily(full_daily, all_days),
        "is": _proxy_from_daily(subset(days_is), days_is),
        "oos": _proxy_from_daily(subset(days_oos), days_oos),
        "max_tokens_per_day": 3,
        "risk_frac_per_token": RISK_FRAC,
    }


def build_naive_sum_ub(sleeve_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    solos = [float(s["day_rate_proxy_oos_1pct_risk"] or 0.0) for s in sleeve_results]
    return {
        "scheme": "naive_sum_ub",
        "note": "Σ solo OOS day-rate proxies — UPPER BOUND only if zero overlap/correlation. NOT a success claim.",
        "solo_oos_day_rates": {
            s["sleeve_id"]: float(s["day_rate_proxy_oos_1pct_risk"] or 0.0)
            for s in sleeve_results
        },
        "sum_oos_day_rate": float(sum(solos)),
        "vs_0p61_gap_x": (
            None
            if sum(solos) <= 0
            else float(TARGET_DAILY_100X / max(sum(solos), 1e-12))
        ),
        "is_success_claim": False,
    }


def capability_block(best_oos: float) -> Dict[str, Any]:
    gap_x = None if best_oos <= 0 else float(TARGET_DAILY_100X / best_oos)
    return {
        "best_oos_day_rate": best_oos,
        "target_0p61": TARGET_DAILY_100X,
        "w33_sealed": W33_DAILY,
        "gap_vs_0p61_x": gap_x,
        "near_0p61": bool(best_oos >= TARGET_DAILY_100X * 0.9),
        "hit_0p61": bool(best_oos >= TARGET_DAILY_100X),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    install_a6cost()

    scope = {
        "family": FAMILY,
        "ENABLE": False,
        "AllowSend": False,
        "cost_mult": COST_MULT,
        "oil_mass": 0.0,
        "cross_residual_iso_pause": True,
        "no_cross_rank": True,
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "n_frozen_sleeves": len(FROZEN_SLEEVES),
        "sleeves": [
            {
                "sleeve_id": s["sleeve_id"],
                "cell_id": s["cell_id"],
                "session": s["session"],
                "priority": s["priority"],
            }
            for s in FROZEN_SLEEVES
        ],
        "session_windows_utc": {
            k: {"lo": v[0], "hi": v[1]} for k, v in SESSION_WINDOWS.items()
        },
        "schemes": [
            "solo_sleeve",
            "eqw_concurrent",
            "session_order_token",
            "naive_sum_ub",
            "w33_plus_session_order",
        ],
        "target_daily_100x": TARGET_DAILY_100X,
        "w33_daily": W33_DAILY,
        "ts_hk_declared": now_hk(),
        "next_family_if_below": NEXT_FAMILY,
    }
    write_json(OUT_DIR / "thick_edge_pass_below_sleeve_stack_htf_scope.json", scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    w2 = mods["wave2_coarse_bt_v1"]
    register_all(w19, w2)
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _ = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for minutes, tf in ((60, "H1"), (240, "H4")):
        eb = resample_ohlc(eur_m5, minutes, 4 if minutes == 60 else 8)
        eur_atr_by_tf[tf] = float(atr_median(eb))

    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    sleeve_results: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []

    sealed_only: List[Dict[str, Any]] = []

    def _has_m5(sym: str) -> bool:
        try:
            c = resolve_cache(sym, "auto")
            return c.is_dir() and any(
                p.name.startswith(f"{sym}_M5_") and p.suffix == ".npz" for p in c.iterdir()
            )
        except Exception:
            return False

    for i, sleeve in enumerate(FROZEN_SLEEVES):
        print(f"[{i+1}/{len(FROZEN_SLEEVES)}] {sleeve['sleeve_id']} {sleeve['cell_id']}", flush=True)
        try:
            ev = load_frozen_evidence(sleeve)
            need = [str(ev.get("symbol") or "")]
            ref = sleeve.get("ref") or ev.get("ref_symbol")
            if ref:
                need.append(str(ref))
            missing = [s for s in need if s and not _has_m5(s)]
            if missing and sleeve.get("allow_sealed_only"):
                sealed_only.append(
                    {
                        "sleeve_id": sleeve["sleeve_id"],
                        "cell_id": sleeve["cell_id"],
                        "missing_m5": missing,
                        "day_rate_proxy_oos_1pct_risk": float(
                            sleeve.get("sealed_day_rate_oos")
                            or ev.get("day_rate_proxy_oos_1pct_risk")
                            or 0.0
                        ),
                        "e_r_oos": float(
                            sleeve.get("sealed_e_r_oos") or ev.get("e_r_oos") or 0.0
                        ),
                        "tpd_oos": float(
                            sleeve.get("sealed_tpd_oos")
                            or ev.get("tpd_oos_measured")
                            or 0.0
                        ),
                        "session_assigned": sleeve["session"],
                        "note": "sealed_metrics_only_no_trade_stack",
                    }
                )
                print(f"  SEALED_ONLY missing_m5={missing}", flush=True)
                continue
            if missing:
                raise FileNotFoundError(f"missing M5 for {missing}")
            row = run_sleeve_trades(
                w19, mb, sleeve, ev, bar_cache, eur_atr_by_tf
            )
            # Persist trades slim
            slim = dict(row)
            trades = slim.pop("trades")
            write_json(
                OUT_DIR / f"sleeve_{sleeve['sleeve_id']}_meta.json",
                {**slim, "n_trades_persisted": len(trades)},
            )
            write_json(
                OUT_DIR / f"sleeve_{sleeve['sleeve_id']}_trades.json",
                {"sleeve_id": sleeve["sleeve_id"], "trades": trades},
            )
            sleeve_results.append(row)
            print(
                f"  n_is={row['n_is']} n_oos={row['n_oos']} "
                f"e_oos={row['e_r_oos']:.4f} proxy={row['day_rate_proxy_oos_1pct_risk']*100:.4f}%/d "
                f"sess_hist={row['entry_session_hist']}",
                flush=True,
            )
        except Exception as e:
            err = {
                "sleeve_id": sleeve["sleeve_id"],
                "error": str(e),
                "traceback": traceback.format_exc()[-2000:],
            }
            errors.append(err)
            print(f"  ERROR {e}", flush=True)

    if len(sleeve_results) < 2:
        summary = {
            "status": "THICK_EDGE_PBSLEEVESTACK_FAILED_INSUFFICIENT_SLEEVES",
            "n_ok": len(sleeve_results),
            "errors": errors,
            "ENABLE": False,
            "success_claim_3y_100x": False,
        }
        write_json(OUT_DIR / "thick_edge_pass_below_sleeve_stack_htf_summary.json", summary)
        return summary

    eqw = build_eqw_concurrent(sleeve_results)
    sess = build_session_order_token(sleeve_results)
    # naive sum includes sealed-only sleeves (disclosed upper bound)
    naive_inputs = list(sleeve_results) + [
        {
            "sleeve_id": s["sleeve_id"],
            "day_rate_proxy_oos_1pct_risk": s["day_rate_proxy_oos_1pct_risk"],
        }
        for s in sealed_only
    ]
    naive = build_naive_sum_ub(naive_inputs)

    sess_oos = float((sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
    eqw_oos = float((eqw.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
    w33_plus = {
        "scheme": "w33_plus_session_order",
        "note": (
            "W33 sealed smooth day-rate + session_order OOS proxy. "
            "Portfolio additive proxy only; may double-count correlated XAU risk; "
            "≠ ENABLE; ≠ sealed product claim."
        ),
        "w33_daily": W33_DAILY,
        "session_order_oos": sess_oos,
        "sum_proxy": float(W33_DAILY + sess_oos),
        "is_success_claim": False,
    }

    best_oos = max(sess_oos, eqw_oos, float(w33_plus["sum_proxy"]))
    # Primary measured scheme for gate = session_order (the mechanism under test)
    primary = sess_oos
    hit = primary >= TARGET_DAILY_100X
    cap = capability_block(primary)
    cap_w33 = capability_block(float(w33_plus["sum_proxy"]))

    if hit:
        status = "THICK_EDGE_PBSLEEVESTACK_HIT_0P61"
    elif primary > 0:
        status = "THICK_EDGE_PBSLEEVESTACK_PASS_BELOW_0P61"
    else:
        status = "THICK_EDGE_PBSLEEVESTACK_ZERO_OR_NEG"

    solos = [
        {
            "sleeve_id": s["sleeve_id"],
            "cell_id": s["cell_id"],
            "symbol": s["symbol"],
            "session_assigned": s["session_assigned"],
            "n_is": s["n_is"],
            "n_oos": s["n_oos"],
            "e_r_is": s["e_r_is"],
            "e_r_oos": s["e_r_oos"],
            "day_rate_proxy_oos_1pct_risk": s["day_rate_proxy_oos_1pct_risk"],
            "entry_session_hist": s["entry_session_hist"],
            "prior_sealed_day_rate": s["prior_sealed_day_rate"],
        }
        for s in sleeve_results
    ]

    summary: Dict[str, Any] = {
        "kind": "PASS_BELOW_SLEEVE_STACK_HTF",
        "family": FAMILY,
        "status": status,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_mult": COST_MULT,
        "success_claim_3y_100x": bool(hit),
        "near_0p61_claim": bool(cap["near_0p61"]),
        "cross_residual_iso_pause_honored": True,
        "no_cross_rank": True,
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "n_sleeves_ok": len(sleeve_results),
        "n_sleeves_declared": len(FROZEN_SLEEVES),
        "n_sealed_only": len(sealed_only),
        "sealed_only": sealed_only,
        "errors": errors,
        "solos": solos,
        "eqw_concurrent": eqw,
        "session_order_token": sess,
        "naive_sum_ub": naive,
        "w33_plus_session_order": w33_plus,
        "primary_scheme": "session_order_token",
        "primary_oos_day_rate": primary,
        "capability_gap_primary": cap,
        "capability_gap_w33_plus": cap_w33,
        "distance_zh": (
            f"session_order OOS≈{primary*100:.4f}%/日；"
            f"eqw≈{eqw_oos*100:.4f}%/日；"
            f"naive_sum_ub≈{naive['sum_oos_day_rate']*100:.4f}%/日（非宣稱）；"
            f"W33+session≈{w33_plus['sum_proxy']*100:.4f}%/日（組合代理）；"
            f"目標0.61% 差約{(cap.get('gap_vs_0p61_x') or float('nan')):.2f}×"
        ),
        "next_family": NEXT_FAMILY if not hit else None,
        "next_shortest_step": None if hit else NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_pass_below_sleeve_stack_htf_summary.json", summary)
    handoff = {
        "family": FAMILY,
        "status": status,
        "primary_oos_day_rate": primary,
        "hit_0p61": hit,
        "success_claim_3y_100x": bool(hit),
        "ENABLE": False,
        "next_family": summary["next_family"],
        "distance_zh": summary["distance_zh"],
        "evidence_dir": str(OUT_DIR),
    }
    write_json(OUT_DIR / "thick_edge_pass_below_sleeve_stack_htf_handoff.json", handoff)
    print(json.dumps(handoff, ensure_ascii=False, indent=2), flush=True)
    return summary


if __name__ == "__main__":
    main()

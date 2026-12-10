"""
RESEARCH_ONLY — orthogonal-edge-sleeve-htf

Upstream: regime-vol-budget-htf claimable best OOS ≈0.234%/day (gap ≈2.61× to 0.61%).
CROSS_RESIDUAL_ISO_PAUSE honored; no paused-family reopen; no fake leverage; no gate relax.

Mechanism (≠ cross-residual iso; ≠ paused calendar/bar/session-range/meanrev-stat/
opening-gap/MP/BAR_OHLC/CALENDAR_OPEN_LIQ; ≠ ultrashort):
  Admit already IS-stable PASS_BELOW sleeves that were NOT in the sleeve-stack book,
  only if their daily-R correlation vs the base session_order book is low
  (|ρ| ≤ CORR_MAX, declared a priori). Then rebuild session_order with base + admitted.

Candidate orthogonal passers (frozen cells; ≠ micro-variant reopen):
  1) fvg-imbalance-fill   EURUSD H1 FillShort   → London (sealed ≈0.082%/d)
  2) inversion-fvg        XAGUSD H1 InvBoth     → NY     (sealed ≈0.014%/d)
  3) pair-spread-zscore   XAG→XAU H1 L144       → London (sealed ≈0.031%/d)
     (pair-spread ≠ MEANREV_STAT_PAUSE ADF/Hurst/VR/KPSS/HL micro-layer)

CORR_MAX = 0.45 (Pearson on overlapping calendar daily R; abs).
Priority within session declared a priori by sealed solo day-rate
(lower number wins collisions — same rule as sleeve-stack).

cost×1.5; oil_mass=0; ENABLE=false.
Primary claim = session_order OOS day-rate with base+admitted ≥ 0.61%/day.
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
from a6research.pass_below_sleeve_stack_htf_v1 import (  # type: ignore  # noqa: E402
    FROZEN_SLEEVES,
    RISK_FRAC,
    SESSION_WINDOWS,
    TARGET_DAILY_100X,
    W33_DAILY,
    _daily_from_trades,
    _day_utc,
    _hour_utc,
    _proxy_from_daily,
    _session_of_ts,
    build_eqw_concurrent,
    build_naive_sum_ub,
    build_session_order_token,
    capability_block,
    day_rate_proxy,
    load_m5,
)

ENABLE = False
ALLOW_SEND = False
FAMILY = "orthogonal-edge-sleeve-htf"
COST_MULT = 1.5
CORR_MAX = 0.45  # |Pearson ρ| ceiling for admission (declared a priori)
OUT_DIR = (
    REPO_ROOT / "research" / "evidence" / "thick_edge_orthogonal_edge_sleeve_htf_2026_12_10"
)
UPSTREAM_STACK = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"
)
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"

NEXT_FAMILY = "realized-skew-fade-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic after orthogonal-edge-sleeve: "
    "realized-skew-fade-htf — fade after extreme signed multi-day return skew "
    "(≠ cross-residual iso; ≠ paused meanrev-stat ADF/Hurst/VR/KPSS; ≠ calendar/"
    "bar/session-range; ≠ fake leverage; ≠ gate relax)"
)

# Already IS-stable PASS_BELOW passers NOT in sleeve-stack (orthogonal search set).
CANDIDATE_SLEEVES: Tuple[Dict[str, Any], ...] = (
    {
        "sleeve_id": "fvg-imbalance-fill",
        "family": "fvg-imbalance-fill-htf",
        "evidence_dir": "thick_edge_fvg_imbalance_fill_htf_2026_12_10",
        "cell_id": "EURUSD-FVGHTF-H1-FillShort-F48-G0p15-TS48",
        "session": "london",
        # sealed ≈0.082%/d > bracketed ≈0.071 → highest London priority
        "priority": 5,
        "register": "register_fvg_imbalance_fill_htf_runners",
        "strats_mod": "fvg_imbalance_fill_htf_strats_v1",
        "ref": None,
        "peer": None,
        "sealed_day_rate_oos": 0.0008189154993193527,
    },
    {
        "sleeve_id": "pair-spread-zscore",
        "family": "pair-spread-zscore-meanrev-htf",
        "evidence_dir": "thick_edge_pair_spread_zscore_2026_12_10",
        "cell_id": "XAGUSD_to_XAUUSD-PSZ-H1-L144-Z2p0-TS48",
        "session": "london",
        # sealed ≈0.031%/d → between OTF(30) and excess(40)
        "priority": 35,
        "register": "register_pair_spread_zscore_runners",
        "strats_mod": "pair_spread_zscore_meanrev_strats_v1",
        "ref": None,
        "peer": "XAGUSD",  # signal peer; traded = XAUUSD from evidence
        "sealed_day_rate_oos": 0.00031306615116426896,
    },
    {
        "sleeve_id": "inversion-fvg",
        "family": "inversion-fvg-htf",
        "evidence_dir": "thick_edge_inversion_fvg_htf_2026_12_10",
        "cell_id": "XAGUSD-IFVGHTF-H1-InvBoth-I48-R24-G0p15-TS48",
        "session": "ny",
        # sealed ≈0.014%/d → after SMT(30)
        "priority": 40,
        "register": "register_inversion_fvg_htf_runners",
        "strats_mod": "inversion_fvg_htf_strats_v1",
        "ref": None,
        "peer": None,
        "sealed_day_rate_oos": 0.00013859978489822415,
    },
)


def _import_strats(mod_name: str) -> Any:
    return __import__(f"a6research.{mod_name}", fromlist=[mod_name])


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


def load_base_sleeves() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for sleeve in FROZEN_SLEEVES:
        sid = sleeve["sleeve_id"]
        meta_p = UPSTREAM_STACK / f"sleeve_{sid}_meta.json"
        trades_p = UPSTREAM_STACK / f"sleeve_{sid}_trades.json"
        if not meta_p.is_file() or not trades_p.is_file():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        trades = list(
            (json.loads(trades_p.read_text(encoding="utf-8")).get("trades") or [])
        )
        rows.append(
            {
                "sleeve_id": sid,
                "family": meta.get("family") or sleeve["family"],
                "cell_id": meta.get("cell_id") or sleeve["cell_id"],
                "symbol": meta["symbol"],
                "session_assigned": meta.get("session_assigned") or sleeve["session"],
                "priority": int(meta.get("priority") or sleeve["priority"]),
                "n_is": int(meta.get("n_is") or 0),
                "n_oos": int(meta.get("n_oos") or 0),
                "e_r_is": float(meta.get("e_r_is") or 0.0),
                "e_r_oos": float(meta.get("e_r_oos") or 0.0),
                "day_rate_proxy_oos_1pct_risk": float(
                    meta.get("day_rate_proxy_oos_1pct_risk") or 0.0
                ),
                "entry_session_hist": meta.get("entry_session_hist") or {},
                "t_cut": int(meta.get("t_cut") or 0),
                "trades": trades,
                "is_base": True,
                "is_orthogonal_candidate": False,
            }
        )
    return rows


def pearson_corr(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 8:
        return None
    ax = float(sum(xs) / n)
    ay = float(sum(ys) / n)
    num = 0.0
    dx = 0.0
    dy = 0.0
    for a, b in zip(xs, ys):
        xa = a - ax
        yb = b - ay
        num += xa * yb
        dx += xa * xa
        dy += yb * yb
    if dx <= 1e-18 or dy <= 1e-18:
        return 0.0
    return float(num / math.sqrt(dx * dy))


def daily_r_series(trades: List[Dict[str, Any]]) -> Dict[str, float]:
    return _daily_from_trades(trades, fold="full")


def corr_vs_base(
    candidate_daily: Dict[str, float], base_daily: Dict[str, float]
) -> Dict[str, Any]:
    days = sorted(set(candidate_daily) | set(base_daily))
    xs = [float(base_daily.get(d, 0.0)) for d in days]
    ys = [float(candidate_daily.get(d, 0.0)) for d in days]
    # Also active-overlap (either nonzero)
    active_days = [
        d
        for d in days
        if abs(base_daily.get(d, 0.0)) > 1e-15 or abs(candidate_daily.get(d, 0.0)) > 1e-15
    ]
    xs_a = [float(base_daily.get(d, 0.0)) for d in active_days]
    ys_a = [float(candidate_daily.get(d, 0.0)) for d in active_days]
    rho_full = pearson_corr(xs, ys)
    rho_active = pearson_corr(xs_a, ys_a)
    # Admission uses abs(rho_full); disclose both
    rho_use = rho_full if rho_full is not None else rho_active
    abs_rho = None if rho_use is None else abs(float(rho_use))
    admitted = bool(abs_rho is not None and abs_rho <= CORR_MAX)
    return {
        "n_days_union": len(days),
        "n_days_active_either": len(active_days),
        "rho_full": rho_full,
        "rho_active_either": rho_active,
        "rho_used": rho_use,
        "abs_rho_used": abs_rho,
        "corr_max": CORR_MAX,
        "admitted_by_corr": admitted,
    }


def register_candidates(w19: Any, w2: Any) -> None:
    seen = set()
    for s in CANDIDATE_SLEEVES:
        key = s["strats_mod"]
        if key in seen:
            continue
        seen.add(key)
        mod = _import_strats(key)
        getattr(mod, s["register"])(w19, w2)


def run_candidate_trades(
    w19: Any,
    mb: Any,
    sleeve: Dict[str, Any],
    ev: Dict[str, Any],
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    eur_atr_by_tf: Dict[str, float],
) -> Dict[str, Any]:
    symbol = str(ev.get("symbol") or ev.get("traded") or "")
    spec = dict(ev["spec"])
    runner_name = str(ev["runner"])
    tf = str(ev.get("timeframe") or spec.get("tf") or "H1")
    peer = sleeve.get("peer") or ev.get("peer")
    ref = sleeve.get("ref") or ev.get("ref_symbol")

    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))

    strats = _import_strats(sleeve["strats_mod"])
    if peer:
        if peer not in bar_cache:
            bar_cache[str(peer)] = load_m5(mb, str(peer))
        peer_m5, _ = bar_cache[str(peer)]
        peer_bars = resample_ohlc(
            peer_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        if hasattr(strats, "clear_peer_cache"):
            strats.clear_peer_cache()
        if hasattr(strats, "set_peer_bars"):
            strats.set_peer_bars(str(peer), tf, peer_bars)
    if ref:
        if ref not in bar_cache:
            bar_cache[str(ref)] = load_m5(mb, str(ref))
        ref_m5, _ = bar_cache[str(ref)]
        ref_bars = resample_ohlc(
            ref_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        if hasattr(strats, "clear_ref_cache"):
            strats.clear_ref_cache()
        if hasattr(strats, "set_ref_bars"):
            strats.set_ref_bars(str(ref), tf, ref_bars)

    params = {
        k: v
        for k, v in (ev.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    try:
        params["rtc_price"] = float(stress_cost_price(symbol, mult=COST_MULT)[1])
    except Exception:
        pass
    params["stop_distance_price"] = None
    params["take_distance_price"] = None
    if "rr_overlay" not in params and "rr" in spec:
        params["rr_overlay"] = float(spec["rr"])
    if peer and "peer" not in params:
        params["peer"] = str(peer)

    hid = f"H-ORTHO-{sleeve['sleeve_id']}-{sleeve['cell_id']}-20261210-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "ORTHOGONAL_EDGE_SLEEVE_HTF",
        "symbol_key": symbol,
        "family": sleeve["family"],
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": f"orthogonal-edge-sleeve:{sleeve['sleeve_id']}",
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
    proxy_oos = day_rate_proxy(e_oos, tpd_oos)
    proxy_is = day_rate_proxy(e_is, float(len(is_rows)) / max(is_days, 1e-9))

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
        "peer": peer,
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
        "prior_sealed_day_rate": float(
            sleeve.get("sealed_day_rate_oos")
            or ev.get("day_rate_proxy_oos_1pct_risk")
            or 0.0
        ),
        "m5": m5_info,
        "trades": trade_rows,
        "is_base": False,
        "is_orthogonal_candidate": True,
        "ENABLE": False,
    }


def session_order_daily_map(sleeve_results: List[Dict[str, Any]]) -> Dict[str, float]:
    """Rebuild session_order daily R map (same rules as build_session_order_token)."""
    by_sess: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SESSION_WINDOWS}
    for s in sleeve_results:
        by_sess[s["session_assigned"]].append(s)
    for k in by_sess:
        by_sess[k].sort(key=lambda x: int(x["priority"]))

    indexed: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for s in sleeve_results:
        sid = s["sleeve_id"]
        indexed[sid] = {}
        for tr in s["trades"]:
            if tr.get("entry_session") != s["session_assigned"]:
                continue
            d = str(tr["entry_day"])
            indexed[sid].setdefault(d, []).append(tr)

    all_days = sorted(
        {tr["exit_day"] for s in sleeve_results for tr in s["trades"]}
        | {tr["entry_day"] for s in sleeve_results for tr in s["trades"]}
    )
    full_daily: Dict[str, float] = {}
    for day in all_days:
        total = 0.0
        for _sess, sleeves in by_sess.items():
            cands: List[Tuple[int, str, float]] = []
            for s in sleeves:
                sid = s["sleeve_id"]
                rows = indexed.get(sid, {}).get(day, [])
                if not rows:
                    continue
                r = float(sum(float(x["r_net_stress"]) for x in rows) / len(rows))
                cands.append((int(s["priority"]), sid, r))
            if not cands:
                continue
            cands.sort(key=lambda x: x[0])
            total += cands[0][2]
        full_daily[day] = total
    return full_daily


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
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "paused_families_not_reopened": True,
        "corr_max": CORR_MAX,
        "base_sleeves_n": len(FROZEN_SLEEVES),
        "candidates": [
            {
                "sleeve_id": s["sleeve_id"],
                "cell_id": s["cell_id"],
                "session": s["session"],
                "priority": s["priority"],
                "sealed_day_rate_oos": s["sealed_day_rate_oos"],
            }
            for s in CANDIDATE_SLEEVES
        ],
        "target_daily_100x": TARGET_DAILY_100X,
        "w33_daily": W33_DAILY,
        "ts_hk_declared": now_hk(),
        "next_family_if_below": NEXT_FAMILY,
        "note": (
            "Admit IS-stable PASS_BELOW sleeves outside current stack iff "
            f"|ρ|≤{CORR_MAX} vs base session_order daily R; then restack."
        ),
    }
    write_json(OUT_DIR / "thick_edge_orthogonal_edge_sleeve_htf_scope.json", scope)

    base_sleeves = load_base_sleeves()
    if len(base_sleeves) < 2:
        summary = {
            "status": "THICK_EDGE_ORTHOSLEEVE_FAILED_NO_BASE",
            "n_base": len(base_sleeves),
            "ENABLE": False,
            "success_claim_3y_100x": False,
        }
        write_json(OUT_DIR / "thick_edge_orthogonal_edge_sleeve_htf_summary.json", summary)
        return summary

    base_sess = build_session_order_token(base_sleeves)
    base_oos = float((base_sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
    base_daily = session_order_daily_map(base_sleeves)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    w2 = mods["wave2_coarse_bt_v1"]
    register_candidates(w19, w2)
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _ = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for minutes, tf in ((60, "H1"), (240, "H4")):
        eb = resample_ohlc(eur_m5, minutes, 4 if minutes == 60 else 8)
        eur_atr_by_tf[tf] = float(atr_median(eb))

    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    candidate_rows: List[Dict[str, Any]] = []
    corr_rows: List[Dict[str, Any]] = []
    admitted: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []

    for i, sleeve in enumerate(CANDIDATE_SLEEVES):
        print(
            f"[cand {i+1}/{len(CANDIDATE_SLEEVES)}] {sleeve['sleeve_id']} "
            f"{sleeve['cell_id']}",
            flush=True,
        )
        try:
            ev = load_frozen_evidence(sleeve)
            row = run_candidate_trades(
                w19, mb, sleeve, ev, bar_cache, eur_atr_by_tf
            )
            cand_daily = daily_r_series(row["trades"])
            corr = corr_vs_base(cand_daily, base_daily)
            # Also require positive measured OOS proxy (no negative orthogonal)
            pos_ok = float(row["day_rate_proxy_oos_1pct_risk"]) > 0.0
            # Reconfirm IS sample floor (already sealed; disclose)
            n_is_ok = int(row["n_is"]) >= 100
            e_is_ok = float(row["e_r_is"]) >= 0.03
            admit = bool(corr["admitted_by_corr"] and pos_ok and n_is_ok and e_is_ok)
            pack = {
                "sleeve_id": sleeve["sleeve_id"],
                "cell_id": sleeve["cell_id"],
                "family": sleeve["family"],
                "session_assigned": sleeve["session"],
                "priority": sleeve["priority"],
                "solo_oos_day_rate": float(row["day_rate_proxy_oos_1pct_risk"]),
                "sealed_oos_day_rate": float(sleeve["sealed_day_rate_oos"]),
                "n_is": row["n_is"],
                "n_oos": row["n_oos"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "entry_session_hist": row["entry_session_hist"],
                "corr": corr,
                "pos_ok": pos_ok,
                "n_is_ok": n_is_ok,
                "e_is_ok": e_is_ok,
                "admitted": admit,
            }
            corr_rows.append(pack)
            slim = dict(row)
            trades = slim.pop("trades")
            write_json(
                OUT_DIR / f"cand_{sleeve['sleeve_id']}_meta.json",
                {**slim, "n_trades_persisted": len(trades), "corr_pack": pack},
            )
            write_json(
                OUT_DIR / f"cand_{sleeve['sleeve_id']}_trades.json",
                {"sleeve_id": sleeve["sleeve_id"], "trades": trades},
            )
            row["corr_pack"] = pack
            candidate_rows.append(row)
            if admit:
                admitted.append(row)
                print(
                    f"  ADMIT ρ={corr['rho_used']:.3f} |ρ|={corr['abs_rho_used']:.3f} "
                    f"proxy={row['day_rate_proxy_oos_1pct_risk']*100:.4f}%/d",
                    flush=True,
                )
            else:
                rejected.append(pack)
                print(
                    f"  REJECT ρ={corr.get('rho_used')} |ρ|={corr.get('abs_rho_used')} "
                    f"pos={pos_ok} n_is_ok={n_is_ok} e_is_ok={e_is_ok} "
                    f"proxy={row['day_rate_proxy_oos_1pct_risk']*100:.4f}%/d",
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

    stacked = list(base_sleeves) + list(admitted)
    base_only_sess = base_sess
    stacked_sess = build_session_order_token(stacked)
    stacked_eqw = build_eqw_concurrent(stacked)
    stacked_naive = build_naive_sum_ub(stacked)

    # Disclosure: base + all candidates regardless of corr (UB if all admitted)
    all_cand_stack = list(base_sleeves) + list(candidate_rows)
    all_cand_sess = (
        build_session_order_token(all_cand_stack) if candidate_rows else None
    )

    sess_oos = float(
        (stacked_sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0
    )
    eqw_oos = float(
        (stacked_eqw.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0
    )
    all_cand_oos = (
        float((all_cand_sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
        if all_cand_sess
        else None
    )
    w33_plus = {
        "scheme": "w33_plus_ortho_session",
        "note": "W33 sealed + orthogonal-admitted session_order — disclosure proxy only.",
        "w33_daily": W33_DAILY,
        "session_order_oos": sess_oos,
        "sum_proxy": float(W33_DAILY + sess_oos),
        "is_success_claim": False,
    }

    primary = sess_oos
    hit = primary >= TARGET_DAILY_100X
    cap = capability_block(primary)
    lift_vs_base = primary - base_oos

    if hit:
        status = "THICK_EDGE_ORTHOSLEEVE_HIT_0P61"
    elif primary > 0:
        status = "THICK_EDGE_ORTHOSLEEVE_PASS_BELOW_0P61"
    else:
        status = "THICK_EDGE_ORTHOSLEEVE_ZERO_OR_NEG"

    summary: Dict[str, Any] = {
        "kind": "ORTHOGONAL_EDGE_SLEEVE_HTF",
        "family": FAMILY,
        "status": status,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_mult": COST_MULT,
        "success_claim_3y_100x": bool(hit),
        "near_0p61_claim": bool(cap["near_0p61"]),
        "cross_residual_iso_pause_honored": True,
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "paused_families_not_reopened": True,
        "corr_max": CORR_MAX,
        "n_base_sleeves": len(base_sleeves),
        "n_candidates_ran": len(candidate_rows),
        "n_admitted": len(admitted),
        "n_rejected": len(rejected),
        "errors": errors,
        "base_session_order_oos": base_oos,
        "upstream_regime_vol_budget_oos": 0.002338,
        "corr_table": corr_rows,
        "admitted_sleeve_ids": [s["sleeve_id"] for s in admitted],
        "rejected": rejected,
        "base_session_order": {
            "oos": base_only_sess.get("oos"),
            "is": base_only_sess.get("is"),
            "selected_counts": base_only_sess.get("selected_counts"),
        },
        "stacked_session_order": stacked_sess,
        "stacked_eqw": stacked_eqw,
        "stacked_naive_ub": stacked_naive,
        "all_candidates_forced_session_oos_disclosure": all_cand_oos,
        "all_candidates_forced_note": (
            "Disclosure only: stack base+all candidates ignoring corr gate. "
            "NOT a success claim if any failed corr."
        ),
        "w33_plus_ortho_session": w33_plus,
        "primary_scheme": "session_order_token_base_plus_admitted",
        "primary_oos_day_rate": primary,
        "lift_vs_base_oos": lift_vs_base,
        "capability_gap_primary": cap,
        "distance_zh": (
            f"ortho session_order OOS≈{primary*100:.4f}%/日"
            f"（base≈{base_oos*100:.4f}%；抬升{lift_vs_base*100:.4f}pp；"
            f"准入{len(admitted)}/{len(CANDIDATE_SLEEVES)}；"
            f"eqw≈{eqw_oos*100:.4f}%；naive_ub≈{stacked_naive['sum_oos_day_rate']*100:.4f}%；"
            f"目標0.61% 差約{(cap.get('gap_vs_0p61_x') or float('nan')):.2f}×）"
        ),
        "next_family": None if hit else NEXT_FAMILY,
        "next_shortest_step": None if hit else NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_orthogonal_edge_sleeve_htf_summary.json", summary)
    handoff = {
        "family": FAMILY,
        "status": status,
        "primary_oos_day_rate": primary,
        "base_oos_day_rate": base_oos,
        "n_admitted": len(admitted),
        "admitted_sleeve_ids": summary["admitted_sleeve_ids"],
        "hit_0p61": hit,
        "success_claim_3y_100x": bool(hit),
        "ENABLE": False,
        "next_family": summary["next_family"],
        "distance_zh": summary["distance_zh"],
        "evidence_dir": str(OUT_DIR),
    }
    write_json(OUT_DIR / "thick_edge_orthogonal_edge_sleeve_htf_handoff.json", handoff)
    print(json.dumps(handoff, ensure_ascii=False, indent=2), flush=True)
    return summary


if __name__ == "__main__":
    main()

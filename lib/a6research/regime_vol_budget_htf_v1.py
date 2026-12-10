"""
RESEARCH_ONLY — regime-vol-budget-htf

Upstream: pass-below-sleeve-stack-htf session_order OOS ≈0.232%/day
(gap ≈2.63× to 0.61%). CROSS_RESIDUAL_ISO_PAUSE honored.

Mechanism (≠ cross-residual iso; ≠ paused families; ≠ fake leverage):
  Reuse sealed sleeve-stack trade books. Overlay regime / realized-vol
  risk-budget allocation on the same Asia/London/NY session-order token
  skeleton. Total daily equity-risk budget stays ≤ 3 × 1% (same as
  session_order). Within that envelope, redistribute token weights by
  inverse-vol / ATR-percentile regime. Mean active scale ≤ 1.0 on the
  primary claim schemes (no VS<1 / risk_frac inflation to fake day-rate).

Schemes (declared a priori; success only if primary ≥ 0.61%/day):
  1) session_order_baseline — exact sleeve-stack control (same day calendar)
  2) inv_vol_parity_renorm — token_w ∝ 1/σ; renorm mean active scale = 1
  3) low_vol_tilt_renorm — low ATR%ile → higher w; high → lower; mean = 1
  4) unused_recycle_cap3 — DISCLOSURE ONLY / structural UB: idle session
     budget recycled so daily Σw=3 on active days. Raises mean deployed
     risk vs time-multiplex 1%/window → NOT a success claim (fake-leverage
     risk inflation).
  5) combo_tilt_recycle — same honesty class as (4); disclosure only
  6) w33_plus_best_rvb — W33 sealed + best CLAIMABLE RVB (disclosure proxy)

Primary claim set = schemes with mean_active_token_scale ≤ 1 and
per-session weight ≤ 1 (honest time-multiplex tokens). Recycle ≠ claimable.

cost×1.5; oil_mass=0; ENABLE=false; ultrashort paused.
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import now_hk, sha256_file, write_json  # type: ignore  # noqa: E402
from a6research.wave33_is_stable_v1 import install_a6cost, resolve_cache  # type: ignore  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.wave2_coarse_bt_v1 import _mdd_r  # type: ignore  # noqa: E402
from a6research.wave6_wf_v1 import IS_FRAC  # type: ignore  # noqa: E402
from a6research.pass_below_sleeve_stack_htf_v1 import (  # type: ignore  # noqa: E402
    FROZEN_SLEEVES,
    RISK_FRAC,
    SESSION_WINDOWS,
    TARGET_DAILY_100X,
    W33_DAILY,
    _proxy_from_daily,
    _session_of_ts,
    build_session_order_token,
    day_rate_proxy,
)

ENABLE = False
ALLOW_SEND = False
FAMILY = "regime-vol-budget-htf"
COST_MULT = 1.5
ATR_LEN = 14
ATR_LOOKBACK = 60  # D1 ATR percentile lookback (signal day excluded)
OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_regime_vol_budget_htf_2026_12_10"
UPSTREAM_EVIDENCE = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"
)

NEXT_FAMILY = "orthogonal-edge-sleeve-htf"
NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic after regime-vol-budget: discover / admit "
    "orthogonal IS-stable sleeves (new mechanism, low correlation to current "
    "PASS_BELOW book) to raise stackable day-rate UB — ≠ cross-residual iso; "
    "≠ paused calendar/bar/session-range; ≠ fake leverage; ≠ gate relax"
)


def _day_utc(ts: int) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")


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


def load_m5(symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "auto")
    if not any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        for p in (cache.iterdir() if cache.is_dir() else [])
    ):
        cache = resolve_cache(symbol, "wave32")
    npz_path = _pick_m5_npz(cache, symbol)
    try:
        from a6research import mt5_bars_v1 as mb  # type: ignore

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


def _true_range(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    prev_c = np.roll(c, 1)
    prev_c[0] = c[0]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    return tr.astype(np.float64)


def daily_atr_map(m5: np.ndarray, atr_len: int = ATR_LEN) -> Dict[str, float]:
    """D1 ATR(atr_len) keyed by UTC calendar day of the D1 bar open."""
    d1 = resample_ohlc(m5, 1440, min_children=12)
    if len(d1) < atr_len + 2:
        return {}
    tr = _true_range(d1["high"], d1["low"], d1["close"])
    atr = np.full(len(d1), np.nan, dtype=np.float64)
    # SMA of TR
    csum = np.cumsum(tr)
    for i in range(atr_len - 1, len(d1)):
        lo = i - atr_len + 1
        prev = csum[lo - 1] if lo > 0 else 0.0
        atr[i] = (csum[i] - prev) / float(atr_len)
    out: Dict[str, float] = {}
    for i in range(len(d1)):
        if not np.isfinite(atr[i]) or atr[i] <= 0:
            continue
        out[_day_utc(int(d1["time"][i]))] = float(atr[i])
    return out


def atr_pctile(
    day: str, atr_by_day: Dict[str, float], lookback: int = ATR_LOOKBACK
) -> Optional[float]:
    """Percentile rank of prior-day ATR vs previous `lookback` days (excl. signal day)."""
    days = sorted(atr_by_day.keys())
    if day not in atr_by_day:
        # use previous available day
        prev = [d for d in days if d < day]
        if not prev:
            return None
        day = prev[-1]
    idx = days.index(day)
    if idx <= 0:
        return None
    # signal uses ATR of previous complete day
    ref_i = idx - 1
    hist = []
    for j in range(max(0, ref_i - lookback + 1), ref_i + 1):
        hist.append(atr_by_day[days[j]])
    if len(hist) < max(10, lookback // 4):
        return None
    ref = hist[-1]
    # percentile of ref among hist
    return float(sum(1 for x in hist if x <= ref) / len(hist))


def load_upstream_sleeves() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for sleeve in FROZEN_SLEEVES:
        sid = sleeve["sleeve_id"]
        meta_p = UPSTREAM_EVIDENCE / f"sleeve_{sid}_meta.json"
        trades_p = UPSTREAM_EVIDENCE / f"sleeve_{sid}_trades.json"
        if not meta_p.is_file() or not trades_p.is_file():
            # sealed-only sleeves have no trade stack — skip for RVB overlays
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        trades_blob = json.loads(trades_p.read_text(encoding="utf-8"))
        trades = list(trades_blob.get("trades") or [])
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
            }
        )
    return rows


def _select_session_candidates(
    sleeve_results: List[Dict[str, Any]],
) -> Tuple[
    Dict[str, Dict[str, List[Dict[str, Any]]]],
    Dict[str, List[Dict[str, Any]]],
    int,
]:
    """Index in-session trades; group sleeves by assigned session."""
    by_sess: Dict[str, List[Dict[str, Any]]] = {k: [] for k in SESSION_WINDOWS}
    for s in sleeve_results:
        by_sess[s["session_assigned"]].append(s)
    for k in by_sess:
        by_sess[k].sort(key=lambda x: int(x["priority"]))

    indexed: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    off = 0
    for s in sleeve_results:
        sid = s["sleeve_id"]
        indexed[sid] = {}
        for tr in s["trades"]:
            if tr.get("entry_session") != s["session_assigned"]:
                off += 1
                continue
            d = str(tr["entry_day"])
            indexed[sid].setdefault(d, []).append(tr)
    return indexed, by_sess, off


def _day_session_picks(
    day: str,
    by_sess: Dict[str, List[Dict[str, Any]]],
    indexed: Dict[str, Dict[str, List[Dict[str, Any]]]],
) -> Dict[str, Optional[Dict[str, Any]]]:
    """For each session, pick highest-priority sleeve's mean R that day (or None)."""
    out: Dict[str, Optional[Dict[str, Any]]] = {}
    for sess, sleeves in by_sess.items():
        cands: List[Tuple[int, str, str, float]] = []
        for s in sleeves:
            sid = s["sleeve_id"]
            rows = indexed.get(sid, {}).get(day, [])
            if not rows:
                continue
            r = float(sum(float(x["r_net_stress"]) for x in rows) / len(rows))
            cands.append((int(s["priority"]), sid, str(s["symbol"]), r))
        if not cands:
            out[sess] = None
            continue
        cands.sort(key=lambda x: x[0])
        _p, sid, sym, r = cands[0]
        out[sess] = {
            "sleeve_id": sid,
            "symbol": sym,
            "r_net_stress": r,
            "n_candidates": len(cands),
            "collision": len(cands) > 1,
        }
    return out


def _sigma_proxy(
    day: str,
    symbol: str,
    atr_maps: Dict[str, Dict[str, float]],
) -> float:
    m = atr_maps.get(symbol) or {}
    # Prefer previous day ATR; fall back to any earlier
    days = sorted(d for d in m if d < day)
    if not days:
        # global median fallback
        vals = list(m.values())
        return float(np.median(vals)) if vals else 1.0
    return float(m[days[-1]])


def _regime_mult(pctile: Optional[float]) -> float:
    """Declared low-vol tilt: low ATR%ile → more budget; high → less. Mid=1."""
    if pctile is None:
        return 1.0
    if pctile <= 0.33:
        return 1.35
    if pctile >= 0.67:
        return 0.65
    return 1.0


def build_budget_scheme(
    sleeve_results: List[Dict[str, Any]],
    atr_maps: Dict[str, Dict[str, float]],
    *,
    scheme: str,
) -> Dict[str, Any]:
    indexed, by_sess, off = _select_session_candidates(sleeve_results)
    # Match sleeve-stack calendar exactly (exit-day universe; lookup by that key
    # as entry_day inside day_r — same as build_session_order_token).
    days = sorted(
        {tr["exit_day"] for s in sleeve_results for tr in s["trades"]}
    )
    if not days:
        return {"error": "no_days", "scheme": scheme}
    cut_i = max(1, min(len(days) - 1, int(len(days) * IS_FRAC)))
    days_is, days_oos = days[:cut_i], days[cut_i:]

    full_daily: Dict[str, float] = {}
    scale_sum = 0.0
    scale_n = 0
    token_hist: Dict[str, int] = {}
    daily_budget_used: List[float] = []
    max_session_w = 0.0

    for d in days:
        picks = _day_session_picks(d, by_sess, indexed)
        active = {s: p for s, p in picks.items() if p is not None}
        if not active:
            full_daily[d] = 0.0
            daily_budget_used.append(0.0)
            continue

        raw_w: Dict[str, float] = {}
        for sess, p in active.items():
            assert p is not None
            sig = _sigma_proxy(d, p["symbol"], atr_maps)
            inv = 1.0 / max(sig, 1e-12)
            pct = atr_pctile(d, atr_maps.get(p["symbol"]) or {}, ATR_LOOKBACK)
            if scheme == "session_order_baseline":
                w = 1.0
            elif scheme == "inv_vol_parity_renorm":
                w = inv
            elif scheme == "low_vol_tilt_renorm":
                w = _regime_mult(pct)
            elif scheme in ("unused_recycle_cap3", "combo_tilt_recycle"):
                base = inv
                if scheme == "combo_tilt_recycle":
                    base *= _regime_mult(pct)
                w = base
            else:
                raise ValueError(scheme)
            raw_w[sess] = float(w)

        if scheme in ("inv_vol_parity_renorm", "low_vol_tilt_renorm"):
            # Relative weights, then cap each session at 1.0 (time-multiplex).
            mean_w = float(sum(raw_w.values()) / len(raw_w))
            weights = {
                s: min(1.0, float(raw_w[s] / max(mean_w, 1e-12))) for s in raw_w
            }
        elif scheme in ("unused_recycle_cap3", "combo_tilt_recycle"):
            # Disclosure-only: recycle idle slots → can push session w > 1.
            mean_w = float(sum(raw_w.values()) / len(raw_w))
            base = {s: raw_w[s] / max(mean_w, 1e-12) for s in raw_w}
            room = float(len(SESSION_WINDOWS) - len(active))
            if room > 0 and base:
                inv_sum = float(sum(raw_w[s] for s in base))
                for s in list(base):
                    base[s] += room * (raw_w[s] / max(inv_sum, 1e-12))
            ssum = float(sum(base.values()))
            if ssum > 3.0:
                base = {s: base[s] * 3.0 / ssum for s in base}
            weights = base
        else:
            weights = {s: 1.0 for s in raw_w}

        day_r = 0.0
        day_w = 0.0
        for sess, p in active.items():
            assert p is not None
            w = float(weights.get(sess, 1.0))
            day_r += w * float(p["r_net_stress"])
            day_w += w
            scale_sum += w
            scale_n += 1
            max_session_w = max(max_session_w, w)
            sid = p["sleeve_id"]
            token_hist[sid] = token_hist.get(sid, 0) + 1
        full_daily[d] = day_r
        daily_budget_used.append(day_w)

    def subset(ds: List[str]) -> Dict[str, float]:
        return {d: float(full_daily.get(d, 0.0)) for d in ds}

    mean_scale = float(scale_sum / max(scale_n, 1))
    mean_daily_budget = float(sum(daily_budget_used) / max(len(daily_budget_used), 1))
    # Claimable only if time-multiplex honesty holds: per-session w ≤ 1 and
    # mean active scale ≤ 1. Recycle fills idle slots into active sessions →
    # mean deployed risk rises (≈2× here) → disclosure UB only, not a claim.
    claimable = bool(
        mean_scale <= 1.0001
        and max_session_w <= 1.0001
        and scheme
        not in ("unused_recycle_cap3", "combo_tilt_recycle")
    )
    disclosure_only = scheme in ("unused_recycle_cap3", "combo_tilt_recycle")

    note = {
        "session_order_baseline": "Control: sleeve-stack session_order (1 token×session).",
        "inv_vol_parity_renorm": "Inverse-vol weights among active sessions; mean scale=1.",
        "low_vol_tilt_renorm": "ATR%ile tilt (low→1.35, mid→1, high→0.65); mean scale=1.",
        "unused_recycle_cap3": (
            "DISCLOSURE ONLY: recycle idle session slots so active days deploy "
            "Σw=3. Inflates mean risk vs 1%/window time-multiplex — NOT claimable."
        ),
        "combo_tilt_recycle": (
            "DISCLOSURE ONLY: tilt × recycle; same honesty class as unused_recycle."
        ),
    }.get(scheme, scheme)

    return {
        "scheme": scheme,
        "note": note,
        "off_session_trades_dropped": off,
        "selected_counts": token_hist,
        "mean_active_token_scale": mean_scale,
        "mean_daily_budget_tokens": mean_daily_budget,
        "max_session_weight": max_session_w,
        "daily_budget_cap_tokens": 3.0,
        "risk_frac_per_unit_token": RISK_FRAC,
        "claimable": claimable,
        "disclosure_only": disclosure_only,
        "no_fake_leverage_claim_ok": claimable,
        "mean_scale_le_1": bool(mean_scale <= 1.0001),
        "honesty_note": (
            "Day equity move = risk_frac × Σ (w_sess × R_sess). "
            "Primary claim requires per-session w≤1 and mean active scale≤1 "
            "(time-multiplex 1%/window). Recycle that fills idle budget into "
            "active sessions is disclosure-only."
        ),
        "full": _proxy_from_daily(full_daily, days),
        "is": _proxy_from_daily(subset(days_is), days_is),
        "oos": _proxy_from_daily(subset(days_oos), days_oos),
        "n_days": len(days),
        "cut_i": cut_i,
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
        "usd10k_expected_daily_pnl": float(10000.0 * best_oos),
        "years3_multiple_proxy": (
            None
            if best_oos <= 0
            else float((1.0 + best_oos) ** 1095)  # ~3×365
        ),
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
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "upstream_family": "pass-below-sleeve-stack-htf",
        "upstream_evidence": str(UPSTREAM_EVIDENCE),
        "upstream_primary_oos_day_rate": 0.002322679164703402,
        "atr_len": ATR_LEN,
        "atr_lookback_d1": ATR_LOOKBACK,
        "schemes": [
            "session_order_baseline",
            "inv_vol_parity_renorm",
            "low_vol_tilt_renorm",
            "unused_recycle_cap3",
            "combo_tilt_recycle",
            "w33_plus_best_rvb",
        ],
        "target_daily_100x": TARGET_DAILY_100X,
        "primary_scheme_rule": (
            "Max OOS among CLAIMABLE schemes only: mean active scale≤1 and "
            "per-session weight≤1 (time-multiplex). Recycle = disclosure UB."
        ),
        "ts_hk_declared": now_hk(),
        "next_family_if_below": NEXT_FAMILY,
    }
    write_json(OUT_DIR / "thick_edge_regime_vol_budget_htf_scope.json", scope)

    errors: List[Dict[str, Any]] = []
    try:
        sleeves = load_upstream_sleeves()
    except Exception as e:
        summary = {
            "status": "THICK_EDGE_REGIMEVOLBUDGET_FAILED_LOAD",
            "error": str(e),
            "traceback": traceback.format_exc()[-2000:],
            "ENABLE": False,
            "success_claim_3y_100x": False,
        }
        write_json(OUT_DIR / "thick_edge_regime_vol_budget_htf_summary.json", summary)
        return summary

    if len(sleeves) < 2:
        summary = {
            "status": "THICK_EDGE_REGIMEVOLBUDGET_FAILED_INSUFFICIENT_SLEEVES",
            "n_ok": len(sleeves),
            "ENABLE": False,
            "success_claim_3y_100x": False,
        }
        write_json(OUT_DIR / "thick_edge_regime_vol_budget_htf_summary.json", summary)
        return summary

    symbols = sorted({s["symbol"] for s in sleeves})
    atr_maps: Dict[str, Dict[str, float]] = {}
    bar_info: Dict[str, Any] = {}
    for sym in symbols:
        print(f"[ATR] {sym}", flush=True)
        try:
            m5, info = load_m5(sym)
            atr_maps[sym] = daily_atr_map(m5, ATR_LEN)
            bar_info[sym] = {**info, "n_d1_atr": len(atr_maps[sym])}
            print(f"  d1_atr_days={len(atr_maps[sym])}", flush=True)
        except Exception as e:
            errors.append({"symbol": sym, "error": str(e)})
            print(f"  ERROR {e}", flush=True)
            atr_maps[sym] = {}

    scheme_names = [
        "session_order_baseline",
        "inv_vol_parity_renorm",
        "low_vol_tilt_renorm",
        "unused_recycle_cap3",
        "combo_tilt_recycle",
    ]
    schemes: Dict[str, Any] = {}
    for name in scheme_names:
        print(f"[SCHEME] {name}", flush=True)
        try:
            schemes[name] = build_budget_scheme(sleeves, atr_maps, scheme=name)
            oos = float((schemes[name].get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
            print(
                f"  OOS≈{oos*100:.4f}%/d mean_scale={schemes[name].get('mean_active_token_scale'):.3f} "
                f"mean_daily_budget={schemes[name].get('mean_daily_budget_tokens'):.3f}",
                flush=True,
            )
        except Exception as e:
            errors.append({"scheme": name, "error": str(e), "traceback": traceback.format_exc()[-1500:]})
            schemes[name] = {"scheme": name, "error": str(e)}

    # Also keep exact upstream builder as audit twin
    try:
        audit = build_session_order_token(sleeves)
        schemes["session_order_audit_twin"] = {
            "scheme": "session_order_audit_twin",
            "note": "Exact pass_below build_session_order_token on reused trades",
            "oos": audit.get("oos"),
            "is": audit.get("is"),
            "full": audit.get("full"),
        }
    except Exception as e:
        errors.append({"scheme": "session_order_audit_twin", "error": str(e)})

    eligible: List[Tuple[str, float, Dict[str, Any]]] = []
    disclosure_rows: List[Tuple[str, float, Dict[str, Any]]] = []
    for name in scheme_names:
        row = schemes.get(name) or {}
        if row.get("error"):
            continue
        oos = float((row.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
        if row.get("claimable"):
            eligible.append((name, oos, row))
        if row.get("disclosure_only"):
            disclosure_rows.append((name, oos, row))

    if not eligible:
        primary_name, primary, primary_row = "none", 0.0, {}
    else:
        primary_name, primary, primary_row = max(eligible, key=lambda x: x[1])

    best_disclosure = (
        max(disclosure_rows, key=lambda x: x[1]) if disclosure_rows else None
    )

    w33_plus = {
        "scheme": "w33_plus_best_rvb",
        "note": (
            "W33 sealed smooth day-rate + best CLAIMABLE RVB OOS. "
            "Portfolio additive proxy; may correlate with XAU sleeves; ≠ ENABLE."
        ),
        "w33_daily": W33_DAILY,
        "best_rvb_scheme": primary_name,
        "best_rvb_oos": primary,
        "sum_proxy": float(W33_DAILY + primary),
        "is_success_claim": False,
    }
    schemes["w33_plus_best_rvb"] = w33_plus

    hit = primary >= TARGET_DAILY_100X
    cap = capability_block(primary)
    cap_w33 = capability_block(float(w33_plus["sum_proxy"]))

    if hit:
        status = "THICK_EDGE_REGIMEVOLBUDGET_HIT_0P61"
    elif primary > 0:
        status = "THICK_EDGE_REGIMEVOLBUDGET_PASS_BELOW_0P61"
    else:
        status = "THICK_EDGE_REGIMEVOLBUDGET_ZERO_OR_NEG"

    # Geometric note vs naive sleeve UB from upstream summary if present
    upstream_sum = None
    up_sum_path = UPSTREAM_EVIDENCE / "thick_edge_pass_below_sleeve_stack_htf_summary.json"
    if up_sum_path.is_file():
        try:
            upstream_sum = json.loads(up_sum_path.read_text(encoding="utf-8"))
        except Exception:
            upstream_sum = None

    table = []
    for name in scheme_names + ["w33_plus_best_rvb"]:
        row = schemes.get(name) or {}
        if name == "w33_plus_best_rvb":
            oos = float(row.get("sum_proxy") or 0.0)
            table.append(
                {
                    "scheme": name,
                    "oos_day_rate": oos,
                    "oos_pct": oos * 100.0,
                    "gap_x": (TARGET_DAILY_100X / oos) if oos > 0 else None,
                    "claimable": False,
                }
            )
            continue
        oos = float((row.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
        table.append(
            {
                "scheme": name,
                "oos_day_rate": oos,
                "oos_pct": oos * 100.0,
                "gap_x": (TARGET_DAILY_100X / oos) if oos > 0 else None,
                "mean_active_token_scale": row.get("mean_active_token_scale"),
                "mean_daily_budget_tokens": row.get("mean_daily_budget_tokens"),
                "max_session_weight": row.get("max_session_weight"),
                "claimable": bool(row.get("claimable")),
                "disclosure_only": bool(row.get("disclosure_only")),
            }
        )

    disc_zh = ""
    if best_disclosure:
        disc_zh = (
            f"；披露UB {best_disclosure[0]}≈{best_disclosure[1]*100:.4f}%/日"
            f"（抬均部署風險、非宣稱）"
        )

    summary: Dict[str, Any] = {
        "kind": "REGIME_VOL_BUDGET_HTF",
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
        "n_sleeves_loaded": len(sleeves),
        "symbols": symbols,
        "bar_info": bar_info,
        "errors": errors,
        "schemes": schemes,
        "scheme_table": table,
        "primary_scheme": primary_name,
        "primary_oos_day_rate": primary,
        "best_disclosure_only": (
            {
                "scheme": best_disclosure[0],
                "oos_day_rate": best_disclosure[1],
                "note": "inflates mean deployed risk; NOT success claim",
            }
            if best_disclosure
            else None
        ),
        "capability_gap_primary": cap,
        "capability_gap_w33_plus": cap_w33,
        "w33_plus_best_rvb": w33_plus,
        "upstream_primary_oos": (upstream_sum or {}).get("primary_oos_day_rate"),
        "upstream_naive_sum_ub": ((upstream_sum or {}).get("naive_sum_ub") or {}).get(
            "sum_oos_day_rate"
        ),
        "distance_zh": (
            f"主測(可宣稱) {primary_name} OOS≈{primary*100:.4f}%/日；"
            f"目標0.61% 差約{(cap.get('gap_vs_0p61_x') or float('nan')):.2f}×；"
            f"W33+best_claimable≈{w33_plus['sum_proxy']*100:.4f}%/日（非宣稱）；"
            f"上游 session_order≈{float((upstream_sum or {}).get('primary_oos_day_rate') or 0)*100:.4f}%/日"
            f"{disc_zh}"
        ),
        "next_family": None if hit else NEXT_FAMILY,
        "next_shortest_step": None if hit else NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_regime_vol_budget_htf_summary.json", summary)
    handoff = {
        "family": FAMILY,
        "status": status,
        "primary_scheme": primary_name,
        "primary_oos_day_rate": primary,
        "hit_0p61": hit,
        "success_claim_3y_100x": bool(hit),
        "ENABLE": False,
        "next_family": summary["next_family"],
        "distance_zh": summary["distance_zh"],
        "evidence_dir": str(OUT_DIR),
    }
    write_json(OUT_DIR / "thick_edge_regime_vol_budget_htf_handoff.json", handoff)
    print(json.dumps(handoff, ensure_ascii=False, indent=2), flush=True)
    return summary


if __name__ == "__main__":
    main()

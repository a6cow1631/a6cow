"""
RESEARCH_ONLY — Wave46: $1000/day geometry + multi-symbol 24h + thick-edge.

G1: lock public arithmetic for ≈$1000 profit / day on $1000 base (NOT a gate pass).
U7: multi-symbol-24h-harvest — session relay (Asia/London/NY), raise qualified tpd
     without fake leverage (sequential risk budget, not concurrent f stacking).
U8: thick-edge-asymmetric — high RR / sparse / thick e (lift per-trade e).

Hard constraints (user 2026-12-09 HK):
  - Success horizon: ≈$1000 base, ≈$1000 profit / day, 24h HFT harvest; expectation≠guarantee
  - Line gate UNCHANGED: n_is≥300; e_is≥0.03; is_ratio≥0.60; oos_keep≥0.50
  - Regime-robust: pre-declared calendar thirds / vol terciles / sessions; e>0 across
    ALL slices with enough n — single-regime pass ≠ sustainable 24h harvest
  - Primary eval: calib Demo floor; a6cost×1.5 contrast
  - ENABLE=false; AllowSend=false; no EVENTS; oil_mass=0; prod 8% untouched
  - No VS<1 / full-position story to fabricate $1000/day
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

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
    load_bars,
    ultra_gate,
)
from a6research.wave40_ultrashort_strats_v1 import register_wave40_ultrashort_runners  # noqa: E402
from a6research.wave41_ultrashort_v1 import G0_MDD_HARD  # noqa: E402
from a6research.wave43_jp225_near_miss_v1 import (  # noqa: E402
    a6cost_row,
    load_wave42_calib_rows,
    patch_a6cost_calib,
)

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4646
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave46_1k_per_day_2026_12_09"
W45_GEOM = (
    EVIDENCE_ROOT
    / "wave45_jp225_3day_fold_2026_12_09"
    / "wave45_geometry_vs_measured.json"
)
W45_SUMMARY = (
    EVIDENCE_ROOT
    / "wave45_jp225_3day_fold_2026_12_09"
    / "wave45_jp225_3day_fold_summary.json"
)

# ---------------------------------------------------------------------------
# SUCCESS HORIZON — locked to $1000 / day (user 2026-12-09 evening HK)
# ---------------------------------------------------------------------------
SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "profit_per_day_usd_target": 1000.0,
    "daily_multiple_target": 2.0,
    "trading_days": 1,
    "clock_hours": 24,
    "primary_eval": "calib_demo_floor_1day_path_median_mdd",
    "contrast_eval": "a6cost_x1p5_1day_path_median_mdd",
    "leverage_is_not_edge": True,
    "mdd_research_hard_approx": G0_MDD_HARD,
    "regime_robust_required_for_sustainable_claim": True,
    "legacy_3day_horizon": "contrast_only_historical_pin",
    "note": (
        "Do not fabricate $1000/day via all-in leverage / VS<1 / concurrent "
        "full-f multi-symbol stacking. Expectation≠guarantee."
    ),
}

PROCESS_LOCK = {
    "locked_before_run": True,
    "horizon": "1000usd_x_1_calendar_day_24h_harvest",
    "risk_frac_total": 0.02,
    "risk_mode_u7": "session_relay_sequential",
    "mdd_hard": G0_MDD_HARD,
    "n_paths": 500,
    "primary_cost": "calib_demo_floor",
    "contrast_cost": "a6cost_x1p5",
    "daily_profit_p50_target_usd": 1000.0,
    "daily_final_p50_min_usd": 2000.0,
    "calib_frac_hit_mdd_max": 0.05,
    "a6_frac_hit_mdd_max": 0.10,
    "note_zh": (
        "U7 session 接力＝時段順序用同一風險預算 f=2%，唔係多市同時各開滿倉。"
        "U8 抬每筆 e，唔靠加密度殺邊。跨 thirds／vol／session 要 e>0 先談可持續。"
    ),
}

# Sessions (UTC hours; Exness bar clock). Soft overlaps OK; relay mutex by session bucket.
ASIA_H = [0, 1, 2, 3, 4, 5, 6, 7, 8]
LONDON_H = [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
NY_H = [13, 14, 15, 16, 17, 18, 19, 20, 21]
H24 = list(range(24))

# ---------------------------------------------------------------------------
# REGIME ROBUSTNESS — pre-declared cuts (locked BEFORE any screen)
# ---------------------------------------------------------------------------
REGIME_LOCK = {
    "locked_before_run": True,
    "min_trades_per_slice": 30,
    "require_e_gt_0_all_qualified_slices": True,
    "single_regime_pass_is_not_sustainable_24h": True,
    "cuts": {
        "calendar_thirds": {
            "method": "equal_bar_count_contiguous_thirds",
            "labels": ["T1_early", "T2_mid", "T3_late"],
        },
        "vol_terciles": {
            "method": "atr14_bar_membership_terciles_on_trades",
            "labels": ["V1_low", "V2_mid", "V3_high"],
        },
        "sessions": {
            "method": "entry_hour_utc_buckets",
            "labels": ["ASIA", "LONDON", "NY"],
            "hours": {"ASIA": ASIA_H, "LONDON": LONDON_H, "NY": NY_H},
        },
    },
    "note_zh": (
        "預先宣告切法；只喺單一 regime 過線閘 ≠ 可持續 24h 收割。"
        "regime_robust 要所有達 min_n 嘅切片成本後 e>0。"
    ),
}

# U7: session table + per-symbol cap locked before run (oil excluded)
U7_SESSION_TABLE: List[Dict[str, Any]] = [
    {
        "session": "ASIA",
        "hours": ASIA_H,
        "symbols": ["JP225", "AUDUSD", "EURJPY"],
        "max_per_day": 6,
        "role": "asia_open_relay",
    },
    {
        "session": "LONDON",
        "hours": LONDON_H,
        "symbols": ["EURUSD", "GBPUSD", "XAUUSD"],
        "max_per_day": 6,
        "role": "london_liquidity_relay",
    },
    {
        "session": "NY",
        "hours": NY_H,
        "symbols": ["US30", "USTEC", "US500"],
        "max_per_day": 6,
        "role": "ny_index_relay",
    },
]

# Wave45 best line-gate template (contrast parent; not claimed as $1000/day)
U7_PARENT_TEMPLATE = {
    "mid_len": 20,
    "z_k": 1.0,
    "time_stop_bars": 16,
    "rr_overlay": 1.8,
    "atr_len": 14,
    "stop_atr_mult": 1.0,
    "side_mode": "long",
    "stop_distance_price": None,
    "take_distance_price": None,
}
# Small sealed variants per symbol (declared): session-native + H24 contrast
U7_RR_VARIANTS = (1.5, 1.8)
U7_TS_VARIANTS = (12, 16)

# U8 thick-edge: high RR / sparse / JP225 + high-ATR names
U8_SYMBOLS = ["JP225", "XAUUSD", "US30", "USTEC"]
U8_RR = (2.5, 3.0)  # thick RR only (small net)
U8_MAX_PER_DAY = (2, 3)
U8_TS = (8, 12)
U8_BASE = {
    "mid_len": 20,
    "z_k": 1.2,
    "atr_len": 14,
    "stop_atr_mult": 1.25,
    "side_mode": "both",
    "allow_hours": H24,
    "session_tag": "H24",
    "stop_distance_price": None,
    "take_distance_price": None,
}

MEASURED_BEST_E = 0.08342522899244263  # Wave45 amp best e_r_min
MEASURED_BEST_TPD = 6.196822660264396


def now_hk() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")


def _tag(v: float | int) -> str:
    return str(v).replace(".", "p")


# ---------------------------------------------------------------------------
# G1 — $1000 / day geometry (public arithmetic; NOT a gate pass)
# ---------------------------------------------------------------------------
def g1_geometry_1k_per_day() -> Dict[str, Any]:
    """
    Day-profit $1000 @ base $1000 ⇒ multiple=2.0 in 1 day.
    Model: (1 + f * e_r) ** tpd = 2.0 ; fixed fractional; no fake leverage.
    """
    base = float(SUCCESS_HORIZON["base_usd"])
    target_profit = float(SUCCESS_HORIZON["profit_per_day_usd_target"])
    mult = float(SUCCESS_HORIZON["daily_multiple_target"])
    assert abs(base + target_profit - base * mult) < 1e-9
    f = float(PROCESS_LOCK["risk_frac_total"])
    days = 1
    tpd_grid = (6.2, 10.0, 20.0, 40.0, 80.0, 120.0, 200.0, 400.0)
    e_grid = (0.03, 0.05, 0.08, 0.10, 0.20, 0.50, 1.0, 2.0)

    required = []
    for tpd in tpd_grid:
        e_need = ((mult ** (1.0 / (tpd * days))) - 1.0) / f
        tpd_at_floor = math.log(mult) / (days * math.log(1.0 + f * E_IS_FLOOR))
        tpd_at_meas = math.log(mult) / (days * math.log(1.0 + f * MEASURED_BEST_E))
        required.append(
            {
                "target_multiple": mult,
                "target_profit_usd": target_profit,
                "tpd_assumed": tpd,
                "risk_frac": f,
                "e_r_needed": e_need,
                "tpd_needed_at_e_is_floor_0p03": tpd_at_floor,
                "tpd_needed_at_measured_best_e": tpd_at_meas,
                "max_consec_full_loss_before_mdd40": int(math.floor(G0_MDD_HARD / f)),
            }
        )

    implied_rows = []
    for e in e_grid:
        for tpd in tpd_grid:
            mult_i = float((1.0 + f * e) ** (tpd * days))
            implied_rows.append(
                {
                    "e_r": e,
                    "tpd": tpd,
                    "risk_frac": f,
                    "implied_daily_multiple": mult_i,
                    "implied_daily_profit_usd": base * (mult_i - 1.0),
                    "hits_1000_profit": bool(base * (mult_i - 1.0) >= target_profit - 1e-6),
                }
            )

    # Measured world (Wave45 best)
    meas_mult = float((1.0 + f * MEASURED_BEST_E) ** (MEASURED_BEST_TPD * days))
    meas_profit = base * (meas_mult - 1.0)
    e_need_at_meas_tpd = ((mult ** (1.0 / MEASURED_BEST_TPD)) - 1.0) / f
    tpd_need_at_meas_e = math.log(mult) / math.log(1.0 + f * MEASURED_BEST_E)
    gap_e = e_need_at_meas_tpd / MEASURED_BEST_E if MEASURED_BEST_E > 0 else float("inf")
    gap_tpd = tpd_need_at_meas_e / MEASURED_BEST_TPD if MEASURED_BEST_TPD > 0 else float("inf")
    gap_profit = (
        target_profit / meas_profit if meas_profit > 1e-12 else float("inf")
    )

    # Session-relay optimistic: 3× independent sequential sessions at measured e/tpd
    relay_tpd = MEASURED_BEST_TPD * 3.0
    relay_mult = float((1.0 + f * MEASURED_BEST_E) ** (relay_tpd * days))
    relay_profit = base * (relay_mult - 1.0)

    infeasible = bool(gap_e >= 10.0 and gap_profit >= 10.0)
    verdict = (
        f"日賺 $1000＠本金 $1000 ⇒ 要 2×／日。＠f=2%／測得最佳 e≈{MEASURED_BEST_E:.4f}、"
        f"tpd≈{MEASURED_BEST_TPD:.1f} → 隱含日利潤≈${meas_profit:.1f}（≈{meas_mult:.4f}×）。"
        f"要達標＠同樣 tpd 需 e≈{e_need_at_meas_tpd:.2f}／筆（≈測得×{gap_e:.0f}）；"
        f"＠同樣 e 需 ≈{tpd_need_at_meas_e:.0f} 單／日（≈測得×{gap_tpd:.0f}）。"
        f"樂觀 3 session 接力（tpd×3 順序用 f）日利潤≈${relay_profit:.1f}——"
        f"仍差目標約 {target_profit / max(relay_profit, 1e-9):.0f}×。"
        "測得世界同目標差≥1 個數量級；禁改風險％充當假槓桿。唔報成功。"
    )
    return {
        "tag": "WAVE46_G1_GEOMETRY_1K_PER_DAY",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "NOT_A_GATE_PASS": True,
        "success_claim": False,
        "assumptions": {
            "model": "(1+f*e_r)^(tpd*days); days=1; fixed fractional; no fake leverage",
            "base_usd": base,
            "target_profit_usd_per_day": target_profit,
            "target_multiple": mult,
            "risk_frac": f,
            "mdd_hard_research": G0_MDD_HARD,
            "prod_mdd_8pct_unchanged": True,
            "measured_best_e_wave45": MEASURED_BEST_E,
            "measured_best_tpd_wave45": MEASURED_BEST_TPD,
        },
        "required_table": required,
        "implied_surface": implied_rows,
        "measured_world": {
            "e_r": MEASURED_BEST_E,
            "tpd": MEASURED_BEST_TPD,
            "implied_daily_multiple": meas_mult,
            "implied_daily_profit_usd": meas_profit,
            "e_needed_at_measured_tpd": e_need_at_meas_tpd,
            "tpd_needed_at_measured_e": tpd_need_at_meas_e,
            "gap_factor_e": gap_e,
            "gap_factor_tpd": gap_tpd,
            "gap_factor_profit": gap_profit,
        },
        "optimistic_3session_relay": {
            "tpd_total": relay_tpd,
            "e_r": MEASURED_BEST_E,
            "implied_daily_profit_usd": relay_profit,
            "gap_factor_vs_1000": target_profit / max(relay_profit, 1e-9),
            "note": "sequential f reuse across sessions; not concurrent stacking",
        },
        "ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE": infeasible,
        "verdict_zh": verdict,
        "success_horizon": SUCCESS_HORIZON,
        "process_lock": PROCESS_LOCK,
    }


# ---------------------------------------------------------------------------
# Books
# ---------------------------------------------------------------------------
def _cell_id(symbol: str, family: str, params: Dict[str, Any], tag: str) -> str:
    sess = params.get("session_tag") or "HSESS"
    return (
        f"{symbol}-{family}-M{params['mid_len']}-Z{_tag(params['z_k'])}"
        f"-TS{params['time_stop_bars']}-RR{_tag(params['rr_overlay'])}"
        f"-SA{_tag(params['stop_atr_mult'])}-{sess}"
        f"-MP{int(params.get('max_per_day') or 0)}-{tag}"
    )


def build_u7_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for block in U7_SESSION_TABLE:
        sess = block["session"]
        hours = list(block["hours"])
        mpd = int(block["max_per_day"])
        for sym in block["symbols"]:
            for rr in U7_RR_VARIANTS:
                for ts in U7_TS_VARIANTS:
                    # only keep diagonal small net: (rr,ts) pairs matching parent spirit
                    if not (
                        (rr == 1.8 and ts == 16)
                        or (rr == 1.5 and ts == 12)
                        or (rr == 1.8 and ts == 12)
                    ):
                        continue
                    p = deepcopy(U7_PARENT_TEMPLATE)
                    p["rr_overlay"] = float(rr)
                    p["time_stop_bars"] = int(ts)
                    p["allow_hours"] = hours
                    p["session_tag"] = sess
                    p["max_per_day"] = mpd
                    cid = _cell_id(sym, "U7", p, "REL")
                    books.append(
                        {
                            "symbol": sym,
                            "cell_id": cid,
                            "tf": "M1",
                            "family": "multi-symbol-24h-harvest",
                            "runner": "m1_micro_meanrev",
                            "experiment": "U7",
                            "session": sess,
                            "params": p,
                            "hypothesis": (
                                f"U7 session-relay {sess} {sym}; RR={rr} TS={ts} "
                                f"mpd={mpd}; oil_mass=0; no fake leverage"
                            ),
                        }
                    )
    # dedup
    seen: set[str] = set()
    out = []
    for b in books:
        if b["cell_id"] in seen:
            continue
        seen.add(b["cell_id"])
        out.append(b)
    return out


def build_u8_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for sym in U8_SYMBOLS:
        for rr in U8_RR:
            for mpd in U8_MAX_PER_DAY:
                for ts in U8_TS:
                    p = deepcopy(U8_BASE)
                    p["rr_overlay"] = float(rr)
                    p["max_per_day"] = int(mpd)
                    p["time_stop_bars"] = int(ts)
                    cid = _cell_id(sym, "U8", p, "THK")
                    books.append(
                        {
                            "symbol": sym,
                            "cell_id": cid,
                            "tf": "M1",
                            "family": "thick-edge-asymmetric",
                            "runner": "m1_micro_meanrev",
                            "experiment": "U8",
                            "session": "H24",
                            "params": p,
                            "hypothesis": (
                                f"U8 thick-edge {sym}; RR={rr} sparse mpd={mpd} TS={ts}; "
                                "lift e not density; oil_mass=0"
                            ),
                        }
                    )
    seen: set[str] = set()
    out = []
    for b in books:
        if b["cell_id"] in seen:
            continue
        seen.add(b["cell_id"])
        out.append(b)
    return out


# ---------------------------------------------------------------------------
# Cell eval + regime robustness
# ---------------------------------------------------------------------------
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
    hid = f"H-W46-{book['cell_id']}-{cost_label}-20261209-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "WAVE46_1K_PER_DAY",
        "symbol_key": book["symbol"],
        "family": book["family"],
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": book["hypothesis"],
        "runner": book["runner"],
        "params": deepcopy(book["params"]),
        "mechanism": book["hypothesis"],
        "cost_label": cost_label,
    }
    res = w19.run_simple_wf(
        bars,
        hypothesis_id=hid,
        eur_atr_med=eur_atr,
        cost_stress_mult=float(cost_stress_mult),
    )
    n_is = int(res.is_fold.n_trades)
    n_oos = int(res.oos_fold.n_trades)
    e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
    e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
    gate = ultra_gate(e_is, e_oos, n_is)
    span = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    tpd = float(n_oos) / (span * max(1.0 / 3.0, 1e-6))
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

    # Trade-level R for regime cuts (full sample under same cost stress)
    regime = regime_robustness_from_wf(res, bars, w19, book, cost_stress_mult)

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
        "tpd_oos_measured": tpd,
        "feasibility_1000": feas,
        "bars_n": info.get("n"),
        "bars_sha256": info.get("bars_sha256"),
        "regime_robustness": regime,
        "sustainable_24h_harvest_ok": bool(
            pass_line and regime.get("regime_robust") is True
        ),
    }


def _hour_utc(ts: int) -> int:
    return int(datetime.fromtimestamp(int(ts), tz=timezone.utc).hour)


def regime_robustness_from_wf(
    res: Any,
    bars: np.ndarray,
    w19: Any,
    book: Dict[str, Any],
    cost_stress_mult: float,
) -> Dict[str, Any]:
    """
    Pre-declared cuts on full-sample trades:
      - calendar thirds by entry bar index
      - ATR14 vol terciles by entry bar
      - session hour buckets
    regime_robust iff every qualified slice (n≥min) has mean net-stress e>0.
    """
    min_n = int(REGIME_LOCK["min_trades_per_slice"])
    runner_name = book["runner"]
    runner = w19.RUNNERS.get(runner_name)
    if runner is None:
        return {
            "error": f"runner_missing:{runner_name}",
            "regime_robust": False,
            "single_regime_only": None,
        }
    params = deepcopy(book["params"])
    # Ensure stop distances resolved like WF (from params_used when present)
    used = dict(res.params_used or {})
    for k in ("stop_distance_price", "take_distance_price"):
        if used.get(k) is not None:
            params[k] = used[k]
    trades = runner(bars, params)
    if not trades:
        return {
            "n_trades_full": 0,
            "regime_robust": False,
            "single_regime_only": False,
            "slices": {},
            "note": "no_trades",
        }

    # Cost in price → R
    crow = a6cost_row(book["symbol"])
    spread = float(crow.get("spread_med_overall") or 0.0)
    slip = float(crow.get("slippage_floor_per_side") or 0.0)
    cost_px = float(cost_stress_mult) * (spread + 2.0 * slip)

    # ATR14 for vol terciles
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    prev_c = np.roll(close, 1)
    prev_c[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev_c), np.abs(low - prev_c)))
    atr = np.copy(tr)
    win = 14
    for i in range(1, len(atr)):
        atr[i] = atr[i - 1] + (tr[i] - atr[i - 1]) / min(i + 1, win)
    # tercile thresholds on finite atr
    finite = atr[np.isfinite(atr)]
    if len(finite) < 10:
        q1, q2 = 0.0, 0.0
    else:
        q1, q2 = np.quantile(finite, [1.0 / 3.0, 2.0 / 3.0])

    n_bars = len(bars)
    t1, t2 = n_bars // 3, 2 * n_bars // 3

    buckets: Dict[str, Dict[str, List[float]]] = {
        "calendar_thirds": {"T1_early": [], "T2_mid": [], "T3_late": []},
        "vol_terciles": {"V1_low": [], "V2_mid": [], "V3_high": []},
        "sessions": {"ASIA": [], "LONDON": [], "NY": []},
    }

    for trd in trades:
        ei = int(trd.entry_i)
        if ei < 0 or ei >= n_bars:
            continue
        sd = float(trd.stop_distance or 0.0)
        if sd <= 0:
            continue
        gross_r = float(trd.side) * (float(trd.exit_px) - float(trd.entry_px)) / sd
        net_r = gross_r - (cost_px / sd)
        # calendar
        if ei < t1:
            buckets["calendar_thirds"]["T1_early"].append(net_r)
        elif ei < t2:
            buckets["calendar_thirds"]["T2_mid"].append(net_r)
        else:
            buckets["calendar_thirds"]["T3_late"].append(net_r)
        # vol
        a = float(atr[ei])
        if a <= q1:
            buckets["vol_terciles"]["V1_low"].append(net_r)
        elif a <= q2:
            buckets["vol_terciles"]["V2_mid"].append(net_r)
        else:
            buckets["vol_terciles"]["V3_high"].append(net_r)
        # session (a trade can land in overlapping London/NY — count both; robust requires each)
        h = _hour_utc(int(bars["time"][ei]))
        if h in ASIA_H:
            buckets["sessions"]["ASIA"].append(net_r)
        if h in LONDON_H:
            buckets["sessions"]["LONDON"].append(net_r)
        if h in NY_H:
            buckets["sessions"]["NY"].append(net_r)

    slice_report: Dict[str, Any] = {}
    qualified_pos = []
    qualified_neg = []
    for family, labs in buckets.items():
        fam_out = {}
        for lab, rs in labs.items():
            n = len(rs)
            e = float(np.mean(rs)) if n else None
            ok_n = n >= min_n
            e_pos = bool(e is not None and e > 0.0)
            fam_out[lab] = {
                "n": n,
                "e_net_stress": e,
                "qualified": ok_n,
                "e_gt_0": e_pos if ok_n else None,
            }
            if ok_n:
                if e_pos:
                    qualified_pos.append(f"{family}:{lab}")
                else:
                    qualified_neg.append(f"{family}:{lab}")
        slice_report[family] = fam_out

    n_qual = len(qualified_pos) + len(qualified_neg)
    regime_robust = bool(n_qual > 0 and len(qualified_neg) == 0)
    # single-regime: some qualified positive but at least one family has only 1/3 pos or any neg
    single_only = bool(
        (not regime_robust)
        and len(qualified_pos) > 0
        and len(qualified_neg) > 0
    )
    return {
        "n_trades_full": len(trades),
        "cost_px_rt_stress": cost_px,
        "min_trades_per_slice": min_n,
        "slices": slice_report,
        "qualified_positive": qualified_pos,
        "qualified_negative_or_zero": qualified_neg,
        "regime_robust": regime_robust,
        "single_regime_only": single_only,
        "sustainable_24h_harvest_ok": regime_robust,
        "note_zh": REGIME_LOCK["note_zh"],
    }


# ---------------------------------------------------------------------------
# 1-day path sims
# ---------------------------------------------------------------------------
def one_day_path_sim(
    lines: Sequence[Dict[str, Any]],
    *,
    seed: int,
    cost_column: str,
    risk_mode: str,
) -> Dict[str, Any]:
    """
    risk_mode:
      - session_relay_sequential: each line uses full f (sessions don't stack)
      - split_equal: portfolio f split across lines (concurrent book)
    """
    rng = np.random.default_rng(seed)
    k = max(len(lines), 1)
    f_total = float(PROCESS_LOCK["risk_frac_total"])
    if risk_mode == "session_relay_sequential":
        f_i = f_total
    else:
        f_i = f_total / float(k)
    n_paths = int(PROCESS_LOCK["n_paths"])
    mdd_hard = float(PROCESS_LOCK["mdd_hard"])
    specs = []
    for ln in lines:
        if cost_column == "a6cost_x1p5":
            a6 = ln.get("a6cost_x1p5") or {}
            e_is = float(a6.get("e_r_is") or 0.0)
            e_oos = float(a6.get("e_r_oos") or 0.0)
            tpd = float(a6.get("tpd_oos_measured") or ln.get("tpd_oos_measured") or 1.0)
        else:
            e_is = float(ln.get("e_r_is") or 0.0)
            e_oos = float(ln.get("e_r_oos") or 0.0)
            tpd = float(ln.get("tpd_oos_measured") or 1.0)
        specs.append(
            {
                "cell_id": ln.get("cell_id"),
                "session": ln.get("session"),
                "e_r": min(e_is, e_oos),
                "tpd": max(tpd, 0.1),
            }
        )
    finals = []
    mdds = []
    profits = []
    for _ in range(n_paths):
        eq = 1000.0
        peak = eq
        mdd = 0.0
        stopped = False
        for sp in specs:
            n_tr = max(1, int(round(sp["tpd"])))
            for _t in range(n_tr):
                r = float(rng.normal(sp["e_r"], 1.0))
                eq = eq * (1.0 + f_i * r)
                peak = max(peak, eq)
                mdd = max(mdd, (peak - eq) / peak if peak > 0 else 0.0)
                if mdd >= mdd_hard:
                    stopped = True
                    break
            if stopped:
                break
        finals.append(eq)
        mdds.append(mdd)
        profits.append(eq - 1000.0)
    arr_f = np.asarray(finals, dtype=np.float64)
    arr_m = np.asarray(mdds, dtype=np.float64)
    arr_p = np.asarray(profits, dtype=np.float64)
    frac_hit = float(np.mean(arr_m >= mdd_hard))
    final_p50 = float(np.median(arr_f))
    profit_p50 = float(np.median(arr_p))
    mdd_p50 = float(np.median(arr_m))
    target = float(PROCESS_LOCK["daily_profit_p50_target_usd"])
    if cost_column == "calib_demo_floor":
        frac_cap = float(PROCESS_LOCK["calib_frac_hit_mdd_max"])
    else:
        frac_cap = float(PROCESS_LOCK["a6_frac_hit_mdd_max"])
    hard_ok = bool(frac_hit <= frac_cap + 1e-12 and mdd_p50 < mdd_hard)
    profit_ok = bool(profit_p50 >= target - 1e-6)
    return {
        "cost_column": cost_column,
        "risk_mode": risk_mode,
        "n_lines": k,
        "risk_frac_per_trade": f_i,
        "line_specs": specs,
        "n_paths": n_paths,
        "final_p50": final_p50,
        "profit_p50": profit_p50,
        "profit_p10": float(np.percentile(arr_p, 10)),
        "profit_p90": float(np.percentile(arr_p, 90)),
        "mdd_p50": mdd_p50,
        "mdd_hard": mdd_hard,
        "frac_hit_mdd_hard": frac_hit,
        "hard_ok": hard_ok,
        "daily_profit_target_hit": profit_ok,
        "daily_profit_p50_target_usd": target,
        "leverage_is_not_edge": True,
        "note": "expectation≠guarantee; 1-day path only",
    }


# ---------------------------------------------------------------------------
# Scan helpers
# ---------------------------------------------------------------------------
def scan_books(
    *,
    books: List[Dict[str, Any]],
    experiment: str,
    w19: Any,
    mb: Any,
    eur_atr: float,
    lines_dir: Path,
) -> List[Dict[str, Any]]:
    # Group by symbol to load bars once
    by_sym: Dict[str, List[Dict[str, Any]]] = {}
    for b in books:
        by_sym.setdefault(b["symbol"], []).append(b)

    # Column A: a6×1.5 on archived install
    rows_by_id: Dict[str, Dict[str, Any]] = {}
    print(f"WAVE46 {experiment} COL a6cost_x1p5 …", flush=True)
    for sym, sym_books in by_sym.items():
        try:
            bars, info = load_bars(mb, sym, "M1")
        except Exception as exc:  # noqa: BLE001
            print(f"  SKIP load {sym}: {exc}", flush=True)
            bars, info = None, {"n": 0, "error": str(exc)}
        for i, book in enumerate(sym_books):
            print(
                f"  [a6x1.5 {sym} {i+1}/{len(sym_books)}] {book['cell_id']}",
                flush=True,
            )
            if not info.get("n"):
                col_a6 = {
                    "cost_label": "a6cost_x1p5",
                    "error": f"no_bars:{info}",
                    "gate_pass": False,
                    "regime_robustness": {"regime_robust": False},
                    "sustainable_24h_harvest_ok": False,
                }
            else:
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
                        "regime_robustness": {"regime_robust": False},
                        "sustainable_24h_harvest_ok": False,
                    }
                    print(f"    SKIP a6 {exc}", flush=True)
            rows_by_id[book["cell_id"]] = {
                "symbol": book["symbol"],
                "cell_id": book["cell_id"],
                "experiment": experiment,
                "family": book["family"],
                "session": book.get("session"),
                "params": book["params"],
                "hypothesis": book["hypothesis"],
                "a6cost_x1p5": col_a6,
                "calib_demo_floor": None,
                "scanned": False,
                "oil_mass": 0.0,
            }

    # Column B primary: calib
    print(f"WAVE46 {experiment} COL calib_demo_floor (primary) …", flush=True)
    for sym, sym_books in by_sym.items():
        try:
            bars, info = load_bars(mb, sym, "M1")
        except Exception as exc:  # noqa: BLE001
            bars, info = None, {"n": 0, "error": str(exc)}
        for i, book in enumerate(sym_books):
            row = rows_by_id[book["cell_id"]]
            print(
                f"  [calib {sym} {i+1}/{len(sym_books)}] {book['cell_id']}",
                flush=True,
            )
            if not info.get("n"):
                col_cal = {
                    "cost_label": "calib_demo_floor",
                    "error": f"no_bars:{info}",
                    "gate_pass": False,
                    "regime_robustness": {"regime_robust": False},
                    "sustainable_24h_harvest_ok": False,
                }
            else:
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
                        "regime_robustness": {"regime_robust": False},
                        "sustainable_24h_harvest_ok": False,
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
            row["regime_robustness"] = primary.get("regime_robustness")
            row["regime_robust"] = bool(
                (primary.get("regime_robustness") or {}).get("regime_robust")
            )
            row["sustainable_24h_harvest_ok"] = bool(
                primary.get("sustainable_24h_harvest_ok")
            )
            row["single_regime_only"] = bool(
                (primary.get("regime_robustness") or {}).get("single_regime_only")
            )
            # evidence line
            ev_path = lines_dir / f"{book['cell_id']}_evidence.json"
            write_json(ev_path, row)
            row["evidence_path"] = str(ev_path)
            print(
                f"    calib e_is={row.get('e_r_is')} pass={row.get('is_stable_pass')} "
                f"regime={row.get('regime_robust')} sustain={row.get('sustainable_24h_harvest_ok')} "
                f"| a6 e_is={(row.get('a6cost_x1p5') or {}).get('e_r_is')} "
                f"tpd={row.get('tpd_oos_measured')}",
                flush=True,
            )
    return [rows_by_id[b["cell_id"]] for b in books]


def summarize_experiment(
    *,
    experiment: str,
    family: str,
    books: List[Dict[str, Any]],
    rows: List[Dict[str, Any]],
    scope_path: Path,
    risk_mode: str,
) -> Dict[str, Any]:
    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    sustain = [r for r in passers if r.get("sustainable_24h_harvest_ok")]
    single_only = [
        r for r in passers if r.get("single_regime_only") and not r.get("regime_robust")
    ]
    path_calib = None
    path_a6 = None
    if sustain:
        path_calib = one_day_path_sim(
            sustain, seed=RNG_SEED, cost_column="calib_demo_floor", risk_mode=risk_mode
        )
        path_a6 = one_day_path_sim(
            sustain, seed=RNG_SEED + 17, cost_column="a6cost_x1p5", risk_mode=risk_mode
        )
    elif passers:
        # Path on line-gate passers for gap disclosure (NOT success — lack regime robust)
        path_calib = one_day_path_sim(
            passers, seed=RNG_SEED, cost_column="calib_demo_floor", risk_mode=risk_mode
        )
        path_a6 = one_day_path_sim(
            passers, seed=RNG_SEED + 17, cost_column="a6cost_x1p5", risk_mode=risk_mode
        )

    e_vals = [float(r["e_r_is"]) for r in scanned if r.get("e_r_is") is not None]
    best = None
    if scanned:
        best = max(
            scanned,
            key=lambda r: (
                float(r.get("e_r_is") or -999),
                float(r.get("tpd_oos_measured") or 0),
            ),
        )
    profit_p50 = (path_calib or {}).get("profit_p50")
    hit = bool((path_calib or {}).get("daily_profit_target_hit"))
    success = bool(
        len(sustain) > 0
        and hit
        and (path_calib or {}).get("hard_ok")
        and (path_a6 or {}).get("hard_ok")
    )
    return {
        "experiment": experiment,
        "family": family,
        "declared_n": len(books),
        "n_scanned": len(scanned),
        "n_pass_line_gate": len(passers),
        "n_regime_robust_sustainable": len(sustain),
        "n_single_regime_only_passers": len(single_only),
        "e_is_distribution": {
            "n": len(e_vals),
            "max": max(e_vals) if e_vals else None,
            "median": float(np.median(e_vals)) if e_vals else None,
            "n_ge_floor_0p03": sum(1 for e in e_vals if e >= E_IS_FLOOR),
            "n_positive": sum(1 for e in e_vals if e > 0),
        },
        "best_cell": None
        if best is None
        else {
            "cell_id": best.get("cell_id"),
            "symbol": best.get("symbol"),
            "e_r_is": best.get("e_r_is"),
            "e_r_oos": best.get("e_r_oos"),
            "tpd": best.get("tpd_oos_measured"),
            "line_pass": best.get("is_stable_pass"),
            "regime_robust": best.get("regime_robust"),
            "sustainable_24h": best.get("sustainable_24h_harvest_ok"),
        },
        "passers": [
            {
                "cell_id": p["cell_id"],
                "symbol": p["symbol"],
                "session": p.get("session"),
                "e_r_is": p.get("e_r_is"),
                "e_r_oos": p.get("e_r_oos"),
                "tpd": p.get("tpd_oos_measured"),
                "regime_robust": p.get("regime_robust"),
                "sustainable_24h": p.get("sustainable_24h_harvest_ok"),
                "single_regime_only": p.get("single_regime_only"),
            }
            for p in passers
        ],
        "one_day_path_calib": path_calib,
        "one_day_path_a6x1p5": path_a6,
        "daily_profit_p50_calib": profit_p50,
        "daily_profit_target_hit": hit,
        "success_claim": success,
        "scope_path": str(scope_path),
        "sha256_scope": sha256_file(scope_path),
        "forbid_post_hoc_grid_expand": True,
        "note_zh": (
            "線閘過但唔 regime_robust → 唔算可持續 24h 收割；"
            "日 PnL 中位近 $1000 先談 success_claim。"
        ),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines_dir = OUT_DIR / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)

    # --- G1 first (lock geometry before any screen) ---
    g1 = g1_geometry_1k_per_day()
    g1_path = OUT_DIR / "g1_geometry_1k_per_day.json"
    write_json(g1_path, g1)
    print(
        f"WAVE46 G1 locked sha={sha256_file(g1_path)} "
        f"infeasible_flag={g1['ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE']}",
        flush=True,
    )
    print(f"  G1 verdict: {g1['verdict_zh']}", flush=True)

    regime_path = OUT_DIR / "regime_robustness_lock.json"
    write_json(
        regime_path,
        {
            "tag": "WAVE46_REGIME_ROBUSTNESS_LOCK",
            "ts_hk": now_hk(),
            **REGIME_LOCK,
            "success_horizon": SUCCESS_HORIZON,
        },
    )

    u7_books = build_u7_books()
    u8_books = build_u8_books()
    u7_scope = {
        "tag": "WAVE46_U7_DECLARED_SCOPE",
        "ts_hk_declared": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "family": "multi-symbol-24h-harvest",
        "session_table": U7_SESSION_TABLE,
        "declared_n": len(u7_books),
        "cell_ids": [b["cell_id"] for b in u7_books],
        "template": U7_PARENT_TEMPLATE,
        "rr_variants": list(U7_RR_VARIANTS),
        "ts_variants": list(U7_TS_VARIANTS),
        "risk_mode": PROCESS_LOCK["risk_mode_u7"],
        "cost_primary": "calib_demo_floor",
        "cost_contrast": "a6cost_x1p5",
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "regime_lock_sha256": sha256_file(regime_path),
        "forbid_post_hoc_grid_expand": True,
        "success_horizon": SUCCESS_HORIZON,
        "g1_sha256": sha256_file(g1_path),
    }
    u7_scope_path = OUT_DIR / "u7_declared_scope.json"
    write_json(u7_scope_path, u7_scope)
    print(
        f"WAVE46 U7 DECLARED_N={len(u7_books)} sha={sha256_file(u7_scope_path)}",
        flush=True,
    )

    u8_scope = {
        "tag": "WAVE46_U8_DECLARED_SCOPE",
        "ts_hk_declared": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "family": "thick-edge-asymmetric",
        "symbols": U8_SYMBOLS,
        "declared_n": len(u8_books),
        "cell_ids": [b["cell_id"] for b in u8_books],
        "rr": list(U8_RR),
        "max_per_day": list(U8_MAX_PER_DAY),
        "time_stop": list(U8_TS),
        "base": U8_BASE,
        "cost_primary": "calib_demo_floor",
        "cost_contrast": "a6cost_x1p5",
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "regime_lock_sha256": sha256_file(regime_path),
        "forbid_post_hoc_grid_expand": True,
        "success_horizon": SUCCESS_HORIZON,
        "g1_sha256": sha256_file(g1_path),
        "note_zh": "抬每筆 e；閘唔放寬；小網鎖死",
    }
    u8_scope_path = OUT_DIR / "u8_declared_scope.json"
    write_json(u8_scope_path, u8_scope)
    print(
        f"WAVE46 U8 DECLARED_N={len(u8_books)} sha={sha256_file(u8_scope_path)}",
        flush=True,
    )

    # --- installs ---
    cost_meta_a6 = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave40_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])
    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    # U7 under a6 first then patch calib inside scan — scan_books expects a6 install
    # active for column A; we patch before column B inside scan by doing patch between.
    # Replicate wave43 order: a6 column while archived, then patch, then calib.
    # Our scan_books does both — patch AFTER a6 column.
    # So: run a6 portion... actually scan_books does a6 then expects calib already?
    # Looking at scan_books: it runs a6 first, then calib — but doesn't patch in between.
    # Fix: patch after a6 loop. Refactor call:

    def _scan_with_patch(books: List[Dict[str, Any]], experiment: str) -> List[Dict[str, Any]]:
        # manually two-phase to keep patch timing correct
        by_sym: Dict[str, List[Dict[str, Any]]] = {}
        for b in books:
            by_sym.setdefault(b["symbol"], []).append(b)
        rows_by_id: Dict[str, Dict[str, Any]] = {}
        print(f"WAVE46 {experiment} COL a6cost_x1p5 …", flush=True)
        for sym, sym_books in by_sym.items():
            try:
                bars, info = load_bars(mb, sym, "M1")
            except Exception as exc:  # noqa: BLE001
                bars, info = None, {"n": 0, "error": str(exc)}
            for i, book in enumerate(sym_books):
                print(
                    f"  [a6x1.5 {sym} {i+1}/{len(sym_books)}] {book['cell_id']}",
                    flush=True,
                )
                if not info.get("n"):
                    col_a6: Dict[str, Any] = {
                        "cost_label": "a6cost_x1p5",
                        "error": f"no_bars:{info}",
                        "gate_pass": False,
                        "regime_robustness": {"regime_robust": False},
                        "sustainable_24h_harvest_ok": False,
                    }
                else:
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
                            "regime_robustness": {"regime_robust": False},
                            "sustainable_24h_harvest_ok": False,
                        }
                        print(f"    SKIP a6 {exc}", flush=True)
                rows_by_id[book["cell_id"]] = {
                    "symbol": book["symbol"],
                    "cell_id": book["cell_id"],
                    "experiment": experiment,
                    "family": book["family"],
                    "session": book.get("session"),
                    "params": book["params"],
                    "hypothesis": book["hypothesis"],
                    "a6cost_x1p5": col_a6,
                    "calib_demo_floor": None,
                    "scanned": False,
                    "oil_mass": 0.0,
                }

        calib = load_wave42_calib_rows()
        patch_a6cost_calib(calib)
        print(f"WAVE46 {experiment} COL calib_demo_floor (primary) …", flush=True)
        for sym, sym_books in by_sym.items():
            try:
                bars, info = load_bars(mb, sym, "M1")
            except Exception as exc:  # noqa: BLE001
                bars, info = None, {"n": 0, "error": str(exc)}
            for i, book in enumerate(sym_books):
                row = rows_by_id[book["cell_id"]]
                print(
                    f"  [calib {sym} {i+1}/{len(sym_books)}] {book['cell_id']}",
                    flush=True,
                )
                if not info.get("n"):
                    col_cal: Dict[str, Any] = {
                        "cost_label": "calib_demo_floor",
                        "error": f"no_bars:{info}",
                        "gate_pass": False,
                        "regime_robustness": {"regime_robust": False},
                        "sustainable_24h_harvest_ok": False,
                    }
                else:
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
                            "regime_robustness": {"regime_robust": False},
                            "sustainable_24h_harvest_ok": False,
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
                row["regime_robustness"] = primary.get("regime_robustness")
                row["regime_robust"] = bool(
                    (primary.get("regime_robustness") or {}).get("regime_robust")
                )
                row["sustainable_24h_harvest_ok"] = bool(
                    primary.get("sustainable_24h_harvest_ok")
                )
                row["single_regime_only"] = bool(
                    (primary.get("regime_robustness") or {}).get("single_regime_only")
                )
                ev_path = lines_dir / f"{book['cell_id']}_evidence.json"
                write_json(ev_path, row)
                row["evidence_path"] = str(ev_path)
                print(
                    f"    calib e_is={row.get('e_r_is')} pass={row.get('is_stable_pass')} "
                    f"regime={row.get('regime_robust')} sustain={row.get('sustainable_24h_harvest_ok')} "
                    f"| a6 e_is={(row.get('a6cost_x1p5') or {}).get('e_r_is')} "
                    f"tpd={row.get('tpd_oos_measured')}",
                    flush=True,
                )
        # reinstall a6 for next experiment's a6 column
        install_a6cost()
        return [rows_by_id[b["cell_id"]] for b in books]

    u7_rows = _scan_with_patch(u7_books, "U7")
    u7_sum = summarize_experiment(
        experiment="U7",
        family="multi-symbol-24h-harvest",
        books=u7_books,
        rows=u7_rows,
        scope_path=u7_scope_path,
        risk_mode="session_relay_sequential",
    )
    write_json(OUT_DIR / "u7_multi_symbol_24h_summary.json", u7_sum)

    u8_rows = _scan_with_patch(u8_books, "U8")
    u8_sum = summarize_experiment(
        experiment="U8",
        family="thick-edge-asymmetric",
        books=u8_books,
        rows=u8_rows,
        scope_path=u8_scope_path,
        risk_mode="split_equal",
    )
    write_json(OUT_DIR / "u8_thick_edge_summary.json", u8_sum)

    # Gap + flags
    meas = g1["measured_world"]
    best_profit = None
    for s in (u7_sum, u8_sum):
        p = s.get("daily_profit_p50_calib")
        if p is None:
            continue
        best_profit = p if best_profit is None else max(best_profit, p)
    gap_vs_1000 = (
        1000.0 / best_profit if best_profit and best_profit > 0 else float("inf")
    )
    infeasible = bool(
        g1["ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE"]
        and (best_profit is None or best_profit < 100.0)
    )
    success = bool(u7_sum.get("success_claim") or u8_sum.get("success_claim"))
    status = (
        "WAVE46_1K_PER_DAY_SUCCESS"
        if success
        else (
            "WAVE46_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE"
            if infeasible
            else "WAVE46_1K_PER_DAY_GAP_NO_CLAIM"
        )
    )
    summary = {
        "tag": "WAVE46_1K_PER_DAY_SUMMARY",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "status": status,
        "success_claim": success,
        "ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE": infeasible,
        "success_horizon": SUCCESS_HORIZON,
        "process_lock": PROCESS_LOCK,
        "regime_lock": REGIME_LOCK,
        "g1": {
            "path": str(g1_path),
            "sha256": sha256_file(g1_path),
            "measured_daily_profit_usd": meas["implied_daily_profit_usd"],
            "gap_factor_profit": meas["gap_factor_profit"],
            "gap_factor_e": meas["gap_factor_e"],
            "optimistic_3session_profit_usd": g1["optimistic_3session_relay"][
                "implied_daily_profit_usd"
            ],
        },
        "u7": u7_sum,
        "u8": u8_sum,
        "best_daily_profit_p50_calib": best_profit,
        "gap_factor_vs_1000_day_profit": gap_vs_1000,
        "wave45_contrast_3day_best_usd": 1031.3,
        "account_usd_target": ACCOUNT_USD,
        "cost_meta_a6": cost_meta_a6,
        "verdict_zh": (
            f"G1 寫死日賺 $1000 幾何：測得世界日利潤≈${meas['implied_daily_profit_usd']:.1f}，"
            f"差目標≈{meas['gap_factor_profit']:.0f}×。"
            f"U7 線閘{u7_sum['n_pass_line_gate']}/{u7_sum['n_scanned']}；"
            f"regime 可持續{u7_sum['n_regime_robust_sustainable']}；"
            f"日利潤p50={u7_sum.get('daily_profit_p50_calib')}。"
            f"U8 線閘{u8_sum['n_pass_line_gate']}/{u8_sum['n_scanned']}；"
            f"regime 可持續{u8_sum['n_regime_robust_sustainable']}；"
            f"日利潤p50={u8_sum.get('daily_profit_p50_calib')}。"
            f"旗={status}；success_claim={success}。"
        ),
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "oil_mass": 0.0,
            "no_fake_leverage": True,
            "gate_unrelaxed": True,
            "regime_robust_required": True,
        },
    }
    sum_path = OUT_DIR / "wave46_1k_per_day_summary.json"
    write_json(sum_path, summary)
    handoff = {
        "tag": "WAVE46_HANDOFF",
        "ts_hk": now_hk(),
        "summary_path": str(sum_path),
        "summary_sha256": sha256_file(sum_path),
        "g1_path": str(g1_path),
        "status": status,
        "success_claim": success,
        "infeasible_flag": infeasible,
        "ENABLE": False,
        "AllowSend": False,
    }
    write_json(OUT_DIR / "wave46_1k_per_day_handoff.json", handoff)
    print(
        f"WAVE46 DONE status={status} success_claim={success} "
        f"infeasible={infeasible} best_day_p50={best_profit} "
        f"gap_vs_1000≈{gap_vs_1000} ENABLE=false",
        flush=True,
    )
    print(f"  verdict: {summary['verdict_zh']}", flush=True)
    return summary


if __name__ == "__main__":
    main()

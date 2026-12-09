"""
RESEARCH_ONLY — Wave24 local edge WF (AC-117).

Extends Wave23: new markets + discrete USOIL rule variants + honesty controls.
Mechanism freeze — FAILFADE session-book transplant only (no new family / no param grid).

ENABLE=false. AllowSend=false. Production 8% unchanged.
Expectation ≠ guarantee. Coarse WF ≠ sealed OOS.
"""
from __future__ import annotations

import hashlib
import json
import socket
import sys
import traceback
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave24_er_push_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave24_edge_handoff.json"
BARS_DIR = OUT_DIR / "bars"
COST_PROBE_PATH = OUT_DIR / "wave24_live_cost_probe.json"
# Prefer wave23 USOIL/GBP caches when present
W23_BARS = REPO_ROOT / "research" / "evidence" / "wave23_er_push_2026_12_09" / "bars"
W19_BARS = REPO_ROOT / "research" / "evidence" / "wave19" / "bars"
PINNED_COST_SHA = "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6"
COST_STRESS_MULT = 1.5
BAR_COUNT = 100_000
HARD_N_IS = 100

BROKER_EXT = {
    "UKOIL": "UKOILm",
    "XNGUSD": "XNGUSDm",
    "EURJPY": "EURJPYm",
    "AUDJPY": "AUDJPYm",
    "AUS200": "AUS200m",
    "EURGBP": "EURGBPm",
    "USDCHF": "USDCHFm",
    "EURCHF": "EURCHFm",
    "ETHUSD": "ETHUSDm",
    "USOIL": "USOILm",
    "GBPUSD": "GBPUSDm",
    "DE40": "DE40m",
}

# Discrete books — new markets + USOIL variants (not a continuous grid)
BOOKS: List[Dict[str, Any]] = [
    # --- Energy sibling of Wave23 passer ---
    {
        "symbol": "UKOIL",
        "cell_id": "UKOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Brent sibling of USOIL UKFIX passer — same session book",
    },
    {
        "symbol": "XNGUSD",
        "cell_id": "XNGUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Nat-gas energy book transplant of USOIL/XAG UKFIX",
    },
    # --- JPY crosses (new microstructure vs USDJPY FAIL) ---
    {
        "symbol": "EURJPY",
        "cell_id": "EURJPY-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "jpy_asia_long_handoff_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "asia_side_mode": "long",
            "handoff_side_mode": "short",
            "asia_geometries": [([0, 1, 2, 3], [4], [5]), ([2, 3, 4, 5], [6], [7])],
            "handoff_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURJPY Asia long + US handoff short — cross vs USDJPY FAIL",
    },
    {
        "symbol": "EURJPY",
        "cell_id": "EURJPY-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "book",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([10, 11, 12, 13], [14], [15]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURJPY EU morning long + NY short",
    },
    {
        "symbol": "AUDJPY",
        "cell_id": "AUDJPY-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "jpy_asia_long_handoff_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "asia_side_mode": "long",
            "handoff_side_mode": "short",
            "asia_geometries": [([0, 1, 2, 3], [4], [5]), ([2, 3, 4, 5], [6], [7])],
            "handoff_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "AUDJPY Asia risk-on long + handoff short",
    },
    # --- AUS200 ---
    {
        "symbol": "AUS200",
        "cell_id": "AUS200-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "jpy_asia_long_handoff_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "asia_side_mode": "long",
            "handoff_side_mode": "short",
            "asia_geometries": [([0, 1, 2, 3], [4], [5]), ([2, 3, 4, 5], [6], [7])],
            "handoff_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "AUS200 Asia cash long + US handoff short",
    },
    {
        "symbol": "AUS200",
        "cell_id": "AUS200-FRANK-LONG-N12-N14-SHORT-K0-TS36",
        "role": "book",
        "runner": "us30_frank_long_n12_n14_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "frank_side_mode": "long",
            "handoff_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 36,
            "handoff_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([10, 11, 12, 13], [14], [15]),
            ],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10",
        },
        "hypothesis": "AUS200 US30-shape FRANK + N12/N14 short",
    },
    # --- CHF / GBP crosses ---
    {
        "symbol": "EURGBP",
        "cell_id": "EURGBP-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([10, 11, 12, 13], [14], [15]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURGBP EU session long + NY short (cross vs GBPUSD FAIL)",
    },
    {
        "symbol": "USDCHF",
        "cell_id": "USDCHF-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "USDCHF FRANK/LOND long + NY short",
    },
    {
        "symbol": "EURCHF",
        "cell_id": "EURCHF-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "book",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURCHF EU morning long + NY short",
    },
    # --- ETH expect cost FAIL (honesty) ---
    {
        "symbol": "ETHUSD",
        "cell_id": "ETHUSD-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
        "role": "book",
        "runner": "jpy_asia_long_handoff_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "asia_side_mode": "long",
            "handoff_side_mode": "short",
            "asia_geometries": [([0, 1, 2, 3], [4], [5]), ([2, 3, 4, 5], [6], [7])],
            "handoff_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "ETH Asia/handoff transplant; expect cost×1.5 FAIL",
    },
    # --- USOIL discrete rule variants (raise E_R without new market) ---
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS48-RR2p5",
        "role": "variant",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache_wave23": True,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL UKFIX discrete TS48 (vs Wave23 TS72)",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR3",
        "role": "variant",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache_wave23": True,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 3.0,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL UKFIX discrete RR3 overlay",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-UKFIX-LONG-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "variant",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache_wave23": True,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "long",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL UKFIX long-only fix leg (prune short-fix)",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS96-RR2p5",
        "role": "variant",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache_wave23": True,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 96,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL UKFIX discrete TS96 (longer hold)",
    },
    # honesty control — Wave23 passer reconfirm
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-CONTROL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "control",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache_wave23": True,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Control: Wave23 USOIL passer reconfirm",
    },
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, payload: Dict[str, Any]) -> str:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    digest = sha256_bytes(text.encode("utf-8"))
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def probe_live_costs(symbols: List[str]) -> Dict[str, Dict[str, Any]]:
    import MetaTrader5 as mt5
    from datetime import timezone

    if not mt5.initialize():
        raise RuntimeError(f"MT5 init fail: {mt5.last_error()}")
    out: Dict[str, Dict[str, Any]] = {}
    for key in symbols:
        broker = BROKER_EXT.get(key)
        if not broker:
            continue
        info = mt5.symbol_info(broker)
        if info is None:
            out[key] = {"ok": False, "fail": "symbol_missing", "broker_symbol": broker}
            continue
        mt5.symbol_select(broker, True)
        ticks = mt5.copy_ticks_from(broker, datetime.now(timezone.utc), 4000, mt5.COPY_TICKS_ALL)
        if ticks is None or len(ticks) == 0:
            med = p90 = float(info.spread * info.point)
            tick_n = 0
        else:
            sp = ticks["ask"] - ticks["bid"]
            sp = sp[sp > 0]
            tick_n = int(len(sp))
            if tick_n == 0:
                med = p90 = float(info.spread * info.point)
            else:
                med = float(np.median(sp))
                p90 = float(np.percentile(sp, 90))
        slip = max(med * 0.05, float(info.point))
        out[key] = {
            "ok": True,
            "key": key,
            "broker_symbol": broker,
            "point": float(info.point),
            "digits": int(info.digits),
            "contract_size": float(info.trade_contract_size),
            "spread_med_overall": med,
            "spread_p90_overall": p90,
            "slippage_floor_per_side": slip,
            "commission_standard": 0.0,
            "slippage_measured": {"adverse_price_med": slip},
            "swap_history": [{"long_points": None, "short_points": None}],
            "tick_n": tick_n,
            "source": "MT5_LIVE_TICK_SAMPLE_WAVE24",
            "live_sha256": "LIVE_PROBE_NOT_PINNED_72ec1d04",
        }
    mt5.shutdown()
    return out


def patch_a6cost_and_bars(cost_by_key: Dict[str, Dict[str, Any]], mb) -> None:
    import a6cost

    base = a6cost.load_live_params()
    existing = {row["key"]: row for row in base.get("symbols", [])}
    merged = dict(existing)
    for k, row in cost_by_key.items():
        if not row.get("ok"):
            continue
        if k in merged:
            continue
        merged[k] = {
            "key": k,
            "broker_symbol": row["broker_symbol"],
            "spread_med_overall": row["spread_med_overall"],
            "spread_p90_overall": row["spread_p90_overall"],
            "slippage_floor_per_side": row["slippage_floor_per_side"],
            "commission_standard": 0.0,
            "point": row["point"],
            "contract_size": row["contract_size"],
            "digits": row["digits"],
            "slippage_measured": row["slippage_measured"],
            "swap_history": row["swap_history"]
            if isinstance(row.get("swap_history"), list)
            else [{"long_points": None, "short_points": None}],
            "wave24_cost_note": "live tick probe; not in pinned 72ec1d04 set",
        }
    patched = deepcopy(base)
    patched["symbols"] = list(merged.values())
    patched["wave24_overlay"] = {
        "note": "in-memory overlay for research WF only",
        "added_keys": [k for k in cost_by_key if cost_by_key[k].get("ok") and k not in existing],
    }
    a6cost.load_live_params = lambda: patched  # type: ignore
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)


def register_candidates(w19, books: List[Dict[str, Any]]) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for book in books:
        hid = f"H-W24-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": f"WAVE24_{book['role'].upper()}",
            "symbol_key": book["symbol"],
            "family": "failed-break-fade",
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave24 local edge: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        mapping[book["cell_id"]] = hid
    return mapping


def _cache_dir_for(book: Dict[str, Any]) -> Path:
    if book.get("prefer_cache_wave23") and W23_BARS.is_dir():
        return W23_BARS
    if book.get("prefer_cache_wave19"):
        return W19_BARS
    return BARS_DIR


def run_one(
    *,
    w19,
    mb,
    book: Dict[str, Any],
    hid: str,
    eur_atr: float,
    bars_sha: Optional[str],
) -> Dict[str, Any]:
    sym = book["symbol"]
    cache_dir = _cache_dir_for(book)
    try:
        bars, meta = mb.get_bars(
            sym,
            cache_dir=cache_dir,
            prefer_cache=True,
            force_fetch=False,
            count=BAR_COUNT,
            timeframe="M5",
            chunked=True,
        )
        # Also stash into wave24 bars dir for replay
        if cache_dir != BARS_DIR:
            try:
                mb.get_bars(
                    sym,
                    cache_dir=BARS_DIR,
                    prefer_cache=False,
                    force_fetch=False,
                    count=BAR_COUNT,
                    timeframe="M5",
                    chunked=True,
                )
            except Exception:
                pass
        meta_sha = getattr(meta, "bars_sha256", None) or getattr(meta, "sha256", None)
        if meta_sha is None and hasattr(meta, "__dict__"):
            meta_sha = meta.__dict__.get("bars_sha256")
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_STRESS_MULT,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        pf = float(res.is_fold.metrics.pf_net_stress or 0.0)
        passed = bool(
            n_is >= HARD_N_IS and e_is > 0.0 and e_oos > 0.0 and ver.get("metric_pass_is100_both_pos")
        )
        evidence = {
            "hypothesis_id": hid,
            "symbol": sym,
            "cell_id": book["cell_id"],
            "runner": book["runner"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "pf_stress_is": pf,
            "pf_stress_oos": float(res.oos_fold.metrics.pf_net_stress or 0.0),
            "bars_n": int(len(bars)),
            "bars_sha256": meta_sha,
            "cost_stress_mult": COST_STRESS_MULT,
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
                "candidate_pass": ver.get("candidate_pass"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "is_oos_formal_gate_opened": False,
            "g_11_14_pass": False,
            "kind": "COARSE_WF_IS_OOS_ROUGH_CUT_NOT_SEALED",
            "wave": 24,
        }
        ev_path = OUT_DIR / "lines" / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        fail_reason = None
        if not passed:
            if n_is < HARD_N_IS:
                fail_reason = f"n_is<{HARD_N_IS} ({n_is})"
            elif e_is <= 0:
                fail_reason = f"e_r_is<=0 ({e_is:.4f})"
            elif e_oos <= 0:
                fail_reason = f"e_r_oos<=0 ({e_oos:.4f})"
            else:
                fail_reason = str(ver.get("fail_reason") or "metric_fail")
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "role": "passer" if passed else book["role"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "pf_stress": pf,
            "pass": passed,
            "bars_sha256": meta_sha,
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "fail_reason": fail_reason,
            "hypothesis": book["hypothesis"],
            "runner": book["runner"],
        }
    except Exception as e:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "role": book["role"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "pf_stress": 0.0,
            "pass": False,
            "bars_sha256": bars_sha,
            "evidence_path": None,
            "evidence_sha256": None,
            "fail_reason": f"{type(e).__name__}: {e}",
            "hypothesis": book["hypothesis"],
            "runner": book["runner"],
            "traceback": traceback.format_exc()[-1500:],
        }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "lines").mkdir(parents=True, exist_ok=True)
    BARS_DIR.mkdir(parents=True, exist_ok=True)

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]

    symbols = sorted({b["symbol"] for b in BOOKS} | {"EURUSD"})
    de40_note = "DE40/GER40 unavailable on Exness trial terminal (symbol_info missing)"

    cost_by_key = probe_live_costs([s for s in symbols if s != "EURUSD"])
    write_json(
        COST_PROBE_PATH,
        {
            "ts_hk": now_hk(),
            "ENABLE": False,
            "AllowSend": False,
            "pinned_a6cost_sha256": PINNED_COST_SHA,
            "de40_note": de40_note,
            "rows": list(cost_by_key.values()),
        },
    )

    patch_a6cost_and_bars(cost_by_key, mb)
    hid_map = register_candidates(w19, BOOKS)

    eur_cache = W19_BARS if W19_BARS.is_dir() else BARS_DIR
    ebars, _ = mb.get_bars(
        "EURUSD", cache_dir=eur_cache, prefer_cache=True, count=BAR_COUNT, timeframe="M5"
    )
    eur_atr = float(w19.atr_median(ebars))

    candidates: List[Dict[str, Any]] = []
    for book in BOOKS:
        if not book.get("prefer_cache_wave23") and not book.get("prefer_cache_wave19"):
            crow = cost_by_key.get(book["symbol"], {})
            if not crow.get("ok"):
                candidates.append(
                    {
                        "symbol": book["symbol"],
                        "cell_id": book["cell_id"],
                        "role": book["role"],
                        "n_is": 0,
                        "n_oos": 0,
                        "e_r_is": 0.0,
                        "e_r_oos": 0.0,
                        "pass": False,
                        "fail_reason": crow.get("fail") or "symbol_unavailable",
                        "hypothesis": book["hypothesis"],
                    }
                )
                print("SKIP", book["cell_id"], crow.get("fail"))
                continue
        print("RUN", book["cell_id"], "...")
        row = run_one(
            w19=w19,
            mb=mb,
            book=book,
            hid=hid_map[book["cell_id"]],
            eur_atr=eur_atr,
            bars_sha=None,
        )
        candidates.append(row)
        status = "PASS" if row["pass"] else "FAIL"
        print(
            f"  {status} n_is={row['n_is']} e_is={row['e_r_is']:.4f} "
            f"e_oos={row['e_r_oos']:.4f} reason={row.get('fail_reason')}"
        )

    # New passers = pass AND not the Wave23 control reconfirm cell
    passers = [
        c
        for c in candidates
        if c.get("pass") and not str(c.get("cell_id", "")).startswith("USOIL-CONTROL-")
    ]
    control_passers = [
        c for c in candidates if c.get("pass") and str(c.get("cell_id", "")).startswith("USOIL-CONTROL-")
    ]

    handoff = {
        "handoff_id": "WAVE24-LOCAL-WF-DESKTOP-PKSLKH3",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "source_worker": {
            "machine": socket.gethostname(),
            "workspace": str(REPO_ROOT),
            "bars_root": str(BARS_DIR),
            "cost_sha256": PINNED_COST_SHA,
            "new_market_cost_source": "MT5_LIVE_TICK_SAMPLE_WAVE24 overlay",
        },
        "wave23_baseline_passer": {
            "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
            "e_r_oos": 0.10499992169754892,
            "note": "Wave23 sixth-line pin; reconfirm via USOIL-CONTROL cell",
        },
        "candidates": candidates,
        "passers": passers,
        "control_passers": control_passers,
        "corr_vs_locked_oos": {},
        "honesty": [
            "No fabricated WF numbers",
            "IS/OOS = coarse calendar split ≠ sealed OOS",
            "ENABLE=false",
            "AllowSend=false",
            "Production Portfolio MDD 8% unchanged",
            "New-market costs = live tick probe overlay (not inventing into G6 pin)",
            de40_note,
            "Wave23 FAIL markets not reclaimed without new microstructure",
            "Mechanism freeze: FAILFADE session-book transplant + discrete USOIL variants only",
            "USOIL-CONTROL is reconfirm, not a new lever",
        ],
        "summary": {
            "n_candidates": len(candidates),
            "n_passers": len(passers),
            "n_control_passers": len(control_passers),
            "passer_cell_ids": [p["cell_id"] for p in passers],
            "success_claim_ready": len(passers) >= 1,
        },
    }
    digest = write_json(HANDOFF_PATH, handoff)
    print("HANDOFF", HANDOFF_PATH, "sha", digest[:16], "passers", len(passers))
    return handoff


if __name__ == "__main__":
    main()

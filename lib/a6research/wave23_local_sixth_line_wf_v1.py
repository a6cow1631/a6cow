"""
RESEARCH_ONLY — Wave23 local sixth-line coarse WF (AC-116).

Fetches live MT5 bars for candidate markets, ports FAILFADE session books
(mechanism freeze — no new strategy family), scores under cost×1.5 coarse
IS/OOS, writes wave23_sixth_line_handoff.json.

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
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave23_er_push_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave23_sixth_line_handoff.json"
BARS_DIR = OUT_DIR / "bars"
COST_PROBE_PATH = OUT_DIR / "wave23_live_cost_probe.json"
PINNED_COST_SHA = "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6"
COST_STRESS_MULT = 1.5
BAR_COUNT = 100_000
HARD_N_IS = 100

# Broker map extensions (Exness m-suffix)
BROKER_EXT = {
    "AUDUSD": "AUDUSDm",
    "NZDUSD": "NZDUSDm",
    "USDCAD": "USDCADm",
    "UK100": "UK100m",
    "BTCUSD": "BTCUSDm",
    "US500": "US500m",
    "USOIL": "USOILm",
    "JP225": "JP225m",
    "HK50": "HK50m",
    "AUDJPY": "AUDJPYm",
    "EURJPY": "EURJPYm",
    "XCUUSD": "XCUUSDm",
    "DE40": "DE40m",  # expected missing on this broker
}

# Discrete book transplants (mechanism freeze; not a param grid)
BOOKS: List[Dict[str, Any]] = [
    # --- AUDUSD ---
    {
        "symbol": "AUDUSD",
        "cell_id": "AUDUSD-ASIA-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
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
                ([13, 14], [15], [16]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "AUD commodity FX: FRANK/LOND long reclaim + NY short fade",
    },
    {
        "symbol": "AUDUSD",
        "cell_id": "AUDUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "book",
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
        "hypothesis": "AUD mirror of XAG UKFIX/N12/NYSHORT book",
    },
    # --- NZDUSD ---
    {
        "symbol": "NZDUSD",
        "cell_id": "NZDUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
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
        "hypothesis": "NZD UKFIX-like + N12 long + NY short (XAG micro mirror)",
    },
    {
        "symbol": "NZDUSD",
        "cell_id": "NZDUSD-ASIA-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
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
        "hypothesis": "NZD FRANK/LOND long + NY short",
    },
    # --- USDCAD ---
    {
        "symbol": "USDCAD",
        "cell_id": "USDCAD-FRANK-LONG-N12-N14-SHORT-K0-TS36",
        "role": "adapt",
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
        "hypothesis": "Oil-linked CAD: US30-shape FRANK long + N12/N14 short",
    },
    # --- UK100 ---
    {
        "symbol": "UK100",
        "cell_id": "UK100-FRANK-LONG-N12-N14-SHORT-K0-TS36",
        "role": "adapt",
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
        "hypothesis": "UK100 index: US30-shape EU open long + US overlap short",
    },
    {
        "symbol": "UK100",
        "cell_id": "UK100-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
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
        "hypothesis": "UK100 LSE/London long + NY short",
    },
    # --- BTCUSD ---
    {
        "symbol": "BTCUSD",
        "cell_id": "BTCUSD-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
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
        "hypothesis": "BTC Asia compression long + US cash handoff short; cost harsh",
    },
    {
        "symbol": "BTCUSD",
        "cell_id": "BTCUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "book",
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
        "hypothesis": "BTC session-book transplant of XAG; expect cost FAIL possible",
    },
    # --- extras first-principles ---
    {
        "symbol": "US500",
        "cell_id": "US500-FRANK-LONG-N12-N14-SHORT-K0-TS36",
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
        "hypothesis": "US500 vs US30/USTEC diversification check",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "book",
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
        "hypothesis": "Energy: London window + NY short",
    },
    {
        "symbol": "JP225",
        "cell_id": "JP225-ASIA-LONG-HANDOFF-SHORT-K0-TS72-RR2p5",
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
        "hypothesis": "JP225 Asia session long + US handoff short",
    },
    # honesty controls — prior FAIL markets (do not reclaim unless new micro)
    {
        "symbol": "GBPUSD",
        "cell_id": "GBPUSD-CONTROL-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "control",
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
                ([13, 14], [15], [16]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "Control: prior FAIL — expect still FAIL",
        "prefer_cache_wave19": True,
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
            # load_symbol_cost indexes swap_history[0] — must be a list
            "swap_history": [{"long_points": None, "short_points": None}],
            "tick_n": tick_n,
            "source": "MT5_LIVE_TICK_SAMPLE_WAVE23",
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
            continue  # keep pinned for known symbols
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
            "wave23_cost_note": "live tick probe; not in pinned 72ec1d04 set",
        }
    patched = deepcopy(base)
    patched["symbols"] = list(merged.values())
    patched["wave23_overlay"] = {
        "note": "in-memory overlay for research WF only",
        "added_keys": [k for k in cost_by_key if cost_by_key[k].get("ok") and k not in existing],
    }
    a6cost.load_live_params = lambda: patched  # type: ignore

    # Extend broker map
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)


def register_candidates(w19, books: List[Dict[str, Any]]) -> Dict[str, str]:
    """Register temporary ACTIVE_CANDIDATES; return cell_id -> hypothesis_id."""
    mapping: Dict[str, str] = {}
    for book in books:
        hid = f"H-W23-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": f"WAVE23_{book['role'].upper()}",
            "symbol_key": book["symbol"],
            "family": "failed-break-fade",
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave23 local sixth-line: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        mapping[book["cell_id"]] = hid
    return mapping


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
    cache_dir = BARS_DIR
    if book.get("prefer_cache_wave19"):
        cache_dir = REPO_ROOT / "research" / "evidence" / "wave19" / "bars"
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
    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]

    symbols = sorted({b["symbol"] for b in BOOKS} | {"EURUSD"})
    # DE40 availability note
    de40_note = "DE40/GER40 unavailable on Exness trial terminal (symbol_info missing)"

    cost_by_key = probe_live_costs([s for s in symbols if s != "EURUSD"])
    # also ensure EUR path works via pinned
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

    # EUR ATR reference from wave19 cache or fetch
    eur_cache = REPO_ROOT / "research" / "evidence" / "wave19" / "bars"
    ebars, _ = mb.get_bars(
        "EURUSD", cache_dir=eur_cache, prefer_cache=True, count=BAR_COUNT, timeframe="M5"
    )
    eur_atr = float(w19.atr_median(ebars))

    candidates: List[Dict[str, Any]] = []
    for book in BOOKS:
        # skip if live symbol missing (except cached GBP control)
        if not book.get("prefer_cache_wave19"):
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

    passers = [c for c in candidates if c.get("pass")]
    handoff = {
        "handoff_id": "WAVE23-LOCAL-WF-DESKTOP-PKSLKH3",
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
            "new_market_cost_source": "MT5_LIVE_TICK_SAMPLE_WAVE23 overlay",
        },
        "candidates": candidates,
        "passers": passers,
        "corr_vs_locked_oos": {},
        "honesty": [
            "No fabricated WF numbers",
            "IS/OOS = coarse calendar split ≠ sealed OOS",
            "ENABLE=false",
            "AllowSend=false",
            "Production Portfolio MDD 8% unchanged",
            "New-market costs = live tick probe overlay (not inventing into G6 pin)",
            de40_note,
            "GBP control re-checked; prior FAIL markets not claimed as new edge",
            "Mechanism freeze: FAILFADE session-book transplant only",
        ],
        "summary": {
            "n_candidates": len(candidates),
            "n_passers": len(passers),
            "passer_cell_ids": [p["cell_id"] for p in passers],
            "success_claim_ready": len(passers) >= 1,
        },
    }
    digest = write_json(HANDOFF_PATH, handoff)
    print("HANDOFF", HANDOFF_PATH, "sha", digest[:16], "passers", len(passers))
    return handoff


if __name__ == "__main__":
    main()

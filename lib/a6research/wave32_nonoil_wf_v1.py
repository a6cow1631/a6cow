"""
RESEARCH_ONLY — Wave32 non-USOIL true-bar new lines (AC-127).

Upstream Wave31:
  OIL_SEAL_FAIL_HARD_SIX_TRADEOFF
  - oil_mass≤7 hard-ok frontier @×1.5 p50≈92k (gap≈7–8k)
  - oil×VS=1 joint=0; calendar seal FAIL; IS≪OOS
  - measured 6th/7th lines ALL USOIL → non_oil_edge=ABSENT_MEASURED

Wave32 goals:
  1) Measure NEW non-USOIL edges on real M5 bars
     (new markets and/or new families vs FAILFADE-oil stack).
  2) If passer: fold into combo; retest joint stress + seal core.
  3) success_claim only if stress AND seal both improve/pass.
  4) Else honest ABSENT / FAIL — do NOT upgrade「十萬已成」.

Red lines:
  ENABLE=false; AllowSend=false; prod Portfolio MDD 8% untouched.
  Expectation ≠ guarantee. Coarse WF ≠ sealed OOS. No fabricated bars.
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
from a6research.wave25_family_strats_v1 import register_wave25_runners  # noqa: E402

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave32_nonoil_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave32_nonoil_handoff.json"
BARS_DIR = OUT_DIR / "bars"
COST_PROBE_PATH = OUT_DIR / "wave32_live_cost_probe.json"
LINES_DIR = OUT_DIR / "lines"

W19_BARS = REPO_ROOT / "research" / "evidence" / "wave19" / "bars"
W20_BARS = REPO_ROOT / "research" / "evidence" / "wave20" / "bars"
W23_BARS = REPO_ROOT / "research" / "evidence" / "wave23_er_push_2026_12_09" / "bars"
W24_BARS = REPO_ROOT / "research" / "evidence" / "wave24_er_push_2026_12_09" / "bars"
W25_BARS = REPO_ROOT / "research" / "evidence" / "wave25_alpha_2026_12_09" / "bars"

PINNED_COST_SHA = "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6"
COST_STRESS_MULT = 1.5
BAR_COUNT = 100_000
HARD_N_IS = 100

BROKER_EXT = {
    # locked / known
    "EURUSD": "EURUSDm",
    "GBPUSD": "GBPUSDm",
    "USDJPY": "USDJPYm",
    "XAUUSD": "XAUUSDm",
    "XAGUSD": "XAGUSDm",
    "US30": "US30m",
    "USTEC": "USTECm",
    # W23 extras
    "AUDUSD": "AUDUSDm",
    "NZDUSD": "NZDUSDm",
    "USDCAD": "USDCADm",
    "BTCUSD": "BTCUSDm",
    "HK50": "HK50m",
    "JP225": "JP225m",
    "UK100": "UK100m",
    "US500": "US500m",
    "XCUUSD": "XCUUSDm",
    # W24 extras (non-USOIL)
    "UKOIL": "UKOILm",
    "XNGUSD": "XNGUSDm",
    "EURJPY": "EURJPYm",
    "AUDJPY": "AUDJPYm",
    "AUS200": "AUS200m",
    "EURGBP": "EURGBPm",
    "USDCHF": "USDCHFm",
    "EURCHF": "EURCHFm",
    "ETHUSD": "ETHUSDm",
    "DE40": "DE40m",
}


def _orb(
    symbol: str,
    cell: str,
    *,
    orb_hours: List[int],
    entry_hours: List[int],
    side_mode: str = "both",
    orb_bars: int = 6,
    ts: int = 72,
    rr: float = 2.5,
    cache: str = "auto",
    hyp: str = "",
) -> Dict[str, Any]:
    return {
        "symbol": symbol,
        "cell_id": cell,
        "family": "session-orb-continuation",
        "role": "adapt",
        "runner": "session_orb_continuation",
        "prefer_cache": cache,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "side_mode": side_mode,
            "orb_hours": list(orb_hours),
            "entry_hours": list(entry_hours),
            "orb_bars": int(orb_bars),
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": int(ts),
            "rr_overlay": float(rr),
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": hyp or f"{symbol} ORB continuation (non-USOIL new family)",
    }


def _mr(
    symbol: str,
    cell: str,
    *,
    signal_hours: List[int],
    z_k: float = 1.5,
    mid_len: int = 48,
    ts: int = 48,
    rr: float = 2.0,
    side_mode: str = "both",
    cache: str = "auto",
    hyp: str = "",
) -> Dict[str, Any]:
    return {
        "symbol": symbol,
        "cell_id": cell,
        "family": "atr-band-meanrev",
        "role": "adapt",
        "runner": "atr_band_meanrev",
        "prefer_cache": cache,
        "params": {
            "atr_len": 14,
            "mid_len": int(mid_len),
            "z_k": float(z_k),
            "stop_atr_mult": 1.0,
            "side_mode": side_mode,
            "signal_hours": list(signal_hours),
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": int(ts),
            "rr_overlay": float(rr),
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": hyp or f"{symbol} ATR-band meanrev (non-USOIL new family)",
    }


# Discrete non-USOIL books only — NO USOIL cells in primary sweep.
# Angle: new-family (ORB/MEANREV) × markets never given these families in W24/W25,
# plus locked-five second-pass variants W25 did not exhaust.
BOOKS: List[Dict[str, Any]] = [
    # --- Energy sibling (non-USOIL) new family ---
    _orb(
        "UKOIL",
        "UKOIL-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave24",
        hyp="UKOIL London ORB — Brent sibling, NOT FAILFADE transplant",
    ),
    _orb(
        "UKOIL",
        "UKOIL-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        cache="wave24",
        hyp="UKOIL NY ORB continuation",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
        hyp="UKOIL London meanrev z=2 (W25 oil-only passer pattern, non-oil market)",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-NY-Z1p5-M48-TS48-RR2",
        signal_hours=[14, 15, 16, 17, 18],
        cache="wave24",
        hyp="UKOIL NY meanrev",
    ),
    _mr(
        "XNGUSD",
        "XNGUSD-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
        hyp="Nat-gas London meanrev (energy non-oil)",
    ),
    # --- FX crosses / CHF (W24 FAILFADE failed; new family) ---
    _orb(
        "EURCHF",
        "EURCHF-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave24",
        hyp="EURCHF London ORB (W24 near-miss FAILFADE IS+ OOS−; new family)",
    ),
    _mr(
        "EURCHF",
        "EURCHF-MEANREV-LOND-Z1p5-M48-TS48-RR2",
        signal_hours=[8, 9, 10, 11, 12],
        cache="wave24",
        hyp="EURCHF London meanrev",
    ),
    _mr(
        "EURCHF",
        "EURCHF-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
        hyp="EURCHF London meanrev z=2 TS72",
    ),
    _orb(
        "USDCHF",
        "USDCHF-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave24",
    ),
    _mr(
        "USDCHF",
        "USDCHF-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _orb(
        "EURGBP",
        "EURGBP-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave24",
    ),
    _mr(
        "EURGBP",
        "EURGBP-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    # --- JPY / Asia ---
    _orb(
        "EURJPY",
        "EURJPY-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        cache="wave24",
        hyp="EURJPY Asia ORB",
    ),
    _mr(
        "EURJPY",
        "EURJPY-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _orb(
        "AUDJPY",
        "AUDJPY-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        cache="wave24",
    ),
    _mr(
        "AUDJPY",
        "AUDJPY-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _orb(
        "AUS200",
        "AUS200-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        cache="wave24",
    ),
    _mr(
        "AUS200",
        "AUS200-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    # --- W23 markets never given ORB/MEANREV ---
    _orb(
        "BTCUSD",
        "BTCUSD-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        cache="wave23",
        hyp="BTCUSD NY ORB (crypto non-oil)",
    ),
    _mr(
        "BTCUSD",
        "BTCUSD-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18, 19],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "ETHUSD",
        "ETHUSD-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        cache="wave24",
    ),
    _mr(
        "ETHUSD",
        "ETHUSD-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _orb(
        "JP225",
        "JP225-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        cache="wave23",
    ),
    _mr(
        "JP225",
        "JP225-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "HK50",
        "HK50-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[1, 2],
        entry_hours=[2, 3, 4, 5, 6],
        cache="wave23",
    ),
    _mr(
        "HK50",
        "HK50-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[1, 2, 3, 4, 5, 6, 7],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "UK100",
        "UK100-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave23",
    ),
    _mr(
        "UK100",
        "UK100-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "US500",
        "US500-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        cache="wave23",
    ),
    _mr(
        "US500",
        "US500-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "XCUUSD",
        "XCUUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave23",
        hyp="Copper London ORB (commodity non-oil)",
    ),
    _mr(
        "XCUUSD",
        "XCUUSD-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "AUDUSD",
        "AUDUSD-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        cache="wave23",
    ),
    _mr(
        "AUDUSD",
        "AUDUSD-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _orb(
        "USDCAD",
        "USDCAD-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        cache="wave23",
    ),
    _mr(
        "USDCAD",
        "USDCAD-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    # --- Locked-five second-pass (W25 ORB/MR first pass FAIL; discrete near variants) ---
    _mr(
        "EURUSD",
        "EURUSD-MEANREV-LOND-Z2-M96-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        mid_len=96,
        ts=72,
        rr=2.5,
        cache="wave25",
        hyp="EURUSD meanrev second-pass z2/M96 (locked5 non-oil)",
    ),
    _mr(
        "XAUUSD",
        "XAUUSD-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave25",
        hyp="XAUUSD London meanrev z2 (locked5 non-oil)",
    ),
    _mr(
        "XAGUSD",
        "XAGUSD-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _orb(
        "USTEC",
        "USTEC-ORB-NY-LONG-N6-TS96-RR2p5",
        orb_hours=[13, 14],
        entry_hours=[14, 15, 16, 17],
        side_mode="long",
        ts=96,
        cache="wave25",
        hyp="USTEC NY ORB long-only TS96 (W25 both-side FAIL)",
    ),
    _mr(
        "US30",
        "US30-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _mr(
        "GBPUSD",
        "GBPUSD-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave19",
        hyp="GBPUSD London meanrev (locked FX non-oil)",
    ),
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
            "source": "MT5_LIVE_TICK_SAMPLE_WAVE32",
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
            "wave32_cost_note": "live tick probe; not in pinned 72ec1d04 set",
        }
    patched = deepcopy(base)
    patched["symbols"] = list(merged.values())
    patched["wave32_overlay"] = {
        "note": "in-memory overlay for research WF only",
        "added_keys": [k for k in cost_by_key if cost_by_key[k].get("ok") and k not in existing],
    }
    a6cost.load_live_params = lambda: patched  # type: ignore
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)


def _cache_dir_for(book: Dict[str, Any]) -> Path:
    pref = book.get("prefer_cache")
    if pref == "wave25" and W25_BARS.is_dir():
        return W25_BARS
    if pref == "wave24" and W24_BARS.is_dir():
        return W24_BARS
    if pref == "wave23" and W23_BARS.is_dir():
        return W23_BARS
    if pref == "wave20" and W20_BARS.is_dir():
        return W20_BARS
    if pref == "wave19" and W19_BARS.is_dir():
        return W19_BARS
    # auto: prefer any existing cache for symbol
    for d in (W25_BARS, W24_BARS, W23_BARS, W20_BARS, W19_BARS, BARS_DIR):
        if not d.is_dir():
            continue
        if any(p.name.startswith(f"{book['symbol']}_M5_") and p.suffix == ".npz" for p in d.iterdir()):
            return d
    return BARS_DIR


def register_candidates(w19, books: List[Dict[str, Any]]) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for book in books:
        hid = f"H-W32-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": f"WAVE32_{book['role'].upper()}",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave32 non-oil: {book['hypothesis']}",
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
) -> Dict[str, Any]:
    sym = book["symbol"]
    if sym == "USOIL":
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "role": "skipped",
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "pf_stress": 0.0,
            "pass": False,
            "bars_sha256": None,
            "evidence_path": None,
            "evidence_sha256": None,
            "fail_reason": "USOIL_EXCLUDED_WAVE32_NONOIL",
            "hypothesis": book["hypothesis"],
            "runner": book["runner"],
        }
    cache_dir = _cache_dir_for(book)
    try:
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
        except Exception:
            # Cache miss → live MT5 fetch into wave32 bars dir (still real bars).
            bars, meta = mb.get_bars(
                sym,
                cache_dir=BARS_DIR,
                prefer_cache=False,
                force_fetch=True,
                count=BAR_COUNT,
                timeframe="M5",
                chunked=True,
            )
            cache_dir = BARS_DIR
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
            "family": book["family"],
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
            "wave": 32,
            "non_usoil": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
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
            "family": book["family"],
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
            "family": book["family"],
            "role": book["role"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "pf_stress": 0.0,
            "pass": False,
            "bars_sha256": None,
            "evidence_path": None,
            "evidence_sha256": None,
            "fail_reason": f"{type(e).__name__}: {e}",
            "hypothesis": book["hypothesis"],
            "runner": book["runner"],
            "traceback": traceback.format_exc()[-1500:],
        }


def near_miss_rank(row: Dict[str, Any]) -> float:
    """Score near-misses: prefer IS>0 & OOS near 0, or both small positive with n shortfall."""
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    n_is = int(row.get("n_is") or 0)
    if row.get("pass"):
        return 1e9
    score = 0.0
    if e_is > 0 and e_oos > -0.05:
        score += 100.0 + 50.0 * e_is + 80.0 * max(e_oos, -0.05)
    if e_is > 0 and e_oos > 0 and n_is < HARD_N_IS:
        score += 200.0 + n_is
    if e_oos > 0 and e_is > -0.05:
        score += 40.0 + 60.0 * e_oos
    return score


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    BARS_DIR.mkdir(parents=True, exist_ok=True)

    # Hard assert: no USOIL in BOOKS
    usoil_books = [b for b in BOOKS if b["symbol"] == "USOIL"]
    if usoil_books:
        raise SystemExit(f"Wave32 BOOKS must exclude USOIL; found {len(usoil_books)}")

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])

    symbols = sorted({b["symbol"] for b in BOOKS})
    cost_by_key = probe_live_costs(symbols)
    patch_a6cost_and_bars(cost_by_key, mb)

    hid_map = register_candidates(w19, BOOKS)

    eur_cache = W25_BARS if W25_BARS.is_dir() else (W20_BARS if W20_BARS.is_dir() else W19_BARS)
    ebars, _ = mb.get_bars(
        "EURUSD", cache_dir=eur_cache, prefer_cache=True, count=BAR_COUNT, timeframe="M5"
    )
    eur_atr = float(w19.atr_median(ebars))

    write_json(
        COST_PROBE_PATH,
        {
            "ts_hk": now_hk(),
            "ENABLE": False,
            "AllowSend": False,
            "pinned_a6cost_sha256": PINNED_COST_SHA,
            "note": "Non-USOIL cost overlay from live tick probe; G6 pin unchanged",
            "symbols": symbols,
            "cost_rows": cost_by_key,
            "n_books": len(BOOKS),
            "families": sorted({b["family"] for b in BOOKS}),
        },
    )

    candidates: List[Dict[str, Any]] = []
    for book in BOOKS:
        print("RUN", book["cell_id"], book["family"], "...")
        row = run_one(w19=w19, mb=mb, book=book, hid=hid_map[book["cell_id"]], eur_atr=eur_atr)
        candidates.append(row)
        status = "PASS" if row["pass"] else "FAIL"
        print(
            f"  {status} n_is={row['n_is']} e_is={row['e_r_is']:.4f} "
            f"e_oos={row['e_r_oos']:.4f} reason={row.get('fail_reason')}"
        )

    passers = [c for c in candidates if c.get("pass")]
    near = sorted(
        [c for c in candidates if not c.get("pass")],
        key=near_miss_rank,
        reverse=True,
    )[:8]

    by_sym: Dict[str, List[Dict[str, Any]]] = {}
    for c in candidates:
        by_sym.setdefault(str(c["symbol"]), []).append(c)

    handoff = {
        "handoff_id": f"WAVE32-NONOIL-{socket.gethostname().upper()}",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "wave": 32,
        "kind": "NON_USOIL_TRUE_BAR_NEW_FAMILY_WF",
        "n_books": len(BOOKS),
        "n_candidates": len(candidates),
        "n_passers": len(passers),
        "passers": passers,
        "near_misses": near,
        "candidates": candidates,
        "symbols_tested": symbols,
        "families": sorted({b["family"] for b in BOOKS}),
        "non_oil_edge_status": "MEASURED_PASSERS" if passers else "ABSENT_MEASURED",
        "summary": {
            "n_passers": len(passers),
            "n_fail": len(candidates) - len(passers),
            "best_passer": max(passers, key=lambda x: float(x["e_r_oos"])) if passers else None,
            "by_symbol_pass_counts": {
                s: sum(1 for r in rows if r.get("pass")) for s, rows in by_sym.items()
            },
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "usoil_excluded": True,
            "fabricated_bars": False,
            "upgrade_shiwan_requires_stress_and_seal": True,
        },
    }
    write_json(HANDOFF_PATH, handoff)
    print(
        f"DONE passers={len(passers)}/{len(candidates)} "
        f"status={handoff['non_oil_edge_status']} ENABLE=false"
    )
    return handoff


if __name__ == "__main__":
    main()

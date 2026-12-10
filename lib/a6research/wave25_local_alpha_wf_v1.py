"""
RESEARCH_ONLY — Wave25 local alpha WF (AC-118).

First-principles angle change vs Wave24:
  - NEW families: SESSION_ORB_CONTINUATION + ATR_BAND_MEANREV
  - NOT another FAILFADE-UKFIX market transplant sweep
  - Books on locked five + USOIL (known bars / cost pin)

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
from a6research.wave25_family_strats_v1 import register_wave25_runners  # noqa: E402

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave25_alpha_2026_12_09"
HANDOFF_PATH = OUT_DIR / "wave25_alpha_handoff.json"
BARS_DIR = OUT_DIR / "bars"
COST_PROBE_PATH = OUT_DIR / "wave25_live_cost_probe.json"
W23_BARS = REPO_ROOT / "research" / "evidence" / "wave23_er_push_2026_12_09" / "bars"
W20_BARS = REPO_ROOT / "research" / "evidence" / "wave20" / "bars"
W19_BARS = REPO_ROOT / "research" / "evidence" / "wave19" / "bars"
PINNED_COST_SHA = "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6"
COST_STRESS_MULT = 1.5
BAR_COUNT = 100_000
HARD_N_IS = 100

BROKER_EXT = {
    "EURUSD": "EURUSDm",
    "XAUUSD": "XAUUSDm",
    "US30": "US30m",
    "XAGUSD": "XAGUSDm",
    "USTEC": "USTECm",
    "USOIL": "USOILm",
}

# Discrete new-family books — NOT FAILFADE transplants
BOOKS: List[Dict[str, Any]] = [
    # --- ORB continuation (momentum) ---
    {
        "symbol": "EURUSD",
        "cell_id": "EURUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [7, 8],
            "entry_hours": [8, 9, 10, 11],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURUSD London ORB continuation (momentum; not FAILFADE)",
    },
    {
        "symbol": "EURUSD",
        "cell_id": "EURUSD-ORB-NY-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [13, 14],
            "entry_hours": [14, 15, 16, 17],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURUSD NY cash ORB continuation",
    },
    {
        "symbol": "XAUUSD",
        "cell_id": "XAUUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [7, 8],
            "entry_hours": [8, 9, 10, 11],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "XAU London ORB continuation",
    },
    {
        "symbol": "US30",
        "cell_id": "US30-ORB-NY-BOTH-N6-TS48-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [14, 15],
            "entry_hours": [15, 16, 17, 18],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "US30 NY open ORB continuation",
    },
    {
        "symbol": "USTEC",
        "cell_id": "USTEC-ORB-NY-BOTH-N6-TS48-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [14, 15],
            "entry_hours": [15, 16, 17, 18],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "USTEC NY open ORB continuation",
    },
    {
        "symbol": "XAGUSD",
        "cell_id": "XAGUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [7, 8],
            "entry_hours": [8, 9, 10, 11],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "XAG London ORB continuation",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-ORB-LOND-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [7, 8],
            "entry_hours": [8, 9, 10, 11],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL London ORB continuation (new family vs W23 FAILFADE)",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-ORB-NY-BOTH-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "book",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "orb_hours": [13, 14],
            "entry_hours": [14, 15, 16, 17],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL NY ORB continuation",
    },
    # --- ATR-band mean reversion ---
    {
        "symbol": "EURUSD",
        "cell_id": "EURUSD-MEANREV-LOND-Z1p5-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURUSD London ATR-band mean-reversion z=1.5",
    },
    {
        "symbol": "EURUSD",
        "cell_id": "EURUSD-MEANREV-NY-Z2-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 2.0,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [14, 15, 16, 17],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURUSD NY ATR-band mean-reversion z=2.0",
    },
    {
        "symbol": "XAUUSD",
        "cell_id": "XAUUSD-MEANREV-LOND-Z1p5-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "XAU London ATR-band mean-reversion",
    },
    {
        "symbol": "US30",
        "cell_id": "US30-MEANREV-NY-Z1p5-M48-TS36-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 36,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [15, 16, 17, 18, 19],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "US30 NY ATR-band mean-reversion",
    },
    {
        "symbol": "XAGUSD",
        "cell_id": "XAGUSD-MEANREV-LOND-Z1p5-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "XAG London ATR-band mean-reversion",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-MEANREV-LOND-Z1p5-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12, 13],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL London ATR-band mean-reversion (new family)",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-MEANREV-NY-Z2-M48-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "book",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 2.0,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [14, 15, 16, 17],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "USOIL NY ATR-band mean-reversion z=2",
    },
    # honesty control — Wave23 FAILFADE passer reconfirm (not a new lever)
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-CONTROL-FAILFADE-UKFIX-TS72-RR2p5",
        "family": "failed-break-fade",
        "role": "control",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "prefer_cache": "wave23",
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
        "hypothesis": "Control: Wave23 USOIL FAILFADE passer reconfirm",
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


def patch_usoil_cost_overlay(mb) -> Dict[str, Any]:
    """In-memory a6cost overlay for USOIL (not in pinned 72ec1d04 seven)."""
    import a6cost

    # Prefer wave23 probe pin for replay stability; refresh if absent
    probe_path = (
        REPO_ROOT
        / "research"
        / "evidence"
        / "wave23_er_push_2026_12_09"
        / "wave23_live_cost_probe.json"
    )
    usoil_row: Optional[Dict[str, Any]] = None
    if probe_path.is_file():
        probe = json.loads(probe_path.read_text(encoding="utf-8"))
        for r in probe.get("rows") or []:
            if r.get("key") == "USOIL" and r.get("ok"):
                usoil_row = r
                break
    if usoil_row is None:
        # live tick probe fallback
        import MetaTrader5 as mt5
        from datetime import timezone

        if not mt5.initialize():
            raise RuntimeError(f"MT5 init fail: {mt5.last_error()}")
        info = mt5.symbol_info("USOILm")
        if info is None:
            mt5.shutdown()
            raise RuntimeError("USOILm missing")
        mt5.symbol_select("USOILm", True)
        ticks = mt5.copy_ticks_from("USOILm", datetime.now(timezone.utc), 4000, mt5.COPY_TICKS_ALL)
        mt5.shutdown()
        if ticks is None or len(ticks) == 0:
            med = p90 = float(info.spread * info.point)
        else:
            sp = ticks["ask"] - ticks["bid"]
            sp = sp[sp > 0]
            med = float(np.median(sp)) if len(sp) else float(info.spread * info.point)
            p90 = float(np.percentile(sp, 90)) if len(sp) else med
        slip = max(med * 0.05, float(info.point))
        usoil_row = {
            "ok": True,
            "key": "USOIL",
            "broker_symbol": "USOILm",
            "point": float(info.point),
            "digits": int(info.digits),
            "contract_size": float(info.trade_contract_size),
            "spread_med_overall": med,
            "spread_p90_overall": p90,
            "slippage_floor_per_side": slip,
            "commission_standard": 0.0,
            "slippage_measured": {"adverse_price_med": slip},
            "swap_history": [{"long_points": None, "short_points": None}],
            "source": "MT5_LIVE_TICK_SAMPLE_WAVE25",
        }

    base = a6cost.load_live_params()
    existing = {row["key"]: row for row in base.get("symbols", [])}
    if "USOIL" not in existing:
        existing["USOIL"] = {
            "key": "USOIL",
            "broker_symbol": usoil_row["broker_symbol"],
            "spread_med_overall": usoil_row["spread_med_overall"],
            "spread_p90_overall": usoil_row["spread_p90_overall"],
            "slippage_floor_per_side": usoil_row["slippage_floor_per_side"],
            "commission_standard": 0.0,
            "point": usoil_row["point"],
            "contract_size": usoil_row["contract_size"],
            "digits": usoil_row["digits"],
            "slippage_measured": usoil_row["slippage_measured"],
            "swap_history": usoil_row.get("swap_history")
            or [{"long_points": None, "short_points": None}],
            "wave25_cost_note": "USOIL overlay from wave23 probe / live; not in G6 pin",
        }
    patched = deepcopy(base)
    patched["symbols"] = list(existing.values())
    patched["wave25_overlay"] = {"note": "in-memory USOIL cost for research WF only", "added": ["USOIL"]}
    a6cost.load_live_params = lambda: patched  # type: ignore
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)
    return usoil_row


def _cache_dir_for(book: Dict[str, Any]) -> Path:
    pref = book.get("prefer_cache")
    if pref == "wave23" and W23_BARS.is_dir():
        return W23_BARS
    if pref == "wave20" and W20_BARS.is_dir():
        return W20_BARS
    if pref == "wave19" and W19_BARS.is_dir():
        return W19_BARS
    return BARS_DIR


def register_candidates(w19, books: List[Dict[str, Any]]) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for book in books:
        hid = f"H-W25-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": f"WAVE25_{book['role'].upper()}",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave25 new family: {book['hypothesis']}",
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
            "wave": 25,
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


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "lines").mkdir(parents=True, exist_ok=True)
    BARS_DIR.mkdir(parents=True, exist_ok=True)

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])
    usoil_cost = patch_usoil_cost_overlay(mb)

    hid_map = register_candidates(w19, BOOKS)

    eur_cache = W20_BARS if W20_BARS.is_dir() else (W19_BARS if W19_BARS.is_dir() else BARS_DIR)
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
            "note": "Locked-five from G6 pin; USOIL = wave23/live overlay (not inventing into pin)",
            "symbols": sorted({b["symbol"] for b in BOOKS}),
            "usoil_overlay": usoil_cost,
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

    passers = [
        c
        for c in candidates
        if c.get("pass") and not str(c.get("cell_id", "")).startswith("USOIL-CONTROL-")
    ]
    control_passers = [
        c
        for c in candidates
        if c.get("pass") and str(c.get("cell_id", "")).startswith("USOIL-CONTROL-")
    ]
    new_family_passers = [
        p for p in passers if p.get("family") in ("session-orb-continuation", "atr-band-meanrev")
    ]

    handoff = {
        "handoff_id": "WAVE25-LOCAL-ALPHA-DESKTOP-PKSLKH3",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "angle": "NEW_FAMILY_ORB_AND_MEANREV_NOT_FAILFADE_SCAN",
        "source_worker": {
            "machine": socket.gethostname(),
            "workspace": str(REPO_ROOT),
            "bars_root": str(BARS_DIR),
            "cost_sha256": PINNED_COST_SHA,
        },
        "wave23_baseline_passer": {
            "cell_id": "USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
            "e_r_oos": 0.10499992169754892,
            "note": "Wave23 sixth-line pin; reconfirm via USOIL-CONTROL cell",
        },
        "candidates": candidates,
        "passers": passers,
        "new_family_passers": new_family_passers,
        "control_passers": control_passers,
        "corr_vs_locked_oos": {},
        "honesty": [
            "No fabricated WF numbers",
            "IS/OOS = coarse calendar split ≠ sealed OOS",
            "ENABLE=false",
            "AllowSend=false",
            "Production Portfolio MDD 8% unchanged",
            "NOT a Wave24-style FAILFADE new-market sweep",
            "New families: session-orb-continuation + atr-band-meanrev",
            "USOIL-CONTROL is reconfirm, not a new lever",
        ],
        "summary": {
            "n_candidates": len(candidates),
            "n_passers": len(passers),
            "n_new_family_passers": len(new_family_passers),
            "n_control_passers": len(control_passers),
            "passer_cell_ids": [p["cell_id"] for p in passers],
            "new_family_passer_cell_ids": [p["cell_id"] for p in new_family_passers],
            "success_claim_ready": False,  # pack fold-in decides
        },
    }
    digest = write_json(HANDOFF_PATH, handoff)
    print(
        "HANDOFF",
        HANDOFF_PATH,
        "sha",
        digest[:16],
        "new_family_passers",
        len(new_family_passers),
    )
    return handoff


if __name__ == "__main__":
    main()

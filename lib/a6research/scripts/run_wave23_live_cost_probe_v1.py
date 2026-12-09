#!/usr/bin/env python3
"""Probe live MT5 costs for Wave23 sixth-line candidate markets.

Pinned a6cost (sha 72ec1d04…) only covers EURUSD/GBPUSD/USDJPY/XAU/XAG/US30/USTEC.
New candidates need disclosed live tick probes — not invented pins.
ENABLE=false. AllowSend=false.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

REPO = ROOT.parent
OUT = REPO / "research" / "evidence" / "wave23_er_push_2026_12_09" / "wave23_live_cost_probe.json"

CANDS = {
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
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    import MetaTrader5 as mt5

    if not mt5.initialize():
        print("MT5_INIT_FAIL", mt5.last_error())
        return 2

    rows = []
    for key, broker in CANDS.items():
        info = mt5.symbol_info(broker)
        if info is None:
            rows.append({"key": key, "broker_symbol": broker, "ok": False, "fail": "symbol_missing"})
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
        cost_rt_med = med + 2.0 * slip
        cost_rt_stress = 2.0 * p90 + 2.0 * slip
        rows.append(
            {
                "key": key,
                "broker_symbol": broker,
                "ok": True,
                "point": float(info.point),
                "digits": int(info.digits),
                "contract_size": float(info.trade_contract_size),
                "spread_med": med,
                "spread_p90": p90,
                "slippage_floor_per_side": slip,
                "cost_rt_med": cost_rt_med,
                "cost_rt_stress_1x": cost_rt_stress,
                "cost_rt_stress_1p5": cost_rt_stress * 1.5,
                "tick_n": tick_n,
                "source": "MT5_LIVE_TICK_SAMPLE_WAVE23",
            }
        )
        print(
            f"{key:8} med={med:.6g} p90={p90:.6g} "
            f"stress×1.5={cost_rt_stress * 1.5:.6g} ticks={tick_n}"
        )

    mt5.shutdown()
    payload = {
        "ts_utc": datetime.now(timezone.utc).isoformat(),
        "ENABLE": False,
        "AllowSend": False,
        "pinned_a6cost_sha256": "72ec1d04a0b896438fd971793b48c4d0632c57febf7cda0df8c19cb0f2f040a6",
        "pinned_covers_only": [
            "EURUSD",
            "GBPUSD",
            "USDJPY",
            "XAUUSD",
            "XAGUSD",
            "US30",
            "USTEC",
        ],
        "note": (
            "New-market costs NOT in pinned seven-symbol set; "
            "live tick probe for research WF only. Not G6 re-close."
        ),
        "rows": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    OUT.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    print("wrote", OUT, digest[:16])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

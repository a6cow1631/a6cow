"""One-shot M5 cache rebuild for thick-edge family (disclosed; research-only)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research import mt5_bars_v1 as mb  # noqa: E402
from a6research.wave33_is_stable_v1 import install_a6cost  # noqa: E402

OUT = REPO / "research" / "evidence" / "wave32_nonoil_2026_12_09" / "bars"
SYMBOLS = ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD", "AUDUSD"]


def main() -> None:
    cost_meta = install_a6cost()
    print("a6cost", {k: cost_meta.get(k) for k in list(cost_meta)[:8]})
    OUT.mkdir(parents=True, exist_ok=True)
    mb.BROKER_BY_KEY.setdefault("AUDUSD", "AUDUSDm")
    mb.BROKER_BY_KEY.setdefault("NZDUSD", "NZDUSDm")
    for sym in SYMBOLS:
        print("fetching", sym, flush=True)
        bars, side = mb.fetch_mt5_bars_chunked(sym, timeframe="M5", target_count=100_000)
        meta = mb.save_bars_cache(
            OUT,
            symbol_key=sym,
            broker_symbol=side["broker_symbol"],
            timeframe="M5",
            bars=bars,
            source="mt5_cache_rebuild_for_thick_edge_2026_12_10",
            terminal_path=mb.TERMINAL_PATH,
            account_login_masked=side.get("account_login_masked"),
            account_server=side.get("account_server"),
        )
        print(
            " saved",
            sym,
            "n=",
            meta.n_bars,
            meta.time_first_utc,
            "->",
            meta.time_last_utc,
            flush=True,
        )
    print("done", flush=True)


if __name__ == "__main__":
    main()

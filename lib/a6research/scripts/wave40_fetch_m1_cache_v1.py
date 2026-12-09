"""
RESEARCH_ONLY — Wave40 seed M1 local cache from live MT5 (Exness Trial5).

One-shot force_fetch=True to write real bars into wave32 bars dir.
Subsequent U1/U4 scans MUST use force_fetch=false.
ENABLE=false. AllowSend=false. No fabricated bars. oil_mass=0.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    install_a6cost,
    resolve_cache,
)
from a6research.wave39_ultrashort_v1 import OIL_EXCLUDED, SYMBOLS_CANDIDATE  # noqa: E402
from _wave23_bootstrap import bootstrap  # noqa: E402


def main() -> dict:
    install_a6cost()
    mods = bootstrap()
    mb = mods["mt5_bars_v1"]
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    out_meta = REPO_ROOT / "research" / "evidence" / "wave40_ultrashort_m1_cache_2026_12_09"
    out_meta.mkdir(parents=True, exist_ok=True)
    rows = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED:
            continue
        cache = resolve_cache(sym, "wave32")
        has_m5 = (
            any(p.name.startswith(f"{sym}_M5_") and p.suffix == ".npz" for p in cache.iterdir())
            if cache.is_dir()
            else False
        )
        if not has_m5:
            rows.append({"symbol": sym, "status": "skip_no_m5_cache", "cache_dir": str(cache)})
            print(f"SKIP {sym} no M5", flush=True)
            continue
        existing = [
            p for p in cache.iterdir() if p.name.startswith(f"{sym}_M1_") and p.suffix == ".npz"
        ]
        if existing:
            bars, meta = mb.get_bars(
                sym,
                cache_dir=cache,
                prefer_cache=True,
                force_fetch=False,
                count=BAR_COUNT,
                timeframe="M1",
                chunked=True,
            )
            rows.append(
                {
                    "symbol": sym,
                    "status": "already_cached",
                    "n": int(len(bars)),
                    "time_first_utc": getattr(meta, "time_first_utc", None),
                    "time_last_utc": getattr(meta, "time_last_utc", None),
                    "bars_sha256": getattr(meta, "bars_sha256", None),
                    "cache_path": getattr(meta, "cache_path", str(existing[0])),
                    "source": getattr(meta, "source", None),
                    "account_server": getattr(meta, "account_server", None),
                }
            )
            print(f"HAVE {sym} n={len(bars)}", flush=True)
            continue
        t0 = time.time()
        print(f"FETCH {sym} M1 count={BAR_COUNT} -> {cache}", flush=True)
        try:
            bars, meta = mb.get_bars(
                sym,
                cache_dir=cache,
                prefer_cache=False,
                force_fetch=True,
                count=BAR_COUNT,
                timeframe="M1",
                chunked=True,
            )
            dt = time.time() - t0
            row = {
                "symbol": sym,
                "status": "fetched",
                "n": int(len(bars)),
                "elapsed_s": round(dt, 2),
                "time_first_utc": getattr(meta, "time_first_utc", None),
                "time_last_utc": getattr(meta, "time_last_utc", None),
                "bars_sha256": getattr(meta, "bars_sha256", None),
                "cache_path": getattr(meta, "cache_path", None),
                "source": getattr(meta, "source", None),
                "account_server": getattr(meta, "account_server", None),
                "account_login_masked": getattr(meta, "account_login_masked", None),
                "terminal_path": getattr(meta, "terminal_path", None),
                "ENABLE": False,
                "AllowSend": False,
            }
            rows.append(row)
            print(
                f"OK {sym} n={len(bars)} sha={row['bars_sha256']} {dt:.1f}s",
                flush=True,
            )
        except Exception as exc:  # noqa: BLE001 — research fetch ledger
            rows.append({"symbol": sym, "status": "error", "error": f"{type(exc).__name__}: {exc}"})
            print(f"ERR {sym} {exc}", flush=True)

    manifest = {
        "tag": "WAVE40_M1_CACHE_MANIFEST",
        "ts_hk": now_hk(),
        "tz": "Asia/Hong_Kong",
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "broker": "Exness-MT5Trial5",
        "timeframe": "M1",
        "bar_count_requested": BAR_COUNT,
        "force_fetch_used_once_to_seed": True,
        "subsequent_scans_force_fetch": False,
        "oil_excluded": OIL_EXCLUDED,
        "symbols": rows,
        "n_ok": sum(1 for r in rows if r.get("status") in ("fetched", "already_cached")),
        "note": (
            "Real MT5 copy_rates only; no fabricated bars. "
            "Written into wave32 bars dir so resolve_cache finds them."
        ),
    }
    path = out_meta / "m1_cache_manifest.json"
    write_json(path, manifest)
    print(f"MANIFEST {path} n_ok={manifest['n_ok']}", flush=True)
    return manifest


if __name__ == "__main__":
    main()

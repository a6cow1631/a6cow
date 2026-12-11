"""CLI: B5 ENABLE latch (never live open)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.braintick_b5_enable_latch import (  # noqa: E402
    assert_b5_enable_latch_contract,
    build_b5_enable_latch_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "braintick_b5_enable_latch_2026_12_11"


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def write_json(path: Path, obj: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(h + "\n")
    return h


def main() -> dict:
    assert_b5_enable_latch_contract()
    pack = build_b5_enable_latch_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb"
    sha = write_json(OUT / "braintick_b5_enable_latch_summary.json", pack)
    handoff = {
        "kind": "braintick_b5_enable_latch",
        "status": pack["status"],
        "skeleton": pack["skeleton"]["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "live_trading_opened": False,
        "claimable_ptisrc_pct_day": pack["claimable_ptisrc_pct_day"],
        "summary_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "braintick_b5_enable_latch_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} skeleton={pack['skeleton']['status']} "
        f"ENABLE=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

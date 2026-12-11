"""CLI: BrainTick paper loop contract (no bars; no fake 24-cell)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.braintick_paper_loop import (  # noqa: E402
    assert_paper_loop_contract,
    build_paper_loop_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "braintick_paper_loop_2026_12_11"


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
    assert_paper_loop_contract()
    pack = build_paper_loop_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb"
    sha = write_json(OUT / "braintick_paper_loop_pack_summary.json", pack)
    handoff = {
        "kind": "braintick_paper_loop_pack",
        "status": pack["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "claimable_ptisrc": pack["claimable_holds_ptisrc"],
        "summary_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "braintick_paper_loop_pack_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} ENABLE=false fake_24=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

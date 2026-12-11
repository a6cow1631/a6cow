"""CLI: B3 PTISRC mirror gate (claimable ≈0.2782%/day)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.braintick_b3_ptisrc_gate import (  # noqa: E402
    assert_b3_ptisrc_gate_contract,
    build_b3_ptisrc_gate_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "braintick_b3_ptisrc_gate_2026_12_11"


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
    assert_b3_ptisrc_gate_contract()
    pack = build_b3_ptisrc_gate_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb"
    sha = write_json(OUT / "braintick_b3_ptisrc_gate_summary.json", pack)
    handoff = {
        "kind": "braintick_b3_ptisrc_gate",
        "status": pack["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "claimable_ptisrc_pct_day": pack["claimable_ptisrc_pct_day"],
        "summary_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "braintick_b3_ptisrc_gate_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} claimable≈{pack['claimable_ptisrc_pct_day']}%/day "
        f"ENABLE=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

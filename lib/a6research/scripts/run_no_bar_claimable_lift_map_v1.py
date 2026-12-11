"""Seal no-bar claimable day-rate lift map evidence (AC-446).

Cloud-safe: inventory + availability probe only. Never fake 24-cell.
Never ENABLE. Never invent L5 ops shells as day-rate lift.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from a6port.no_bar_claimable_lift_map import (  # noqa: E402
    assert_no_bar_claimable_lift_contract,
    build_no_bar_claimable_lift_map,
    summarize_for_cli,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "no_bar_claimable_lift_map_2026_12_11"

os.environ["A6COW_ENABLE"] = "false"
os.environ["A6COW_ALLOW_SEND"] = "false"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_json(path: Path, obj: Dict[str, Any]) -> str:
    raw = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    digest = _sha256_bytes(raw.encode("utf-8"))
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pack = build_no_bar_claimable_lift_map(ROOT)
    pack["ts_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")
    pack["worker"] = os.environ.get("CURSOR_AGENT_ID") or "bc-7730c025-b959-525d-9e6a-cc9aae340c44"
    pack["docs"] = [
        "docs/no-bar-claimable-lift-map-2026-12-11.md",
        "docs/cloud-nonbar-first-principles-map-2026-12-11.md",
        "docs/local-return-ctcrc-unblock-runbook-2026-12-11.md",
        "docs/trading-brain-upgrade-headroom-deep-research-2026-12-11.md",
    ]
    assert_no_bar_claimable_lift_contract(pack)

    summary_path = OUT / "no_bar_claimable_lift_map_summary.json"
    handoff_path = OUT / "no_bar_claimable_lift_map_handoff.json"
    sum_sha = _write_json(summary_path, pack)
    handoff = {
        "kind": "no_bar_claimable_lift_map_handoff",
        "status": pack["status"],
        "verdict": pack["verdict"],
        "verdict_zh": pack["verdict_zh"],
        "cloud_executable_claimable_lift_path_count": pack[
            "cloud_executable_claimable_lift_path_count"
        ],
        "claimable_pct_day": pack["claimable_pct_day"],
        "gap_x": pack["gap_x"],
        "ENABLE": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "summary_sha256": sum_sha,
        "summary_path": str(summary_path.relative_to(ROOT)),
        "ts_hk": pack["ts_hk"],
    }
    _write_json(handoff_path, handoff)
    print(json.dumps(summarize_for_cli(pack), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

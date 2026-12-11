"""Sealed smoke: regime→sleeve/edge budget adaptive (REBA).

Writes evidence under research/evidence/regime_edge_budget_adaptive_2026_12_11/.
ENABLE=false; no day-rate mint; no fake leverage. Exit 0 on redline-clean pack.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.regime_edge_budget_adaptive import (  # noqa: E402
    CLAIMABLE,
    TARGET,
    assert_reba_redlines,
    build_reba_scaffold_pack,
)

EVID = ROOT / "research" / "evidence" / "regime_edge_budget_adaptive_2026_12_11"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    EVID.mkdir(parents=True, exist_ok=True)
    pack = build_reba_scaffold_pack()
    assert_reba_redlines(pack)
    pack["sealed_at_utc"] = datetime.now(timezone.utc).isoformat()
    pack["status"] = "REBA_SMOKE_PASS"
    summary = {
        "family": pack["family"],
        "code": pack["code"],
        "status": pack["status"],
        "pass": True,
        "rate": None,
        "lift": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "edge_budget_mult_final": pack["edge_budget_mult"],
        "steps": pack["steps"],
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "note": pack["note"],
    }
    for name, obj in (
        ("regime_edge_budget_adaptive_scaffold.json", pack),
        ("regime_edge_budget_adaptive_summary.json", summary),
    ):
        p = EVID / name
        p.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (EVID / f"{name}.sha256").write_text(_sha(p) + "\n", encoding="utf-8")
    print(
        f"REBA smoke PASS mult={summary['edge_budget_mult_final']} "
        f"claimable_hold={CLAIMABLE*100:.4f}%/d lift=False"
    )
    return summary


if __name__ == "__main__":
    main()
    raise SystemExit(0)

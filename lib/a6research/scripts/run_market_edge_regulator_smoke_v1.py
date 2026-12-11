"""Sealed smoke: MarketEdgeRegulator (MER) over claimable PTISRC book.

Writes evidence under research/evidence/market_edge_regulator_2026_12_11/.
ENABLE=false; no day-rate mint; no fake leverage; no claimable upgrade here.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.market_edge_regulator import (  # noqa: E402
    CLAIMABLE,
    TARGET,
    assert_mer_redlines,
    build_mer_sealed_smoke_pack,
)

EVID = ROOT / "research" / "evidence" / "market_edge_regulator_2026_12_11"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    EVID.mkdir(parents=True, exist_ok=True)
    pack = build_mer_sealed_smoke_pack()
    assert_mer_redlines(pack)
    pack["sealed_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary = {
        "family": pack["family"],
        "code": pack["code"],
        "status": pack["status"],
        "pass": pack["pass"],
        "rate": pack["rate"],
        "lift": pack["lift"],
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gates": pack["gates"],
        "edge_budget_mult_final": pack["edge_budget_mult_final"],
        "steps": pack["steps"],
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "note": pack["note"],
    }
    for name, obj in (
        ("market_edge_regulator_scaffold.json", pack),
        ("market_edge_regulator_summary.json", summary),
    ):
        p = EVID / name
        p.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (EVID / f"{name}.sha256").write_text(_sha(p) + "\n", encoding="utf-8")
    print(
        f"MER smoke {'PASS' if summary['pass'] else 'FAIL'} "
        f"mult={summary['edge_budget_mult_final']} "
        f"claimable_hold={CLAIMABLE*100:.4f}%/d lift=False"
    )
    return summary


if __name__ == "__main__":
    s = main()
    raise SystemExit(0 if s.get("pass") else 1)

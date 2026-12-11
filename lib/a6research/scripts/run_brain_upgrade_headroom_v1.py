"""CLI: trading-brain upgrade headroom deep research pack (no bars; no fake 24-cell)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.brain_hub_ops import assert_hub_ops_contract, build_hub_ops_pack  # noqa: E402
from a6port.brain_upgrade_headroom import (  # noqa: E402
    assert_upgrade_headroom_contract,
    build_upgrade_headroom_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "trading_brain_upgrade_headroom_2026_12_11"
OUT_OPS = ROOT / "research" / "evidence" / "brain_hub_ops_2026_12_11"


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
    assert_hub_ops_contract()
    ops = build_hub_ops_pack()
    ops["ts_hk"] = now_hk()
    ops["worker"] = "bc-6ec967fa-9c2e-5681-96ad-7795fcfa00e0"
    ops_sha = write_json(OUT_OPS / "brain_hub_ops_summary.json", ops)
    write_json(
        OUT_OPS / "brain_hub_ops_handoff.json",
        {
            "kind": "brain_hub_ops",
            "status": ops["status"],
            "ENABLE": False,
            "fake_24_cell": False,
            "summary_sha256": ops_sha,
            "ts_hk": now_hk(),
        },
    )

    assert_upgrade_headroom_contract()
    pack = build_upgrade_headroom_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-6ec967fa-9c2e-5681-96ad-7795fcfa00e0"
    sha = write_json(OUT / "trading_brain_upgrade_headroom_summary.json", pack)
    handoff = {
        "kind": "trading_brain_upgrade_headroom",
        "status": pack["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "can_hub_alone_reach_0p61": pack["hub_only_max_credible"][
            "can_hub_alone_reach_0p61"
        ],
        "gap_x_claimable_to_0p61": pack["edge_headroom"]["gap_x_claimable_to_0p61"],
        "claimable_ptisrc_pct_day": pack["edge_headroom"]["claimable_ptisrc_pct_day"],
        "verdict_plain": pack["verdict"]["plain"],
        "summary_sha256": sha,
        "hub_ops_summary_sha256": ops_sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "trading_brain_upgrade_headroom_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} gap_x={handoff['gap_x_claimable_to_0p61']} "
        f"hub_alone_0p61={handoff['can_hub_alone_reach_0p61']} ENABLE=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

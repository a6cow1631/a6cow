"""CLI: cockroach / $1k symmetric ERS paper contract (no bars; no fake 24-cell)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.cockroach_1k_symmetric_scale import build_contract_pack  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = (
    ROOT
    / "research"
    / "evidence"
    / "cockroach_1k_symmetric_scale_ers_contract_2026_12_11"
)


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
    pack = build_contract_pack()
    pack["ts_hk"] = now_hk()
    sha = write_json(OUT / "cockroach_1k_symmetric_scale_ers_contract.json", pack)
    handoff = {
        "kind": "cockroach_1k_symmetric_scale_ers_contract",
        "status": pack["status"],
        "seed_usd": pack["seed_usd"],
        "claimable_pct_day": round(pack["claimable_holds_ptisrc"] * 100.0, 4),
        "ENABLE": False,
        "contract_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "cockroach_1k_symmetric_scale_ers_contract_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} seed=1000 claimable≈0.2782%/day ENABLE=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

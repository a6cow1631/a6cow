"""CLI: trading-brain S0→S5 hub alignment pack (design; no bars; no fake 24-cell)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.trading_brain_hub_align import build_hub_align_pack  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "trading_brain_minimal_hub_s0_s5_2026_12_11"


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
    pack = build_hub_align_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb"
    sha = write_json(OUT / "trading_brain_minimal_hub_s0_s5_align.json", pack)
    handoff = {
        "kind": "trading_brain_minimal_hub_s0_s5_align",
        "status": pack["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "claimable_ptisrc_pct_day": pack["dual_rate"]["claimable_ptisrc_pct_day"],
        "w33_pct_day": pack["dual_rate"]["product_w33_pct_day"],
        "core_ok": pack["product_core_freeze"]["ok"],
        "align_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "trading_brain_minimal_hub_s0_s5_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} core_ok={pack['product_core_freeze']['ok']} "
        f"ENABLE=false fake_24=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

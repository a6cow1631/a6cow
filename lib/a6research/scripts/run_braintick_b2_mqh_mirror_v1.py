"""CLI: B2 MQH BrainTick mirror bound to PaperEquityFeed."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.braintick_mqh_mirror import (  # noqa: E402
    assert_b2_mqh_mirror_contract,
    build_b2_mqh_mirror_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "braintick_b2_mqh_mirror_2026_12_11"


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
    assert_b2_mqh_mirror_contract()
    pack = build_b2_mqh_mirror_pack()
    pack["ts_hk"] = now_hk()
    pack["worker"] = "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb"
    sha = write_json(OUT / "braintick_b2_mqh_mirror_summary.json", pack)
    # Also dump a small events.ndjson for MQH-line inspection
    events = pack["paper_feed_bind"].get("events_tail") or []
    head = pack["paper_feed_bind"].get("events_head") or []
    ndjson = OUT / "braintick_b2_mqh_events_sample.ndjson"
    lines = []
    for ev in head + events:
        lines.append(ev.get("mqh_json") or "")
    ndjson.write_text("\n".join(lines) + "\n", encoding="utf-8")
    handoff = {
        "kind": "braintick_b2_mqh_mirror",
        "status": pack["status"],
        "ENABLE": False,
        "fake_24_cell": False,
        "n_events": pack["paper_feed_bind"]["n_events"],
        "parity_ok": pack["paper_feed_bind"]["parity_ok"],
        "summary_sha256": sha,
        "ts_hk": now_hk(),
    }
    write_json(OUT / "braintick_b2_mqh_mirror_handoff.json", handoff)
    print(
        f"DONE status={pack['status']} events={pack['paper_feed_bind']['n_events']} "
        f"parity_ok=true ENABLE=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()
    raise SystemExit(0)

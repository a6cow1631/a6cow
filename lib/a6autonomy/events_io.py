"""Read / optional-append EVENTS.jsonl (authority + mirror). Never ENABLE."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from .constants import ACTOR_AUTONOMY, assert_red_lines, red_line_payload
from .paths import EVENTS_MIRROR, LOOP_EVENTS

HK = timezone(timedelta(hours=8), name="Asia/Hong_Kong")


def hk_now() -> datetime:
    return datetime.now(HK)


def hk_now_str() -> str:
    return hk_now().strftime("%Y-%m-%d %H:%M:%S")


def parse_ts_hk(s: str | None) -> datetime | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s[:19], fmt).replace(tzinfo=HK)
        except ValueError:
            continue
    return None


def _iter_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    if not path.is_file():
        return
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # tolerate rare double-brace corrupt lines
            if line.startswith("{{"):
                line = line[1:]
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                yield obj


def read_events(
    *,
    authority: bool = True,
    mirror: bool = True,
    tail: int | None = None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if authority:
        rows.extend(_iter_jsonl(LOOP_EVENTS))
    if mirror and EVENTS_MIRROR != LOOP_EVENTS:
        # mirror may duplicate authority; keep both, mark source
        for r in _iter_jsonl(EVENTS_MIRROR):
            r = dict(r)
            r.setdefault("_source", "mirror")
            rows.append(r)
    if tail is not None and tail >= 0:
        rows = rows[-tail:]
    return rows


def filter_recent(
    rows: Iterable[dict[str, Any]],
    *,
    hours: float,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    now = now or hk_now()
    cut = now - timedelta(hours=hours)
    out: list[dict[str, Any]] = []
    for r in rows:
        ts = parse_ts_hk(r.get("ts_hk"))
        if ts is None or ts >= cut:
            out.append(r)
    return out


def next_seq(path: Path = LOOP_EVENTS) -> int:
    seq = 0
    for r in _iter_jsonl(path):
        for key in ("seq", "seq_local"):
            v = r.get(key)
            if isinstance(v, int) and v > seq:
                seq = v
    return seq + 1


def append_event(
    tag: str,
    event: str,
    verdict: str,
    payload: dict[str, Any] | None = None,
    *,
    write_authority: bool = False,
    write_mirror: bool = True,
) -> dict[str, Any]:
    """Append ALERT / report events. Hard-refuses ENABLE flips."""
    assert_red_lines()
    pl = dict(payload or {})
    for bad in ("ENABLE", "AllowSend", "ADAPT_ENABLE"):
        if pl.get(bad) is True:
            raise RuntimeError(f"REFUSE_WRITE: payload may not set {bad}=true")
    pl.update(red_line_payload())

    rec = {
        "seq": next_seq(LOOP_EVENTS) if write_authority else None,
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "tag": tag,
        "event": event,
        "verdict": verdict,
        "actor": ACTOR_AUTONOMY,
        "ea_version": None,
        **red_line_payload(),
        "payload": pl,
    }
    if rec["seq"] is None:
        del rec["seq"]

    line = json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n"
    if write_authority:
        LOOP_EVENTS.parent.mkdir(parents=True, exist_ok=True)
        with LOOP_EVENTS.open("a", encoding="utf-8") as f:
            f.write(line)
    if write_mirror:
        EVENTS_MIRROR.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS_MIRROR.open("a", encoding="utf-8") as f:
            f.write(line)
    return rec

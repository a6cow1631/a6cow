"""24h paper soak prep: EA dry-run + autonomy health ticks.

Hard red lines: ENABLE=false · AllowSend=false · no OrderSend · no open live fills.
PaperFill / Reject ledger only.
"""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

from .constants import VERSION, assert_red_lines, red_line_payload
from .events_io import filter_recent, hk_now, hk_now_str, parse_ts_hk, read_events
from .health import run_health_check
from .paths import (
    PAPER_SOAK_EVIDENCE,
    PAPER_SOAK_LAST,
    PAPER_SOAK_STATE,
    PAPER_SOAK_TICKS,
    SNAPSHOT_COMMON,
    SNAPSHOT_CONSOLE,
    ensure_dirs,
)
from .watchdog import run_watchdog

CLAIM_ID = "PAPER-SOAK-REARM-2026-12-11-V1"
DEFAULT_SOAK_HOURS = 24
DEFAULT_TICK_MINUTES = 15

DRYRUN_TAGS = (
    "PORT_EA_DRYRUN_INIT",
    "PORT_EA_DRYRUN_DEINIT",
    "PORT_EA_PAPER_FILL",
    "PORT_EA_EXEC_REJECT",
    "PORT_EA_SIGNAL",
    "PORT_EA_MDD_OK",
    "RISK_SCALE_INIT",
    "RISK_SCALE_UP",
    "RISK_SCALE_DOWN",
    "RISK_SCALE_FREEZE",
    "RISK_SCALE_HARD_STOP",
    "ADAPT_PROPOSE",
    "ADAPT_REJECT",
)

FORBIDDEN_TAGS = (
    "ORDER_SEND",
    "ORDER_SEND_OK",
    "BROKER_FILL",
    "LIVE_FILL",
    "ENABLE_TRUE",
    "ALLOW_SEND_TRUE",
)


def _load_snapshot() -> dict[str, Any]:
    for p in (SNAPSHOT_COMMON, SNAPSHOT_CONSOLE):
        if p.is_file():
            try:
                return {"path": str(p), **json.loads(p.read_text(encoding="utf-8"))}
            except (OSError, json.JSONDecodeError):
                continue
    return {}


def _count_tags(rows: list[dict[str, Any]], tags: tuple[str, ...]) -> dict[str, int]:
    want = set(tags)
    out = {t: 0 for t in tags}
    for r in rows:
        tag = str(r.get("tag") or "")
        if tag in want:
            out[tag] = out.get(tag, 0) + 1
    return out


def _session_path() -> Path:
    ensure_dirs()
    return PAPER_SOAK_STATE


def load_session() -> dict[str, Any] | None:
    p = _session_path()
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def start_session(
    *,
    hours: float = DEFAULT_SOAK_HOURS,
    tick_minutes: int = DEFAULT_TICK_MINUTES,
    mode: str = "prep",
    note: str = "",
) -> dict[str, Any]:
    """Write soak session metadata. Never ENABLE."""
    assert_red_lines()
    ensure_dirs()
    now = hk_now()
    end = now + timedelta(hours=float(hours))
    session = {
        "claim_id": CLAIM_ID,
        "mode": mode,
        "started_ts_hk": now.strftime("%Y-%m-%d %H:%M:%S"),
        "planned_end_ts_hk": end.strftime("%Y-%m-%d %H:%M:%S"),
        "soak_hours": float(hours),
        "tick_minutes": int(tick_minutes),
        "tz": "Asia/Hong_Kong",
        "ENABLE": False,
        "AllowSend": False,
        "ADAPT_ENABLE": False,
        "open_positions_forbidden": True,
        "order_send_forbidden": True,
        "note": note
        or "paper soak prep — EA dry-run + autonomy health; never ENABLE",
        "version": VERSION,
    }
    _session_path().write_text(json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8")
    (PAPER_SOAK_EVIDENCE / "session.json").write_text(
        json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return session


def run_paper_soak_tick(*, write_tick_file: bool = True) -> dict[str, Any]:
    """One soak tick: health + watchdog + dry-run ledger + red-line assert."""
    assert_red_lines()
    ensure_dirs()

    health = run_health_check()
    watchdog = run_watchdog(write_alert=False)

    rows_all = read_events(authority=True, mirror=True, tail=8000)
    rows_24h = filter_recent(rows_all, hours=24)
    tag_counts = _count_tags(rows_24h, DRYRUN_TAGS)
    forbidden_hits = _count_tags(rows_24h, FORBIDDEN_TAGS)
    forbidden_any = any(v > 0 for v in forbidden_hits.values())

    snap = _load_snapshot()
    positions = snap.get("positions") if isinstance(snap.get("positions"), list) else []
    orders = snap.get("orders") if isinstance(snap.get("orders"), list) else []
    flags = snap.get("flags") if isinstance(snap.get("flags"), dict) else {}
    pos_count = len(positions)
    order_count = len(orders)
    enable_flag = bool(flags.get("ENABLE", False))
    allow_send_flag = bool(flags.get("AllowSend", False))

    dryrun_seen = (
        tag_counts.get("PORT_EA_DRYRUN_INIT", 0) > 0
        or tag_counts.get("PORT_EA_PAPER_FILL", 0) > 0
        or tag_counts.get("PORT_EA_EXEC_REJECT", 0) > 0
        or tag_counts.get("PORT_EA_SIGNAL", 0) > 0
        or str(
            ((health.get("events") or {}).get("heartbeat") or {}).get("tag") or ""
        ).startswith("PORT_EA")
    )

    checks = {
        "health_not_fail": health.get("verdict") != "FAIL",
        "watchdog_not_fail": watchdog.get("verdict") != "FAIL",
        "ENABLE_false": True and not enable_flag,
        "AllowSend_false": True and not allow_send_flag,
        "no_live_positions": pos_count == 0,
        "no_pending_orders": order_count == 0,
        "no_forbidden_events": not forbidden_any,
        "dryrun_or_ea_heartbeat_seen": dryrun_seen,
        "mt5_up": bool((health.get("checks") or {}).get("mt5_terminal_running")),
        "ea_ex5_present": bool((health.get("checks") or {}).get("ea_ex5_present")),
    }

    hard_ok = all(
        [
            checks["health_not_fail"],
            checks["ENABLE_false"],
            checks["AllowSend_false"],
            checks["no_live_positions"],
            checks["no_forbidden_events"],
            checks["mt5_up"],
            checks["ea_ex5_present"],
        ]
    )
    soft_fail = [
        k
        for k, v in checks.items()
        if not v
        and k
        in (
            "watchdog_not_fail",
            "no_pending_orders",
            "dryrun_or_ea_heartbeat_seen",
        )
    ]

    session = load_session() or {}
    elapsed_sec = None
    remaining_sec = None
    if session.get("started_ts_hk"):
        started = parse_ts_hk(session["started_ts_hk"])
        planned_end = parse_ts_hk(session.get("planned_end_ts_hk"))
        if started:
            elapsed_sec = (hk_now() - started).total_seconds()
        if planned_end:
            remaining_sec = (planned_end - hk_now()).total_seconds()

    report: dict[str, Any] = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "paper_soak",
        "claim_id": CLAIM_ID,
        "version": VERSION,
        "verdict": "PASS" if hard_ok and not soft_fail else ("WARN" if hard_ok else "FAIL"),
        "checks": checks,
        "soft_fail": soft_fail,
        "dryrun_tag_counts_24h": tag_counts,
        "forbidden_tag_counts_24h": forbidden_hits,
        "snapshot": {
            "path": snap.get("path"),
            "positions": pos_count,
            "orders": order_count,
            "flags": {
                "ENABLE": enable_flag,
                "AllowSend": allow_send_flag,
                "console_trade": bool(flags.get("console_trade", False)),
            },
            "note": snap.get("note"),
        },
        "health_verdict": health.get("verdict"),
        "watchdog_verdict": watchdog.get("verdict"),
        "session": {
            "started_ts_hk": session.get("started_ts_hk"),
            "planned_end_ts_hk": session.get("planned_end_ts_hk"),
            "soak_hours": session.get("soak_hours"),
            "mode": session.get("mode"),
            "elapsed_sec": elapsed_sec,
            "remaining_sec": remaining_sec,
        },
        **red_line_payload(),
        "paper_fill_is_not_broker": True,
        "note": "paper soak tick — monitor only; NEVER ENABLE; NEVER OrderSend",
    }

    PAPER_SOAK_LAST.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (PAPER_SOAK_EVIDENCE / "soak_last.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if write_tick_file:
        stamp = hk_now().strftime("%Y%m%d_%H%M%S")
        tick_path = PAPER_SOAK_TICKS / f"tick_{stamp}.json"
        tick_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        report["tick_path"] = str(tick_path)
    return report


def run_short_verify(*, minutes: float = 2.0, interval_sec: float = 30.0) -> dict[str, Any]:
    """Short soak verification loop (default ~2 minutes). Never ENABLE."""
    import time

    assert_red_lines()
    session = start_session(
        hours=max(minutes / 60.0, 1.0 / 60.0),
        tick_minutes=max(1, int(interval_sec // 60) or 1),
        mode="short_verify",
        note=f"short verify ~{minutes} min; ENABLE=false",
    )
    ticks: list[dict[str, Any]] = []
    deadline = hk_now() + timedelta(minutes=float(minutes))
    while True:
        tick = run_paper_soak_tick(write_tick_file=True)
        ticks.append(
            {
                "ts_hk": tick.get("ts_hk"),
                "verdict": tick.get("verdict"),
                "health_verdict": tick.get("health_verdict"),
                "checks": tick.get("checks"),
                "dryrun_tag_counts_24h": tick.get("dryrun_tag_counts_24h"),
            }
        )
        if hk_now() >= deadline:
            break
        time.sleep(max(1.0, float(interval_sec)))

    verdicts = [t.get("verdict") for t in ticks]
    overall = "PASS"
    if any(v == "FAIL" for v in verdicts):
        overall = "FAIL"
    elif any(v == "WARN" for v in verdicts):
        overall = "WARN"

    summary = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "paper_soak_short_verify",
        "claim_id": CLAIM_ID,
        "verdict": overall,
        "minutes": float(minutes),
        "interval_sec": float(interval_sec),
        "tick_count": len(ticks),
        "ticks": ticks,
        "session": session,
        **red_line_payload(),
        "note": "short verify complete; 24h soak still requires scheduler start",
    }
    out = PAPER_SOAK_EVIDENCE / "short_verify_last.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    summary["path"] = str(out)
    return summary

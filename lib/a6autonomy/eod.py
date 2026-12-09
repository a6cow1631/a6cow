"""End-of-day autonomy report JSON (+ optional EVENTS append)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .constants import VERSION, assert_red_lines, red_line_payload
from .drift import run_drift_monitor
from .events_io import append_event, hk_now, hk_now_str
from .health import run_health_check
from .paths import EOD_DIR, ensure_dirs
from .watchdog import run_watchdog


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_eod_report(
    *,
    write_events: bool = False,
    write_authority: bool = False,
) -> dict[str, Any]:
    """Build EOD JSON. Default does NOT write EVENTS (opt-in)."""
    assert_red_lines()
    ensure_dirs()

    health = run_health_check()
    # drift check without spamming alerts during EOD unless already alerting path
    drift = run_drift_monitor(write_alert_events=False, write_authority=False)
    watchdog = run_watchdog()

    day = hk_now().strftime("%Y-%m-%d")
    report = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "day_hk": day,
        "module": "eod",
        "version": VERSION,
        "claim_id": "AUTONOMY-EOD-SKELETON",
        "verdict": "HOLD",
        "summary": {
            "health_verdict": health.get("verdict"),
            "drift_verdict": drift.get("verdict"),
            "watchdog_verdict": watchdog.get("verdict"),
            "mt5_up": (health.get("checks") or {}).get("mt5_terminal_running"),
            "ea_mounted": (health.get("checks") or {}).get("ea_chart_mounted"),
            "heartbeat_fresh": (health.get("checks") or {}).get("events_heartbeat_fresh"),
            "mdd_proxy": (health.get("mdd_proxy") or {}).get("mdd_pct_proxy"),
            "adapt_propose_n_24h": drift.get("adapt_propose_n"),
            "adapt_reject_n_24h": drift.get("adapt_reject_n"),
        },
        "health": health,
        "drift": drift,
        "watchdog": watchdog,
        "actions_taken": [],
        "actions_forbidden": [
            "ENABLE",
            "AllowSend",
            "ADAPT_ENABLE",
            "OrderSend",
            "auto_apply_live_knobs",
        ],
        **red_line_payload(),
        "note": "EOD skeleton report. Monitor-only. ENABLE=false.",
    }

    out_path = EOD_DIR / f"eod_{day.replace('-', '')}.json"
    raw = json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8")
    out_path.write_bytes(raw)
    report["path"] = str(out_path)
    report["sha256"] = _sha256_bytes(raw)

    # rewrite with path/sha
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    if write_events:
        append_event(
            "AUTONOMY_EOD_REPORT",
            "autonomy_eod_report_written",
            "HOLD",
            {
                "day_hk": day,
                "path": str(out_path),
                "sha256": report["sha256"],
                "summary": report["summary"],
                "ENABLE": False,
                "AllowSend": False,
            },
            write_authority=write_authority,
            write_mirror=True,
        )
        report["actions_taken"].append("WROTE_EVENTS_MIRROR" + ("_AND_AUTHORITY" if write_authority else ""))

    return report

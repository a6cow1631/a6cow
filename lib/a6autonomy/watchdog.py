"""Simple process / script watchdog for Task Scheduler hooks.

Does not ENABLE. Does not restart trading. Optionally notes MT5 down.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from .constants import VERSION, assert_red_lines, red_line_payload
from .events_io import hk_now_str
from .health import _mt5_processes
from .paths import (
    EA_EX5,
    LOOP_EVENTS,
    PKG_ROOT,
    WATCHDOG_LAST,
    WORKSPACE,
    ensure_dirs,
)

SCRIPTS = PKG_ROOT / "scripts"


def run_watchdog(*, write_alert: bool = False) -> dict[str, Any]:
    assert_red_lines()
    ensure_dirs()

    procs = _mt5_processes()
    terminal_up = any(
        str(p.get("name", "")).lower().startswith("terminal") for p in procs if "error" not in p
    )
    python_ok = True
    try:
        subprocess.check_output(["python", "--version"], text=True, errors="replace")
    except Exception as exc:  # noqa: BLE001
        python_ok = False
        py_err = str(exc)
    else:
        py_err = None

    checks = {
        "mt5_terminal_running": terminal_up,
        "ea_ex5_present": EA_EX5.is_file(),
        "events_authority_present": LOOP_EVENTS.is_file(),
        "python_available": python_ok,
        "scripts_dir_present": SCRIPTS.is_dir(),
        "ENABLE_false": True,
        "AllowSend_false": True,
    }
    missing = [k for k, v in checks.items() if not v]
    verdict = "PASS" if not missing else ("WARN" if terminal_up is False and len(missing) <= 2 else "FAIL")
    if not terminal_up and verdict == "PASS":
        verdict = "WARN"

    report = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "watchdog",
        "version": VERSION,
        "verdict": verdict,
        "checks": checks,
        "missing": missing,
        "mt5_processes": procs,
        "python_error": py_err,
        "scheduler_hint": str(SCRIPTS / "install_task_scheduler.ps1"),
        "readme_hint": str(SCRIPTS / "README_TASK_SCHEDULER.md"),
        "workspace": str(WORKSPACE),
        "auto_restart_trading": False,
        "auto_enable": False,
        **red_line_payload(),
        "note": "Watchdog observes processes only. Never ENABLE. Never OrderSend.",
    }
    if write_alert and not terminal_up:
        from .events_io import append_event

        append_event(
            "AUTONOMY_WATCHDOG_ALERT",
            "autonomy_watchdog_mt5_down",
            "ALERT",
            {
                "checks": checks,
                "action": "ALERT_ONLY",
                "auto_enable": False,
                "ENABLE": False,
                "AllowSend": False,
            },
            write_authority=False,
            write_mirror=True,
        )
        report["alerted"] = True
    else:
        report["alerted"] = False

    WATCHDOG_LAST.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report

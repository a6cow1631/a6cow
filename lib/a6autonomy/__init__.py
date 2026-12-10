"""a6autonomy — 3-year autonomy runtime skeleton (monitor-only).

ENABLE=false · AllowSend=false · never auto-ENABLE.
"""

from .constants import (
    ALLOW_SEND,
    ENABLE,
    G_11_14_PASS,
    MDD_HARD,
    VERSION,
    assert_red_lines,
    red_line_payload,
)
from .adapt_calibration import run_adapt_calibration
from .drift import run_drift_monitor
from .eod import run_eod_report
from .health import run_health_check
from .paper_soak import run_paper_soak_tick, run_short_verify, start_session
from .watchdog import run_watchdog

__all__ = [
    "ALLOW_SEND",
    "ENABLE",
    "G_11_14_PASS",
    "MDD_HARD",
    "VERSION",
    "assert_red_lines",
    "red_line_payload",
    "run_adapt_calibration",
    "run_drift_monitor",
    "run_eod_report",
    "run_health_check",
    "run_paper_soak_tick",
    "run_short_verify",
    "run_watchdog",
    "start_session",
]

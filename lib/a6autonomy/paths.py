"""Canonical paths for autonomy runtime (Exness terminal + loop EVENTS)."""

from __future__ import annotations

import os
from pathlib import Path

WORKSPACE = Path(r"C:\workspace\a6cow")
LOOP_EVENTS = Path(r"C:\workspace\loop\EVENTS.jsonl")

TERMINAL_ID = "53785E099C927DB68A545C249CDBCE06"
APPDATA = Path(os.environ.get("APPDATA", r"C:\Users\USER\AppData\Roaming"))
MQ_ROOT = APPDATA / "MetaQuotes" / "Terminal"
TERMINAL_ROOT = MQ_ROOT / TERMINAL_ID
COMMON_FILES = MQ_ROOT / "Common" / "Files" / "a6cow"

EVENTS_MIRROR = COMMON_FILES / "EVENTS.jsonl"
SNAPSHOT_COMMON = COMMON_FILES / "snapshot.json"
SNAPSHOT_CONSOLE = WORKSPACE / "console" / "state" / "snapshot.json"

EA_EX5 = TERMINAL_ROOT / "MQL5" / "Experts" / "A6PortSkel" / "A6PortfolioSkeleton.ex5"
EA_MQ5 = TERMINAL_ROOT / "MQL5" / "Experts" / "A6PortSkel" / "A6PortfolioSkeleton.mq5"
EA_SRC = WORKSPACE / "ea" / "portfolio_skeleton" / "A6PortfolioSkeleton.mq5"
EA_SRC_EX5 = WORKSPACE / "ea" / "portfolio_skeleton" / "A6PortfolioSkeleton.ex5"
CHARTS_ROOT = TERMINAL_ROOT / "MQL5" / "Profiles" / "Charts"

PKG_ROOT = WORKSPACE / "lib" / "a6autonomy"
STATE_DIR = PKG_ROOT / "state"
EVIDENCE_DIR = WORKSPACE / "research" / "evidence" / "autonomy_runtime_2026_12_09"
# New 24h paper-soak window (rearm 2026-12-11). Old window paper_soak_2026_12_10 is retired.
PAPER_SOAK_EVIDENCE = WORKSPACE / "research" / "evidence" / "paper_soak_2026_12_11"
ALERTS_JSONL = STATE_DIR / "alerts.jsonl"
HEALTH_LAST = STATE_DIR / "health_last.json"
DRIFT_LAST = STATE_DIR / "drift_last.json"
EOD_DIR = EVIDENCE_DIR / "eod"
WATCHDOG_LAST = STATE_DIR / "watchdog_last.json"
MDD_PEAK_STATE = STATE_DIR / "mdd_peak_proxy.json"
PAPER_SOAK_STATE = STATE_DIR / "paper_soak_session.json"
PAPER_SOAK_LAST = STATE_DIR / "paper_soak_last.json"
PAPER_SOAK_TICKS = PAPER_SOAK_EVIDENCE / "ticks"
ADAPT_CALIB_EVIDENCE = WORKSPACE / "research" / "evidence" / "adapt_long_calibration_2026_12_09"
ADAPT_CALIB_LAST = STATE_DIR / "adapt_calibration_last.json"


def ensure_dirs() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    EOD_DIR.mkdir(parents=True, exist_ok=True)
    PAPER_SOAK_EVIDENCE.mkdir(parents=True, exist_ok=True)
    PAPER_SOAK_TICKS.mkdir(parents=True, exist_ok=True)
    ADAPT_CALIB_EVIDENCE.mkdir(parents=True, exist_ok=True)

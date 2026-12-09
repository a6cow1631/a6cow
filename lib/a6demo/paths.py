"""Canonical paths for G-DEMO plan / ledger / status."""

from __future__ import annotations

from pathlib import Path

WORKSPACE = Path(r"C:\workspace\a6cow")
STORE = Path(
    r"C:\Users\USER\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
    r"\bc-16bb2ccb-ebc1-4f5a-993f-f30e4d36c5de\files"
)

PKG_ROOT = WORKSPACE / "lib" / "a6demo"
STATE_DIR = PKG_ROOT / "state"
EVIDENCE_DIR = WORKSPACE / "research" / "evidence" / "g_demo_2026_12_09"
LEDGER_DIR = EVIDENCE_DIR / "ledger"
TICKS_DIR = EVIDENCE_DIR / "ticks"
QUOTES_DIR = EVIDENCE_DIR / "quote_cache"

SESSION_STATE = STATE_DIR / "g_demo_session.json"
LEDGER_STATE = STATE_DIR / "g_demo_ledger.json"
STATUS_STATE = STATE_DIR / "g_demo_status.json"
LAST_TICK = STATE_DIR / "g_demo_last_tick.json"

SESSION_EVIDENCE = EVIDENCE_DIR / "session.json"
STATUS_EVIDENCE = EVIDENCE_DIR / "status_last.json"
LEDGER_EVIDENCE = EVIDENCE_DIR / "ledger_last.json"

DOCS_PLAN = STORE / "docs" / "g-demo-two-week-plan-2026-12-09.md"

TERMINAL_PATH = r"C:\Program Files\MetaTrader 5 EXNESS\terminal64.exe"


def ensure_dirs() -> None:
    for p in (STATE_DIR, EVIDENCE_DIR, LEDGER_DIR, TICKS_DIR, QUOTES_DIR):
        p.mkdir(parents=True, exist_ok=True)

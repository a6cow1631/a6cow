"""Read honest G-DEMO progress. Never invent PASS."""

from __future__ import annotations

import json
from typing import Any

from .constants import (
    CLAIM_ID,
    MIN_DAYS,
    MIN_TRADES_PER_STRATEGY,
    assert_red_lines,
)
from .paths import SESSION_STATE, STATUS_STATE, ensure_dirs
from .session import load_session
from .timeutil import hk_now, hk_now_str, parse_hk


def load_status() -> dict[str, Any] | None:
    if not STATUS_STATE.is_file():
        return None
    try:
        return json.loads(STATUS_STATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def read_progress() -> dict[str, Any]:
    """Return current progress without claiming two weeks done."""
    assert_red_lines()
    ensure_dirs()
    session = load_session()
    status = load_status()
    if not session:
        return {
            "claim_id": CLAIM_ID,
            "counting_active": False,
            "g_demo_pass": False,
            "g_demo_pass_eligible": False,
            "honest_state": "NOT_STARTED",
            "honest_note": "未開始計數 — 劇本檔存在 ≠ 已完成兩週",
            "ENABLE": False,
            "AllowSend": False,
            "written_ts_hk": hk_now_str(),
        }
    if status:
        try:
            start = parse_hk(str(session["clock_start_ts_hk"]))
            days = max(0.0, (hk_now() - start).total_seconds() / 86400.0)
            status = dict(status)
            status["days_elapsed_live"] = round(days, 6)
            status["days_ok_live"] = days >= float(
                session.get("min_days") or MIN_DAYS
            )
        except (KeyError, ValueError):
            pass
        status["plan_is_not_completed_two_weeks"] = True
        status["g_demo_pass"] = False
        status["ENABLE"] = False
        status["AllowSend"] = False
        if not status.get("honest_note"):
            status["honest_note"] = (
                f"門檻：≥{MIN_DAYS} 日 ∧ ≥{MIN_TRADES_PER_STRATEGY}"
                " 單／策略；達標仍要 Ruling；劇本 ≠ 已完成"
            )
        return status
    return {
        "claim_id": CLAIM_ID,
        "counting_active": bool(session.get("counting_active")),
        "clock_start_ts_hk": session.get("clock_start_ts_hk"),
        "g_demo_pass": False,
        "g_demo_pass_eligible": False,
        "honest_state": "SESSION_WITHOUT_STATUS",
        "honest_note": "有 session 但未跑 ledger tick",
        "ENABLE": False,
        "AllowSend": False,
        "plan_is_not_completed_two_weeks": True,
        "written_ts_hk": hk_now_str(),
    }

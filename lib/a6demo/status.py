"""Read honest G-DEMO progress. Never invent PASS."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .constants import (
    CLAIM_ID,
    MIN_DAYS,
    MIN_TRADES_PER_STRATEGY,
    assert_red_lines,
)
from .paths import STATUS_EVIDENCE, STATUS_STATE, ensure_dirs
from .session import load_session
from .timeutil import hk_now, hk_now_str, parse_hk


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_status() -> dict[str, Any] | None:
    if not STATUS_STATE.is_file():
        return None
    try:
        return json.loads(STATUS_STATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def read_progress(*, write_live: bool = True) -> dict[str, Any]:
    """Return current progress without claiming two weeks done.

    When write_live is True (default), refresh days_elapsed_live and persist
    g_demo_status.json for daily checks. Never flips ENABLE / AllowSend /
    g_demo_pass. Never rewrites clock_start.
    """
    assert_red_lines()
    ensure_dirs()
    session = load_session()
    status = load_status()
    if not session:
        out = {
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
        if write_live:
            _write_json(STATUS_STATE, out)
            _write_json(STATUS_EVIDENCE, out)
        return out
    if status:
        try:
            start = parse_hk(str(session["clock_start_ts_hk"]))
            days = max(0.0, (hk_now() - start).total_seconds() / 86400.0)
            status = dict(status)
            status["days_elapsed_live"] = round(days, 6)
            status["days_ok_live"] = days >= float(
                session.get("min_days") or MIN_DAYS
            )
            status["days_remaining_live"] = round(
                max(0.0, float(session.get("min_days") or MIN_DAYS) - days),
                6,
            )
        except (KeyError, ValueError):
            pass
        # Keep clock fields aligned from session; never invent a new start.
        if session.get("clock_start_ts_hk"):
            status["clock_start_ts_hk"] = session["clock_start_ts_hk"]
        if session.get("planned_end_ts_hk"):
            status["planned_end_ts_hk"] = session["planned_end_ts_hk"]
        status["plan_is_not_completed_two_weeks"] = True
        status["g_demo_pass"] = False
        status["ENABLE"] = False
        status["AllowSend"] = False
        status["status_refreshed_ts_hk"] = hk_now_str()
        if not status.get("honest_note"):
            status["honest_note"] = (
                f"門檻：≥{MIN_DAYS} 日 ∧ ≥{MIN_TRADES_PER_STRATEGY}"
                " 單／策略；達標仍要 Ruling；劇本 ≠ 已完成"
            )
        if write_live:
            _write_json(STATUS_STATE, status)
            _write_json(STATUS_EVIDENCE, status)
        return status
    out = {
        "claim_id": CLAIM_ID,
        "counting_active": bool(session.get("counting_active")),
        "clock_start_ts_hk": session.get("clock_start_ts_hk"),
        "planned_end_ts_hk": session.get("planned_end_ts_hk"),
        "g_demo_pass": False,
        "g_demo_pass_eligible": False,
        "honest_state": "SESSION_WITHOUT_STATUS",
        "honest_note": "有 session 但未跑 ledger tick",
        "ENABLE": False,
        "AllowSend": False,
        "plan_is_not_completed_two_weeks": True,
        "written_ts_hk": hk_now_str(),
    }
    if write_live:
        _write_json(STATUS_STATE, out)
        _write_json(STATUS_EVIDENCE, out)
    return out

"""G-DEMO session: write「開始計數」status file. Never ENABLE."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

from .constants import (
    CLAIM_ID,
    LINE_MAGICS,
    LOCKED_CELLS,
    MIN_DAYS,
    MIN_TRADES_PER_STRATEGY,
    MODES,
    ONESHOT_MAGIC,
    VERSION,
    assert_red_lines,
    red_line_payload,
)
from .paths import (
    SESSION_EVIDENCE,
    SESSION_STATE,
    STATUS_EVIDENCE,
    STATUS_STATE,
    ensure_dirs,
)
from .timeutil import hk_now, hk_now_str


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_session() -> dict[str, Any] | None:
    if not SESSION_STATE.is_file():
        return None
    try:
        return json.loads(SESSION_STATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def start_counting(
    *,
    mode: str = "track_only",
    days: int = MIN_DAYS,
    strategies: list[str] | None = None,
    note: str = "",
    include_legacy_micro: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    """Write 開始計數 session + initial status. Does NOT claim two weeks done."""
    assert_red_lines()
    ensure_dirs()

    mode = (mode or "track_only").strip().lower()
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got {mode!r}")

    existing = load_session()
    if existing and existing.get("counting_active") and not force:
        raise RuntimeError(
            "counting already active — pass force=True to restart (started="
            f"{existing.get('clock_start_ts_hk')})"
        )

    lines = strategies or list(LINE_MAGICS.keys())
    for line in lines:
        if line not in LINE_MAGICS:
            raise ValueError(f"unknown strategy line: {line}")

    now = hk_now()
    planned_end = now + timedelta(days=int(days))
    session: dict[str, Any] = {
        "claim_id": CLAIM_ID,
        "version": VERSION,
        "action": "開始計數",
        "counting_active": True,
        "mode": mode,
        "tz": "Asia/Hong_Kong",
        "clock_start_ts_hk": now.strftime("%Y-%m-%d %H:%M:%S"),
        "planned_end_ts_hk": planned_end.strftime("%Y-%m-%d %H:%M:%S"),
        "min_days": int(days),
        "min_trades_per_strategy": MIN_TRADES_PER_STRATEGY,
        "strategies": lines,
        "line_magics": {k: LINE_MAGICS[k] for k in lines},
        "oneshot_magic": ONESHOT_MAGIC,
        "include_legacy_micro": bool(include_legacy_micro),
        "locked_cells": {k: LOCKED_CELLS[k] for k in lines if k in LOCKED_CELLS},
        "ENABLE": False,
        "AllowSend": False,
        "ADAPT_ENABLE": False,
        "portfolio_ea_enable": False,
        "honest": {
            "plan_is_not_completed_two_weeks": True,
            "g_demo_pass": False,
            "thresholds_not_shortened": True,
            "note": "開始計數只開鐘／寫狀態檔；≠ G-DEMO PASS；≠ 已完成兩週",
        },
        "red_lines": red_line_payload(),
        "note": note
        or (
            f"G-DEMO 開始計數 — track deals/slippage; mode={mode}"
            "; Portfolio ENABLE stays false"
        ),
        "written_ts_hk": hk_now_str(),
    }

    _write_json(SESSION_STATE, session)
    _write_json(SESSION_EVIDENCE, session)

    status = initial_status(session)
    _write_json(STATUS_STATE, status)
    _write_json(STATUS_EVIDENCE, status)
    return session


def initial_status(session: dict[str, Any]) -> dict[str, Any]:
    per: dict[str, Any] = {}
    for line in session.get("strategies") or []:
        per[line] = {
            "trades_closed": 0,
            "deals": 0,
            "min_trades": MIN_TRADES_PER_STRATEGY,
            "trades_ok": False,
            "days_elapsed": 0.0,
            "days_ok": False,
            "adverse_med": None,
            "adverse_p90": None,
            "line_pass_eligible": False,
        }
    return {
        "claim_id": CLAIM_ID,
        "counting_active": True,
        "clock_start_ts_hk": session.get("clock_start_ts_hk"),
        "planned_end_ts_hk": session.get("planned_end_ts_hk"),
        "mode": session.get("mode"),
        "days_elapsed": 0.0,
        "min_days": session.get("min_days", MIN_DAYS),
        "days_ok": False,
        "per_strategy": per,
        "all_strategies_trade_ok": False,
        "g_demo_pass_eligible": False,
        "g_demo_pass": False,
        "ENABLE": False,
        "AllowSend": False,
        "honest_state": "STARTED_NOT_COMPLETE",
        "honest_note": "劇本／開始計數 ≠ 已完成兩週；門檻仍係 ≥14 日 ∧ ≥30 單／策略",
        "written_ts_hk": hk_now_str(),
    }


def stop_counting(*, reason: str = "manual_stop") -> dict[str, Any] | None:
    """Mark counting inactive. Does not claim PASS/FAIL."""
    assert_red_lines()
    session = load_session()
    if not session:
        return None
    session["counting_active"] = False
    session["stopped_ts_hk"] = hk_now_str()
    session["stop_reason"] = reason
    honest = dict(session.get("honest") or {})
    honest.update(
        {
            "plan_is_not_completed_two_weeks": True,
            "note": "stop counting ≠ G-DEMO PASS/FAIL ruling",
        }
    )
    session["honest"] = honest
    _write_json(SESSION_STATE, session)
    _write_json(SESSION_EVIDENCE, session)
    return session

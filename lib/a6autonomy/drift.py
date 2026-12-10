"""Drift monitor: ADAPT_PROPOSE + recent proxy performance → ALERT only.

Never auto-ENABLE. Never AllowSend. Never mutate live knobs.
"""

from __future__ import annotations

import json
from typing import Any

from .constants import (
    DRIFT_LOOKBACK_HOURS,
    DRIFT_PROPOSE_HARD,
    DRIFT_PROPOSE_SOFT,
    PROXY_ER_SOFT_FLOOR,
    VERSION,
    assert_red_lines,
    red_line_payload,
)
from .events_io import append_event, filter_recent, hk_now_str, read_events
from .paths import ALERTS_JSONL, DRIFT_LAST, ensure_dirs


def _is_adapt_tag(tag: str) -> bool:
    t = tag.upper()
    return t.startswith("ADAPT_") or "ADAPT" in t


def _extract_proxy_er(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Pull latest proxy / formal E[R] figures if present (read-only)."""
    best: dict[str, Any] = {"e_r_proxy": None, "source_tag": None, "ts_hk": None}
    for r in reversed(rows):
        payload = r.get("payload") if isinstance(r.get("payload"), dict) else {}
        metrics = payload.get("metrics") if isinstance(payload.get("metrics"), dict) else {}
        candidates = [
            ("payload.e_r_net_stress", payload.get("e_r_net_stress")),
            ("payload.e_r_combo_daily_oos", payload.get("e_r_combo_daily_oos")),
            ("metrics.e_r_combo_daily_oos", metrics.get("e_r_combo_daily_oos")),
            ("metrics.e_r_combo_daily_is", metrics.get("e_r_combo_daily_is")),
        ]
        for src, val in candidates:
            if isinstance(val, (int, float)):
                return {
                    "e_r_proxy": float(val),
                    "source_tag": r.get("tag"),
                    "source_field": src,
                    "ts_hk": r.get("ts_hk"),
                }
        # adapt sense detail may embed ratios; skip non-numeric
    return best


def run_drift_monitor(
    *,
    write_alert_events: bool = True,
    write_authority: bool = False,
) -> dict[str, Any]:
    assert_red_lines()
    ensure_dirs()

    rows = read_events(authority=True, mirror=True, tail=8000)
    recent = filter_recent(rows, hours=DRIFT_LOOKBACK_HOURS)

    proposes: list[dict[str, Any]] = []
    rejects: list[dict[str, Any]] = []
    for r in recent:
        tag = str(r.get("tag") or "")
        if tag == "ADAPT_PROPOSE" or tag.endswith("ADAPT_PROPOSE"):
            proposes.append(r)
        elif tag == "ADAPT_REJECT" or tag.endswith("ADAPT_REJECT"):
            rejects.append(r)
        elif _is_adapt_tag(tag) and "PROPOSE" in tag.upper():
            proposes.append(r)
        elif _is_adapt_tag(tag) and "REJECT" in tag.upper():
            rejects.append(r)

    proxy = _extract_proxy_er(rows)
    n_prop = len(proposes)
    n_rej = len(rejects)

    reasons: list[str] = []
    severity = "OK"
    if n_prop >= DRIFT_PROPOSE_HARD:
        severity = "HARD"
        reasons.append(f"ADAPT_PROPOSE_COUNT>={DRIFT_PROPOSE_HARD} ({n_prop})")
    elif n_prop >= DRIFT_PROPOSE_SOFT:
        severity = "SOFT"
        reasons.append(f"ADAPT_PROPOSE_COUNT>={DRIFT_PROPOSE_SOFT} ({n_prop})")

    er = proxy.get("e_r_proxy")
    if isinstance(er, (int, float)) and er < PROXY_ER_SOFT_FLOOR:
        if severity == "OK":
            severity = "SOFT"
        reasons.append(f"PROXY_ER_BELOW_FLOOR ({er} < {PROXY_ER_SOFT_FLOOR})")

    # reject storm without proposes still worth a soft note
    if n_rej >= DRIFT_PROPOSE_HARD and severity == "OK":
        severity = "SOFT"
        reasons.append(f"ADAPT_REJECT_COUNT_HIGH ({n_rej})")

    alerted = False
    alert_rec = None
    if severity != "OK" and write_alert_events:
        alert_payload = {
            "severity": severity,
            "reasons": reasons,
            "lookback_hours": DRIFT_LOOKBACK_HOURS,
            "adapt_propose_n": n_prop,
            "adapt_reject_n": n_rej,
            "proxy": proxy,
            "action": "ALERT_ONLY",
            "auto_enable": False,
            "ENABLE": False,
            "AllowSend": False,
            "note": "Drift alert only. Do NOT ENABLE. Human review required.",
        }
        alert_rec = append_event(
            "AUTONOMY_DRIFT_ALERT",
            "autonomy_drift_threshold_crossed",
            "ALERT",
            alert_payload,
            write_authority=write_authority,
            write_mirror=True,
        )
        with ALERTS_JSONL.open("a", encoding="utf-8") as f:
            f.write(json.dumps(alert_rec, ensure_ascii=False) + "\n")
        alerted = True

    report = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "drift",
        "version": VERSION,
        "verdict": severity,
        "alerted": alerted,
        "reasons": reasons,
        "lookback_hours": DRIFT_LOOKBACK_HOURS,
        "thresholds": {
            "propose_soft": DRIFT_PROPOSE_SOFT,
            "propose_hard": DRIFT_PROPOSE_HARD,
            "proxy_er_soft_floor": PROXY_ER_SOFT_FLOOR,
        },
        "adapt_propose_n": n_prop,
        "adapt_reject_n": n_rej,
        "recent_propose_tags": [p.get("tag") for p in proposes[-5:]],
        "proxy": proxy,
        "alert_event": alert_rec,
        "auto_enable": False,
        **red_line_payload(),
    }
    DRIFT_LAST.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report

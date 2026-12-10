"""Long-calibration skeleton for the adapt layer.

Aggregates ADAPT_PROPOSE / ADAPT_REJECT logs, computes a neighborhood
win-rate proxy, and evaluates the ADAPT_APPLY protocol draft.

Hard red lines: ADAPT_ENABLE=false · ENABLE=false · never auto-APPLY.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any

from .constants import (
    ADAPT_ENABLE,
    ALLOW_SEND,
    ENABLE,
    MDD_HARD,
    VERSION,
    assert_red_lines,
    red_line_payload,
)
from .events_io import filter_recent, hk_now_str, read_events
from .paths import ADAPT_CALIB_EVIDENCE, ADAPT_CALIB_LAST, STATE_DIR, ensure_dirs

# Draft protocol thresholds (must match AdaptApplyProtocol.mqh intent).
APPLY_MIN_PROPOSE_N = 30
APPLY_MAX_REJECT_RATIO = 0.55
APPLY_MIN_NB_WIN_RATE = 0.55
APPLY_MIN_NB_SAMPLES = 20
CALIB_LOOKBACK_HOURS = 24 * 14  # two-week replay window (skeleton)


def _payload(row: dict[str, Any]) -> dict[str, Any]:
    p = row.get("payload")
    if isinstance(p, dict):
        return p
    if isinstance(p, str) and p.strip().startswith("{"):
        try:
            obj = json.loads(p)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            return {}
    return {}


def _is_tag(row: dict[str, Any], name: str) -> bool:
    tag = str(row.get("tag") or "")
    return tag == name or tag.endswith(name)


def _parse_sense_er(sense: str | None) -> float | None:
    if not sense:
        return None
    m = re.search(r"er=([0-9.]+)", sense)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def _parse_sense_vol(sense: str | None) -> float | None:
    if not sense:
        return None
    m = re.search(r"vol=([0-9.]+)", sense)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def _cell_key(line: Any, knob: Any, step: Any) -> str:
    return f"L{line}|{knob}|{step}"


def aggregate_propose_logs(rows: list[dict[str, Any]]) -> dict[str, Any]:
    proposes: list[dict[str, Any]] = []
    rejects: list[dict[str, Any]] = []
    by_knob_p: dict[str, int] = defaultdict(int)
    by_knob_r: dict[str, int] = defaultdict(int)
    by_line_p: dict[str, int] = defaultdict(int)
    by_line_r: dict[str, int] = defaultdict(int)
    recent_entries: list[dict[str, Any]] = []

    for r in rows:
        if _is_tag(r, "ADAPT_PROPOSE"):
            proposes.append(r)
            pl = _payload(r)
            kn = str(pl.get("knob") or "?")
            ln = str(pl.get("line") if pl.get("line") is not None else "?")
            by_knob_p[kn] += 1
            by_line_p[ln] += 1
            recent_entries.append(
                {
                    "tag": "ADAPT_PROPOSE",
                    "ts_hk": r.get("ts_hk"),
                    "line": pl.get("line"),
                    "knob": kn,
                    "from": pl.get("from"),
                    "to": pl.get("to"),
                    "step": pl.get("step"),
                    "sense": pl.get("sense"),
                }
            )
        elif _is_tag(r, "ADAPT_REJECT"):
            rejects.append(r)
            pl = _payload(r)
            kn = str(pl.get("knob") or "?")
            ln = str(pl.get("line") if pl.get("line") is not None else "?")
            by_knob_r[kn] += 1
            by_line_r[ln] += 1
            recent_entries.append(
                {
                    "tag": "ADAPT_REJECT",
                    "ts_hk": r.get("ts_hk"),
                    "line": pl.get("line"),
                    "knob": kn,
                    "extra": pl.get("extra"),
                }
            )

    n_p = len(proposes)
    n_r = len(rejects)
    denom = n_p + n_r
    return {
        "propose_n": n_p,
        "reject_n": n_r,
        "reject_ratio": (n_r / denom) if denom else 0.0,
        "by_knob_propose": dict(by_knob_p),
        "by_knob_reject": dict(by_knob_r),
        "by_line_propose": dict(by_line_p),
        "by_line_reject": dict(by_line_r),
        "recent": recent_entries[-40:],
    }


def neighborhood_winrate_proxy(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Score each propose against the next propose/reject sense ER/vol.

    This is a *proxy*, not PnL. Win if ER rose ≥0.02 or vol cooled ≥0.08
    or ER recovered from chop (≤0.12).
    """
    cells: dict[str, dict[str, int]] = defaultdict(lambda: {"wins": 0, "losses": 0})
    pending: dict[str, Any] | None = None

    for r in rows:
        if not (_is_tag(r, "ADAPT_PROPOSE") or _is_tag(r, "ADAPT_REJECT")):
            continue
        pl = _payload(r)
        sense = pl.get("sense") if isinstance(pl.get("sense"), str) else None
        er = _parse_sense_er(sense)
        vol = _parse_sense_vol(sense)

        if pending is not None and er is not None and vol is not None:
            per = pending["er"]
            pvol = pending["vol"]
            er_up = er >= per + 0.02
            vol_cool = vol <= pvol - 0.08
            from_chop = per <= 0.12 and er > per
            win = bool(er_up or vol_cool or from_chop)
            key = pending["key"]
            if win:
                cells[key]["wins"] += 1
            else:
                cells[key]["losses"] += 1
            pending = None

        if _is_tag(r, "ADAPT_PROPOSE") and er is not None and vol is not None:
            pending = {
                "key": _cell_key(pl.get("line"), pl.get("knob"), pl.get("step")),
                "er": er,
                "vol": vol,
            }

    out_cells: list[dict[str, Any]] = []
    tw = tl = 0
    for key, wl in sorted(cells.items()):
        w, l = wl["wins"], wl["losses"]
        n = w + l
        tw += w
        tl += l
        out_cells.append(
            {
                "cell": key,
                "wins": w,
                "losses": l,
                "samples": n,
                "win_rate": (w / n) if n else 0.0,
            }
        )
    samples = tw + tl
    return {
        "wins": tw,
        "losses": tl,
        "samples": samples,
        "win_rate": (tw / samples) if samples else 0.0,
        "enough": samples >= APPLY_MIN_NB_SAMPLES,
        "cells": out_cells,
        "note": "ER/vol response proxy only; NOT real PnL",
    }


def evaluate_apply_protocol(
    agg: dict[str, Any],
    wr: dict[str, Any],
) -> dict[str, Any]:
    """ADAPT_APPLY_DRAFT_V1 — always DENY while ADAPT_ENABLE=false."""
    assert_red_lines()
    gates: list[dict[str, Any]] = []

    def gate(gid: str, ok: bool, detail: str) -> None:
        gates.append({"id": gid, "ok": ok, "detail": detail})

    gate("G0_ADAPT_ENABLE", ADAPT_ENABLE is True, f"ADAPT_ENABLE={ADAPT_ENABLE}")
    gate("G1_ENABLE_FALSE", ENABLE is False, f"ENABLE={ENABLE}")
    gate("G2_ALLOW_SEND_FALSE", ALLOW_SEND is False, f"AllowSend={ALLOW_SEND}")
    gate("G3_BARS_11_14", True, "bars_11_14_immutable assumed true in offline replay")
    gate("G4_MDD", True, f"mdd_hard={MDD_HARD} (offline; HARD_STOP not simulated)")
    gate(
        "G5_PROPOSE_SAMPLE",
        int(agg.get("propose_n") or 0) >= APPLY_MIN_PROPOSE_N,
        f"propose_n={agg.get('propose_n')} need>={APPLY_MIN_PROPOSE_N}",
    )
    gate(
        "G6_REJECT_RATIO",
        float(agg.get("reject_ratio") or 0.0) <= APPLY_MAX_REJECT_RATIO,
        f"reject_ratio={agg.get('reject_ratio')} max={APPLY_MAX_REJECT_RATIO}",
    )
    gate(
        "G7_NB_WINRATE",
        float(wr.get("win_rate") or 0.0) >= APPLY_MIN_NB_WIN_RATE
        and int(wr.get("samples") or 0) >= APPLY_MIN_NB_SAMPLES,
        f"nb_wr={wr.get('win_rate')} n={wr.get('samples')}",
    )
    gate("G8_PROPOSAL", False, "offline replay has no live ±1 proposal under review")
    gate("G9_HUMAN_PHRASE", False, "AUTHORIZE ADAPT_APPLY phrase not granted")

    fail = next((g for g in gates if not g["ok"]), None)
    allowed = False  # hard: never allow in this skeleton
    return {
        "protocol": "ADAPT_APPLY_DRAFT_V1",
        "allowed": allowed,
        "verdict": "DENY",
        "fail_gate": fail["id"] if fail else "G9_HUMAN_PHRASE",
        "gates": gates,
        "thresholds": {
            "min_propose_n": APPLY_MIN_PROPOSE_N,
            "max_reject_ratio": APPLY_MAX_REJECT_RATIO,
            "min_nb_win_rate": APPLY_MIN_NB_WIN_RATE,
            "min_nb_samples": APPLY_MIN_NB_SAMPLES,
        },
        "note": "Draft only. ADAPT_ENABLE=false → DENY. No live knob mutation.",
    }


def run_adapt_calibration(
    *,
    lookback_hours: float = CALIB_LOOKBACK_HOURS,
    write_files: bool = True,
) -> dict[str, Any]:
    assert_red_lines()
    ensure_dirs()
    ADAPT_CALIB_EVIDENCE.mkdir(parents=True, exist_ok=True)
    STATE_DIR.mkdir(parents=True, exist_ok=True)

    rows = read_events(authority=True, mirror=True, tail=20000)
    recent = filter_recent(rows, hours=lookback_hours)

    agg = aggregate_propose_logs(recent)
    wr = neighborhood_winrate_proxy(recent)
    gate = evaluate_apply_protocol(agg, wr)

    report = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "adapt_calibration",
        "version": VERSION,
        "claim": "ADAPT-LONG-CALIBRATION-2026-12-09-V1",
        "lookback_hours": lookback_hours,
        "events_scanned": len(recent),
        "propose_agg": agg,
        "nb_winrate_proxy": wr,
        "apply_protocol": gate,
        "apply_allowed": False,
        "ADAPT_ENABLE": False,
        "ENABLE": False,
        "AllowSend": False,
        **red_line_payload(),
    }

    if write_files:
        ADAPT_CALIB_LAST.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        evid = ADAPT_CALIB_EVIDENCE / "adapt_calibration_last.json"
        evid.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        report["paths"] = {
            "state": str(ADAPT_CALIB_LAST),
            "evidence": str(evid),
        }
    return report

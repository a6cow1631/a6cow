"""Health check: MT5 process, EA binary/mount, EVENTS heartbeat, MDD proxy."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from .constants import (
    ACTOR_EA,
    EA_NAME,
    HEARTBEAT_MAX_AGE_SEC,
    MDD_HARD,
    MDD_WARN_A,
    MDD_WARN_B,
    VERSION,
    assert_red_lines,
    red_line_payload,
)
from .events_io import hk_now, hk_now_str, parse_ts_hk, read_events
from .paths import (
    CHARTS_ROOT,
    EA_EX5,
    EA_MQ5,
    EVENTS_MIRROR,
    HEALTH_LAST,
    LOOP_EVENTS,
    MDD_PEAK_STATE,
    SNAPSHOT_COMMON,
    SNAPSHOT_CONSOLE,
    ensure_dirs,
)

try:
    import psutil  # type: ignore
except ImportError:  # pragma: no cover
    psutil = None


def _mt5_processes() -> list[dict[str, Any]]:
    names = {"terminal64.exe", "terminal.exe", "metaeditor64.exe"}
    found: list[dict[str, Any]] = []
    if psutil is None:
        # fallback: tasklist parse via ctypes-free PowerShell-less check
        try:
            import subprocess

            out = subprocess.check_output(
                ["tasklist", "/FI", "IMAGENAME eq terminal64.exe", "/FO", "CSV", "/NH"],
                text=True,
                errors="replace",
            )
            for line in out.splitlines():
                if "terminal64.exe" in line.lower():
                    parts = [p.strip().strip('"') for p in line.split(",")]
                    if len(parts) >= 2 and parts[1].isdigit():
                        found.append({"name": parts[0], "pid": int(parts[1])})
        except Exception as exc:  # noqa: BLE001
            return [{"error": str(exc)}]
        return found

    for p in psutil.process_iter(["pid", "name", "create_time"]):
        try:
            name = (p.info.get("name") or "").lower()
            if name in names:
                found.append(
                    {
                        "name": p.info.get("name"),
                        "pid": p.info.get("pid"),
                        "create_time": p.info.get("create_time"),
                    }
                )
        except (psutil.Error, ProcessLookupError):
            continue
    return found


def _chart_ea_mounts() -> list[dict[str, Any]]:
    mounts: list[dict[str, Any]] = []
    if not CHARTS_ROOT.is_dir():
        return mounts
    pat = re.compile(rf"name\s*=\s*{re.escape(EA_NAME)}", re.I)
    path_pat = re.compile(r"path\s*=\s*(.+)", re.I)
    mode_pat = re.compile(r"expertmode\s*=\s*(\d+)", re.I)
    for chr_path in CHARTS_ROOT.rglob("*.chr"):
        try:
            text = chr_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not pat.search(text):
            continue
        path_m = path_pat.search(text)
        mode_m = mode_pat.search(text)
        mounts.append(
            {
                "chart": str(chr_path),
                "name": EA_NAME,
                "path": path_m.group(1).strip() if path_m else None,
                "expertmode": int(mode_m.group(1)) if mode_m else None,
            }
        )
    return mounts


def _latest_ea_heartbeat(rows: list[dict[str, Any]]) -> dict[str, Any]:
    best: dict[str, Any] | None = None
    best_ts: datetime | None = None
    for r in rows:
        actor = str(r.get("actor") or "")
        tag = str(r.get("tag") or "")
        if actor != ACTOR_EA and not tag.startswith("PORT_EA") and not tag.startswith("ADAPT_"):
            continue
        ts = parse_ts_hk(r.get("ts_hk"))
        if ts is None:
            continue
        if best_ts is None or ts > best_ts:
            best_ts = ts
            best = {
                "ts_hk": r.get("ts_hk"),
                "tag": tag,
                "event": r.get("event"),
                "actor": actor,
                "age_sec": (hk_now() - ts).total_seconds(),
            }
    return best or {"ts_hk": None, "age_sec": None, "detail": "no_ea_events"}


def _load_snapshot() -> dict[str, Any]:
    for p in (SNAPSHOT_COMMON, SNAPSHOT_CONSOLE):
        if p.is_file():
            try:
                return {"path": str(p), **json.loads(p.read_text(encoding="utf-8"))}
            except (OSError, json.JSONDecodeError):
                continue
    return {}


def _mdd_proxy(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Equity peak MDD proxy from snapshot + local peak state. Not live risk."""
    ensure_dirs()
    equity = 0.0
    acct = snapshot.get("account") or {}
    try:
        equity = float(acct.get("equity") or 0.0)
    except (TypeError, ValueError):
        equity = 0.0

    peak = equity
    state: dict[str, Any] = {}
    if MDD_PEAK_STATE.is_file():
        try:
            state = json.loads(MDD_PEAK_STATE.read_text(encoding="utf-8"))
            peak = float(state.get("peak_equity") or peak)
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            peak = equity

    if equity > peak:
        peak = equity

    mdd = 0.0 if peak <= 0 else max(0.0, (peak - equity) / peak)
    state = {
        "peak_equity": peak,
        "equity": equity,
        "mdd_pct_proxy": mdd,
        "hard_stop": MDD_HARD,
        "updated_ts_hk": hk_now_str(),
        "ENABLE": False,
        "AllowSend": False,
        "note": "proxy only; ENABLE=false skeleton",
    }
    MDD_PEAK_STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")

    if mdd >= MDD_HARD:
        tier = "HARD_STOP_PROXY"
    elif mdd >= MDD_WARN_B:
        tier = "WARN_B"
    elif mdd >= MDD_WARN_A:
        tier = "WARN_A"
    else:
        tier = "OK"

    return {
        **state,
        "tier": tier,
        "binding_unchanged": True,
        "latched_for_trading": False,  # no trading while ENABLE=false
    }


def run_health_check() -> dict[str, Any]:
    assert_red_lines()
    ensure_dirs()

    procs = _mt5_processes()
    terminal_up = any(
        str(p.get("name", "")).lower().startswith("terminal") for p in procs if "error" not in p
    )
    mounts = _chart_ea_mounts()
    ea_mounted = any(m.get("expertmode") == 1 for m in mounts)
    ea_ex5_ok = EA_EX5.is_file()
    ea_mq5_ok = EA_MQ5.is_file()

    rows = read_events(authority=True, mirror=True, tail=5000)
    hb = _latest_ea_heartbeat(rows)
    age = hb.get("age_sec")
    heartbeat_ok = isinstance(age, (int, float)) and age <= HEARTBEAT_MAX_AGE_SEC

    snap = _load_snapshot()
    mdd = _mdd_proxy(snap)

    checks = {
        "mt5_terminal_running": terminal_up,
        "ea_ex5_present": ea_ex5_ok,
        "ea_mq5_present": ea_mq5_ok,
        "ea_chart_mounted": ea_mounted,
        "events_authority_present": LOOP_EVENTS.is_file(),
        "events_mirror_present": EVENTS_MIRROR.is_file(),
        "events_heartbeat_fresh": heartbeat_ok,
        "mdd_proxy_below_hard": mdd["mdd_pct_proxy"] < MDD_HARD,
        "ENABLE_false": True,
        "AllowSend_false": True,
    }
    ok = all(
        [
            checks["mt5_terminal_running"],
            checks["ea_ex5_present"],
            checks["events_authority_present"],
            checks["ENABLE_false"],
            checks["AllowSend_false"],
        ]
    )
    # mount + heartbeat are soft for skeleton (EA may be compiled but not live-ticking)
    soft_fail = [
        k
        for k, v in checks.items()
        if not v and k in ("ea_chart_mounted", "events_heartbeat_fresh", "mdd_proxy_below_hard")
    ]

    report = {
        "ts_hk": hk_now_str(),
        "tz": "Asia/Hong_Kong",
        "module": "health",
        "version": VERSION,
        "verdict": "PASS" if ok and not soft_fail else ("WARN" if ok else "FAIL"),
        "checks": checks,
        "soft_fail": soft_fail,
        "mt5_processes": procs,
        "ea": {
            "ex5": str(EA_EX5),
            "ex5_exists": ea_ex5_ok,
            "mq5_exists": ea_mq5_ok,
            "mounts": mounts,
        },
        "events": {
            "authority": str(LOOP_EVENTS),
            "mirror": str(EVENTS_MIRROR),
            "heartbeat": hb,
            "heartbeat_max_age_sec": HEARTBEAT_MAX_AGE_SEC,
        },
        "mdd_proxy": mdd,
        "snapshot_flags": (snap.get("flags") or {}),
        **red_line_payload(),
    }
    HEALTH_LAST.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report

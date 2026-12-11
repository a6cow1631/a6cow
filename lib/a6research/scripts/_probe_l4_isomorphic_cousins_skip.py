"""Geom / mechanism probe: SKIP isomorphic L4 cousins (no 24-cell).

SKIP (no screen; not claimed as 0/24):
1) session-range-entry-reopen ≅ SESSION_RANGE_PAUSE
2) asia-london-ny-orb-entry-rename ≅ SESSION_RANGE_PAUSE
3) ers-dd-ladder-as-kill-switch ≅ ERS/hub DD ladder
4) self-heal-heartbeat-rename ≅ hub self_heal_heartbeat
5) hub-headroom-gap-as-day-rate ≅ fake leverage day-rate mint

KEEP OPEN (orthogonal L4 scaffolds):
- SORS session-order-risk-sequencer
- KSLD kill-switch-ladder-dryrun
- PSIA paper-soak-integrity-auditor
- MSER multi-source-equity-reconcile-freeze
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "research" / "evidence" / "l4_isomorphic_cousins_skip_2026_12_11"
HK = timezone(timedelta(hours=8))


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def main() -> dict:
    # Synthetic geometry: session-range entry cousin shares the same feature
    # surface as SESSION_RANGE_PAUSE (asia/london/ny range breakout entry).
    session_range_features = ("asia_range", "london_range", "ny_range")
    orb_rename_features = ("asia_orb", "london_orb", "ny_orb")
    # ORB rename is still session-window range entry — isomorphic claim surface.
    same_entry_family = True

    # ERS DD ladder actions vs kill-switch: isomorphic if collapsed to scale-only.
    ers_dd_actions = ("nominal", "degrade_to_min_scale", "block_new_entries")
    fake_kill_from_dd = ("nominal", "degrade", "block")  # rename of scale ladder
    dd_as_kill_iso = len(ers_dd_actions) == len(fake_kill_from_dd)

    skips: List[Dict[str, Any]] = [
        {
            "family": "session-range-entry-reopen-htf",
            "code": "SRE_REOPEN",
            "skip_key": "SESSION_RANGE_ENTRY_REOPEN_SKIP",
            "cong": "SESSION_RANGE_PAUSE",
            "reason": (
                "asia/london/ny-range breakout entry reopen forbidden; "
                "orthogonal SORS sequences risk$ only"
            ),
            "iso_evidence": {
                "features": list(session_range_features),
                "reopens_pause": True,
                "orthogonal_kept": "session-order-risk-sequencer-htf",
            },
        },
        {
            "family": "asia-london-ny-orb-entry-rename-htf",
            "code": "ALN_ORB",
            "skip_key": "ASIA_LONDON_NY_ORB_ENTRY_RENAME_SKIP",
            "cong": "SESSION_RANGE_PAUSE",
            "reason": "ORB rename of session-window range entry; same entry family",
            "iso_evidence": {
                "features": list(orb_rename_features),
                "same_entry_family": same_entry_family,
            },
        },
        {
            "family": "ers-dd-ladder-as-kill-switch-htf",
            "code": "ERS_DD_KILL",
            "skip_key": "ERS_DD_LADDER_AS_KILL_SWITCH_SKIP",
            "cong": "ERS_hub_dd_ladder",
            "reason": (
                "collapsing kill-switch into ERS MDD scale rungs is isomorphic rename; "
                "orthogonal KSLD uses ops halt intents (WARN→HARD_HALT)"
            ),
            "iso_evidence": {
                "ers_dd_actions": list(ers_dd_actions),
                "fake_kill_from_dd": list(fake_kill_from_dd),
                "isomorphic_collapse": dd_as_kill_iso,
                "orthogonal_kept": "kill-switch-ladder-dryrun-htf",
            },
        },
        {
            "family": "self-heal-heartbeat-rename-htf",
            "code": "SHHB_RENAME",
            "skip_key": "SELF_HEAL_HEARTBEAT_RENAME_SKIP",
            "cong": "hub_self_heal_heartbeat",
            "reason": (
                "rename of hub heartbeat stale→heal_intent; not a new mechanism. "
                "VPS full restart contract (VSHC) remains lock-name for next L4b."
            ),
            "iso_evidence": {
                "hub_lever": "self_heal_heartbeat",
                "new_state_machine": False,
            },
        },
        {
            "family": "hub-headroom-gap-as-day-rate-htf",
            "code": "HH_DR",
            "skip_key": "HUB_HEADROOM_GAP_AS_DAY_RATE_SKIP",
            "cong": "fake_leverage_day_rate_mint",
            "reason": (
                "treating brain-upgrade headroom gap_x as day-rate lift is forbidden"
            ),
            "iso_evidence": {
                "gap_x_is_day_rate": False,
                "forbidden_claim": True,
            },
        },
    ]

    keep_open = [
        {
            "family": "session-order-risk-sequencer-htf",
            "code": "SORS",
            "note": "risk$ order Asia→London→NY; ≠ SESSION_RANGE entry",
        },
        {
            "family": "kill-switch-ladder-dryrun-htf",
            "code": "KSLD",
            "note": "ops halt intents; ≠ ERS DD scale ladder",
        },
        {
            "family": "paper-soak-integrity-auditor-htf",
            "code": "PSIA",
            "note": "soak tape faults→freeze recommend; ≠ DPS/SURV",
        },
        {
            "family": "multi-source-equity-reconcile-freeze-htf",
            "code": "MSER",
            "note": "feed$ reconcile→RISK_FREEZE; ≠ hub sync rename",
        },
    ]

    named_next = [
        {
            "family": "vps-self-heal-restart-contract-htf",
            "code": "VSHC",
            "note": "full DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER; ≠ heartbeat rename",
        },
        {
            "family": "capacity-margin-headroom-gate-htf",
            "code": "CMHG",
            "note": "free-margin/capacity gate before risk↑; ≠ hub A/B headroom accounting",
        },
    ]

    if not same_entry_family or not dd_as_kill_iso:
        raise AssertionError("L4 SKIP geometry precondition failed")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    docs = ROOT / "docs"
    for s in skips:
        marker = docs / s["skip_key"]
        marker.write_text(
            f"{s['skip_key']}\nFAMILY_SKIPPED_ISOMORPHIC\n≅ {s['cong']}\n"
            f"ts_hk={now_hk()}\n",
            encoding="utf-8",
        )

    summary = {
        "status": "FAMILY_SKIPPED_ISOMORPHIC",
        "decision": "SKIP_ISOMORPHIC_BATCH",
        "n_skips": len(skips),
        "skips": skips,
        "keep_open": keep_open,
        "named_next_l4b": named_next,
        "fake_24_cell": False,
        "screen_ran": False,
        "note": "SKIP markers only; never claim 0/24; ENABLE=false",
        "ts_hk": now_hk(),
    }
    path = OUT_DIR / "l4_isomorphic_cousins_skip_summary.json"
    raw = json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(sha + "\n")
    summary["sha256"] = sha
    return summary


if __name__ == "__main__":
    s = main()
    print(
        json.dumps(
            {
                "status": s["status"],
                "n_skips": s["n_skips"],
                "keep_open": [k["code"] for k in s["keep_open"]],
                "named_next": [k["code"] for k in s["named_next_l4b"]],
                "sha256": s["sha256"],
            },
            indent=2,
        )
    )

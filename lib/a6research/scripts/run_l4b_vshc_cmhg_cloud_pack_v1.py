"""L4b VSHC+CMHG cloud pack (AC-444): restart contract + margin gate scaffolds.

No fake 24-cell. ENABLE=false. Dual rates never summed. Claimable holds ≈0.2782%/day.
Does not reopen PAUSE. Does not implement isomorphic cousins.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.capacity_margin_headroom_gate import (  # noqa: E402
    build_cmhg_scaffold_pack,
)
from a6port.vps_self_heal_restart_contract import (  # noqa: E402
    build_vshc_scaffold_pack,
)

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "l4b_vshc_cmhg_cloud_pack_2026_12_11"


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def write_json(path: Path, obj: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(h + "\n")
    return h


def main() -> dict:
    vshc = build_vshc_scaffold_pack()
    cmhg = build_cmhg_scaffold_pack()

    vshc_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "vps_self_heal_restart_contract_2026_12_11"
        / "vps_self_heal_restart_contract_smoke.json",
        {**vshc, "ts_hk": now_hk()},
    )
    cmhg_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "capacity_margin_headroom_gate_2026_12_11"
        / "capacity_margin_headroom_gate_smoke.json",
        {**cmhg, "ts_hk": now_hk()},
    )

    layer_l4b = {
        "vps-self-heal-restart-contract-htf": {
            "code": "VSHC",
            "status": vshc.get("status"),
            "geom": vshc.get("geom_verdict"),
            "sha256": vshc_sha,
            "screen_ran": False,
            "blocker_live_vps": "BLOCKED_SELF_HOSTED",
            "note": "≠ heartbeat rename; DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER",
        },
        "capacity-margin-headroom-gate-htf": {
            "code": "CMHG",
            "status": cmhg.get("status"),
            "geom": cmhg.get("geom_verdict"),
            "sha256": cmhg_sha,
            "screen_ran": False,
            "blocker_live_account": "BLOCKED_SELF_HOSTED",
            "note": "≠ hub A/B headroom; FREEZE_NEW/THROTTLE on margin/capacity",
        },
    }

    summary = {
        "kind": "l4b_vshc_cmhg_cloud_pack",
        "status": "L4B_VSHC_CMHG_CLOUD_SCAFFOLD_COMPLETE",
        "tracker": "AC-444",
        "parent": "AC-131",
        "prior": "AC-443 / PR#362",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": 0.002782,
        "target_0p61": 0.00611,
        "gap_x": 2.2,
        "can_hub_alone_reach_0p61": False,
        "layer_L4b": layer_l4b,
        "skipped_cousins_not_reopened": [
            "self-heal-heartbeat-rename-htf",
            "hub-headroom-gap-as-day-rate-htf",
            "session-range-entry-reopen-htf",
        ],
        "why_not_mint_day_rate": (
            "VSHC=uptime/restart ops; CMHG=freeze/throttle on margin/capacity. "
            "Neither produces microstruct σ or lifts claimable PTISRC."
        ),
        "still_waiting_local": [
            "sealed Exness M5 100k npz + wave LOAD_ORDER",
            "CTCRC→… OHLC queue 24-cell",
            "VSHC live VPS fault injection",
            "CMHG live broker free-margin feed",
            "agent worker start (self-hosted)",
        ],
        "docs": [
            "docs/vshc-cmhg-cloud-scaffold-2026-12-11.md",
            "docs/vps-self-heal-restart-contract-htf-2026-12-11.md",
            "docs/capacity-margin-headroom-gate-htf-2026-12-11.md",
            "docs/cloud-nonbar-first-principles-map-2026-12-11.md",
            "docs/SELF_HEAL_HEARTBEAT_RENAME_SKIP",
            "docs/HUB_HEADROOM_GAP_AS_DAY_RATE_SKIP",
        ],
        "ts_hk": now_hk(),
        "worker": "bc-798cc5f6-1949-507e-bc8d-0ed9536d2efe",
    }
    sum_sha = write_json(OUT / "l4b_vshc_cmhg_cloud_pack_summary.json", summary)
    write_json(
        OUT / "l4b_vshc_cmhg_cloud_pack_handoff.json",
        {
            "tracker": "AC-444",
            "status": summary["status"],
            "claimable": 0.2782,
            "gap_x": 2.2,
            "success_claim": False,
            "ENABLE": False,
            "l4b_codes": ["VSHC", "CMHG"],
            "summary_sha256": sum_sha,
            "ts_hk": now_hk(),
        },
    )
    summary["summary_sha256"] = sum_sha
    return summary


if __name__ == "__main__":
    s = main()
    print(
        json.dumps(
            {
                "status": s["status"],
                "claimable": s["claimable_holds_ptisrc"],
                "l4b": list(s["layer_L4b"].keys()),
                "sha256": s.get("summary_sha256"),
            },
            indent=2,
        )
    )
    raise SystemExit(0)

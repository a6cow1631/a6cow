"""L4 mechanism cloud pack (AC-443): SORS/KSLD/PSIA/MSER + isomorphic SKIP.

No fake 24-cell. ENABLE=false. Dual rates never summed. Claimable holds ≈0.2782%/day.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "lib" / "a6research" / "scripts"))

from a6port.kill_switch_ladder_dryrun import build_ksld_scaffold_pack  # noqa: E402
from a6port.multi_source_equity_reconcile_freeze import (  # noqa: E402
    build_mser_scaffold_pack,
)
from a6port.paper_soak_integrity_auditor import build_psia_scaffold_pack  # noqa: E402
from a6port.session_order_risk_sequencer import build_sors_scaffold_pack  # noqa: E402
import _probe_l4_isomorphic_cousins_skip as skip_probe  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "l4_mechanism_cloud_pack_2026_12_11"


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
    skip = skip_probe.main()
    sors = build_sors_scaffold_pack()
    ksld = build_ksld_scaffold_pack()
    psia = build_psia_scaffold_pack()
    mser = build_mser_scaffold_pack()

    sors_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "session_order_risk_sequencer_2026_12_11"
        / "session_order_risk_sequencer_scaffold.json",
        {**sors, "ts_hk": now_hk()},
    )
    ksld_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "kill_switch_ladder_dryrun_2026_12_11"
        / "kill_switch_ladder_dryrun_smoke.json",
        {**ksld, "ts_hk": now_hk()},
    )
    psia_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "paper_soak_integrity_auditor_2026_12_11"
        / "paper_soak_integrity_auditor_smoke.json",
        {**psia, "ts_hk": now_hk()},
    )
    mser_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "multi_source_equity_reconcile_freeze_2026_12_11"
        / "multi_source_equity_reconcile_freeze_smoke.json",
        {**mser, "ts_hk": now_hk()},
    )

    layer_l4 = {
        "session-order-risk-sequencer-htf": {
            "code": "SORS",
            "status": sors.get("status"),
            "geom": sors.get("geom_verdict"),
            "sha256": sors_sha,
            "screen_ran": False,
            "blocker_24": "BLOCKED_SELF_HOSTED",
            "note": "≠ SESSION_RANGE_PAUSE entry; session-range cousins SKIP'd",
        },
        "kill-switch-ladder-dryrun-htf": {
            "code": "KSLD",
            "status": ksld.get("status"),
            "geom": ksld.get("geom_verdict"),
            "sha256": ksld_sha,
            "screen_ran": False,
            "blocker_live_ops": "BLOCKED_SELF_HOSTED",
            "note": "≠ ERS/hub DD ladder; DD-as-kill cousin SKIP'd",
        },
        "paper-soak-integrity-auditor-htf": {
            "code": "PSIA",
            "status": psia.get("status"),
            "geom": psia.get("geom_verdict"),
            "sha256": psia_sha,
            "screen_ran": False,
            "blocker_live_soak": "BLOCKED_SELF_HOSTED",
        },
        "multi-source-equity-reconcile-freeze-htf": {
            "code": "MSER",
            "status": mser.get("status"),
            "geom": mser.get("geom_verdict"),
            "sha256": mser_sha,
            "screen_ran": False,
            "blocker_live_feeds": "BLOCKED_SELF_HOSTED",
        },
    }

    summary = {
        "kind": "l4_mechanism_cloud_pack",
        "status": "L4_MECHANISM_CLOUD_SCAFFOLD_COMPLETE",
        "tracker": "AC-443",
        "parent": "AC-131",
        "prior": "AC-441 / PR#361",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "day_rates_summed": False,
        "claimable_holds_ptisrc": 0.002782,
        "target_0p61": 0.00611,
        "gap_x": 2.2,
        "can_hub_alone_reach_0p61": False,
        "layer_L4": layer_l4,
        "named_next_l4b": skip.get("named_next_l4b"),
        "isomorphic_skips": {
            "status": skip.get("status"),
            "n_skips": skip.get("n_skips"),
            "skips": [
                {"family": s["family"], "code": s["code"], "cong": s["cong"]}
                for s in skip.get("skips", [])
            ],
            "keep_open": skip.get("keep_open"),
            "sha256": skip.get("sha256"),
        },
        "why_not_reopen_pause": (
            "L4 mechanisms are portfolio/ops/risk-path protocols — not microstruct "
            "σ or session-range entry reopen. Session-range/DD-as-kill/heartbeat-rename "
            "cousins SKIP without screen."
        ),
        "still_waiting_local": [
            "sealed Exness M5 100k npz + wave LOAD_ORDER",
            "CTCRC→… OHLC queue 24-cell",
            "SORS sealed multi-session risk book",
            "KSLD live ops severity feed",
            "PSIA live paper-soak tape",
            "MSER live broker/paper/ledger feeds",
            "VSHC/CMHG L4b scaffolds (named)",
            "agent worker start (self-hosted)",
        ],
        "docs": [
            "docs/l4-mechanism-cloud-scaffold-2026-12-11.md",
            "docs/cloud-nonbar-first-principles-map-2026-12-11.md",
            "docs/session-order-risk-sequencer-htf-2026-12-11.md",
            "docs/kill-switch-ladder-dryrun-htf-2026-12-11.md",
            "docs/paper-soak-integrity-auditor-htf-2026-12-11.md",
            "docs/multi-source-equity-reconcile-freeze-htf-2026-12-11.md",
            "docs/SESSION_RANGE_ENTRY_REOPEN_SKIP",
            "docs/ASIA_LONDON_NY_ORB_ENTRY_RENAME_SKIP",
            "docs/ERS_DD_LADDER_AS_KILL_SWITCH_SKIP",
            "docs/SELF_HEAL_HEARTBEAT_RENAME_SKIP",
            "docs/HUB_HEADROOM_GAP_AS_DAY_RATE_SKIP",
        ],
        "ts_hk": now_hk(),
        "worker": "bc-91057ec7-387e-5057-b32b-636f6f8b6615",
    }
    sum_sha = write_json(OUT / "l4_mechanism_cloud_pack_summary.json", summary)
    write_json(
        OUT / "l4_mechanism_cloud_pack_handoff.json",
        {
            "tracker": "AC-443",
            "status": summary["status"],
            "claimable": 0.2782,
            "gap_x": 2.2,
            "success_claim": False,
            "ENABLE": False,
            "n_skips": summary["isomorphic_skips"]["n_skips"],
            "l4_codes": ["SORS", "KSLD", "PSIA", "MSER"],
            "named_next": ["VSHC", "CMHG"],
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
                "skips": s["isomorphic_skips"]["n_skips"],
                "l4": list(s["layer_L4"].keys()),
                "sha256": s.get("summary_sha256"),
            },
            indent=2,
        )
    )
    raise SystemExit(0)

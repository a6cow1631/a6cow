"""L3 mechanism cloud pack (AC-441): PRBA/EDSG/ECWA/CEBT + isomorphic SKIP.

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

from a6port.cockroach_equity_band_transition import (  # noqa: E402
    build_cebt_scaffold_pack,
)
from a6port.edge_decay_staleness_gate import build_edsg_scaffold_pack  # noqa: E402
from a6port.execution_cost_wall_adaptive import (  # noqa: E402
    build_ecwa_scaffold_pack,
)
from a6port.portfolio_risk_budget_allocator import (  # noqa: E402
    build_prba_scaffold_pack,
)
import _probe_l3_isomorphic_cousins_skip as skip_probe  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "l3_mechanism_cloud_pack_2026_12_11"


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
    prba = build_prba_scaffold_pack()
    edsg = build_edsg_scaffold_pack()
    ecwa = build_ecwa_scaffold_pack()
    cebt = build_cebt_scaffold_pack()

    prba_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "portfolio_risk_budget_allocator_2026_12_11"
        / "portfolio_risk_budget_allocator_scaffold.json",
        {**prba, "ts_hk": now_hk()},
    )
    edsg_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "edge_decay_staleness_gate_2026_12_11"
        / "edge_decay_staleness_gate_scaffold.json",
        {**edsg, "ts_hk": now_hk()},
    )
    ecwa_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "execution_cost_wall_adaptive_2026_12_11"
        / "execution_cost_wall_adaptive_scaffold.json",
        {**ecwa, "ts_hk": now_hk()},
    )
    cebt_sha = write_json(
        ROOT
        / "research"
        / "evidence"
        / "cockroach_equity_band_transition_2026_12_11"
        / "cockroach_equity_band_transition_smoke.json",
        {**cebt, "ts_hk": now_hk()},
    )

    layer_l3 = {
        "portfolio-risk-budget-allocator-htf": {
            "code": "PRBA",
            "status": prba.get("status"),
            "geom": prba.get("geom_verdict"),
            "sha256": prba_sha,
            "screen_ran": False,
            "blocker_24": "BLOCKED_SELF_HOSTED",
        },
        "edge-decay-staleness-gate-htf": {
            "code": "EDSG",
            "status": edsg.get("status"),
            "geom": edsg.get("geom_verdict"),
            "sha256": edsg_sha,
            "screen_ran": False,
            "blocker_sealed_oos": "BLOCKED_SELF_HOSTED",
            "note": "≠ THICK_EDGE_CALENDAR_PAUSE; calendar cousin SKIP'd",
        },
        "execution-cost-wall-adaptive-htf": {
            "code": "ECWA",
            "status": ecwa.get("status"),
            "geom": ecwa.get("geom_verdict"),
            "sha256": ecwa_sha,
            "screen_ran": False,
            "blocker_sealed_fills": "BLOCKED_SELF_HOSTED",
        },
        "cockroach-equity-band-transition-s0-s1-htf": {
            "code": "CEBT",
            "status": cebt.get("status"),
            "geom": cebt.get("geom_verdict"),
            "sha256": cebt_sha,
            "screen_ran": False,
            "blocker_live_feed": "BLOCKED_SELF_HOSTED",
        },
    }

    summary = {
        "kind": "l3_mechanism_cloud_pack",
        "status": "L3_MECHANISM_CLOUD_SCAFFOLD_COMPLETE",
        "tracker": "AC-441",
        "parent": "AC-131",
        "prior": "AC-440 / PR#360",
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
        "layer_L3": layer_l3,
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
            "L3 mechanisms are portfolio/execution/stage protocols — not microstruct "
            "σ reopen. Calendar/HCW/MSCT≅OSSO cousins SKIP without screen."
        ),
        "still_waiting_local": [
            "sealed Exness M5 100k npz + wave LOAD_ORDER",
            "CTCRC→… OHLC queue 24-cell",
            "PRBA multi-passer sealed book",
            "EDSG sealed OOS half-life path",
            "ECWA sealed fill tape",
            "CEBT LocalAccountEquityFeed",
            "agent worker start (self-hosted)",
        ],
        "docs": [
            "docs/l3-mechanism-cloud-scaffold-2026-12-11.md",
            "docs/cloud-nonbar-first-principles-map-2026-12-11.md",
            "docs/portfolio-risk-budget-allocator-htf-2026-12-11.md",
            "docs/edge-decay-staleness-gate-htf-2026-12-11.md",
            "docs/execution-cost-wall-adaptive-htf-2026-12-11.md",
            "docs/cockroach-equity-band-transition-s0-s1-htf-2026-12-11.md",
            "docs/MULTI_SLEEVE_CORR_THROTTLE_OSSO_SKIP",
            "docs/OSSO_SOFT_THROTTLE_RENAME_SKIP",
            "docs/EDGE_DECAY_CALENDAR_GATE_SKIP",
            "docs/HCW_ENTRY_COST_WALL_REOPEN_SKIP",
            "docs/ERS_DAY_RATE_SCALED_BUDGET_SKIP",
        ],
        "ts_hk": now_hk(),
        "worker": "bc-c4ac371a-64cd-563d-9451-52f38d99d44d",
    }
    sum_sha = write_json(OUT / "l3_mechanism_cloud_pack_summary.json", summary)
    write_json(
        OUT / "l3_mechanism_cloud_pack_handoff.json",
        {
            "tracker": "AC-441",
            "status": summary["status"],
            "claimable": 0.2782,
            "gap_x": 2.2,
            "success_claim": False,
            "ENABLE": False,
            "n_skips": summary["isomorphic_skips"]["n_skips"],
            "l3_codes": ["PRBA", "EDSG", "ECWA", "CEBT"],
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
                "l3": list(s["layer_L3"].keys()),
                "sha256": s.get("summary_sha256"),
            },
            indent=2,
        )
    )
    raise SystemExit(0)

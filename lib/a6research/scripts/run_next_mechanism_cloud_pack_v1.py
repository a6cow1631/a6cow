"""Next-mechanism cloud pack (AC-440): L2 scaffolds + SKIP + LFS readiness.

No fake 24-cell. ENABLE=false. Dual rates never summed.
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

from a6port.drawdown_path_survivability import run_dps_smoke  # noqa: E402
from a6port.orthogonal_sleeve_stack_opt import build_osso_scaffold_pack  # noqa: E402
from a6port.survivability_trades_replay import (  # noqa: E402
    assert_no_day_rate_mint,
    run_default_smoke,
)
from a6research.feature_interaction_ptis_x_ctc_htf_v1 import main as pxc_main  # noqa: E402
from a6research.multi_lag_ptis_return_crosscorr_htf_v1 import main as mlptis_main  # noqa: E402
from a6research.holding_horizon_cost_wall_stack_opt_htf_v1 import (  # noqa: E402
    main as hhso_main,
)
import check_sealed_lfs_readiness_v1 as lfs_ready  # noqa: E402
import _probe_mlptis_isomorphic_cousins_skip as skip_probe  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "next_mechanism_cloud_pack_2026_12_11"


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
    mlptis = mlptis_main()
    hhso = hhso_main()
    pxc = pxc_main()
    surv = run_default_smoke(ROOT)
    assert_no_day_rate_mint(surv)
    dps = run_dps_smoke(ROOT)
    osso = build_osso_scaffold_pack()
    readiness = lfs_ready.main()

    # Persist component evidence dirs
    surv_dir = (
        ROOT
        / "research"
        / "evidence"
        / "pass_below_sleeve_reweight_survivability_design_2026_12_11"
    )
    surv_sha = write_json(
        surv_dir / "survivability_trades_replay_smoke.json",
        {**surv, "ts_hk": now_hk()},
    )
    osso_dir = (
        ROOT / "research" / "evidence" / "orthogonal_sleeve_stack_opt_2026_12_11"
    )
    osso_sha = write_json(
        osso_dir / "orthogonal_sleeve_stack_opt_scaffold.json",
        {**osso, "ts_hk": now_hk()},
    )
    dps_dir = (
        ROOT / "research" / "evidence" / "drawdown_path_survivability_2026_12_11"
    )
    dps_sha = write_json(
        dps_dir / "drawdown_path_survivability_smoke.json",
        {**dps, "ts_hk": now_hk()},
    )

    layer_l1 = {
        "multi-lag-ptis-return-crosscorr-htf": {
            "code": "MLPTIS",
            "status": mlptis.get("status"),
            "blocker": mlptis.get("blocker_code"),
            "screen_ran": mlptis.get("screen_ran"),
            "geom": mlptis.get("geom_verdict"),
        },
        "pass-below-sleeve-reweight-survivability-htf": {
            "code": "SURV",
            "status": surv.get("status"),
            "screen_ran": False,
            "note": "trades-only smoke; ≠ 24-cell",
            "smoke_sha256": surv_sha,
        },
        "feature-interaction-ptis-x-ctc-htf": {
            "code": "PXC",
            "status": pxc.get("status"),
            "blocker": pxc.get("blocker_code"),
            "screen_ran": pxc.get("screen_ran"),
        },
        "holding-horizon-cost-wall-stack-opt": {
            "code": "HHSO",
            "status": hhso.get("status"),
            "blocker": hhso.get("blocker_code"),
            "screen_ran": hhso.get("screen_ran"),
            "geom": hhso.get("geom_verdict"),
        },
    }
    layer_l2 = {
        "orthogonal-sleeve-stack-optimizer-htf": {
            "code": "OSSO",
            "status": osso.get("status"),
            "geom": osso.get("geom_verdict"),
            "sha256": osso_sha,
            "screen_ran": False,
        },
        "drawdown-path-survivability-htf": {
            "code": "DPS",
            "status": dps.get("status"),
            "sha256": dps_sha,
            "screen_ran": False,
            "blocker_24": "BLOCKED_SELF_HOSTED",
        },
        "edge-half-life-monitor-htf": {
            "code": "EHL",
            "status": "DESIGN_LOCKED_NAME_ONLY",
            "note": "diagnostic monitor; no day-rate mint; implement after multi-passer",
            "screen_ran": False,
        },
    }

    summary = {
        "kind": "next_mechanism_cloud_pack",
        "status": "NEXT_MECHANISM_CLOUD_PUSH_COMPLETE",
        "tracker": "AC-440",
        "parent": "AC-131",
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
        "ohlc_return_crosscorr_queue": "BLOCKED_SELF_HOSTED (CTCRC→…→HHSO bars)",
        "layer_after_ohlc_queue_L1": layer_l1,
        "layer_L2_post_L1": layer_l2,
        "isomorphic_skips": {
            "status": skip.get("status"),
            "n_skips": len(skip.get("skips", [])),
            "skips": skip.get("skips"),
            "mlptis_kept_open": skip.get("keep_open"),
        },
        "lfs_readiness": {
            "status": readiness.get("status"),
            "ready_for_ctcrc_local": readiness.get("ready_for_ctcrc_local"),
            "gaps": readiness.get("gaps"),
            "missing_modules_count": len(readiness.get("missing_modules") or []),
        },
        "why_not_reopen_pause": (
            "PAUSE lattices exhausted 0/24 or PASS_BELOW≪0.61; isomorphic cousins "
            "SKIP without screen; next edge is non-iso mechanism / portfolio path."
        ),
        "still_waiting_local": [
            "sealed Exness M5 100k npz + wave LOAD_ORDER",
            "CTCRC→CTCARC→QRSARC→OTC/CTO 24-cell",
            "MLPTIS / HHSO / PXC sealed screens",
            "DPS 24-scenario book",
            "agent worker start (self-hosted)",
        ],
        "docs": [
            "docs/next-mechanism-cloud-push-2026-12-11.md",
            "docs/orthogonal-sleeve-stack-optimizer-htf-2026-12-11.md",
            "docs/drawdown-path-survivability-htf-2026-12-11.md",
            "docs/local-return-to-run-autostart-2026-12-11.md",
            "docs/PTIS_LAG1_SIGNED_RETURN_CROSSCORR_RENAME_SKIP",
            "docs/PTIS_LAG1_ABS_RETURN_CROSSCORR_RENAME_SKIP",
        ],
        "ts_hk": now_hk(),
        "worker": "bc-b05c21d0-904c-5996-a9fc-0e153b3d39c6",
    }
    sum_sha = write_json(OUT / "next_mechanism_cloud_pack_summary.json", summary)
    write_json(
        OUT / "next_mechanism_cloud_pack_handoff.json",
        {
            "tracker": "AC-440",
            "status": summary["status"],
            "claimable": 0.2782,
            "gap_x": 2.2,
            "success_claim": False,
            "ENABLE": False,
            "summary_sha256": sum_sha,
            "lfs_ready": readiness.get("ready_for_ctcrc_local"),
            "ts_hk": now_hk(),
        },
    )
    return summary


if __name__ == "__main__":
    s = main()
    print(
        json.dumps(
            {
                "status": s["status"],
                "claimable": s["claimable_holds_ptisrc"],
                "lfs": s["lfs_readiness"]["status"],
                "skips": s["isomorphic_skips"]["n_skips"],
            },
            indent=2,
        )
    )
    raise SystemExit(0)

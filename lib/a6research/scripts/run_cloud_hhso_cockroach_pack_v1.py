"""Pack: HHSO scaffold + cockroach/$1k ERS contract (cloud; no fake 24-cell)."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.cockroach_1k_symmetric_scale import build_contract_pack  # noqa: E402
from a6research.holding_horizon_cost_wall_stack_opt_htf_v1 import main as hhso_main  # noqa: E402

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "cloud_hhso_cockroach_ers_pack_2026_12_11"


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
    hhso = hhso_main()
    ers = build_contract_pack()
    # Persist ERS contract under its own evidence dir as well
    ers_dir = (
        ROOT
        / "research"
        / "evidence"
        / "cockroach_1k_symmetric_scale_ers_contract_2026_12_11"
    )
    ers = dict(ers)
    ers["ts_hk"] = now_hk()
    ers_sha = write_json(
        ers_dir / "cockroach_1k_symmetric_scale_ers_contract.json", ers
    )
    summary = {
        "kind": "cloud_hhso_cockroach_ers_pack",
        "status": "CLOUD_DESIGN_SCAFFOLD_COMPLETE",
        "ENABLE": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "claimable_holds_ptisrc": 0.002782,
        "gap_x": 2.2,
        "hhso": {
            "status": hhso.get("status"),
            "geom": hhso.get("geom_verdict"),
            "screen_ran": hhso.get("screen_ran"),
            "n_declared": hhso.get("n_declared"),
            "base_sleeve": hhso.get("base_sleeve"),
            "geom_sha256": hhso.get("geom_sha256"),
        },
        "cockroach_1k_ers": {
            "status": ers["status"],
            "seed_usd": 1000.0,
            "sha256": ers_sha,
            "recovery_trading_days": ers["cockroach_mdd40"]["recovery_trading_days_ptisrc"],
        },
        "docs": [
            "docs/holding-horizon-cost-wall-stack-opt-htf-2026-12-11.md",
            "docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md",
        ],
        "ts_hk": now_hk(),
        "worker": "bc-1e03557c-6285-5f99-8493-d68a64c3dfcb",
    }
    sum_sha = write_json(OUT / "cloud_hhso_cockroach_ers_pack_summary.json", summary)
    handoff = {
        "status": summary["status"],
        "claimable": 0.2782,
        "ENABLE": False,
        "summary_sha256": sum_sha,
        "hhso_blocker": hhso.get("blocker_code"),
        "ers_status": ers["status"],
        "ts_hk": now_hk(),
    }
    write_json(OUT / "cloud_hhso_cockroach_ers_pack_handoff.json", handoff)
    print(
        f"DONE pack={summary['status']} hhso={hhso.get('status')} ers={ers['status']}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
    raise SystemExit(0)

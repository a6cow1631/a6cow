"""CLI: MER v2 sealed A/B contrast + policy calibration."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.mer_sealed_contrast_v1 import (  # noqa: E402
    CLAIMABLE,
    build_mer_sealed_contrast_pack,
)
from a6port.market_edge_regulator import build_mer_sealed_smoke_pack  # noqa: E402

EVID = ROOT / "research" / "evidence" / "market_edge_regulator_contrast_2026_12_12"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    EVID.mkdir(parents=True, exist_ok=True)
    # Refresh v2 smoke under same family evidence tree
    smoke = build_mer_sealed_smoke_pack()
    pack = build_mer_sealed_contrast_pack(ROOT, calibrate=True)
    pack["sealed_at_utc"] = datetime.now(timezone.utc).isoformat()
    pack["mer_smoke_pass"] = bool(smoke.get("pass"))
    verd = pack["verdict"]
    summary = {
        "family": pack["family"],
        "code": pack["code"],
        "status": pack["status"],
        "pass": pack["pass"],
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "preserve_edge": pack["preserve_edge"],
        "optimize_edge": pack["optimize_edge"],
        "verdict_label": verd["label"],
        "equity_ratio": verd["equity_ratio"],
        "delta_max_mdd": verd["delta_max_mdd"],
        "delta_final_equity": verd["delta_final_equity"],
        "delta_path_day_rate": verd["delta_path_day_rate"],
        "false_shrink_rate": verd["false_shrink_rate"],
        "false_widen_rate": verd["false_widen_rate"],
        "score": verd["score"],
        "policy_id": pack["policy"]["policy_id"],
        "calibration_top": (pack.get("calibration") or {}).get("top_trials"),
        "arm_no_mer": {
            k: pack["arm_no_mer"][k]
            for k in (
                "final_equity",
                "max_mdd",
                "alive",
                "diagnostic_path_day_rate",
                "n_days",
            )
        },
        "arm_mer": {
            k: pack["arm_mer"][k]
            for k in (
                "final_equity",
                "max_mdd",
                "alive",
                "diagnostic_path_day_rate",
                "n_days",
                "edge_budget_mult_final",
                "false_shrink_rate",
                "false_widen_rate",
                "n_decisions",
            )
        },
        "accuracy": pack["accuracy"],
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "note": pack["note"],
    }
    for name, obj in (
        ("mer_v2_smoke_pack.json", smoke),
        ("mer_sealed_contrast_pack.json", pack),
        ("mer_sealed_contrast_summary.json", summary),
    ):
        p = EVID / name
        p.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (EVID / f"{name}.sha256").write_text(_sha(p) + "\n", encoding="utf-8")
    print(
        f"MERABX {verd['label']} pass={summary['pass']} "
        f"eqRatio={verd['equity_ratio']:.3f} dMDD={verd['delta_max_mdd']} "
        f"fs={verd['false_shrink_rate']:.3f} fw={verd['false_widen_rate']:.3f} "
        f"policy={summary['policy_id']} claimable_hold={CLAIMABLE*100:.4f}%/d lift=False"
    )
    return summary


if __name__ == "__main__":
    s = main()
    raise SystemExit(0 if s.get("pass") else 1)

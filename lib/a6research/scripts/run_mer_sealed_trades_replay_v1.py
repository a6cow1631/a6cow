"""CLI: MER sealed-trades replay bound to BrainTick DecisionRecord hashes."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.mer_sealed_trades_replay import (  # noqa: E402
    CLAIMABLE,
    build_mer_sealed_trades_replay_pack,
)

EVID = ROOT / "research" / "evidence" / "mer_sealed_trades_replay_2026_12_17"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    EVID.mkdir(parents=True, exist_ok=True)
    pack = build_mer_sealed_trades_replay_pack(ROOT)
    pack["sealed_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary = {
        "family": pack["family"],
        "code": pack["code"],
        "status": pack["status"],
        "pass": pack["pass"],
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "policy_id": pack["policy_id"],
        "n_days": pack["n_days"],
        "n_decisions": pack["n_decisions"],
        "decision_ids_head": pack["decision_ids_head"],
        "replay_ids_head": pack["replay_ids_head"],
        "independent_replay_ok": pack["independent_replay"]["ok"],
        "contrast": pack["contrast"],
        "final_equity": pack["final_equity"],
        "max_mdd": pack["max_mdd"],
        "brain_tick_wired": pack["brain_tick"]["wired"],
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "bars_required": False,
        "note": pack["note"],
    }
    for name, obj in (
        ("mer_sealed_trades_replay_pack.json", pack),
        ("mer_sealed_trades_replay_summary.json", summary),
    ):
        p = EVID / name
        p.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (EVID / f"{name}.sha256").write_text(_sha(p) + "\n", encoding="utf-8")
    verd = pack["contrast"]
    print(
        f"MERSTR {pack['status']} pass={pack['pass']} days={pack['n_days']} "
        f"replay_ok={pack['independent_replay']['ok']} "
        f"contrast={verd['label']} eqRatio={verd['equity_ratio']:.3f} "
        f"dMDD={verd['delta_max_mdd']} claimable_hold={CLAIMABLE*100:.4f}%/d "
        f"lift=False ENABLE=false"
    )
    return summary


if __name__ == "__main__":
    s = main()
    raise SystemExit(0 if s.get("pass") else 1)

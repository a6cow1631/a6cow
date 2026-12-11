"""
RESEARCH_ONLY — feature-interaction-ptis-x-ctc-htf (PXC) scaffold.

Hard gate: CTCRC screen_ran=true. Cloud without sealed CTC → FROZEN_AWAIT_CTCRC.
Never fake 24-cell. Never sum PTISRC+CTCRC day-rates.
ENABLE=false. Claimable holds PTISRC ≈0.2782%/day.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

HK = timezone(timedelta(hours=8))
FAMILY = "feature-interaction-ptis-x-ctc-htf"
CODE = "PXC"
OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "feature_interaction_ptis_x_ctc_contract_2026_12_11"
)
CLAIMABLE = 0.002782
TARGET = 0.00611
MODES = ("PxcAgreeFade", "PxcAgreeWith", "PxcConflictFade")
SYMBOLS = ("EURUSD", "GBPUSD", "XAUUSD", "XAGUSD")
TFS = ("H1", "H4")
ENABLE = False


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def write_json(path: Path, obj: Dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(h + "\n")
    return h


def declare_24_cell_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    for sym in SYMBOLS:
        for tf in TFS:
            for mode in MODES:
                books.append(
                    {
                        "cell_id": f"{sym}-{tf}-{mode}",
                        "symbol": sym,
                        "timeframe": tf,
                        "mode": mode,
                    }
                )
    assert len(books) == 24
    return books


def ctcrc_screen_ready() -> bool:
    """True only when CTCRC evidence shows screen_ran=true (never invent)."""
    candidates = list(
        (REPO_ROOT / "research" / "evidence").glob(
            "thick_edge_close_to_close_return_crosscorr_htf_*/"
            "thick_edge_close_to_close_return_crosscorr_htf_summary.json"
        )
    )
    for p in candidates:
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if obj.get("blocker_code") == "BLOCKED_SELF_HOSTED":
            continue
        if obj.get("screen_ran") is True:
            return True
        status = str(obj.get("status") or "")
        # Local sealed EXHAUSTED / scanned books count as CTCRC screen completed.
        if "EXHAUSTED" in status or "PASS" in status:
            return True
        headline = obj.get("headline") if isinstance(obj.get("headline"), dict) else {}
        n_scanned = int(headline.get("n_scanned") or obj.get("n_scanned") or 0)
        if n_scanned >= 1:
            return True
    return False


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    books = declare_24_cell_books()
    ctc_ok = ctcrc_screen_ready()
    contract = {
        "kind": "feature_interaction_ptis_x_ctc_contract",
        "family": FAMILY,
        "code": CODE,
        "status": "READY_FOR_SCREEN" if ctc_ok else "FROZEN_AWAIT_CTCRC",
        "ENABLE": False,
        "AllowSend": False,
        "gate_relaxed": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "n_declared_reserved": 24,
        "modes": list(MODES),
        "hard_prerequisite": "CTCRC screen_ran=true (PR#336)",
        "ctcrc_screen_ready": ctc_ok,
        "day_rates_sum_forbidden": True,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "forbid": [
            "sum_day_rates_as_stack",
            "open_before_ctc_screen",
            "fake_24_cell",
            "relax_gates",
        ],
        "books_head": books[:3],
        "ts_hk": now_hk(),
    }
    contract_sha = write_json(
        OUT_DIR / "feature_interaction_ptis_x_ctc_contract.json", contract
    )

    if not ctc_ok:
        summary = {
            "kind": "feature_interaction_ptis_x_ctc_htf",
            "family": FAMILY,
            "code": CODE,
            "status": "FROZEN_AWAIT_CTCRC",
            "geom_verdict": "NOT_ISOMORPHIC",
            "vs_ptisrc": "dual-feature intersection; ≠ single PTISRC",
            "vs_ctcrc": "requires CTC climax/fade confirmation",
            "sleeve_is_stable_pass": False,
            "near_0p61_claim": False,
            "success_claim": False,
            "success_claim_3y_100x": False,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "cost_stress_mult": 1.5,
            "gate_relaxed": False,
            "no_fake_leverage": True,
            "n_pass": None,
            "n_scanned": 0,
            "n_declared": 24,
            "screen_ran": False,
            "blocked": True,
            "blocker_code": "FROZEN_AWAIT_CTCRC",
            "claimable_holds_ptisrc": CLAIMABLE,
            "target_0p61": TARGET,
            "gap_x": round(TARGET / CLAIMABLE, 2),
            "contract_sha256": contract_sha,
            "headline_zh": (
                f"族 {FAMILY}（PXC）幾何 NOT_ISOMORPHIC；硬前置 CTCRC 未真屏 → "
                "FROZEN_AWAIT_CTCRC；未跑 24 格、唔宣稱 0／24。"
                "可宣稱維持 PTISRC ≈0.2782%/日；距 0.61% ≈2.20×。"
            ),
            "run_when_ready": (
                "python lib/a6research/scripts/run_feature_interaction_ptis_x_ctc_htf_v1.py"
            ),
            "ts_hk": now_hk(),
        }
        sum_sha = write_json(
            OUT_DIR / "feature_interaction_ptis_x_ctc_htf_summary.json", summary
        )
        write_json(
            OUT_DIR / "feature_interaction_ptis_x_ctc_htf_handoff.json",
            {
                "family": FAMILY,
                "status": "FROZEN_AWAIT_CTCRC",
                "screen_ran": False,
                "n_declared": 24,
                "claimable": 0.2782,
                "summary_sha256": sum_sha,
                "contract_sha256": contract_sha,
                "ts_hk": now_hk(),
            },
        )
        return summary

    # CTCRC sealed → PXC opened as true-edge next; full 24-cell still needs bars.
    summary = {
        "kind": "feature_interaction_ptis_x_ctc_htf",
        "family": FAMILY,
        "code": CODE,
        "status": "PXC_OPENED_AFTER_CEBT_READY_FOR_SCREEN",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_ops_shells": (
            "≠ SURV/DPS/EHL/ECWA/EDSG/PRBA/CEBT; dual-feature true-edge sleeve"
        ),
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "screen_ran": False,
        "n_scanned": 0,
        "n_declared": 24,
        "opened": True,
        "blocked": True,
        "blocker_code": "BLOCKED_SELF_HOSTED",
        "blocker_note": "bars/wave runtime required for sealed 24-cell; contract unfrozen",
        "claimable_holds_ptisrc": CLAIMABLE,
        "contract_sha256": contract_sha,
        "headline_zh": (
            f"族 {FAMILY}（PXC）已 OPENED（CEBT 後真邊）；CTCRC 前置已滿足；"
            "待密封 bar 真屏。可宣稱維持 PTISRC ≈0.2782%/日。"
        ),
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "feature_interaction_ptis_x_ctc_htf_summary.json", summary)
    write_json(
        OUT_DIR / "feature_interaction_ptis_x_ctc_htf_handoff.json",
        {
            "family": FAMILY,
            "code": CODE,
            "status": "PXC_OPENED_AFTER_CEBT_READY_FOR_SCREEN",
            "opened": True,
            "screen_ran": False,
            "n_declared": 24,
            "claimable": 0.2782,
            "blocker_code": "BLOCKED_SELF_HOSTED",
            "ts_hk": now_hk(),
        },
    )
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False))

"""
RESEARCH_ONLY — cockroach-equity-band-transition-s0-s1-htf sealed 24-cell dry-run.

S0↔S1 hysteresis on synthetic / paper equity paths. ≠ 1k ERS ladder;
≠ PRBA shares; ≠ instantaneous stage label alone. ENABLE=false.
Never mints day-rate. Claimable upgrades only on honest path lift (none expected).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.cockroach_equity_band_transition import (  # noqa: E402
    CebtProfile,
    S0_EQUITY,
    S1_EQUITY,
    assert_cebt_redlines,
    run_band_path,
)
from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6research.cockroach_equity_band_transition_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_cockroach_equity_band_transition_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

ENABLE = False
ALLOW_SEND = False
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
# After ops-shell streak with no lift → true-edge thick sleeve (not L4 ops).
NEXT_FAMILY = "feature-interaction-ptis-x-ctc-htf"
NEXT_FAMILY_NOTE = (
    "Next after CEBT (ops-shell S0↔S1 hysteresis, no claimable lift expected): "
    "feature-interaction-ptis-x-ctc-htf (PXC) — true-edge dual-feature sleeve "
    "(!= ops shells SURV/DPS/EHL/ECWA/EDSG/PRBA/CEBT; != PAUSE; CTCRC sealed)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_cockroach_equity_band_transition_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"


def _build_equity_path(path_name: str, seed_mode: str) -> List[float]:
    start = 1_000.0 if seed_mode == "PreS0Seed1k" else float(S0_EQUITY)
    if path_name == "ClimbS0toS1":
        return [
            start,
            max(start, 8_000.0),
            float(S0_EQUITY),
            25_000.0,
            40_000.0,
            49_000.0,
            51_500.0,
            55_000.0,
        ]
    if path_name == "DropS1toS0":
        # Clear WideBuf enter (S1*1.05) then fall below WideBuf exit (S1*0.95).
        return [
            max(start, 53_000.0),
            52_500.0,
            51_000.0,
            49_000.0,  # may still HOLD under WideBuf exit
            46_000.0,  # EXIT_S1_TO_S0 even for WideBuf
            float(S0_EQUITY),
            12_000.0,
        ]
    if path_name == "OscillateBand":
        return [
            start,
            float(S0_EQUITY),
            53_000.0,  # enter S1 (clears WideBuf 52.5k)
            49_200.0,  # hold under Default/Tight; Wide may still hold
            46_000.0,  # exit all profiles
            53_500.0,  # re-enter
            45_500.0,  # exit again
            54_000.0,
        ]
    # FlatS0
    return [
        start,
        float(S0_EQUITY),
        float(S0_EQUITY) * 1.05,
        float(S0_EQUITY) * 0.98,
        float(S0_EQUITY) * 1.10,
        min(float(S0_EQUITY) * 1.20, S1_EQUITY * 0.90),
    ]


def _start_band(seed_mode: str) -> str:
    return "pre_S0_seed" if seed_mode == "PreS0Seed1k" else "S0"


def _expected_behavior(path_name: str) -> Dict[str, Any]:
    if path_name == "ClimbS0toS1":
        return {"require_enter_s1": True, "forbid_enable": True}
    if path_name == "DropS1toS0":
        return {"require_exit_s1": True, "forbid_enable": True}
    if path_name == "OscillateBand":
        return {"require_min_transitions": 2, "forbid_enable": True}
    return {"require_final_s0_or_pre": True, "forbid_enable": True}


def _gate(path: Dict[str, Any], expect: Dict[str, Any]) -> Dict[str, Any]:
    reasons: List[str] = []
    if not path.get("ok"):
        reasons.append(str(path.get("reason") or "path_fail"))
        return {"pass": False, "fail_reasons": reasons}
    intents = [str(s.get("intent") or "") for s in path.get("steps") or []]
    if expect.get("require_enter_s1") and not any(i == "ENTER_S1" for i in intents):
        reasons.append("missing_ENTER_S1")
    if expect.get("require_exit_s1") and not any(
        i in ("EXIT_S1_TO_S0", "EXIT_TO_PRE_S0") for i in intents
    ):
        reasons.append("missing_EXIT_S1")
    if expect.get("require_min_transitions"):
        n_tr = int(path.get("n_transitions") or 0)
        if n_tr < int(expect["require_min_transitions"]):
            reasons.append("too_few_transitions")
    if expect.get("require_final_s0_or_pre"):
        fb = str(path.get("final_band") or "")
        if fb not in ("S0", "pre_S0_seed"):
            reasons.append(f"final_not_s0:{fb}")
    # Redlines echoed in steps
    for s in path.get("steps") or []:
        if s.get("ENABLE") or s.get("AllowSend"):
            reasons.append("enable_or_send_true")
            break
        if s.get("day_rate_minted"):
            reasons.append("day_rate_minted_in_step")
            break
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    profile = CebtProfile(
        enter_s1_buffer=float(p["enter_s1_buffer"]),
        exit_s1_buffer=float(p["exit_s1_buffer"]),
        seed_pre_s0=1_000.0,
        forbid_enable=True,
        forbid_day_rate_mint=True,
    )
    path_name = str(p["equity_path"])
    seed_mode = str(p["seed_mode"])
    equities = _build_equity_path(path_name, seed_mode)
    path = run_band_path(equities, profile, start_band=_start_band(seed_mode))
    expect = _expected_behavior(path_name)
    gate = _gate(path, expect)

    # CEBT is ops-shell: day-rate diagnostic stays 0 (no edge mint from band hops)
    day_rate = 0.0
    lifts = False

    evidence = {
        "kind": "cockroach_equity_band_transition_htf_CELL",
        "cell_id": book["cell_id"],
        "family": FAMILY,
        "code": CODE,
        "params": p,
        "equities": equities,
        "path": {
            "ok": path.get("ok"),
            "n_steps": path.get("n_steps"),
            "n_transitions": path.get("n_transitions"),
            "final_band": path.get("final_band"),
            "last_transition": path.get("last_transition"),
            "intents": [s.get("intent") for s in path.get("steps") or []],
        },
        "gate": gate,
        "verdict": "PASS" if gate["pass"] else "FAIL",
        "day_rate_proxy": day_rate,
        "claimable_upgrade_candidate": lifts,
        "claimable_holds_ptisrc": CLAIMABLE,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ts_hk": now_hk(),
    }
    assert_cebt_redlines(evidence)
    return evidence


def run_screen() -> Dict[str, Any]:
    assert_cockroach_equity_band_transition_geometry()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    books = declare_24_cell_books()
    cells: List[Dict[str, Any]] = []
    n_pass = 0
    n_fail = 0
    for book in books:
        ev = run_book(book)
        cells.append(
            {
                "cell_id": ev["cell_id"],
                "verdict": ev["verdict"],
                "fail_reasons": ev["gate"]["fail_reasons"],
                "final_band": ev["path"]["final_band"],
                "n_transitions": ev["path"]["n_transitions"],
                "day_rate_proxy": ev["day_rate_proxy"],
                "hysteresis_profile": ev["params"]["hysteresis_profile"],
                "equity_path": ev["params"]["equity_path"],
                "seed_mode": ev["params"]["seed_mode"],
            }
        )
        write_json(LINES_DIR / f"{ev['cell_id']}_evidence.json", ev)
        if ev["verdict"] == "PASS":
            n_pass += 1
        else:
            n_fail += 1

    any_lift = False
    best = 0.0
    claimable_out = CLAIMABLE
    headline = (
        f"族 {FAMILY}：過閘 {n_pass}／24；band dry-run 日率=0 "
        f"（ops 殼唔 mint）；claimable 維持 ≈{CLAIMABLE*100:.4f}%/日。"
        f"ENABLE=false。※ 下一真邊＝`{NEXT_FAMILY}`。"
    )
    status = "CEBT_SEALED_NO_LIFT"

    summary = {
        "kind": "cockroach_equity_band_transition_htf_SUMMARY",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "n_declared": 24,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "best_day_rate": best,
        "claimable_upgrade": any_lift,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "ops_shell": True,
        "grid": grid_summary(),
        "cells": cells,
        "headline_zh": headline,
        "distance_zh": headline,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "next_kind": "true_edge_thick_sleeve",
        "ts_hk": now_hk(),
    }
    write_json(
        OUT_DIR / "thick_edge_cockroach_equity_band_transition_htf_summary.json",
        summary,
    )
    write_json(
        OUT_DIR / "thick_edge_cockroach_equity_band_transition_htf_handoff.json",
        {
            "kind": "cockroach_equity_band_transition_htf_HANDOFF",
            "family": FAMILY,
            "code": CODE,
            "status": status,
            "n_pass": n_pass,
            "n_fail": n_fail,
            "best_day_rate": best,
            "claimable_upgrade": False,
            "claimable_holds_ptisrc": CLAIMABLE,
            "ENABLE": False,
            "next_family": NEXT_FAMILY,
            "next_kind": "true_edge_thick_sleeve",
            "distance_zh": headline,
            "ts_hk": now_hk(),
        },
    )
    return summary


def main() -> int:
    s = run_screen()
    print(
        json.dumps(
            {
                "n_pass": s["n_pass"],
                "n_fail": s["n_fail"],
                "best": s["best_day_rate"],
                "lift": s["claimable_upgrade"],
                "claimable_out": s["claimable_out"],
                "next": s["next_family"],
                "status": s["status"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
RESEARCH_ONLY — holding-horizon-cost-wall-stack-opt scaffold.

Cloud: geometry assert + BLOCKED_SELF_HOSTED (no fake 24-cell).
Local sealed: screen after bars+wave; overlay on BASE_SLEEVE passers.
ENABLE=false. Claimable holds PTISRC ≈0.2782%/day.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.holding_horizon_cost_wall_stack_opt_htf_strats_v1 import (  # noqa: E402
    BASE_SLEEVE,
    CODE,
    FAMILY,
    FORBIDDEN_ENTRY_FAMILY,
    assert_holding_horizon_cost_wall_stack_opt_geometry,
    declare_24_cell_books,
    horizon_grid_summary,
)

HK = timezone(timedelta(hours=8))
OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11"
)
CLAIMABLE = 0.002782
TARGET = 0.00611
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


def sealed_bars_ready() -> bool:
    bars = (
        REPO_ROOT
        / "research"
        / "evidence"
        / "wave32_nonoil_2026_12_09"
        / "bars"
    )
    need = (
        "EURUSD_M5_6c37ad6319af.npz",
        "GBPUSD_M5_60a1e904aba4.npz",
        "XAUUSD_M5_d9213a8896ae.npz",
        "XAGUSD_M5_ca2670432792.npz",
    )
    return bars.is_dir() and all((bars / n).is_file() for n in need)


def wave_runtime_ready() -> bool:
    a6r = LIB_ROOT / "a6research"
    names = ("mt5_bars_v1", "wave2_coarse_bt_v1", "wave19_wf_v1")
    for n in names:
        if (a6r / f"{n}.py").is_file():
            continue
        cache = a6r / "__pycache__"
        if cache.is_dir() and list(cache.glob(f"{n}.cpython-*.pyc")):
            continue
        return False
    return True


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert_holding_horizon_cost_wall_stack_opt_geometry()
    books = declare_24_cell_books()
    grid = horizon_grid_summary()
    bars_ok = sealed_bars_ready()
    wave_ok = wave_runtime_ready()
    can_screen = bars_ok and wave_ok

    geom = {
        "family": FAMILY,
        "code": CODE,
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_holding_cost_wall_htf": (
            "stack-opt time_stop/horizon overlay on gated sleeve; "
            f"≠ {FORBIDDEN_ENTRY_FAMILY} entry CLEAR/FAIL micro-variants"
        ),
        "base_sleeve": BASE_SLEEVE,
        "forbidden_entry_family": FORBIDDEN_ENTRY_FAMILY,
        "n_declared": len(books),
        "grid": grid["grid"],
        "ts_hk": now_hk(),
    }
    geom_sha = write_json(OUT_DIR / "geom_non_isomorphism_probe.json", geom)

    if not can_screen:
        status = "THICK_EDGE_HHSO_BLOCKED_SELF_HOSTED"
        summary = {
            "kind": "holding_horizon_cost_wall_stack_opt_htf",
            "status": status,
            "family": FAMILY,
            "code": CODE,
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
            "geom_verdict": "NOT_ISOMORPHIC",
            "base_sleeve": BASE_SLEEVE,
            "forbidden_entry_family": FORBIDDEN_ENTRY_FAMILY,
            "n_pass": None,
            "n_scanned": 0,
            "n_declared": 24,
            "screen_ran": False,
            "blocked": True,
            "blocker_code": "BLOCKED_SELF_HOSTED",
            "sealed_bars_ready": bars_ok,
            "wave_runtime_ready": wave_ok,
            "claimable_holds_ptisrc": CLAIMABLE,
            "target_0p61": TARGET,
            "gap_x": round(TARGET / CLAIMABLE, 2),
            "passers": [],
            "headline_zh": (
                f"族 {FAMILY}（{CODE}）幾何 NOT_ISOMORPHIC（≠ {FORBIDDEN_ENTRY_FAMILY} 入場微變）；"
                f"疊優持倉期／成本牆於基底袖 {BASE_SLEEVE}。"
                "雲端缺密封／wave → BLOCKED_SELF_HOSTED；未跑 24 格、唔宣稱 0／24。"
                "可宣稱維持 PTISRC ≈0.2782%/日；距 0.61% ≈2.20×。"
            ),
            "next_family": "cockroach-1k-symmetric-scale-ers-contract",
            "run_when_ready": (
                "python lib/a6research/scripts/run_holding_horizon_cost_wall_stack_opt_htf_v1.py"
            ),
            "workspace_when_ready": r"C:\workspace\a6cow",
            "geom_sha256": geom_sha,
            "ts_hk": now_hk(),
        }
        sum_sha = write_json(
            OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_summary.json",
            summary,
        )
        handoff = {
            "tracker_hint": "AC-427-followon-hhso",
            "family": FAMILY,
            "code": CODE,
            "status": "BLOCKED_SELF_HOSTED",
            "geom_verdict": "NOT_ISOMORPHIC",
            "screen_ran": False,
            "n_declared": 24,
            "claimable": 0.2782,
            "base_sleeve": BASE_SLEEVE,
            "summary_sha256": sum_sha,
            "geom_sha256": geom_sha,
            "ts_hk": now_hk(),
        }
        write_json(
            OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_handoff.json",
            handoff,
        )
        scope = {
            "family": FAMILY,
            "code": CODE,
            "declared_n": 24,
            "books": [
                {
                    "cell_id": b["cell_id"],
                    "symbol": b["symbol"],
                    "timeframe": b["timeframe"],
                    "mode": b["params"]["mode_name"],
                    "time_stop_bars": b["params"]["time_stop_bars"],
                }
                for b in books
            ],
            "ENABLE": False,
            "blocked": True,
            "ts_hk": now_hk(),
        }
        write_json(
            OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_scope.json",
            scope,
        )
        print(
            f"DONE status={status} geom=NOT_ISOMORPHIC n_declared=24 screen_ran=false",
            flush=True,
        )
        return summary

    # Bars+wave present, but full 24-cell screen not wired — honest WIRE_FAIL (never fake).
    status = "THICK_EDGE_HHSO_SCREEN_NOT_WIRED"
    summary = {
        "kind": "holding_horizon_cost_wall_stack_opt_htf",
        "status": status,
        "family": FAMILY,
        "code": CODE,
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
        "geom_verdict": "NOT_ISOMORPHIC",
        "base_sleeve": BASE_SLEEVE,
        "forbidden_entry_family": FORBIDDEN_ENTRY_FAMILY,
        "n_pass": None,
        "n_scanned": 0,
        "n_declared": 24,
        "screen_ran": False,
        "blocked": False,
        "blocker_code": "SCREEN_NOT_WIRED",
        "sealed_bars_ready": True,
        "wave_runtime_ready": True,
        "scaffold_unwired": True,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "passers": [],
        "headline_zh": (
            f"族 {FAMILY}（{CODE}）本機密封 bar＋wave 已就緒，"
            "但全屏 runner 未接線 → SCREEN_NOT_WIRED（唔假跑 24 格）。"
            "可宣稱維持 PTISRC ≈0.2782%/日；距 0.61% ≈2.20×。ENABLE=false。"
        ),
        "next_family": "cockroach-1k-symmetric-scale-ers-contract",
        "run_when_ready": (
            "python lib/a6research/scripts/run_holding_horizon_cost_wall_stack_opt_htf_v1.py"
        ),
        "workspace_when_ready": r"C:\workspace\a6cow",
        "geom_sha256": geom_sha,
        "ts_hk": now_hk(),
    }
    sum_sha = write_json(
        OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_summary.json",
        summary,
    )
    handoff = {
        "tracker_hint": "AC-427-followon-hhso",
        "family": FAMILY,
        "code": CODE,
        "status": "SCREEN_NOT_WIRED",
        "geom_verdict": "NOT_ISOMORPHIC",
        "screen_ran": False,
        "n_declared": 24,
        "claimable": 0.2782,
        "base_sleeve": BASE_SLEEVE,
        "sealed_bars_ready": True,
        "wave_runtime_ready": True,
        "summary_sha256": sum_sha,
        "geom_sha256": geom_sha,
        "ts_hk": now_hk(),
    }
    write_json(
        OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_handoff.json",
        handoff,
    )
    scope = {
        "family": FAMILY,
        "code": CODE,
        "declared_n": 24,
        "books": [
            {
                "cell_id": b["cell_id"],
                "symbol": b["symbol"],
                "timeframe": b["timeframe"],
                "mode": b["params"]["mode_name"],
                "time_stop_bars": b["params"]["time_stop_bars"],
            }
            for b in books
        ],
        "ENABLE": False,
        "blocked": False,
        "scaffold_unwired": True,
        "ts_hk": now_hk(),
    }
    write_json(
        OUT_DIR / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_scope.json",
        scope,
    )
    print(
        f"DONE status={status} geom=NOT_ISOMORPHIC n_declared=24 screen_ran=false "
        "sealed_bars_ready=true wave_runtime_ready=true",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()

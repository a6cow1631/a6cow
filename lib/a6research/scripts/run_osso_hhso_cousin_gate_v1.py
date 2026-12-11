"""Local OSSO: corr-gate sealed HHSO passers (cousin drop). ENABLE=false.

Does NOT mint / upgrade claimable day-rate. Weights sum to 1.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.orthogonal_sleeve_stack_opt import (  # noqa: E402
    CODE,
    CORR_MAX,
    FAMILY,
    SleeveSeries,
    assert_osso_redlines,
    corr_gated_weights,
    pairwise_corr_matrix,
)
from a6research.wave23_er_push_v1 import write_json  # noqa: E402

HK = timezone(timedelta(hours=8))
HHSO_DIR = (
    ROOT
    / "research"
    / "evidence"
    / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11"
)
OUT_DIR = ROOT / "research" / "evidence" / "orthogonal_sleeve_stack_opt_2026_12_11"
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def daily_from_trades(trades: List[Dict[str, Any]]) -> Tuple[List[str], List[float]]:
    by: Dict[str, float] = defaultdict(float)
    for t in trades:
        d = t.get("exit_day") or t.get("day") or t.get("exit_ymd")
        if d is None and t.get("exit_ts") is not None:
            d = datetime.utcfromtimestamp(int(t["exit_ts"])).strftime("%Y-%m-%d")
        if d is None and t.get("exit_time") is not None:
            d = datetime.utcfromtimestamp(int(t["exit_time"])).strftime("%Y-%m-%d")
        r = float(t.get("r_net_stress") or t.get("r_net") or t.get("r") or 0.0)
        if d is not None:
            by[str(d)] += r
    keys = sorted(by)
    return keys, [by[k] for k in keys]


def load_hhso_passers() -> List[Tuple[str, Dict[str, float]]]:
    rows: List[Tuple[str, Dict[str, float]]] = []
    for p in sorted(HHSO_DIR.glob("cand_*_trades.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        keys, series = daily_from_trades(obj.get("trades") or [])
        rows.append((str(obj["sleeve_id"]), dict(zip(keys, series))))
    return rows


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_hhso_passers()
    if not rows:
        raise SystemExit("no HHSO passer trade packs found")
    all_days = sorted(set().union(*(set(mp) for _, mp in rows)))
    sleeves = [
        SleeveSeries(
            sleeve_id=sid,
            kind="research",
            daily_r=tuple(float(mp.get(d, 0.0)) for d in all_days),
        )
        for sid, mp in rows
    ]
    corr = pairwise_corr_matrix(sleeves)
    gated = corr_gated_weights(sleeves)
    pack: Dict[str, Any] = {
        "kind": "orthogonal_sleeve_stack_optimizer",
        "family": FAMILY,
        "code": CODE,
        "status": "OSSO_LOCAL_HHSO_COUSIN_GATE",
        "geom_verdict": "NOT_ISOMORPHIC",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": True,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "stacked_day_rate_claim": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": False,
        "target_0p61": TARGET_DAILY_100X,
        "gap_x": round(TARGET_DAILY_100X / CLAIMABLE, 2),
        "corr_max": CORR_MAX,
        "n_input_sleeves": len(sleeves),
        "n_kept": len(gated.get("kept") or []),
        "n_dropped": len(gated.get("dropped") or []),
        "aligned_days": len(all_days),
        "corr_matrix": corr,
        "gated": gated,
        "source_hhso_dir": str(HHSO_DIR),
        "headline_zh": (
            f"OSSO 本機對 HHSO 3 過閘袖做 corr_max={CORR_MAX} 表親閘："
            f"kept={len(gated.get('kept') or [])}／input={len(sleeves)}；"
            "唔升級 claimable（維持 PTISRC ≈0.2782%/日）；ENABLE=false。"
        ),
        "next_family": "pass-below-sleeve-reweight-survivability-htf",
        "ts_hk": now_hk(),
    }
    assert_osso_redlines(pack)
    write_json(OUT_DIR / "orthogonal_sleeve_stack_opt_hhso_cousin_gate.json", pack)
    write_json(
        OUT_DIR / "orthogonal_sleeve_stack_opt_hhso_cousin_gate_handoff.json",
        {
            "status": pack["status"],
            "family": FAMILY,
            "code": CODE,
            "n_kept": pack["n_kept"],
            "n_input": pack["n_input_sleeves"],
            "claimable_upgraded": False,
            "claimable": 0.2782,
            "next_family": pack["next_family"],
            "ts_hk": now_hk(),
        },
    )
    print(
        f"DONE status={pack['status']} kept={pack['n_kept']}/{pack['n_input_sleeves']} "
        f"claimable_upgraded=false",
        flush=True,
    )
    return pack


if __name__ == "__main__":
    main()

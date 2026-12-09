#!/usr/bin/env python3
"""Wave24 second-pass: discrete variants for near-miss UKOIL/EURCHF (AC-117)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402
from a6research.wave24_local_edge_wf_v1 import (  # noqa: E402
    BAR_COUNT,
    OUT_DIR,
    W19_BARS,
    now_hk,
    patch_a6cost_and_bars,
    probe_live_costs,
    register_candidates,
    run_one,
    write_json,
)

EXTRA = [
    {
        "symbol": "UKOIL",
        "cell_id": "UKOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS96-RR2p5",
        "role": "adapt",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "both",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 96,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "UKOIL TS96 mirror of USOIL passer variant",
    },
    {
        "symbol": "UKOIL",
        "cell_id": "UKOIL-UKFIX-LONG-N12-LONG-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "xag_ukfix_both_n12_long_nyshort_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "fix_side_mode": "long",
            "comex_side_mode": "long",
            "ny_side_mode": "short",
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "fix_geometry": ([13, 14], [15], [16]),
            "comex_geometries": [([8, 9, 10, 11], [12], [13])],
            "ny_geometries": [([14, 15, 16], [17], [18])],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "UKOIL long-only fix prune",
    },
    {
        "symbol": "EURCHF",
        "cell_id": "EURCHF-FRANK-LOND-LONG-NYSHORT-K0-TS96-RR2p5",
        "role": "adapt",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 96,
            "rr_overlay": 2.5,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURCHF near-miss TS96",
    },
    {
        "symbol": "EURCHF",
        "cell_id": "EURCHF-FRANK-LOND-LONG-NYSHORT-K0-TS72-RR3",
        "role": "adapt",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 3.0,
            "morning_side_mode": "long",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURCHF near-miss RR3",
    },
    {
        "symbol": "EURCHF",
        "cell_id": "EURCHF-FRANK-LOND-BOTH-NYSHORT-K0-TS72-RR2p5",
        "role": "adapt",
        "runner": "gbp_frank_lond_long_ny_short_k0",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "morning_side_mode": "both",
            "ny_side_mode": "short",
            "morning_sessions": ["FRANK", "LOND"],
            "ny_geometries": [
                ([8, 9, 10, 11], [12], [13]),
                ([14, 15, 16], [17], [18]),
            ],
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "EURCHF morning both-side",
    },
]


def main() -> dict:
    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    syms = sorted({b["symbol"] for b in EXTRA})
    cost = probe_live_costs(syms)
    patch_a6cost_and_bars(cost, mb)
    hid = register_candidates(w19, EXTRA)
    ebars, _ = mb.get_bars(
        "EURUSD",
        cache_dir=W19_BARS,
        prefer_cache=True,
        count=BAR_COUNT,
        timeframe="M5",
    )
    eur_atr = float(w19.atr_median(ebars))
    rows = []
    for book in EXTRA:
        print("RUN", book["cell_id"], "...")
        row = run_one(
            w19=w19,
            mb=mb,
            book=book,
            hid=hid[book["cell_id"]],
            eur_atr=eur_atr,
            bars_sha=None,
        )
        rows.append(row)
        print(
            f"  {'PASS' if row['pass'] else 'FAIL'} n_is={row['n_is']} "
            f"e_is={row['e_r_is']:.4f} e_oos={row['e_r_oos']:.4f} reason={row.get('fail_reason')}"
        )
    out = {
        "ts_hk": now_hk(),
        "ENABLE": False,
        "AllowSend": False,
        "RESEARCH_ONLY": True,
        "note": "Wave24 second-pass near-miss discrete variants",
        "results": rows,
        "passers": [r for r in rows if r.get("pass")],
    }
    write_json(OUT_DIR / "wave24_second_pass_near_miss.json", out)
    print("passers", len(out["passers"]))
    return out


if __name__ == "__main__":
    main()

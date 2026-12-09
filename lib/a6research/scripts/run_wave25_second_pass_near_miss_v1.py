#!/usr/bin/env python3
"""Wave25 second-pass: discrete near-miss variants (USOIL MEANREV / USTEC ORB)."""
from __future__ import annotations

import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "a6research" / "scripts"))

from a6research.wave25_local_alpha_wf_v1 import (  # noqa: E402
    OUT_DIR,
    BOOKS,
    HARD_N_IS,
    COST_STRESS_MULT,
    BAR_COUNT,
    BARS_DIR,
    W20_BARS,
    W19_BARS,
    W23_BARS,
    register_candidates,
    run_one,
    write_json,
    now_hk,
    patch_usoil_cost_overlay,
)
from a6research.wave25_family_strats_v1 import register_wave25_runners  # noqa: E402
from _wave23_bootstrap import bootstrap  # noqa: E402

NEAR_MISS_BOOKS = [
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        "family": "atr-band-meanrev",
        "role": "second_pass",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 2.0,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12, 13],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Near-miss2: USOIL LOND meanrev z=2 TS72 RR2.5",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-MEANREV-LOND-Z1p5-M96-TS48-RR2",
        "family": "atr-band-meanrev",
        "role": "second_pass",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 96,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "both",
            "signal_hours": [8, 9, 10, 11, 12, 13],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Near-miss2: USOIL LOND meanrev mid96",
    },
    {
        "symbol": "USOIL",
        "cell_id": "USOIL-MEANREV-LOND-Z1p5-M48-TS48-LONG",
        "family": "atr-band-meanrev",
        "role": "second_pass",
        "runner": "atr_band_meanrev",
        "prefer_cache": "wave23",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "mid_len": 48,
            "z_k": 1.5,
            "stop_atr_mult": 1.0,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 48,
            "rr_overlay": 2.0,
            "side_mode": "long",
            "signal_hours": [8, 9, 10, 11, 12, 13],
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": "Near-miss2: USOIL LOND meanrev long-only",
    },
    {
        "symbol": "USTEC",
        "cell_id": "USTEC-ORB-NY-LONG-N6-TS72-RR2p5",
        "family": "session-orb-continuation",
        "role": "second_pass",
        "runner": "session_orb_continuation",
        "prefer_cache": "wave20",
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "side_mode": "long",
            "orb_hours": [14, 15],
            "entry_hours": [15, 16, 17, 18],
            "orb_bars": 6,
            "stop_rule": "ATR_MATCHED_THEN_RR_2p5",
        },
        "hypothesis": "Near-miss2: USTEC NY ORB long-only TS72",
    },
]


def main() -> dict:
    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])
    patch_usoil_cost_overlay(mb)
    hid_map = register_candidates(w19, NEAR_MISS_BOOKS)
    eur_cache = W20_BARS if W20_BARS.is_dir() else W19_BARS
    ebars, _ = mb.get_bars(
        "EURUSD", cache_dir=eur_cache, prefer_cache=True, count=BAR_COUNT, timeframe="M5"
    )
    eur_atr = float(w19.atr_median(ebars))
    rows = []
    for book in NEAR_MISS_BOOKS:
        print("RUN2", book["cell_id"], "...")
        row = run_one(w19=w19, mb=mb, book=book, hid=hid_map[book["cell_id"]], eur_atr=eur_atr)
        rows.append(row)
        print(
            f"  {'PASS' if row['pass'] else 'FAIL'} n_is={row['n_is']} "
            f"e_is={row['e_r_is']:.4f} e_oos={row['e_r_oos']:.4f} reason={row.get('fail_reason')}"
        )
    passers = [r for r in rows if r.get("pass")]
    payload = {
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "kind": "WAVE25_SECOND_PASS_NEAR_MISS",
        "hard_gate": f"n_is>={HARD_N_IS} AND e_is>0 AND e_oos>0 @cost×{COST_STRESS_MULT}",
        "rows": rows,
        "passers": passers,
        "n_passers": len(passers),
    }
    path = OUT_DIR / "wave25_second_pass_near_miss.json"
    sha = write_json(path, payload)

    # Merge into handoff if present
    handoff_path = OUT_DIR / "wave25_alpha_handoff.json"
    if handoff_path.is_file() and passers:
        import json

        handoff = json.loads(handoff_path.read_text(encoding="utf-8"))
        handoff["candidates"] = list(handoff.get("candidates") or []) + rows
        existing_passers = list(handoff.get("passers") or [])
        existing_nf = list(handoff.get("new_family_passers") or [])
        for p in passers:
            existing_passers.append(p)
            existing_nf.append(p)
        handoff["passers"] = existing_passers
        handoff["new_family_passers"] = existing_nf
        handoff["summary"]["n_passers"] = len(existing_passers)
        handoff["summary"]["n_new_family_passers"] = len(existing_nf)
        handoff["summary"]["passer_cell_ids"] = [p["cell_id"] for p in existing_passers]
        handoff["summary"]["new_family_passer_cell_ids"] = [p["cell_id"] for p in existing_nf]
        handoff["second_pass"] = {"path": str(path), "sha256": sha, "n_passers": len(passers)}
        write_json(handoff_path, handoff)
        print("HANDOFF updated with second-pass passers", len(passers))
    else:
        print("second_pass done; passers", len(passers), "sha", sha[:16])
    return payload


if __name__ == "__main__":
    main()

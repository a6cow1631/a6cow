"""
RESEARCH_ONLY — Wave32 second-pass discrete variants on non-oil near-misses.

First pass: 0/42 passers. Closest:
  - UKOIL MEANREV LOND z2: IS≈−0.019 / OOS≈+0.049
  - US500 MEANREV NY z2:   IS≈−0.007 / OOS≈+0.056
  - JP225 MEANREV ASIA z2: IS≈−0.165 / OOS≈+0.173
  - UKOIL/BTC/XAU: IS+ OOS− flips

Discrete books only (no continuous grid). USOIL excluded.
ENABLE=false. Expectation ≠ guarantee.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave32_nonoil_wf_v1 import (  # noqa: E402
    BARS_DIR,
    HARD_N_IS,
    LINES_DIR,
    OUT_DIR,
    _mr,
    _orb,
    now_hk,
    patch_a6cost_and_bars,
    probe_live_costs,
    register_candidates,
    run_one,
    write_json,
)
from a6research.wave25_family_strats_v1 import register_wave25_runners  # noqa: E402
from _wave23_bootstrap import bootstrap  # noqa: E402

SECOND_PASS_PATH = OUT_DIR / "wave32_second_pass_near_miss.json"
BAR_COUNT = 100_000

# Discrete near-miss follow-ups — still non-USOIL only
BOOKS: List[Dict[str, Any]] = [
    # UKOIL meanrev — IS barely negative; try z/TS/mid/side flips
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave24",
        hyp="UKOIL LOND meanrev z1.5 TS72 (near-miss soften z)",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z2-M96-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        mid_len=96,
        ts=72,
        rr=2.5,
        cache="wave24",
        hyp="UKOIL LOND meanrev z2 M96",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z2p5-M48-TS96-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.5,
        ts=96,
        rr=2.5,
        cache="wave24",
        hyp="UKOIL LOND meanrev z2.5 TS96",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z2-M48-TS72-RR2p5-LONG",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        side_mode="long",
        cache="wave24",
        hyp="UKOIL LOND meanrev long-only",
    ),
    _mr(
        "UKOIL",
        "UKOIL-MEANREV-LOND-Z2-M48-TS48-RR2",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=48,
        rr=2.0,
        cache="wave24",
        hyp="UKOIL LOND meanrev shorter hold",
    ),
    # US500 — IS≈0
    _mr(
        "US500",
        "US500-MEANREV-NY-Z1p5-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "US500",
        "US500-MEANREV-NY-Z2-M96-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        mid_len=96,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "US500",
        "US500-MEANREV-NY-Z2-M48-TS96-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=96,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "US500",
        "US500-MEANREV-NY-Z2-M48-TS72-RR2p5-LONG",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        side_mode="long",
        cache="wave23",
    ),
    # JP225 — OOS strong / IS weak
    _mr(
        "JP225",
        "JP225-MEANREV-ASIA-Z1p5-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "JP225",
        "JP225-MEANREV-ASIA-Z2-M96-TS48-RR2",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        mid_len=96,
        ts=48,
        rr=2.0,
        cache="wave23",
    ),
    _mr(
        "JP225",
        "JP225-MEANREV-ASIA-Z2-M48-TS96-RR2p5-LONG",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=96,
        rr=2.5,
        side_mode="long",
        cache="wave23",
    ),
    _orb(
        "JP225",
        "JP225-ORB-ASIA-LONG-N6-TS96-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4, 5],
        side_mode="long",
        ts=96,
        cache="wave23",
        hyp="JP225 Asia ORB long-only TS96 (ORB near-zero IS)",
    ),
    # XAUUSD IS+ OOS− — try NY / z / TS
    _mr(
        "XAUUSD",
        "XAUUSD-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _mr(
        "XAUUSD",
        "XAUUSD-MEANREV-LOND-Z1p5-M96-TS48-RR2",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        mid_len=96,
        ts=48,
        rr=2.0,
        cache="wave25",
    ),
    # US30 OOS tiny +
    _mr(
        "US30",
        "US30-MEANREV-NY-Z1p5-M48-TS96-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=1.5,
        ts=96,
        rr=2.5,
        cache="wave25",
    ),
    _mr(
        "US30",
        "US30-MEANREV-NY-Z2-M96-TS72-RR2p5-LONG",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        mid_len=96,
        ts=72,
        rr=2.5,
        side_mode="long",
        cache="wave25",
    ),
    # Extra new market: DE40 / NZD not in first pass
    _orb(
        "DE40",
        "DE40-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="auto",
        hyp="DE40 London ORB (new market first measure)",
    ),
    _mr(
        "DE40",
        "DE40-MEANREV-LOND-Z2-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="auto",
    ),
    _mr(
        "NZDUSD",
        "NZDUSD-MEANREV-ASIA-Z2-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
]


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    BARS_DIR.mkdir(parents=True, exist_ok=True)

    if any(b["symbol"] == "USOIL" for b in BOOKS):
        raise SystemExit("second pass must exclude USOIL")

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])

    symbols = sorted({b["symbol"] for b in BOOKS})
    cost_by_key = probe_live_costs(symbols)
    patch_a6cost_and_bars(cost_by_key, mb)
    hid_map = register_candidates(w19, BOOKS)

    from a6research.wave32_nonoil_wf_v1 import W25_BARS, W20_BARS, W19_BARS

    eur_cache = W25_BARS if W25_BARS.is_dir() else (W20_BARS if W20_BARS.is_dir() else W19_BARS)
    ebars, _ = mb.get_bars(
        "EURUSD", cache_dir=eur_cache, prefer_cache=True, count=BAR_COUNT, timeframe="M5"
    )
    eur_atr = float(w19.atr_median(ebars))

    candidates: List[Dict[str, Any]] = []
    for book in BOOKS:
        print("RUN2", book["cell_id"], "...")
        row = run_one(w19=w19, mb=mb, book=book, hid=hid_map[book["cell_id"]], eur_atr=eur_atr)
        candidates.append(row)
        status = "PASS" if row["pass"] else "FAIL"
        print(
            f"  {status} n_is={row['n_is']} e_is={row['e_r_is']:.4f} "
            f"e_oos={row['e_r_oos']:.4f} reason={row.get('fail_reason')}"
        )

    passers = [c for c in candidates if c.get("pass")]
    payload = {
        "tag": "WAVE32_SECOND_PASS_NEAR_MISS",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "n_books": len(BOOKS),
        "n_passers": len(passers),
        "passers": passers,
        "candidates": candidates,
        "hard_n_is": HARD_N_IS,
        "note": "Discrete near-miss + DE40/NZD; still non-USOIL; coarse WF ≠ sealed",
    }
    write_json(SECOND_PASS_PATH, payload)

    # Merge passers into primary handoff if any
    handoff_path = OUT_DIR / "wave32_nonoil_handoff.json"
    if handoff_path.is_file() and passers:
        import json

        h = json.loads(handoff_path.read_text(encoding="utf-8"))
        existing = {p["cell_id"]: p for p in (h.get("passers") or [])}
        for p in passers:
            existing[p["cell_id"]] = p
        merged = list(existing.values())
        h["passers"] = merged
        h["n_passers"] = len(merged)
        h["non_oil_edge_status"] = "MEASURED_PASSERS"
        h["second_pass"] = {
            "n_books": len(BOOKS),
            "n_passers": len(passers),
            "path": str(SECOND_PASS_PATH),
        }
        h["summary"]["n_passers"] = len(merged)
        h["summary"]["best_passer"] = max(merged, key=lambda x: float(x["e_r_oos"]))
        h["ts_hk"] = now_hk()
        write_json(handoff_path, h)
        print(f"MERGED passers into handoff n={len(merged)}")

    print(f"DONE2 passers={len(passers)}/{len(candidates)} ENABLE=false")
    return payload


if __name__ == "__main__":
    main()

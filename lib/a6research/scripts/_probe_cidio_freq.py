"""Structural freq probe for cross-idio knobs (NOT OOS tuning)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "lib"))

from a6research.wave33_is_stable_v1 import resolve_cache  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.cross_idio_htf_strats_v1 import (  # noqa: E402
    CIDIO_MIN_H1,
    CIDIO_PEER,
    IDIO_FLOOR,
    LOOK_H1,
    Z_HI,
    align_ref_closes,
    clear_ref_cache,
    compute_idio_z_abs_level,
    is_idio_arm,
    set_ref_bars,
)


def _load_m5(symbol: str):
    cache = resolve_cache(symbol, "wave32")
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(symbol)
    packed = np.load(matches[0], allow_pickle=False)
    return packed["bars"]


def main() -> None:
    symbol = "EURUSD"
    peer = CIDIO_PEER[symbol]
    m5 = _load_m5(symbol)
    peer_m5 = _load_m5(peer)
    bars = resample_ohlc(m5, 60, 4)
    peer_bars = resample_ohlc(peer_m5, 60, 4)
    clear_ref_cache()
    set_ref_bars(peer, "H1", peer_bars)
    key = f"{peer}|H1"
    peer_c = align_ref_closes(bars["time"], key)
    idio_z, abs_level = compute_idio_z_abs_level(bars["close"], peer_c, LOOK_H1)
    arms = 0
    streak = 0
    armed_events = 0
    idio_z_hi = []
    abs_hi = []
    for i in range(len(idio_z)):
        iz = float(idio_z[i]) if np.isfinite(idio_z[i]) else float("nan")
        al = float(abs_level[i]) if np.isfinite(abs_level[i]) else float("nan")
        if is_idio_arm(iz, al, Z_HI, IDIO_FLOOR):
            streak += 1
            arms += 1
            idio_z_hi.append(abs(iz))
            abs_hi.append(al)
            if streak == CIDIO_MIN_H1:
                armed_events += 1
        else:
            streak = 0
    span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    out = {
        "symbol": symbol,
        "peer": peer,
        "tf": "H1",
        "look": LOOK_H1,
        "z_hi": Z_HI,
        "idio_floor": IDIO_FLOOR,
        "cidio_min": CIDIO_MIN_H1,
        "bars_n": int(len(bars)),
        "span_days": span_days,
        "arm_bars": arms,
        "arm_bar_frac": arms / max(len(bars), 1),
        "armed_events_at_min": armed_events,
        "armed_per_year": armed_events / max(span_days / 365.25, 1e-9),
        "abs_idio_z_when_arm_p50": float(np.median(idio_z_hi)) if idio_z_hi else None,
        "abs_when_arm_p50": float(np.median(abs_hi)) if abs_hi else None,
        "abs_finite_frac": float(np.mean(np.isfinite(abs_level))),
        "idio_z_finite_frac": float(np.mean(np.isfinite(idio_z))),
        "note": "structural only; not OOS knob pick",
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

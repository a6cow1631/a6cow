"""Diagnose trade-size-dispersion climax/fade sample wall (frozen knobs; no gate change)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "lib" / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from a6research.pass_below_sleeve_stack_htf_v1 import load_m5  # noqa: E402
from a6research.trade_size_dispersion_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    TSD_WIN,
    VOL_FLOOR,
    find_tsd_fade,
    is_tsd_climax,
    trade_size_dispersion_series,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag  # noqa: E402


def main() -> None:
    mods = bootstrap()
    mb = mods["mt5_bars_v1"]
    specs = [
        ("EURUSD", 60, 4, LOOK_H1, FADE_MAX_H1, "H1"),
        ("EURUSD", 240, 8, LOOK_H4, FADE_MAX_H4, "H4"),
        ("XAUUSD", 60, 4, LOOK_H1, FADE_MAX_H1, "H1"),
        ("XAGUSD", 60, 4, LOOK_H1, FADE_MAX_H1, "H1"),
        ("GBPUSD", 60, 4, LOOK_H1, FADE_MAX_H1, "H1"),
        ("XAGUSD", 240, 8, LOOK_H4, FADE_MAX_H4, "H4"),
    ]
    for sym, minutes, min_c, look, fade_max, label in specs:
        m5, _ = load_m5(mb, sym)
        bars = resample_ohlc(m5, minutes, min_c)
        cv, signs = trade_size_dispersion_series(
            bars, win=TSD_WIN, vol_floor=VOL_FLOOR
        )
        fill = np.nan_to_num(cv, nan=0.0)
        mean_lam = rolling_mean_mag(fill, look)
        warm = max(look, fade_max, TSD_WIN) + 2
        n = len(bars)
        climaxes = 0
        fade_fires = 0
        finite = cv[np.isfinite(cv)]
        ratios = []
        for i in range(warm, n):
            if not np.isfinite(cv[i]) or mean_lam[i] <= 0:
                continue
            ratios.append(float(cv[i]) / float(mean_lam[i]))
            if is_tsd_climax(float(cv[i]), float(mean_lam[i]), CLIMAX_MULT):
                climaxes += 1
            side, _j = find_tsd_fade(
                cv, signs, mean_lam, i, fade_max, CLIMAX_MULT, FADE_FRAC
            )
            if side != 0:
                fade_fires += 1
        print(
            f"{sym} {label}: bars={n} finite_cv={len(finite)} "
            f"mean_cv={float(np.nanmean(cv)):.4f} "
            f"p95_ratio={float(np.nanpercentile(ratios, 95)):.3f} "
            f"p99={float(np.nanpercentile(ratios, 99)):.3f} "
            f"max_ratio={float(np.nanmax(ratios)):.3f} "
            f"climaxes={climaxes} fade_fires={fade_fires}"
        )


if __name__ == "__main__":
    main()

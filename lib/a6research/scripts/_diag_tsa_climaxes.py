"""Diagnose TSA climax/fade (frozen knobs; no gate relax)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "lib" / "a6research" / "scripts"))

from a6research.pass_below_sleeve_stack_htf_v1 import load_m5  # noqa: E402
from a6research.trade_sign_autocorr_htf_strats_v1 import (  # noqa: E402
    CLIMAX_MULT,
    FADE_FRAC,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    TSA_WIN,
    VOL_FLOOR,
    find_tsa_fade,
    is_tsa_climax,
    trade_sign_autocorr_series,
)
from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag  # noqa: E402
from a6research.wave34_family_strats_v1 import resample_ohlc  # noqa: E402
from _wave23_bootstrap import bootstrap  # noqa: E402


def diag(mb, sym: str, minutes: int, min_ch: int, look: int, fade_max: int) -> None:
    m5, _ = load_m5(mb, sym)
    bars = resample_ohlc(m5, minutes, min_ch)
    rho, signs = trade_sign_autocorr_series(
        bars, win=TSA_WIN, vol_floor=VOL_FLOOR
    )
    fill = np.abs(np.nan_to_num(rho, nan=0.0))
    mean_lam = rolling_mean_mag(fill, look)
    warm = max(look, fade_max, TSA_WIN) + 2
    climaxes = 0
    fade_fires = 0
    finite = rho[np.isfinite(rho)]
    for i in range(warm, len(bars) - 2):
        if is_tsa_climax(float(rho[i]), float(mean_lam[i]), CLIMAX_MULT):
            climaxes += 1
        side, _j = find_tsa_fade(
            rho, signs, mean_lam, i, fade_max, CLIMAX_MULT, FADE_FRAC
        )
        if side != 0:
            fade_fires += 1
    rmean = float(np.nanmean(finite)) if len(finite) else float("nan")
    rabs = float(np.nanmean(np.abs(finite))) if len(finite) else float("nan")
    print(
        f"{sym} m={minutes}: bars={len(bars)} mean_rho={rmean:.4f} "
        f"mean|rho|={rabs:.4f} climaxes={climaxes} fade_fires={fade_fires}"
    )


def main() -> None:
    mods = bootstrap()
    mb = mods["mt5_bars_v1"]
    for sym in ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"]:
        diag(mb, sym, 60, 4, LOOK_H1, FADE_MAX_H1)
        diag(mb, sym, 240, 8, LOOK_H4, FADE_MAX_H4)


if __name__ == "__main__":
    main()

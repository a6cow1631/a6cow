"""One-shot: signed_volume_abs_return_crosscorr_htf_* -> trade_sign_abs_return_crosscorr_htf_*
(lag-1 cross-corr of σ=sign(s) and |r|; size-blind; ≠ SVARC/UVARC/TSRC/SVRC).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_abs_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_abs_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_sign_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_sign_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_trade_sign_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-sign-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-abs-return-crosscorr-htf — lag-1 cross-corr of *signed s* × |r|
    (here = *sign(s)* × |r|; size-blind).
  - ≠ unsigned-volume-abs-return-crosscorr-htf — *unsigned V* × |r|.
  - ≠ trade-sign-return-crosscorr-htf — σ × *signed* r (not |r|).
  - ≠ signed-volume-return-crosscorr-htf — s × signed r.
  - ≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr alone.
  - ≠ Amihud |r|/V; ≠ Kyle / OFI / STAI/SVAI/VAI/TAI / RVOL / paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of σ and |r|:
  - Per-bar signed volume s = V·(2·CLV−1); trade sign σ = sign(s) ∈ {−1,0,+1}.
  - Per-bar mid return r; abs-return a = |r|.
  - Rolling centered lag-1 cross-corr over TSARC_WIN (a priori = 24):
      ρ = mean((σ[k]−μ_σ)(a[k−1]−μ_a))
          / sqrt(mean((σ−μ_σ)²)·mean((a−μ_a)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Size-blind (≠ SVARC s×|r|; ≠ UVARC V×|r|;
    ≠ TSRC σ×signed-r; ≠ Amihud |r|/V).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsarcFade → −d; TsarcWith → +d; TsarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-sign-abs-return-crosscorr-htf

Upstream: unsigned-volume-abs-return-crosscorr (UVARC V×|r|) 0/24 FAMILY_EXHAUSTED;
autocorr + s×r + σ×r + s×|r| + V×|r| exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of trade sign σ=sign(s) and abs mid returns
|r|; climax on |ρ| then fade -> TsarcFade/With/Both.
Not SVARC s×|r|; not UVARC V×|r|; not TSRC σ×signed-r; not SVRC s×r;
not UVAC/SVAC/TSA autocorr; not Amihud |r|/V; not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-sign-"
    "abs-return-crosscorr (autocorr + s×r + sign×r + s×|r| + V×|r| + sign×|r| done): "
    "unsigned-volume-return-crosscorr-htf — "
    "lag-1 cross-correlation of unsigned volume V and signed mid returns r "
    "(!= TSARC sign×|r|; != UVARC V×|r|; != SVARC s×|r|; != SVRC s×r; "
    "!= TSRC sign×r; != UVAC/SVAC/TSA; != Amihud |r|/V; != Kyle; != OFI; != RVOL)"
)'''

MECH = '''"mechanism": (
            "trade-sign-abs-return-crosscorr "
            "(TSARC=lag-1 centered cross-corr of trade sign sigma=sign(s) and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TsarcFade/With/Both); "
            "!= SVARC s x |r|; != UVARC V x |r|; != TSRC sign x signed r; "
            "!= SVRC s x signed r; != UVAC/SVAC/TSA autocorr; "
            "!= Amihud |r|/V level; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def trade_sign_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TSARC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade sign σ=sign(s) and abs mid returns |r|.

    Size-blind (≠ SVARC which uses signed volume magnitudes; ≠ UVARC unsigned V).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("tsarc win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0

    mid = _mid_series(bars)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            aabs[i] = abs(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_s += aa * aa
            den_a += bb * bb
        den = (den_s * den_a) ** 0.5
        if den <= EPS:
            rr = 0.0
        else:
            rr = float(num / den)
            if not np.isfinite(rr):
                rr = 0.0
            if rr > 1.0:
                rr = 1.0
            elif rr < -1.0:
                rr = -1.0
        rho[i] = rr
        if abs(rr) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if rr > 0 else -1
    return rho, shock_signs
'''

CLIMAX_FADE_BLOCK = '''
def is_tsarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_tsarc_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_tsarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tsarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tsarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsarcWith":
        return d
    if mode == "TsarcFade":
        return -d
    return -d
'''


def _replace_pairs(text: str, pairs: list[tuple[str, str]]) -> str:
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def gen_strats() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("strats: no future import")
    text = STRATS_HEADER + raw[idx:]

    pairs = [
        ('MODE_NAMES = ("SvarcFade", "SvarcWith", "SvarcBoth")',
         'MODE_NAMES = ("TsarcFade", "TsarcWith", "TsarcBoth")'),
        ("# Signed-volume×|return| lag-1 crosscorr window / volume event floor.",
         "# Trade-sign×|return| lag-1 crosscorr window / volume event floor."),
        ("signed_volume_abs_return_crosscorr_htf", "trade_sign_abs_return_crosscorr_htf"),
        ("signed_volume_abs_return_crosscorr_series", "trade_sign_abs_return_crosscorr_series"),
        ("assert_signed_volume_abs_return_crosscorr_htf_geometry",
         "assert_trade_sign_abs_return_crosscorr_htf_geometry"),
        ("register_signed_volume_abs_return_crosscorr_htf_runners",
         "register_trade_sign_abs_return_crosscorr_htf_runners"),
        ("strat_signed_volume_abs_return_crosscorr_htf",
         "strat_trade_sign_abs_return_crosscorr_htf"),
        ("is_svarc_climax", "is_tsarc_climax"),
        ("find_svarc_fade", "find_tsarc_fade"),
        ("svarc_side", "tsarc_side"),
        ('"SvarcWith"', '"TsarcWith"'),
        ('"SvarcFade"', '"TsarcFade"'),
        ('"SvarcBoth"', '"TsarcBoth"'),
        ("SvarcFade", "TsarcFade"),
        ("SvarcWith", "TsarcWith"),
        ("SvarcBoth", "TsarcBoth"),
        ("svarc win", "tsarc win"),
        ("svarc_win", "tsarc_win"),
        ('"SIGNED_VOLUME_ABS_RETURN_CROSSCORR_HTF"',
         '"TRADE_SIGN_ABS_RETURN_CROSSCORR_HTF"'),
        ('"signed_volume_abs_return_crosscorr_htf"',
         '"trade_sign_abs_return_crosscorr_htf"'),
        ("expected svarc fade", "expected tsarc fade"),
        ("svarc climax", "tsarc climax"),
        ("svarc fade", "tsarc fade"),
        ("high signed-volume-abs-return-crosscorr regime",
         "high trade-sign-abs-return-crosscorr regime"),
        ('reason="SIGNED_VOLUME_ABS_RETURN_CROSSCORR_HTF"',
         'reason="TRADE_SIGN_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])SVARC_WIN", "TSARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SVARC(?![A-Za-z_])", "TSARC", text)

    start = text.find("def trade_sign_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_tsarc_climax(")
    if c0 < 0:
        raise SystemExit("is_tsarc_climax missing")
    c1 = text.find("\ndef assert_trade_sign_abs_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    # Ensure signed_volume_series import present
    if "signed_volume_series" not in text:
        text = text.replace(
            "from a6research.signed_volume_autocorr_htf_strats_v1 import (\n"
            "    rolling_mean_mag,\n"
            ")\n",
            "from a6research.signed_volume_autocorr_htf_strats_v1 import (\n"
            "    rolling_mean_mag,\n"
            ")\n"
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
        )
    if "signed_volume_series" not in text:
        # SVARC source already imports it
        if "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series" not in text:
            # try insert after future/imports block via rolling_mean_mag peer
            raise SystemExit("signed_volume_series import missing")

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tsarc fade at j=4 sign=+1 got side={side} j={j}")
    if tsarc_side(1, "TsarcFade") != -1:
        raise RuntimeError("TsarcFade must fade high trade-sign-abs-return-crosscorr regime")
    if tsarc_side(1, "TsarcWith") != 1:
        raise RuntimeError("TsarcWith must follow high trade-sign-abs-return-crosscorr regime")
    if tsarc_side(1, "TsarcBoth") != -1:
        raise RuntimeError("TsarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_tsarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg tsarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_tsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+tsarc climax must fire")
    if not is_tsarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-tsarc climax must fire on |rho|")

    n = 200
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    base = 100.0
    half = 0.05

    # σ tracks lagged |r|: buy after large |r|, sell after small — size constant
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        mag = 0.8 if (i % 4) < 2 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        m = base + 0.01 * i + sgn * mag
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        prev_large = (i >= 1) and (((i - 1) % 4) < 2)
        if prev_large:
            bars_hi["close"][i] = m + half * 0.9
        else:
            bars_hi["close"][i] = m - half * 0.9
        bars_hi["tick_volume"][i] = 1000.0  # size-blind: constant V

    rho_hi, _ = trade_sign_abs_return_crosscorr_series(
        bars_hi, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("TSARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"TSARC hi |rho| must be >0.05 got {hi_abs}")

    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.5 if (i % 3) == 0 else 0.02
        m = base + 0.02 * i + step * (1 if (i % 2) == 0 else -1)
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0

    rho_alt, _ = trade_sign_abs_return_crosscorr_series(
        bars_alt, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    tsarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(tsarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("TSARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"TSARC structured |rho| must be >0 got {alt_m}")

    # ≠ SVARC / UVARC / TSRC / SVRC: size-poison — V varies with |r| but σ flips independently
    bars_sz = np.zeros(n, dtype=dtype)
    for i in range(n):
        mag = 0.8 if (i % 4) < 2 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        m = base + 0.01 * i + sgn * mag
        bars_sz["time"][i] = i
        bars_sz["open"][i] = m
        bars_sz["high"][i] = m + half
        bars_sz["low"][i] = m - half
        prev_large = (i >= 1) and (((i - 1) % 4) < 2)
        # σ flips every bar (sign-blind of |r|); V high after large |r|
        if (i % 2) == 0:
            bars_sz["close"][i] = m + half * 0.9
        else:
            bars_sz["close"][i] = m - half * 0.9
        bars_sz["tick_volume"][i] = 5000.0 if prev_large else 100.0

    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )
    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )

    tsarc_sz, _ = trade_sign_abs_return_crosscorr_series(
        bars_sz, win=TSARC_WIN, vol_floor=VOL_FLOOR
    )
    svarc_sz, _ = signed_volume_abs_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    uvarc_sz, _ = unsigned_volume_abs_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    tsrc_sz, _ = trade_sign_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    svrc_sz, _ = signed_volume_return_crosscorr_series(
        bars_sz, win=24, vol_floor=VOL_FLOOR
    )
    ta = np.nan_to_num(tsarc_sz[lo:], nan=0.0)
    sa = np.nan_to_num(svarc_sz[lo:], nan=0.0)
    ua = np.nan_to_num(uvarc_sz[lo:], nan=0.0)
    tc = np.nan_to_num(tsrc_sz[lo:], nan=0.0)
    sb = np.nan_to_num(svrc_sz[lo:], nan=0.0)
    if np.allclose(ta, sa, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal SVARC on size-poison path")
    if float(np.max(np.abs(ta - sa))) < 0.05:
        raise RuntimeError("TSARC must diverge from SVARC when size vs sign disagree")
    if np.allclose(ta, ua, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal UVARC path")
    if np.allclose(ta, tc, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal TSRC (signed-r) path")
    if np.allclose(ta, sb, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal SVRC path")

    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
        ("TSA", trade_sign_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(tsarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(tsarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSARC path must not equal Amihud path")
'''

    g0 = text.find("def assert_trade_sign_abs_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_sign_abs_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SVARC_WIN"', '"TSARC_WIN"')
    text = text.replace(
        '"signed_volume_abs_return_crosscorr_series"',
        '"trade_sign_abs_return_crosscorr_series"',
    )
    text = text.replace("svarc_win", "tsarc_win")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    text = text.replace(
        'NEXT_FAMILY = "unsigned-volume-abs-return-crosscorr-htf"',
        'NEXT_FAMILY = "unsigned-volume-return-crosscorr-htf"',
    )

    OUT_SHIELD = "thick_edge___TSARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_signed_volume_abs_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    # UPSTREAM: retarget to unsigned_volume_abs (immediate upstream UVARC)
    text = text.replace("UPSTREAM_TSRC", "UPSTREAM_UVARC")
    UP_TOKEN = "thick_edge___UVARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_UVARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_UVARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif OUT_SHIELD in chunk:
        raise SystemExit("UPSTREAM unexpectedly OUT_SHIELD")
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    # Module renames — longer first
    text = text.replace(
        "signed_volume_abs_return_crosscorr_htf",
        "trade_sign_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-volume-abs-return-crosscorr-htf",
        "trade-sign-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "signed-volume-abs-return-crosscorr",
        "trade-sign-abs-return-crosscorr",
    )
    text = text.replace(
        "SIGNED_VOLUME_ABS_RETURN_CROSSCORR",
        "TRADE_SIGN_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_SVARCHTF", "THICK_EDGE_TSARCHTF"),
        ("THICK_EDGE_SVARC", "THICK_EDGE_TSARC"),
        ("H-SVARC-", "H-TSARC-"),
        ("SVARCHTF", "TSARCHTF"),
        ("svarc-", "tsarc-"),
        ("is_svarc_passer", "is_tsarc_passer"),
        ("SvarcFade", "TsarcFade"),
        ("SvarcWith", "TsarcWith"),
        ("SvarcBoth", "TsarcBoth"),
        ("svarc_win", "tsarc_win"),
        ("SVARC_WIN", "TSARC_WIN"),
        ("register_signed_volume_abs_return_crosscorr_htf_runners",
         "register_trade_sign_abs_return_crosscorr_htf_runners"),
        ("assert_signed_volume_abs_return_crosscorr_htf_geometry",
         "assert_trade_sign_abs_return_crosscorr_htf_geometry"),
        ("from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1",
         "from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1"),
        ("ortho_base_plus_svarc_admitted", "ortho_base_plus_tsarc_admitted"),
        ("admitted signed-volume-abs-return-crosscorr",
         "admitted trade-sign-abs-return-crosscorr"),
        ("signed-volume-abs-return lag-1 crosscorr",
         "trade-sign-abs-return lag-1 crosscorr"),
        ("≠ SVRC s×r; ≠ TSRC σ×r; ≠ UVAC/SVAC/TSA; ≠ Amihud |r|/V; ≠ Kyle; ≠ OFI",
         "≠ SVARC s×|r|; ≠ UVARC V×|r|; ≠ TSRC σ×r; ≠ SVRC s×r; ≠ UVAC/SVAC/TSA; ≠ Amihud"),
        ('"not_trade_sign_return_crosscorr": True,',
         '"not_unsigned_volume_abs_return_crosscorr": True,\n'
         '            "unsigned_volume_abs_return_crosscorr_exhausted_honored": True,\n'
         '            "not_signed_volume_abs_return_crosscorr": True,\n'
         '            "signed_volume_abs_return_crosscorr_exhausted_honored": True,\n'
         '            "not_trade_sign_return_crosscorr": True,'),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace(OUT_SHIELD, "thick_edge_trade_sign_abs_return_crosscorr_htf_2026_12_10")
    text = text.replace(
        UP_TOKEN,
        "thick_edge_unsigned_volume_abs_return_crosscorr_htf_2026_12_10",
    )

    n0 = text.find("NEXT_FAMILY_NOTE = (")
    if n0 < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    n1 = text.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = text.find("\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        raise SystemExit("SYMBOLS after NEXT missing")
    text = text[:n0] + NEXT_NOTE + "\n" + text[n1:]

    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("after mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    text = text.replace(
        "# A priori session for stacking (signed-volume-abs-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (trade-sign-abs-return-crosscorr fade often clusters in London liquidity).",
    )
    text = text.replace(
        "# A priori session for stacking (trade-sign-abs-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (trade-sign-abs-return-crosscorr fade often clusters in London liquidity).",
    )

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-sign-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "unsigned-volume-return-crosscorr-htf"',
        text,
        count=1,
    )
    if text.count("not_unsigned_volume_abs_return_crosscorr") == 0:
        text = text.replace(
            '"not_trade_sign_return_crosscorr": True,',
            '"not_unsigned_volume_abs_return_crosscorr": True,\n'
            '            "unsigned_volume_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_volume_abs_return_crosscorr": True,\n'
            '            "signed_volume_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_sign_return_crosscorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-sign-abs-return-crosscorr HTF (σ×|r| lag-1 crosscorr + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_sign_abs_return_crosscorr_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


if __name__ == "__main__":
    gen_strats()
    gen_v1()
    gen_runner()
    print("OK")

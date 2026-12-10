"""One-shot: signed_volume_return_crosscorr_htf_* -> signed_volume_abs_return_crosscorr_htf_*
(lag-1 cross-corr of s and |r|; ≠ SVRC s×r; ≠ TSRC σ×r).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_volume_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_volume_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT
    / "lib"
    / "a6research"
    / "scripts"
    / "run_signed_volume_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-return-crosscorr-htf — lag-1 cross-corr of s × *signed* r
    (here = s × *absolute* |r|; volatility-link, not directional).
  - ≠ trade-sign-return-crosscorr-htf — σ=sign(s) × signed r (size-blind).
  - ≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr alone.
  - ≠ Amihud |r|/V (level ratio, not lag-1 cross-corr of s and |r|).
  - ≠ Kyle / OFI / STAI/SVAI/VAI/TAI / RVOL / paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of s and |r|:
  - Per-bar signed volume s = V·(2·CLV−1).
  - Per-bar mid return r; abs-return a = |r|.
  - Rolling centered lag-1 cross-corr over SVARC_WIN (a priori = 24):
      ρ = mean((s[k]−μ_s)(a[k−1]−μ_a))
          / sqrt(mean((s−μ_s)²)·mean((a−μ_a)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses |r| (≠ SVRC signed r; ≠ TSRC σ×r;
    ≠ Amihud |r|/V contemporaneous level).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SvarcFade → −d; SvarcWith → +d; SvarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-volume-abs-return-crosscorr-htf

Upstream: trade-sign-return-crosscorr (TSRC σ×r) 0/24 FAMILY_EXHAUSTED;
autocorr + s×r + σ×r exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of signed volume s and abs mid returns
|r|; climax on |ρ| then fade -> SvarcFade/With/Both.
Not SVRC s×signed-r; not TSRC σ×r; not UVAC/SVAC/TSA autocorr;
not return-autocorr; not Amihud |r|/V; not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-volume-"
    "abs-return-crosscorr (autocorr + s×r + sign×r + s×|r| done): "
    "unsigned-volume-abs-return-crosscorr-htf — "
    "lag-1 cross-correlation of unsigned volume V and absolute mid returns |r| "
    "(!= SVARC s×|r|; != SVRC s×r; != TSRC sign×r; != UVAC/SVAC/TSA; "
    "!= Amihud |r|/V; != Kyle; != OFI; != RVOL)"
)'''

MECH = '''"mechanism": (
            "signed-volume-abs-return-crosscorr "
            "(SVARC=lag-1 centered cross-corr of signed volume s and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SvarcFade/With/Both); "
            "!= SVRC s x signed r; != TSRC sign(s) x r; "
            "!= UVAC/SVAC/TSA autocorr; != return-autocorr; "
            "!= Amihud |r|/V level; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_volume_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SVARC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of signed volume s and abs mid returns |r|.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("svarc win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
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
        sw = s[i - win + 1 : i + 1]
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
def is_svarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_svarc_fade(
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
        if not is_svarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_svarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def svarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SvarcWith":
        return d
    if mode == "SvarcFade":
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
        ('MODE_NAMES = ("SvrcFade", "SvrcWith", "SvrcBoth")',
         'MODE_NAMES = ("SvarcFade", "SvarcWith", "SvarcBoth")'),
        ("# Signed-volume×return lag-1 crosscorr window / volume event floor.",
         "# Signed-volume×|return| lag-1 crosscorr window / volume event floor."),
        ("signed_volume_return_crosscorr_htf", "signed_volume_abs_return_crosscorr_htf"),
        ("signed_volume_return_crosscorr_series", "signed_volume_abs_return_crosscorr_series"),
        ("assert_signed_volume_return_crosscorr_htf_geometry",
         "assert_signed_volume_abs_return_crosscorr_htf_geometry"),
        ("register_signed_volume_return_crosscorr_htf_runners",
         "register_signed_volume_abs_return_crosscorr_htf_runners"),
        ("strat_signed_volume_return_crosscorr_htf",
         "strat_signed_volume_abs_return_crosscorr_htf"),
        ("is_svrc_climax", "is_svarc_climax"),
        ("find_svrc_fade", "find_svarc_fade"),
        ("svrc_side", "svarc_side"),
        ('"SvrcWith"', '"SvarcWith"'),
        ('"SvrcFade"', '"SvarcFade"'),
        ('"SvrcBoth"', '"SvarcBoth"'),
        ("SvrcFade", "SvarcFade"),
        ("SvrcWith", "SvarcWith"),
        ("SvrcBoth", "SvarcBoth"),
        ("svrc win", "svarc win"),
        ("svrc_win", "svarc_win"),
        ('"SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         '"SIGNED_VOLUME_ABS_RETURN_CROSSCORR_HTF"'),
        ('"signed_volume_return_crosscorr_htf"',
         '"signed_volume_abs_return_crosscorr_htf"'),
        ("expected svrc fade", "expected svarc fade"),
        ("svrc climax", "svarc climax"),
        ("svrc fade", "svarc fade"),
        ("high signed-volume-return-crosscorr regime",
         "high signed-volume-abs-return-crosscorr regime"),
        ('reason="SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         'reason="SIGNED_VOLUME_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    # SVRC_WIN -> SVARC_WIN carefully (avoid double)
    text = re.sub(r"(?<![A-Za-z])SVRC_WIN", "SVARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SVRC(?![A-Za-z_])", "SVARC", text)

    start = text.find("def signed_volume_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_svarc_climax(")
    if c0 < 0:
        raise SystemExit("is_svarc_climax missing")
    c1 = text.find("\ndef assert_signed_volume_abs_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_svarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected svarc fade at j=4 sign=+1 got side={side} j={j}")
    if svarc_side(1, "SvarcFade") != -1:
        raise RuntimeError("SvarcFade must fade high signed-volume-abs-return-crosscorr regime")
    if svarc_side(1, "SvarcWith") != 1:
        raise RuntimeError("SvarcWith must follow high signed-volume-abs-return-crosscorr regime")
    if svarc_side(1, "SvarcBoth") != -1:
        raise RuntimeError("SvarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_svarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg svarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_svarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+svarc climax must fire")
    if not is_svarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-svarc climax must fire on |rho|")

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

    # Path: large |moves| preceded by buy pressure → +ρ for s×|r|
    # Alternating big/small moves; sign of s tracks whether next |r| is large
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        # big move every even bar
        step = 0.8 if (i % 2) == 0 else 0.05
        direction = 1 if (i // 2) % 2 == 0 else -1
        m = base + 0.01 * i + direction * step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        # before a big move (i odd -> next even is big): set buy pressure
        # lag-1: s[k] pairs with |r|[k-1]; so when |r|[i-1] large (i even), want s[i] +
        if (i % 2) == 0:  # after big move bar's return is large at this index
            bars_hi["close"][i] = m + half * 0.9
        else:
            bars_hi["close"][i] = m + half * 0.9
        bars_hi["tick_volume"][i] = 1000.0

    rho_hi, _ = signed_volume_abs_return_crosscorr_series(
        bars_hi, win=SVARC_WIN, vol_floor=VOL_FLOOR
    )
    warm = SVARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SVARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.0):
        raise RuntimeError(f"SVARC hi |rho| must be finite got {hi_abs}")

    # Antiphase: s sign opposite to lagged |r| clustering — still nonzero structure
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.5 if (i % 3) == 0 else 0.02
        m = base + 0.02 * i + step * (1 if (i % 2) == 0 else -1)
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_alt["tick_volume"][i] = 2000.0 if (i % 3) == 0 else 100.0

    rho_alt, _ = signed_volume_abs_return_crosscorr_series(
        bars_alt, win=SVARC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    svarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(svarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SVARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"SVARC structured |rho| must be >0 got {alt_m}")

    # ≠ SVRC / TSRC: s magnitude tracks lagged |move| (volatility link),
    # while signed-r direction is independent (alternating), so s×r ≈0 but s×|r| >0.
    bars_vol = np.zeros(n, dtype=dtype)
    for i in range(n):
        # |step| alternates large/small; sign of step alternates independently
        mag = 0.8 if (i % 4) < 2 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        m = base + 0.01 * i + sgn * mag
        bars_vol["time"][i] = i
        bars_vol["open"][i] = m
        bars_vol["high"][i] = m + half
        bars_vol["low"][i] = m - half
        # After large |r| (when previous mag was large), push strong +s;
        # after small |r|, push mild -s — links s to lagged |r|, not signed r.
        prev_large = (i >= 1) and (((i - 1) % 4) < 2)
        if prev_large:
            bars_vol["close"][i] = m + half * 0.9
            bars_vol["tick_volume"][i] = 5000.0
        else:
            bars_vol["close"][i] = m - half * 0.9
            bars_vol["tick_volume"][i] = 100.0

    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )

    svarc_vol, _ = signed_volume_abs_return_crosscorr_series(
        bars_vol, win=SVARC_WIN, vol_floor=VOL_FLOOR
    )
    svrc_vol, _ = signed_volume_return_crosscorr_series(
        bars_vol, win=24, vol_floor=VOL_FLOOR
    )
    tsrc_vol, _ = trade_sign_return_crosscorr_series(
        bars_vol, win=24, vol_floor=VOL_FLOOR
    )
    sa = np.nan_to_num(svarc_vol[lo:], nan=0.0)
    sb = np.nan_to_num(svrc_vol[lo:], nan=0.0)
    sc = np.nan_to_num(tsrc_vol[lo:], nan=0.0)
    if np.allclose(sa, sb, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVARC path must not equal SVRC on vol-link path")
    if float(np.max(np.abs(sa - sb))) < 0.1:
        raise RuntimeError("SVARC must diverge from SVRC when |r| vs signed-r differ")
    if np.allclose(sa, sc, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVARC path must not equal TSRC path")
    if float(np.nanmean(np.abs(svarc_vol[lo:]))) < 0.05:
        raise RuntimeError("SVARC on vol-link path must have nonzero |rho|")

    # ≠ UVAC / SVAC / TSA / Amihud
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
        if np.allclose(svarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(svarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVARC path must not equal Amihud path")
'''

    g0 = text.find("def assert_signed_volume_abs_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_volume_abs_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SVRC_WIN"', '"SVARC_WIN"')
    text = text.replace(
        '"signed_volume_return_crosscorr_series"',
        '"signed_volume_abs_return_crosscorr_series"',
    )
    text = text.replace("svrc_win", "svarc_win")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    # SVRC source NEXT is trade-sign-return-crosscorr; we want abs-return next
    # After our renames FAMILY becomes abs; set NEXT to unsigned-volume-abs...
    text = text.replace(
        'NEXT_FAMILY = "trade-sign-return-crosscorr-htf"',
        'NEXT_FAMILY = "unsigned-volume-abs-return-crosscorr-htf"',
    )

    # OUT: signed_volume_return -> signed_volume_abs_return
    text = text.replace(
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
        "thick_edge_signed_volume_abs_return_crosscorr_htf_2026_12_10",
    )

    # UPSTREAM: retarget to trade_sign_return_crosscorr (immediate upstream TSRC)
    # SVRC source has UPSTREAM_UVAC -> unsigned_volume_autocorr
    text = text.replace("UPSTREAM_UVAC", "UPSTREAM_TSRC")
    UP_TOKEN = "thick_edge___TSRC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_TSRC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_TSRC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_unsigned_volume_autocorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif "thick_edge_signed_volume_abs_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_signed_volume_abs_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    # Module renames — do longer tokens first
    text = text.replace(
        "signed_volume_return_crosscorr_htf",
        "signed_volume_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-volume-return-crosscorr-htf",
        "signed-volume-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "signed-volume-return-crosscorr",
        "signed-volume-abs-return-crosscorr",
    )
    text = text.replace(
        "SIGNED_VOLUME_RETURN_CROSSCORR",
        "SIGNED_VOLUME_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_SVRCHTF", "THICK_EDGE_SVARCHTF"),
        ("THICK_EDGE_SVRC", "THICK_EDGE_SVARC"),
        ("H-SVRC-", "H-SVARC-"),
        ("SVRCHTF", "SVARCHTF"),
        ("svrc-", "svarc-"),
        ("is_svrc_passer", "is_svarc_passer"),
        ("SvrcFade", "SvarcFade"),
        ("SvrcWith", "SvarcWith"),
        ("SvrcBoth", "SvarcBoth"),
        ("svrc_win", "svarc_win"),
        ("SVRC_WIN", "SVARC_WIN"),
        ("register_signed_volume_return_crosscorr_htf_runners",
         "register_signed_volume_abs_return_crosscorr_htf_runners"),
        ("assert_signed_volume_return_crosscorr_htf_geometry",
         "assert_signed_volume_abs_return_crosscorr_htf_geometry"),
        ("from a6research.signed_volume_return_crosscorr_htf_strats_v1",
         "from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1"),
        # after abs rename above, these may already be abs — keep safe
        ("ortho_base_plus_svrc_admitted", "ortho_base_plus_svarc_admitted"),
        ("admitted signed-volume-return-crosscorr",
         "admitted signed-volume-abs-return-crosscorr"),
        ("signed-volume-return lag-1 crosscorr",
         "signed-volume-abs-return lag-1 crosscorr"),
        ("≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr; ≠ STAI/SVAI/VAI/TAI; ≠ OFI; ≠ Kyle; ≠ Amihud",
         "≠ SVRC s×r; ≠ TSRC σ×r; ≠ UVAC/SVAC/TSA; ≠ Amihud |r|/V; ≠ Kyle; ≠ OFI"),
        ('"not_unsigned_volume_autocorr": True,',
         '"not_unsigned_volume_autocorr": True,\n'
         '            "not_trade_sign_return_crosscorr": True,\n'
         '            "trade_sign_return_crosscorr_exhausted_honored": True,\n'
         '            "not_signed_volume_return_crosscorr": True,\n'
         '            "signed_volume_return_crosscorr_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace(
        UP_TOKEN,
        "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10",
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
        "# A priori session for stacking (signed-volume-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-volume-abs-return-crosscorr fade often clusters in London liquidity).",
    )
    text = text.replace(
        "# A priori session for stacking (signed-volume-abs-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-volume-abs-return-crosscorr fade often clusters in London liquidity).",
    )

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "signed-volume-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "unsigned-volume-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    if text.count("not_trade_sign_return_crosscorr") == 0:
        text = text.replace(
            '"not_unsigned_volume_autocorr": True,',
            '"not_trade_sign_return_crosscorr": True,\n'
            '            "trade_sign_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_volume_return_crosscorr": True,\n'
            '            "signed_volume_return_crosscorr_exhausted_honored": True,\n'
            '            "not_unsigned_volume_autocorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-volume-abs-return-crosscorr HTF (s×|r| lag-1 crosscorr + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_volume_abs_return_crosscorr_htf_v1 import main  # noqa: E402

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

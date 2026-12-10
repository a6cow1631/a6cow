"""One-shot: signed_volume_return_crosscorr_htf_* -> unsigned_volume_return_crosscorr_htf_*
(lag-1 cross-corr of unsigned V and signed r; ≠ SVRC s×r; ≠ UVARC V×|r|; ≠ TSRC/TSARC).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "unsigned_volume_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "unsigned_volume_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_unsigned_volume_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: unsigned-volume-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-return-crosscorr-htf — lag-1 cross-corr of *signed s* × r
    (here = *unsigned V* × r; sign-blind volume–direction link).
  - ≠ unsigned-volume-abs-return-crosscorr-htf — V × *|r|* (not signed r).
  - ≠ signed-volume-abs-return-crosscorr / trade-sign-abs-return-crosscorr.
  - ≠ trade-sign-return-crosscorr — σ × r (size-blind sign).
  - ≠ UVAC/SVAC/TSA autocorr; ≠ Amihud |r|/V; ≠ Kyle/OFI/RVOL; ≠ paused.

Mechanism (frozen before any cell result) — lag-1 cross-corr of V and r:
  - Per-bar unsigned volume V (FX-safe via tick_volume).
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1].
  - Rolling centered lag-1 cross-corr over UVRC_WIN (a priori = 24):
      ρ = mean((V[k]−μ_V)(r[k−1]−μ_r))
          / sqrt(mean((V−μ_V)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses unsigned V × signed r
    (≠ SVRC s×r; ≠ UVARC V×|r|; ≠ TSRC/TSARC; ≠ Amihud).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - UvrcFade → −d; UvrcWith → +d; UvrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — unsigned-volume-return-crosscorr-htf

Upstream: trade-sign-abs-return-crosscorr (TSARC σ×|r|) 0/24 FAMILY_EXHAUSTED;
{s,V,σ}×{|r|} + s×r + σ×r exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of unsigned volume V and signed mid returns
r; climax on |ρ| then fade -> UvrcFade/With/Both.
Not SVRC s×r; not UVARC V×|r|; not TSRC/TSARC; not UVAC/SVAC/TSA;
not Amihud |r|/V; not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after unsigned-volume-"
    "return-crosscorr (autocorr + full {s,V,σ}×{r,|r|} lag-1 crosscorr lattice done): "
    "trade-arrival-return-crosscorr-htf — "
    "lag-1 cross-correlation of trade-arrival intensity and signed mid returns r "
    "(!= UVRC V×r; != TAI climax-on-mean intensity; != STAI/SVAI/VAI; "
    "!= SVRC/TSRC/TSARC/UVARC/SVARC; != UVAC/SVAC/TSA; != Amihud; != Kyle; != OFI)"
)'''

MECH = '''"mechanism": (
            "unsigned-volume-return-crosscorr "
            "(UVRC=lag-1 centered cross-corr of unsigned volume V and signed mid returns r; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> UvrcFade/With/Both); "
            "!= SVRC s x r; != UVARC V x |r|; != TSRC/TSARC sign x r/|r|; "
            "!= SVARC s x |r|; != UVAC/SVAC/TSA autocorr; "
            "!= Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def unsigned_volume_return_crosscorr_series(
    bars: np.ndarray,
    win: int = UVRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of unsigned volume V and signed mid returns r.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("uvrc win must be >= 4")

    vol = _volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    v = np.nan_to_num(np.asarray(vol, dtype=np.float64), nan=0.0)
    for i in range(n):
        if v[i] < 0.0:
            v[i] = 0.0
    mid = _mid_series(bars)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
        else:
            rr = (m1 - m0) / m0
            r[i] = rr if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        vw = v[i - win + 1 : i + 1]
        mu_v = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_v += float(vw[j])
            mu_r += float(r[i - win + j])
        mu_v /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_v = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(vw[j]) - mu_v
            bb = float(r[i - win + j]) - mu_r
            num += aa * bb
            den_v += aa * aa
            den_r += bb * bb
        den = (den_v * den_r) ** 0.5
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
def is_uvrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_uvrc_fade(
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
        if not is_uvrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_uvrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def uvrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "UvrcWith":
        return d
    if mode == "UvrcFade":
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
         'MODE_NAMES = ("UvrcFade", "UvrcWith", "UvrcBoth")'),
        ("# Signed-volume×return lag-1 crosscorr window / volume event floor.",
         "# Unsigned-volume×return lag-1 crosscorr window / volume event floor."),
        ("signed_volume_return_crosscorr_htf", "unsigned_volume_return_crosscorr_htf"),
        ("signed_volume_return_crosscorr_series", "unsigned_volume_return_crosscorr_series"),
        ("assert_signed_volume_return_crosscorr_htf_geometry",
         "assert_unsigned_volume_return_crosscorr_htf_geometry"),
        ("register_signed_volume_return_crosscorr_htf_runners",
         "register_unsigned_volume_return_crosscorr_htf_runners"),
        ("strat_signed_volume_return_crosscorr_htf",
         "strat_unsigned_volume_return_crosscorr_htf"),
        ("is_svrc_climax", "is_uvrc_climax"),
        ("find_svrc_fade", "find_uvrc_fade"),
        ("svrc_side", "uvrc_side"),
        ('"SvrcWith"', '"UvrcWith"'),
        ('"SvrcFade"', '"UvrcFade"'),
        ('"SvrcBoth"', '"UvrcBoth"'),
        ("SvrcFade", "UvrcFade"),
        ("SvrcWith", "UvrcWith"),
        ("SvrcBoth", "UvrcBoth"),
        ("svrc win", "uvrc win"),
        ("svrc_win", "uvrc_win"),
        ('"SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         '"UNSIGNED_VOLUME_RETURN_CROSSCORR_HTF"'),
        ('"signed_volume_return_crosscorr_htf"',
         '"unsigned_volume_return_crosscorr_htf"'),
        ("expected svrc fade", "expected uvrc fade"),
        ("svrc climax", "uvrc climax"),
        ("svrc fade", "uvrc fade"),
        ("high signed-volume-return-crosscorr regime",
         "high unsigned-volume-return-crosscorr regime"),
        ('reason="SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         'reason="UNSIGNED_VOLUME_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])SVRC_WIN", "UVRC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SVRC(?![A-Za-z_])", "UVRC", text)

    # Drop unused signed_volume_series if SERIES_FN won't use it
    start = text.find("def unsigned_volume_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_uvrc_climax(")
    if c0 < 0:
        raise SystemExit("is_uvrc_climax missing")
    c1 = text.find("\ndef assert_unsigned_volume_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_uvrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected uvrc fade at j=4 sign=+1 got side={side} j={j}")
    if uvrc_side(1, "UvrcFade") != -1:
        raise RuntimeError("UvrcFade must fade high unsigned-volume-return-crosscorr regime")
    if uvrc_side(1, "UvrcWith") != 1:
        raise RuntimeError("UvrcWith must follow high unsigned-volume-return-crosscorr regime")
    if uvrc_side(1, "UvrcBoth") != -1:
        raise RuntimeError("UvrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_uvrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg uvrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_uvrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+uvrc climax must fire")
    if not is_uvrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-uvrc climax must fire on |rho|")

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

    # High V after up-move (signed r+): V tracks lagged signed r
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        # alternating up/down of equal size
        step = 0.5 if (i % 2) == 0 else -0.5
        m = base + 0.01 * i + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # CLV irrelevant for unsigned V
        # After positive r (even i has +step → r at i positive from prior), raise V
        prev_up = (i >= 1) and (((i - 1) % 2) == 0)
        bars_hi["tick_volume"][i] = 5000.0 if prev_up else 100.0

    rho_hi, _ = unsigned_volume_return_crosscorr_series(
        bars_hi, win=UVRC_WIN, vol_floor=VOL_FLOOR
    )
    warm = UVRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("UVRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"UVRC hi |rho| must be >0.05 got {hi_abs}")

    # Structured but not V-autocorr twin: V spikes every 3rd on +step bars only
    # → lag-1 V×signed-r crosscorr ≠ V lag-1 autocorr
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.5 if (i % 2) == 0 else -0.5
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 5000.0 if (step > 0 and (i % 3) == 0) else 100.0

    rho_alt, _ = unsigned_volume_return_crosscorr_series(
        bars_alt, win=UVRC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    uvrc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(uvrc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("UVRC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"UVRC structured |rho| must be >0.05 got {alt_m}")

    # ≠ SVRC / UVARC / TSRC / TSARC / SVARC:
    # Cumulative small ups / large downs: V tracks signed r (high on +step)
    # so UVRC ≫ 0 while UVARC ≈ 0 (V anti to |r|). CLV sells on high-V → s ≠ V.
    bars_sg = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.1 if (i % 2) == 0 else -1.0  # |r| large on downs
        level = level + step
        bars_sg["time"][i] = i
        bars_sg["open"][i] = level
        bars_sg["high"][i] = level + half
        bars_sg["low"][i] = level - half
        # r[i-1]≈step_i; V high on +step → lag-1 V×signed-r link; |r| opposite
        if step > 0:
            bars_sg["close"][i] = level - half * 0.9  # CLV sell when V high
            bars_sg["tick_volume"][i] = 5000.0
        else:
            bars_sg["close"][i] = level + half * 0.9
            bars_sg["tick_volume"][i] = 100.0

    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )
    from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1 import (
        trade_sign_abs_return_crosscorr_series,
    )
    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )

    uvrc_sg, _ = unsigned_volume_return_crosscorr_series(
        bars_sg, win=UVRC_WIN, vol_floor=VOL_FLOOR
    )
    svrc_sg, _ = signed_volume_return_crosscorr_series(
        bars_sg, win=24, vol_floor=VOL_FLOOR
    )
    uvarc_sg, _ = unsigned_volume_abs_return_crosscorr_series(
        bars_sg, win=24, vol_floor=VOL_FLOOR
    )
    tsrc_sg, _ = trade_sign_return_crosscorr_series(
        bars_sg, win=24, vol_floor=VOL_FLOOR
    )
    tsarc_sg, _ = trade_sign_abs_return_crosscorr_series(
        bars_sg, win=24, vol_floor=VOL_FLOOR
    )
    svarc_sg, _ = signed_volume_abs_return_crosscorr_series(
        bars_sg, win=24, vol_floor=VOL_FLOOR
    )
    ua = np.nan_to_num(uvrc_sg[lo:], nan=0.0)
    sb = np.nan_to_num(svrc_sg[lo:], nan=0.0)
    uc = np.nan_to_num(uvarc_sg[lo:], nan=0.0)
    tc = np.nan_to_num(tsrc_sg[lo:], nan=0.0)
    ta = np.nan_to_num(tsarc_sg[lo:], nan=0.0)
    sa = np.nan_to_num(svarc_sg[lo:], nan=0.0)
    if np.allclose(ua, sb, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal SVRC on sign-poison path")
    if float(np.max(np.abs(ua - sb))) < 0.1:
        raise RuntimeError("UVRC must diverge from SVRC when V vs s disagree")
    if np.allclose(ua, uc, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal UVARC (|r|) path")
    if float(np.max(np.abs(ua - uc))) < 0.05:
        raise RuntimeError("UVRC must diverge from UVARC when signed-r vs |r| differ")
    if np.allclose(ua, tc, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal TSRC path")
    if np.allclose(ua, ta, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal TSARC path")
    if np.allclose(ua, sa, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal SVARC path")
    if float(np.nanmean(np.abs(uvrc_sg[lo:]))) < 0.05:
        raise RuntimeError("UVRC on sign-poison path must have nonzero |rho|")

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
        if np.allclose(uvrc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"UVRC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(uvrc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVRC path must not equal Amihud path")
'''

    g0 = text.find("def assert_unsigned_volume_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_unsigned_volume_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SVRC_WIN"', '"UVRC_WIN"')
    text = text.replace(
        '"signed_volume_return_crosscorr_series"',
        '"unsigned_volume_return_crosscorr_series"',
    )
    text = text.replace("svrc_win", "uvrc_win")

    if "rolling_mean_mag" not in text:
        raise SystemExit("rolling_mean_mag missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    text = text.replace(
        'NEXT_FAMILY = "trade-sign-return-crosscorr-htf"',
        'NEXT_FAMILY = "trade-arrival-return-crosscorr-htf"',
    )

    # Shield before signed→unsigned mass replace (unsigned contains signed)
    OUT_SHIELD = "thick_edge___UVRC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )
    # Shield any already-unsigned tokens in NEXT notes from SVARC-era text
    text = text.replace(
        "unsigned_volume_return_crosscorr_htf",
        "___UVRC_FAM___",
    )
    text = text.replace(
        "unsigned-volume-return-crosscorr-htf",
        "___UVRC-FAM-DASH___",
    )
    text = text.replace(
        "unsigned-volume-return-crosscorr",
        "___UVRC-FAM-SHORT___",
    )
    text = text.replace(
        "UNSIGNED_VOLUME_RETURN_CROSSCORR",
        "___UVRC_CONST___",
    )

    # UPSTREAM: retarget to trade_sign_abs (immediate upstream TSARC)
    text = text.replace("UPSTREAM_UVAC", "UPSTREAM_TSARC")
    UP_TOKEN = "thick_edge___TSARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_TSARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_TSARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_unsigned_volume_autocorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif OUT_SHIELD in chunk:
        raise SystemExit("UPSTREAM unexpectedly OUT_SHIELD")
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "signed_volume_return_crosscorr_htf",
        "unsigned_volume_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-volume-return-crosscorr-htf",
        "unsigned-volume-return-crosscorr-htf",
    )
    # Shield already-unsigned dash forms before short replace
    text = text.replace(
        "unsigned-volume-return-crosscorr",
        "___UVRC_DASH_DONE___",
    )
    text = text.replace(
        "signed-volume-return-crosscorr",
        "unsigned-volume-return-crosscorr",
    )
    text = text.replace("___UVRC_DASH_DONE___", "unsigned-volume-return-crosscorr")
    text = text.replace(
        "SIGNED_VOLUME_RETURN_CROSSCORR",
        "UNSIGNED_VOLUME_RETURN_CROSSCORR",
    )
    text = text.replace(
        "unsigned_volume_return_crosscorr",
        "___UVRC_UNDERSCORE_DONE___",
    )
    text = text.replace("___UVRC_UNDERSCORE_DONE___", "unsigned_volume_return_crosscorr")

    pairs = [
        ("THICK_EDGE_SVRCHTF", "THICK_EDGE_UVRCHTF"),
        ("THICK_EDGE_SVRC", "THICK_EDGE_UVRC"),
        ("H-SVRC-", "H-UVRC-"),
        ("SVRCHTF", "UVRCHTF"),
        ("svrc-", "uvrc-"),
        ("is_svrc_passer", "is_uvrc_passer"),
        ("SvrcFade", "UvrcFade"),
        ("SvrcWith", "UvrcWith"),
        ("SvrcBoth", "UvrcBoth"),
        ("svrc_win", "uvrc_win"),
        ("SVRC_WIN", "UVRC_WIN"),
        ("ortho_base_plus_svrc_admitted", "ortho_base_plus_uvrc_admitted"),
        ("admitted signed-volume-return-crosscorr",
         "admitted unsigned-volume-return-crosscorr"),
        ("signed-volume-return lag-1 crosscorr",
         "unsigned-volume-return lag-1 crosscorr"),
        ("≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr; ≠ STAI/SVAI/VAI/TAI; ≠ OFI; ≠ Kyle; ≠ Amihud",
         "≠ SVRC s×r; ≠ UVARC V×|r|; ≠ TSRC/TSARC; ≠ SVARC; ≠ UVAC/SVAC/TSA; ≠ Amihud"),
        ('"not_unsigned_volume_autocorr": True,',
         '"not_trade_sign_abs_return_crosscorr": True,\n'
         '            "trade_sign_abs_return_crosscorr_exhausted_honored": True,\n'
         '            "not_unsigned_volume_abs_return_crosscorr": True,\n'
         '            "unsigned_volume_abs_return_crosscorr_exhausted_honored": True,\n'
         '            "not_signed_volume_abs_return_crosscorr": True,\n'
         '            "signed_volume_abs_return_crosscorr_exhausted_honored": True,\n'
         '            "not_trade_sign_return_crosscorr": True,\n'
         '            "trade_sign_return_crosscorr_exhausted_honored": True,\n'
         '            "not_unsigned_volume_autocorr": True,'),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(OUT_SHIELD, "thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10")
    text = text.replace("___UVRC_FAM___", "unsigned_volume_return_crosscorr_htf")
    text = text.replace("___UVRC-FAM-DASH___", "unsigned-volume-return-crosscorr-htf")
    text = text.replace("___UVRC-FAM-SHORT___", "unsigned-volume-return-crosscorr")
    text = text.replace("___UVRC_CONST___", "UNSIGNED_VOLUME_RETURN_CROSSCORR")
    text = text.replace(
        UP_TOKEN,
        "thick_edge_trade_sign_abs_return_crosscorr_htf_2026_12_10",
    )
    if "ununsigned" in text:
        text = text.replace("ununsigned", "unsigned")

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
        "# A priori session for stacking (unsigned-volume-return-crosscorr fade often clusters in London liquidity).",
    )
    text = text.replace(
        "# A priori session for stacking (unsigned-volume-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (unsigned-volume-return-crosscorr fade often clusters in London liquidity).",
    )

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "unsigned-volume-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "trade-arrival-return-crosscorr-htf"',
        text,
        count=1,
    )
    if text.count("not_trade_sign_abs_return_crosscorr") == 0:
        text = text.replace(
            '"not_unsigned_volume_autocorr": True,',
            '"not_trade_sign_abs_return_crosscorr": True,\n'
            '            "trade_sign_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_unsigned_volume_abs_return_crosscorr": True,\n'
            '            "unsigned_volume_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_volume_abs_return_crosscorr": True,\n'
            '            "signed_volume_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_sign_return_crosscorr": True,\n'
            '            "trade_sign_return_crosscorr_exhausted_honored": True,\n'
            '            "not_unsigned_volume_autocorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: unsigned-volume-return-crosscorr HTF (V×r lag-1 crosscorr + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.unsigned_volume_return_crosscorr_htf_v1 import main  # noqa: E402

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

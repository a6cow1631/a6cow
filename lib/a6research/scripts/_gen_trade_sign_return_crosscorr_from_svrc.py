"""One-shot: signed_volume_return_crosscorr_htf_* -> trade_sign_return_crosscorr_htf_*
(lag-1 cross-corr of σ=sign(s) and mid returns; size-blind; ≠ SVRC).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_sign_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_sign_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_trade_sign_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-sign-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-return-crosscorr-htf — lag-1 cross-corr of *signed
    volume s* × r (here = *sign(s)* × r; size-blind).
  - ≠ unsigned/signed-volume-autocorr / trade-sign-autocorr — autocorr line.
  - ≠ return-autocorr-fade — autocorr of returns alone.
  - ≠ STAI/SVAI/VAI/TAI / OFI / Kyle / Amihud / RVOL / SVP /
    size-moments / LTS / quote-timing / impact-share / paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of σ and r:
  - Per-bar signed volume s = V·(2·CLV−1); trade sign σ = sign(s) ∈ {−1,0,+1}.
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1] (r[0]=0).
  - Rolling centered lag-1 cross-corr over TSRC_WIN (a priori = 24):
      ρ = mean((σ[k]−μ_σ)(r[k−1]−μ_r))
          / sqrt(mean((σ−μ_σ)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Ignores size (≠ SVRC); ≠ TSA autocorr
    of σ; ≠ return autocorr alone; ≠ Kyle; ≠ Amihud.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsrcFade → −d; TsrcWith → +d; TsrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-sign-return-crosscorr-htf

Upstream: signed-volume-return-crosscorr (SVRC s×r) 0/24 FAMILY_EXHAUSTED;
autocorr line + SVRC exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of trade sign σ=sign(s) and mid
returns; climax on |ρ| then fade -> TsrcFade/With/Both.
Not SVRC size-weighted s×r; not UVAC/SVAC/TSA autocorr; not return-autocorr
alone; not STAI/SVAI/VAI/TAI; not OFI; not Kyle; not Amihud; not RVOL;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-sign-"
    "return-crosscorr (autocorr + s×r + sign×r crosscorr done): "
    "signed-volume-abs-return-crosscorr-htf — "
    "lag-1 cross-correlation of signed volume s and absolute mid returns |r| "
    "(!= TSRC sign×r; != SVRC s×r; != UVAC/SVAC/TSA autocorr; "
    "!= return-autocorr; != Amihud |r|/V; != Kyle; != OFI; != RVOL)"
)'''

MECH = '''"mechanism": (
            "trade-sign-return-crosscorr "
            "(TSRC=lag-1 centered cross-corr of trade sign sigma=sign(s) and mid returns; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TsrcFade/With/Both); "
            "!= SVRC size-weighted s x r crosscorr; "
            "!= UVAC/SVAC/TSA autocorr; "
            "!= return-autocorr alone; "
            "!= STAI/SVAI/VAI/TAI; != OFI; != Kyle; != Amihud; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def trade_sign_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TSRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade sign σ=sign(s) and mid returns r.

    Size-blind (≠ SVRC which uses signed volume magnitudes).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("tsrc win must be >= 4")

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
        sw = sig[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            a = float(sw[j]) - mu_s
            b = float(r[i - win + j]) - mu_r
            num += a * b
            den_s += a * a
            den_r += b * b
        den = (den_s * den_r) ** 0.5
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
def is_tsrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_tsrc_fade(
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
        if not is_tsrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_tsrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def tsrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TsrcWith":
        return d
    if mode == "TsrcFade":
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
         'MODE_NAMES = ("TsrcFade", "TsrcWith", "TsrcBoth")'),
        ("# Signed-volume×return lag-1 crosscorr window / volume event floor.",
         "# Trade-sign×return lag-1 crosscorr window / volume event floor."),
        ("signed_volume_return_crosscorr_htf", "trade_sign_return_crosscorr_htf"),
        ("signed_volume_return_crosscorr_series", "trade_sign_return_crosscorr_series"),
        ("assert_signed_volume_return_crosscorr_htf_geometry",
         "assert_trade_sign_return_crosscorr_htf_geometry"),
        ("register_signed_volume_return_crosscorr_htf_runners",
         "register_trade_sign_return_crosscorr_htf_runners"),
        ("strat_signed_volume_return_crosscorr_htf",
         "strat_trade_sign_return_crosscorr_htf"),
        ("is_svrc_climax", "is_tsrc_climax"),
        ("find_svrc_fade", "find_tsrc_fade"),
        ("svrc_side", "tsrc_side"),
        ('"SvrcWith"', '"TsrcWith"'),
        ('"SvrcFade"', '"TsrcFade"'),
        ('"SvrcBoth"', '"TsrcBoth"'),
        ("SvrcFade", "TsrcFade"),
        ("SvrcWith", "TsrcWith"),
        ("SvrcBoth", "TsrcBoth"),
        ("svrc win", "tsrc win"),
        ("svrc_win", "tsrc_win"),
        ('"SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         '"TRADE_SIGN_RETURN_CROSSCORR_HTF"'),
        ('"signed_volume_return_crosscorr_htf"',
         '"trade_sign_return_crosscorr_htf"'),
        ("expected svrc fade", "expected tsrc fade"),
        ("svrc climax", "tsrc climax"),
        ("svrc fade", "tsrc fade"),
        ("high signed-volume-return-crosscorr regime",
         "high trade-sign-return-crosscorr regime"),
        ('reason="SIGNED_VOLUME_RETURN_CROSSCORR_HTF"',
         'reason="TRADE_SIGN_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])SVRC_WIN", "TSRC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SVRC(?![A-Za-z_])", "TSRC", text)

    start = text.find("def trade_sign_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_tsrc_climax(")
    if c0 < 0:
        raise SystemExit("is_tsrc_climax missing")
    c1 = text.find("\ndef assert_trade_sign_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected tsrc fade at j=4 sign=+1 got side={side} j={j}")
    if tsrc_side(1, "TsrcFade") != -1:
        raise RuntimeError("TsrcFade must fade high trade-sign-return-crosscorr regime")
    if tsrc_side(1, "TsrcWith") != 1:
        raise RuntimeError("TsrcWith must follow high trade-sign-return-crosscorr regime")
    if tsrc_side(1, "TsrcBoth") != -1:
        raise RuntimeError("TsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_tsrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg tsrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_tsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+tsrc climax must fire")
    if not is_tsrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-tsrc climax must fire on |rho|")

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

    # Path A: signs align with lagged return, equal size → both TSRC/SVRC high +
    bars_eq = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_eq["time"][i] = i
        bars_eq["open"][i] = m
        bars_eq["high"][i] = m + half
        bars_eq["low"][i] = m - half
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        bars_eq["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
        bars_eq["tick_volume"][i] = 1000.0

    rho_eq, _ = trade_sign_return_crosscorr_series(
        bars_eq, win=TSRC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSRC_WIN + 2
    if np.any(np.isfinite(rho_eq[:warm])):
        raise RuntimeError("TSRC before warm must be NaN")
    eq_m = float(np.nanmean(rho_eq[warm:]))
    if not (np.isfinite(eq_m) and eq_m > 0.5):
        raise RuntimeError(f"TSRC equal-size aligned must be strongly + got {eq_m}")

    # Path B: majority of signs still align (TSRC +), but HUGE volume on the
    # rare opposing-sign bars so SVRC is dragged toward 0/− while TSRC stays +.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        # every 5th bar: flip sign vs lagged return + huge size
        if (i % 5) == 0:
            bars_mix["close"][i] = m + (-half * 0.9 if prior_up else half * 0.9)
            bars_mix["tick_volume"][i] = 20000.0
        else:
            bars_mix["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
            bars_mix["tick_volume"][i] = 50.0

    rho_mix, _ = trade_sign_return_crosscorr_series(
        bars_mix, win=TSRC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    tsrc_mix_v = np.nan_to_num(rho_mix[lo:], nan=0.0)
    if float(np.max(np.abs(tsrc_mix_v))) > 1.0 + 1e-6:
        raise RuntimeError("TSRC must stay in [-1,1]")
    tsrc_mix_m = float(np.nanmean(rho_mix[lo:]))
    if not (np.isfinite(tsrc_mix_m) and tsrc_mix_m > 0.2):
        raise RuntimeError(f"TSRC on mix path must stay + got {tsrc_mix_m}")

    # ≠ SVRC on size-poisoned path
    from a6research.signed_volume_return_crosscorr_htf_strats_v1 import (
        signed_volume_return_crosscorr_series,
    )

    svrc_mix, _ = signed_volume_return_crosscorr_series(
        bars_mix, win=24, vol_floor=VOL_FLOOR
    )
    svrc_mix_v = np.nan_to_num(svrc_mix[lo:], nan=0.0)
    if np.allclose(tsrc_mix_v, svrc_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSRC path must not equal SVRC on size-poisoned")
    if float(np.max(np.abs(tsrc_mix_v - svrc_mix_v))) < 0.15:
        raise RuntimeError("TSRC must diverge from SVRC when size weights poison")
    # Keep alias for downstream ≠ checks
    bars_alt = bars_mix
    tsrc_alt_v = tsrc_mix_v
    alt_m = float(np.nanmean(np.abs(rho_mix[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"TSRC mix |rho| must be >0 got {alt_m}")

    # ≠ TSA / UVAC / SVAC
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    for name, fn in (
        ("TSA", trade_sign_autocorr_series),
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(tsrc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TSRC path must not equal {name} path")

    # ≠ return autocorr
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - TSRC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    if np.allclose(tsrc_alt_v, np.nan_to_num(ret_rho[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSRC must not equal return-autocorr path")
'''

    g0 = text.find("def assert_trade_sign_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_sign_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SVRC_WIN"', '"TSRC_WIN"')
    text = text.replace(
        '"signed_volume_return_crosscorr_series"',
        '"trade_sign_return_crosscorr_series"',
    )
    text = text.replace("svrc_win", "tsrc_win")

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
        'NEXT_FAMILY = "signed-volume-abs-return-crosscorr-htf"',
    )
    # OUT first
    text = text.replace(
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10",
    )
    # UPSTREAM_UVAC -> UPSTREAM_SVRC pointing at signed_volume_return_crosscorr evidence
    text = text.replace("UPSTREAM_UVAC", "UPSTREAM_SVRC")
    UP_TOKEN = "thick_edge___SVRC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_SVRC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_SVRC missing")
    chunk = text[idx_u : idx_u + 450]
    # Was unsigned_volume_autocorr; retarget to signed_volume_return_crosscorr
    if "thick_edge_unsigned_volume_autocorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_trade_sign_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "signed_volume_return_crosscorr_htf",
        "trade_sign_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-volume-return-crosscorr-htf",
        "trade-sign-return-crosscorr-htf",
    )
    text = text.replace(
        "signed-volume-return-crosscorr",
        "trade-sign-return-crosscorr",
    )
    text = text.replace(
        "SIGNED_VOLUME_RETURN_CROSSCORR",
        "TRADE_SIGN_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_SVRCHTF", "THICK_EDGE_TSRCHTF"),
        ("THICK_EDGE_SVRC", "THICK_EDGE_TSRC"),
        ("H-SVRC-", "H-TSRC-"),
        ("SVRCHTF", "TSRCHTF"),
        ("svrc-", "tsrc-"),
        ("is_svrc_passer", "is_tsrc_passer"),
        ("SvrcFade", "TsrcFade"),
        ("SvrcWith", "TsrcWith"),
        ("SvrcBoth", "TsrcBoth"),
        ("svrc_win", "tsrc_win"),
        ("SVRC_WIN", "TSRC_WIN"),
        ("register_signed_volume_return_crosscorr_htf_runners",
         "register_trade_sign_return_crosscorr_htf_runners"),
        ("assert_signed_volume_return_crosscorr_htf_geometry",
         "assert_trade_sign_return_crosscorr_htf_geometry"),
        ("from a6research.signed_volume_return_crosscorr_htf_strats_v1",
         "from a6research.trade_sign_return_crosscorr_htf_strats_v1"),
        ("ortho_base_plus_svrc_admitted", "ortho_base_plus_tsrc_admitted"),
        ("admitted signed-volume-return-crosscorr",
         "admitted trade-sign-return-crosscorr"),
        ("signed-volume-return lag-1 crosscorr",
         "trade-sign-return lag-1 crosscorr"),
        ("≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr; ≠ STAI/SVAI/VAI/TAI; ≠ OFI; ≠ Kyle; ≠ Amihud",
         "≠ SVRC s×r; ≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr; ≠ STAI/SVAI/VAI/TAI; ≠ OFI; ≠ Kyle; ≠ Amihud"),
        ('"not_unsigned_volume_autocorr": True,',
         '"not_unsigned_volume_autocorr": True,\n'
         '            "not_signed_volume_return_crosscorr": True,\n'
         '            "signed_volume_return_crosscorr_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace(
        UP_TOKEN,
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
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
        "# A priori session for stacking (trade-sign-return-crosscorr fade often clusters in London liquidity).",
    )
    text = text.replace(
        "# A priori session for stacking (trade-sign-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (trade-sign-return-crosscorr fade often clusters in London liquidity).",
    )

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-sign-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "signed-volume-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    if text.count("not_signed_volume_return_crosscorr") == 0:
        text = text.replace(
            '"not_unsigned_volume_autocorr": True,',
            '"not_signed_volume_return_crosscorr": True,\n'
            '            "signed_volume_return_crosscorr_exhausted_honored": True,\n'
            '            "not_unsigned_volume_autocorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-sign-return-crosscorr HTF (sign×r lag-1 crosscorr + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_sign_return_crosscorr_htf_v1 import main  # noqa: E402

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

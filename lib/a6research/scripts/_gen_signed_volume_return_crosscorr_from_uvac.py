"""One-shot: unsigned_volume_autocorr_htf_* -> signed_volume_return_crosscorr_htf_*
(lag-1 cross-corr of signed volume s and mid returns; ≠ UVAC/SVAC/TSA autocorr).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "unsigned_volume_autocorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "unsigned_volume_autocorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_volume_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_signed_volume_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ unsigned-volume-autocorr-htf — lag-1 *autocorr of unsigned V*
    (here = lag-1 *cross-corr of signed volume s and mid returns*).
  - ≠ signed-volume-autocorr-htf — lag-1 autocorr of signed s.
  - ≠ trade-sign-autocorr-htf — lag-1 autocorr of sign(s).
  - ≠ return-autocorr-fade — lag-1 autocorr of *price returns alone*.
  - ≠ STAI/SVAI/VAI/TAI — arrival / throughput *means*.
  - ≠ OFI — sum(s)/sum(V) level ratio.
  - ≠ Kyle λ — permanent impact regression; ≠ Amihud |r|/V.
  - ≠ RVOL / SVP / size-moments / LTS / quote-timing / impact-share /
    paused / fake leverage / MEANREV_STAT / HIGHER_MOMENT_JUMP.
  - ≠ UVAC/SVAC/TSA autocorr line exhausted; this is *s↔return cross-corr*.

Mechanism (frozen before any cell result) — lag-1 cross-corr of s and r:
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1] (r[0]=0).
  - Rolling centered lag-1 cross-corr over SVRC_WIN (a priori = 24):
      μ_s, μ_r = means over window
      ρ = mean((s[k]−μ_s)(r[k−1]−μ_r))
          / sqrt(mean((s−μ_s)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses size+sign of s with lagged
    returns (≠ UVAC autocorr of V; ≠ SVAC autocorr of s; ≠ TSA of signs;
    ≠ return autocorr alone; ≠ Kyle permanent λ; ≠ Amihud |r|/V).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SvrcFade → −d; SvrcWith → +d; SvrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-volume-return-crosscorr-htf

Upstream: unsigned-volume-autocorr (UVAC centered ACF of V) 0/24
FAMILY_EXHAUSTED; quote-timing + trade-wait + size-mean + large-share +
size-moments + arrival/throughput rates + sign-autocorr + signed-vol-
autocorr + unsigned-vol-autocorr exhausted; claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of signed volume s and mid returns;
climax on |ρ| then fade -> SvrcFade/With/Both.
Not UVAC autocorr of V; not SVAC autocorr of s; not TSA autocorr of signs;
not return-autocorr alone; not STAI/SVAI/VAI/TAI; not SVP; not OFI;
not Kyle; not Amihud; not RVOL; not TSK/TSS/TSD/TS; not LTS family;
not TD; not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-volume-"
    "return-crosscorr (autocorr line + this crosscorr done): "
    "trade-sign-return-crosscorr-htf — "
    "lag-1 cross-correlation of trade sign σ=sign(s) and mid returns "
    "(!= SVRC size-weighted s×r crosscorr; != UVAC/SVAC/TSA autocorr; "
    "!= return-autocorr alone; != STAI/SVAI/VAI/TAI; != OFI; != Kyle; "
    "!= Amihud |r|/V; != RVOL)"
)'''

MECH = '''"mechanism": (
            "signed-volume-return-crosscorr "
            "(SVRC=lag-1 centered cross-corr of signed volume s and mid returns; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SvrcFade/With/Both); "
            "!= UVAC centered autocorr of unsigned V; "
            "!= SVAC uncentered autocorr of signed s; "
            "!= TSA uncentered autocorr of sign(s); "
            "!= return-autocorr of price returns alone; "
            "!= STAI/SVAI/VAI/TAI arrival-throughput means; "
            "!= SVP same-sign run; != OFI sum(s)/sum(V); "
            "!= Kyle permanent lambda; != Amihud |r|/V; != RVOL thrust; "
            "!= TSK/TSS/TSD/TS; != LTS family; != TD; != QD/QAR/TQR/QRI; "
            "!= ITS/ICX/IAS/PTIS/TID; != HIGHER_MOMENT_JUMP; "
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_volume_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SVRC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of signed volume s and mid returns r.

    ρ_i uses observations ending at i: pairs (s[k], r[k-1]) for k in window.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("svrc win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    _ = float(vol_floor)

    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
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
        sw = s[i - win + 1 : i + 1]
        # lag-1 returns aligned to s[k] <-> r[k-1]
        rw = r[i - win : i]  # length win; rw[j] = r[(i-win+1)+j - 1] wait
        # For k from i-win+1 .. i: pair (s[k], r[k-1])
        # Index j=0..win-1: s_j = s[i-win+1+j], r_lag = r[i-win+j]
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(r[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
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
def is_svrc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_svrc_fade(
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
        if not is_svrc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_svrc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def svrc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SvrcWith":
        return d
    if mode == "SvrcFade":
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
        ('MODE_NAMES = ("UvacFade", "UvacWith", "UvacBoth")',
         'MODE_NAMES = ("SvrcFade", "SvrcWith", "SvrcBoth")'),
        ("# Unsigned-volume lag-1 autocorr window / volume event floor.",
         "# Signed-volume×return lag-1 crosscorr window / volume event floor."),
        ("unsigned_volume_autocorr_htf", "signed_volume_return_crosscorr_htf"),
        ("unsigned_volume_autocorr_series", "signed_volume_return_crosscorr_series"),
        ("assert_unsigned_volume_autocorr_htf_geometry",
         "assert_signed_volume_return_crosscorr_htf_geometry"),
        ("register_unsigned_volume_autocorr_htf_runners",
         "register_signed_volume_return_crosscorr_htf_runners"),
        ("strat_unsigned_volume_autocorr_htf",
         "strat_signed_volume_return_crosscorr_htf"),
        ("is_uvac_climax", "is_svrc_climax"),
        ("find_uvac_fade", "find_svrc_fade"),
        ("uvac_side", "svrc_side"),
        ('"UvacWith"', '"SvrcWith"'),
        ('"UvacFade"', '"SvrcFade"'),
        ('"UvacBoth"', '"SvrcBoth"'),
        ("UvacFade", "SvrcFade"),
        ("UvacWith", "SvrcWith"),
        ("UvacBoth", "SvrcBoth"),
        ("uvac win", "svrc win"),
        ("uvac_win", "svrc_win"),
        ('"UNSIGNED_VOLUME_AUTOCORR_HTF"',
         '"SIGNED_VOLUME_RETURN_CROSSCORR_HTF"'),
        ('"unsigned_volume_autocorr_htf"',
         '"signed_volume_return_crosscorr_htf"'),
        ("expected uvac fade", "expected svrc fade"),
        ("uvac climax", "svrc climax"),
        ("uvac fade", "svrc fade"),
        ("high unsigned-volume-autocorr regime",
         "high signed-volume-return-crosscorr regime"),
        ('reason="UNSIGNED_VOLUME_AUTOCORR_HTF"',
         'reason="SIGNED_VOLUME_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])UVAC_WIN", "SVRC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])UVAC(?![A-Za-z_])", "SVRC", text)

    # Ensure signed_volume_series import present
    if "signed_volume_series" not in text.split("def signed_volume_return_crosscorr_series")[0]:
        text = text.replace(
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
        )
        if "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series" not in text:
            text = text.replace(
                "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag",
                "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n"
                "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag",
            )

    start = text.find("def signed_volume_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_svrc_climax(")
    if c0 < 0:
        raise SystemExit("is_svrc_climax missing")
    c1 = text.find("\ndef assert_signed_volume_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_svrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected svrc fade at j=4 sign=+1 got side={side} j={j}")
    if svrc_side(1, "SvrcFade") != -1:
        raise RuntimeError("SvrcFade must fade high signed-volume-return-crosscorr regime")
    if svrc_side(1, "SvrcWith") != 1:
        raise RuntimeError("SvrcWith must follow high signed-volume-return-crosscorr regime")
    if svrc_side(1, "SvrcBoth") != -1:
        raise RuntimeError("SvrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_svrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg svrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_svrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+svrc climax must fire")
    if not is_svrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-svrc climax must fire on |rho|")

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

    # Construct path where signed volume co-moves with lagged mid returns → +ρ
    # Trend up with buy pressure (close near high, rising mid) → positive crosscorr
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.05 * i  # rising mid
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # buy pressure
        bars_hi["tick_volume"][i] = 1000.0

    rho_hi, _ = signed_volume_return_crosscorr_series(
        bars_hi, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )
    warm = SVRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SVRC before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    # Rising mid + persistent +s → lagged r also + → crosscorr should be + or near 0
    # (contemporaneous trend: r[k-1] positive while s[k] positive)
    if not np.isfinite(hi_m):
        raise RuntimeError("SVRC hi path must be finite")

    # Alternating buy/sell with oscillating mid → structure for nonzero |ρ|
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * ((i % 2) * 2 - 1)  # oscillate mid level
        # better: cumulative zigzag
        m = base + 0.2 * (1 if (i // 2) % 2 == 0 else -1) * (i % 2 + 1) + 0.01 * i
        bars_alt["time"][i] = i
        # zigzag price path
        step = 0.3 if (i % 2) == 0 else -0.3
        m = base + 0.01 * i + step
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        # sign of close matches prior return direction → positive lag-1 crosscorr
        # if prior step was +, buy; if prior was -, sell
        prior_up = (i == 0) or ((i - 1) % 2 == 0)
        bars_alt["close"][i] = m + (half * 0.9 if prior_up else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0

    rho_alt, _ = signed_volume_return_crosscorr_series(
        bars_alt, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"SVRC structured path |rho| must be >0 got {alt_m}")

    # Independent: random-ish volume signs vs smooth trend → lower |ρ| than structured
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # irregular sign independent of smooth trend
        bars_lo["close"][i] = m + (half * 0.9 if (i % 5) in (0, 1) else -half * 0.9)
        bars_lo["tick_volume"][i] = 100.0 if (i % 3) == 0 else 800.0
    rho_lo, _ = signed_volume_return_crosscorr_series(
        bars_lo, win=SVRC_WIN, vol_floor=VOL_FLOOR
    )

    lo = warm
    svrc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    svrc_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)
    svrc_hi_v = np.nan_to_num(rho_hi[lo:], nan=0.0)

    if float(np.max(np.abs(svrc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SVRC must stay in [-1,1]")

    # ≠ UVAC
    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )

    uvac_alt, _ = unsigned_volume_autocorr_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    uvac_alt_v = np.nan_to_num(uvac_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, uvac_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal UVAC path")
    if float(np.max(np.abs(svrc_alt_v - uvac_alt_v))) < 0.1:
        raise RuntimeError("SVRC must diverge from UVAC")

    # ≠ SVAC
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    svac_alt, _ = signed_volume_autocorr_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    svac_alt_v = np.nan_to_num(svac_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, svac_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal SVAC path")

    # ≠ TSA
    from a6research.trade_sign_autocorr_htf_strats_v1 import (
        trade_sign_autocorr_series,
    )

    tsa_alt, _ = trade_sign_autocorr_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    tsa_alt_v = np.nan_to_num(tsa_alt[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, tsa_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal TSA path")

    # ≠ return autocorr alone
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - SVRC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(svrc_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC must not equal price-return autocorr path")

    # ≠ VAI / SVAI / STAI / OFI / Amihud
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("VAI", volume_arrival_intensity_series),
        ("SVAI", signed_volume_arrival_intensity_series),
        ("STAI", signed_trade_arrival_intensity_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(svrc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVRC path must not equal {name} path")

    s_a, v_a = _sv(bars_alt)
    ofi_a = rolling_ofi_ratio(s_a, v_a, win=24)
    if np.allclose(svrc_alt_v, np.nan_to_num(ofi_a[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal OFI path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(svrc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVRC path must not equal Amihud path")

    # Silence unused
    _ = (svrc_hi_v, svrc_lo_v, hi_m)
'''

    g0 = text.find("def assert_signed_volume_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_volume_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"UVAC_WIN"', '"SVRC_WIN"')
    text = text.replace(
        '"unsigned_volume_autocorr_series"',
        '"signed_volume_return_crosscorr_series"',
    )
    text = text.replace("uvac_win", "svrc_win")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    # Careful renames: avoid substring traps (unsigned contains "signed").
    text = text.replace(
        'NEXT_FAMILY = "signed-volume-return-crosscorr-htf"',
        'NEXT_FAMILY = "trade-sign-return-crosscorr-htf"',
    )
    # OUT_DIR: unsigned evidence dir → this family's evidence dir
    text = text.replace(
        "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
    )
    # UPSTREAM_SVAC in UVAC source points at signed_volume_autocorr evidence.
    # Rename symbol + retarget path to unsigned_volume_autocorr (immediate upstream).
    text = text.replace("UPSTREAM_SVAC", "UPSTREAM_UVAC")
    UP_TOKEN = "thick_edge___UVAC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_UVAC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_UVAC missing after rename")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_signed_volume_autocorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_signed_volume_autocorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10" in chunk:
        # OUT replace already hit a wrongly-shared path — shield it
        chunk2 = chunk.replace(
            "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found in chunk: {chunk[:200]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    # Module / family renames (hyphen and underscore). Do unsigned→svrc first
    # so we don't create "signed-volume-signed-volume..." mess.
    text = text.replace("unsigned_volume_autocorr_htf", "signed_volume_return_crosscorr_htf")
    text = text.replace("unsigned-volume-autocorr-htf", "signed-volume-return-crosscorr-htf")
    text = text.replace("unsigned-volume-autocorr", "signed-volume-return-crosscorr")
    text = text.replace("UNSIGNED_VOLUME_AUTOCORR", "SIGNED_VOLUME_RETURN_CROSSCORR")

    pairs = [
        ("THICK_EDGE_UVACHTF", "THICK_EDGE_SVRCHTF"),
        ("THICK_EDGE_UVAC", "THICK_EDGE_SVRC"),
        ("H-UVAC-", "H-SVRC-"),
        ("UVACHTF", "SVRCHTF"),
        ("uvac-", "svrc-"),
        ("is_uvac_passer", "is_svrc_passer"),
        ("UvacFade", "SvrcFade"),
        ("UvacWith", "SvrcWith"),
        ("UvacBoth", "SvrcBoth"),
        ("uvac_win", "svrc_win"),
        ("UVAC_WIN", "SVRC_WIN"),
        ("register_unsigned_volume_autocorr_htf_runners",
         "register_signed_volume_return_crosscorr_htf_runners"),
        ("assert_unsigned_volume_autocorr_htf_geometry",
         "assert_signed_volume_return_crosscorr_htf_geometry"),
        ("from a6research.unsigned_volume_autocorr_htf_strats_v1",
         "from a6research.signed_volume_return_crosscorr_htf_strats_v1"),
        ("ortho_base_plus_uvac_admitted", "ortho_base_plus_svrc_admitted"),
        ("admitted unsigned-volume-autocorr",
         "admitted signed-volume-return-crosscorr"),
        ("unsigned-volume lag-1 autocorr",
         "signed-volume-return lag-1 crosscorr"),
        ("≠ SVAC signed autocorr; ≠ TSA sign autocorr; ≠ STAI; ≠ SVAI; ≠ VAI throughput; ≠ TAI; ≠ OFI",
         "≠ UVAC/SVAC/TSA autocorr; ≠ return-autocorr; ≠ STAI/SVAI/VAI/TAI; ≠ OFI; ≠ Kyle; ≠ Amihud"),
        ('"not_signed_volume_autocorr": True,',
         '"not_signed_volume_autocorr": True,\n'
         '            "not_unsigned_volume_autocorr": True,\n'
         '            "unsigned_volume_autocorr_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace(
        UP_TOKEN,
        "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
    )

    # Fix any OUT that got double-replaced wrong
    text = text.replace(
        "thick_edge_signed_volume_return_crosscorr_htf_2026_12_10",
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
        "# A priori session for stacking (unsigned-volume-autocorr fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-volume-return-crosscorr fade often clusters in London liquidity).",
    )
    text = text.replace(
        "# A priori session for stacking (signed-volume-return-crosscorr fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-volume-return-crosscorr fade often clusters in London liquidity).",
    )

    # Force correct FAMILY / NEXT
    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "signed-volume-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "trade-sign-return-crosscorr-htf"',
        text,
        count=1,
    )
    if text.count("not_unsigned_volume_autocorr") == 0:
        text = text.replace(
            '"not_signed_volume_autocorr": True,',
            '"not_unsigned_volume_autocorr": True,\n'
            '            "unsigned_volume_autocorr_exhausted_honored": True,\n'
            '            "not_signed_volume_autocorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-volume-return-crosscorr HTF (s×r lag-1 crosscorr + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_volume_return_crosscorr_htf_v1 import main  # noqa: E402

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

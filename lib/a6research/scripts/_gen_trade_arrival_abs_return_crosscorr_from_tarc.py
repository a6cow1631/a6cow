"""One-shot: trade_arrival_return_crosscorr_htf_* -> trade_arrival_abs_return_crosscorr_htf_*
(lag-1 cross-corr of trade-arrival flag λ and |r|; ≠ TARC λ×r; ≠ UVARC V×|r|).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_arrival_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_arrival_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_arrival_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_arrival_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_trade_arrival_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-arrival-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-arrival-return-crosscorr-htf — lag-1 cross-corr of λ × *signed r*
    (here = λ × *|r|*; count-event × absolute move).
  - ≠ unsigned-volume-abs-return-crosscorr — V × |r| (magnitude, not flag).
  - ≠ trade-arrival-intensity — climax on mean arrival level (not |ρ| of λ×|r|).
  - ≠ UVRC/SVRC/TSRC/SVARC/TSARC; ≠ UVAC/SVAC/TSA; ≠ Amihud/Kyle/OFI/RVOL.

Mechanism (frozen before any cell result) — lag-1 cross-corr of λ and |r|:
  - Per-bar trade-arrival flag λ = 1{V ≥ VOL_FLOOR} (FX-safe via tick_volume).
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over TAARC_WIN (a priori = 24):
      ρ = mean((λ[k]−μ_λ)(|r|[k−1]−μ_|r|))
          / sqrt(mean((λ−μ_λ)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses arrival *count flag* × abs return
    (≠ TARC λ×signed-r; ≠ UVARC V×|r|; ≠ TAI mean intensity).
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TaarcFade → −d; TaarcWith → +d; TaarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-arrival-abs-return-crosscorr-htf

Upstream: trade-arrival-return-crosscorr (TARC λ×r) 0/24 FAMILY_EXHAUSTED
(HTF λ saturation); claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of trade-arrival flag λ=1{V≥floor} and
abs mid returns |r|; climax on |ρ| then fade -> TaarcFade/With/Both.
Not TARC λ×r; not UVARC V×|r|; not TAI climax-on-mean intensity;
not UVRC/SVRC/TSRC/SVARC/TSARC; not UVAC/SVAC/TSA; not Amihud |r|/V;
not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-arrival-"
    "abs-return-crosscorr (λ×{|r|,r} arrival-flag lattice done / HTF λ-sat risk): "
    "quote-arrival-return-crosscorr-htf — "
    "lag-1 cross-correlation of quote/mid-revision arrival and signed mid returns r "
    "(!= TAARC/TARC λ×|r|/r; != QAR mean revision intensity; != UVRC V×r; "
    "!= TAI/STAI/SVAI/VAI; != TSARC/UVARC/SVARC; != Amihud; != Kyle; != OFI). "
    "Do NOT reopen isomorphic trade-arrival-flag × return variants."
)'''

MECH = '''"mechanism": (
            "trade-arrival-abs-return-crosscorr "
            "(TAARC=lag-1 centered cross-corr of trade-arrival flag lambda=1{V>=floor} "
            "and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TaarcFade/With/Both); "
            "!= TARC lambda x signed-r; != UVARC V x |r|; != TAI mean intensity; "
            "!= UVRC/SVRC/TSRC/TSARC/SVARC; != UVAC/SVAC/TSA autocorr; "
            "!= Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def trade_arrival_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TAARC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of trade-arrival flag λ and abs mid returns |r|.

    λ[i] = 1 if V[i] ≥ vol_floor else 0 (count-event, not volume magnitude).

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("taarc win must be >= 4")

    vol = _volume_series(bars)
    n = len(vol)
    lam = (np.nan_to_num(np.asarray(vol, dtype=np.float64), nan=0.0) >= float(vol_floor) - EPS).astype(
        np.float64
    )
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
        lw = lam[i - win + 1 : i + 1]
        mu_l = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_l += float(lw[j])
            mu_a += float(aabs[i - win + j])
        mu_l /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_l = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(lw[j]) - mu_l
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_l += aa * aa
            den_a += bb * bb
        den = (den_l * den_a) ** 0.5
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
def is_taarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_taarc_fade(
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
        if not is_taarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_taarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def taarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "TaarcWith":
        return d
    if mode == "TaarcFade":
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
        ('MODE_NAMES = ("TarcFade", "TarcWith", "TarcBoth")',
         'MODE_NAMES = ("TaarcFade", "TaarcWith", "TaarcBoth")'),
        ("# Trade-arrival-flag×return lag-1 crosscorr window / volume event floor.",
         "# Trade-arrival-flag×abs-return lag-1 crosscorr window / volume event floor."),
        ("trade_arrival_return_crosscorr_htf", "trade_arrival_abs_return_crosscorr_htf"),
        ("trade_arrival_return_crosscorr_series", "trade_arrival_abs_return_crosscorr_series"),
        ("assert_trade_arrival_return_crosscorr_htf_geometry",
         "assert_trade_arrival_abs_return_crosscorr_htf_geometry"),
        ("register_trade_arrival_return_crosscorr_htf_runners",
         "register_trade_arrival_abs_return_crosscorr_htf_runners"),
        ("strat_trade_arrival_return_crosscorr_htf",
         "strat_trade_arrival_abs_return_crosscorr_htf"),
        ("is_tarc_climax", "is_taarc_climax"),
        ("find_tarc_fade", "find_taarc_fade"),
        ("tarc_side", "taarc_side"),
        ('"TarcWith"', '"TaarcWith"'),
        ('"TarcFade"', '"TaarcFade"'),
        ('"TarcBoth"', '"TaarcBoth"'),
        ("TarcFade", "TaarcFade"),
        ("TarcWith", "TaarcWith"),
        ("TarcBoth", "TaarcBoth"),
        ("tarc win", "taarc win"),
        ("tarc_win", "taarc_win"),
        ('"TRADE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         '"TRADE_ARRIVAL_ABS_RETURN_CROSSCORR_HTF"'),
        ("expected tarc fade", "expected taarc fade"),
        ("tarc climax", "taarc climax"),
        ("tarc fade", "taarc fade"),
        ("high trade-arrival-return-crosscorr regime",
         "high trade-arrival-abs-return-crosscorr regime"),
        ('reason="TRADE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         'reason="TRADE_ARRIVAL_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    # TARC_WIN -> TAARC_WIN (avoid double A from naive replace)
    text = re.sub(r"(?<![A-Za-z])TARC_WIN", "TAARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])TARC(?![A-Za-z_])", "TAARC", text)

    start = text.find("def trade_arrival_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_taarc_climax(")
    if c0 < 0:
        raise SystemExit("is_taarc_climax missing")
    c1 = text.find("\ndef assert_trade_arrival_abs_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_taarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected taarc fade at j=4 sign=+1 got side={side} j={j}")
    if taarc_side(1, "TaarcFade") != -1:
        raise RuntimeError("TaarcFade must fade high trade-arrival-abs-return-crosscorr regime")
    if taarc_side(1, "TaarcWith") != 1:
        raise RuntimeError("TaarcWith must follow high trade-arrival-abs-return-crosscorr regime")
    if taarc_side(1, "TaarcBoth") != -1:
        raise RuntimeError("TaarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_taarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg taarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_taarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+taarc climax must fire")
    if not is_taarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-taarc climax must fire on |rho|")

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

    # λ=1 on large |move| bars; sign flips on a different period → |r|≠signed-r link
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0 if mag > 0.5 else 0.0

    rho_hi, _ = trade_arrival_abs_return_crosscorr_series(
        bars_hi, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    warm = TAARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("TAARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"TAARC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse large-move arrivals
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        mag = 0.8 if (i % 3) == 0 else 0.05
        sgn = 1 if (i % 2) == 0 else -1
        step = sgn * mag
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0 if mag > 0.5 else 0.0

    rho_alt, _ = trade_arrival_abs_return_crosscorr_series(
        bars_alt, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    lo = warm
    taarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(taarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("TAARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"TAARC structured |rho| must be >0.05 got {alt_m}")

    from a6research.trade_arrival_return_crosscorr_htf_strats_v1 import (
        trade_arrival_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_return_crosscorr_series,
    )
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )
    from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1 import (
        trade_sign_abs_return_crosscorr_series,
    )
    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )

    # ≠ TARC: λ tracks |r| while signed r alternates → TAARC≫0, TARC weak
    taarc_hi, _ = trade_arrival_abs_return_crosscorr_series(
        bars_hi, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    tarc_hi, _ = trade_arrival_return_crosscorr_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    ah = np.nan_to_num(taarc_hi[lo:], nan=0.0)
    th = np.nan_to_num(tarc_hi[lo:], nan=0.0)
    if np.allclose(ah, th, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal TARC on |r|-link path")
    if float(np.max(np.abs(ah - th))) < 0.1:
        raise RuntimeError("TAARC must diverge from TARC when |r| vs signed-r differ")
    if float(np.nanmean(np.abs(taarc_hi[lo:]))) < 0.05:
        raise RuntimeError("TAARC on |r|-link path must have nonzero |rho|")

    # ≠ UVARC: always-present path (λ flat, V magnitude tracks |r|)
    bars_mag = np.zeros(n, dtype=dtype)
    level_m = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_m = level_m + step
        bars_mag["time"][i] = i
        bars_mag["open"][i] = level_m
        bars_mag["high"][i] = level_m + half
        bars_mag["low"][i] = level_m - half
        bars_mag["close"][i] = level_m + half * 0.9
        bars_mag["tick_volume"][i] = 5000.0 if mag > 0.5 else 100.0  # all ≥ floor

    taarc_mag, _ = trade_arrival_abs_return_crosscorr_series(
        bars_mag, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    uvarc_mag, _ = unsigned_volume_abs_return_crosscorr_series(
        bars_mag, win=24, vol_floor=VOL_FLOOR
    )
    if float(np.nanmean(np.abs(uvarc_mag[lo:]))) < 0.05:
        raise RuntimeError("UVARC on mag path must have structure")
    if float(np.nanmean(np.abs(taarc_mag[lo:]))) > 0.05:
        raise RuntimeError("TAARC on always-present path must be near-zero (λ flat)")
    tm = np.nan_to_num(taarc_mag[lo:], nan=0.0)
    um = np.nan_to_num(uvarc_mag[lo:], nan=0.0)
    if np.allclose(tm, um, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal UVARC on magnitude-only path")

    # ≠ TAI / UVRC on bars_hi; ≠ TSARC/SVARC on CLV-poison (sell when λ=1)
    tai_hi, _ = trade_arrival_intensity_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    uvrc_hi, _ = unsigned_volume_return_crosscorr_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    for name, ser in (("TAI", tai_hi), ("UVRC", uvrc_hi)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")

    bars_peer = np.zeros(n, dtype=dtype)
    level_p = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_p = level_p + step
        bars_peer["time"][i] = i
        bars_peer["open"][i] = level_p
        bars_peer["high"][i] = level_p + half
        bars_peer["low"][i] = level_p - half
        if mag > 0.5:
            bars_peer["close"][i] = level_p - half * 0.9  # sell on arrival
            bars_peer["tick_volume"][i] = 100.0
        else:
            bars_peer["close"][i] = level_p + half * 0.9
            bars_peer["tick_volume"][i] = 0.0
    taarc_p, _ = trade_arrival_abs_return_crosscorr_series(
        bars_peer, win=TAARC_WIN, vol_floor=VOL_FLOOR
    )
    tsarc_p, _ = trade_sign_abs_return_crosscorr_series(
        bars_peer, win=24, vol_floor=VOL_FLOOR
    )
    svarc_p, _ = signed_volume_abs_return_crosscorr_series(
        bars_peer, win=24, vol_floor=VOL_FLOOR
    )
    ap = np.nan_to_num(taarc_p[lo:], nan=0.0)
    if float(np.nanmean(np.abs(taarc_p[lo:]))) < 0.05:
        raise RuntimeError("TAARC on peer-poison path must have nonzero |rho|")
    for name, ser in (("TSARC", tsarc_p), ("SVARC", svarc_p)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ap, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")
        if float(np.max(np.abs(ap - other))) < 0.05:
            raise RuntimeError(f"TAARC must diverge from {name} on peer-poison path")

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
        if np.allclose(taarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"TAARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(taarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAARC path must not equal Amihud path")
'''

    g0 = text.find("def assert_trade_arrival_abs_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_arrival_abs_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"TARC_WIN"', '"TAARC_WIN"')
    text = text.replace(
        '"trade_arrival_return_crosscorr_series"',
        '"trade_arrival_abs_return_crosscorr_series"',
    )
    text = text.replace("tarc_win", "taarc_win")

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

    OUT_SHIELD = "thick_edge___TAARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_trade_arrival_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    # UPSTREAM_UVRC -> UPSTREAM_TARC pointing at TARC evidence
    text = text.replace("UPSTREAM_UVRC", "UPSTREAM_TARC")
    UP_TOKEN = "thick_edge___TARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_TARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_TARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif OUT_SHIELD in chunk:
        raise SystemExit("UPSTREAM unexpectedly OUT_SHIELD")
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    # Mass rename: insert abs carefully
    text = text.replace(
        "trade_arrival_return_crosscorr_htf",
        "trade_arrival_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "trade-arrival-return-crosscorr-htf",
        "trade-arrival-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "trade-arrival-return-crosscorr",
        "trade-arrival-abs-return-crosscorr",
    )
    text = text.replace(
        "TRADE_ARRIVAL_RETURN_CROSSCORR",
        "TRADE_ARRIVAL_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_TARCHTF", "THICK_EDGE_TAARCHTF"),
        ("THICK_EDGE_TARC", "THICK_EDGE_TAARC"),
        ("H-TARC-", "H-TAARC-"),
        ("TARCHTF", "TAARCHTF"),
        ("tarc-", "taarc-"),
        ("is_tarc_passer", "is_taarc_passer"),
        ("TarcFade", "TaarcFade"),
        ("TarcWith", "TaarcWith"),
        ("TarcBoth", "TaarcBoth"),
        ("tarc_win", "taarc_win"),
        ("TARC_WIN", "TAARC_WIN"),
        ("ortho_base_plus_tarc_admitted", "ortho_base_plus_taarc_admitted"),
        ("admitted trade-arrival-return-crosscorr",
         "admitted trade-arrival-abs-return-crosscorr"),
        ("trade-arrival-return lag-1 crosscorr",
         "trade-arrival-abs-return lag-1 crosscorr"),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(OUT_SHIELD, "thick_edge_trade_arrival_abs_return_crosscorr_htf_2026_12_10")
    text = text.replace(
        UP_TOKEN,
        "thick_edge_trade_arrival_return_crosscorr_htf_2026_12_10",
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

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-arrival-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-arrival-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_trade_arrival_return_crosscorr" not in text:
        text = text.replace(
            '"not_unsigned_volume_return_crosscorr": True,',
            '"not_trade_arrival_return_crosscorr": True,\n'
            '            "trade_arrival_return_crosscorr_exhausted_honored": True,\n'
            '            "not_unsigned_volume_return_crosscorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-arrival-abs-return-crosscorr HTF (λ×|r| lag-1 crosscorr + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_arrival_abs_return_crosscorr_htf_v1 import main  # noqa: E402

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

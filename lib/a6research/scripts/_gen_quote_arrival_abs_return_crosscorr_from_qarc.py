"""One-shot: quote_arrival_return_crosscorr_* -> quote_arrival_abs_return_crosscorr_*
(lag-1 cross-corr of mid-revision flag κ and |r|;
 ≠ QARC κ×r; ≠ QRIARC ι×|r|; ≠ TARC/TAARC λ).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "quote_arrival_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "quote_arrival_return_crosscorr_htf_v1.py"
DST_STRATS = (
    ROOT / "lib" / "a6research" / "quote_arrival_abs_return_crosscorr_htf_strats_v1.py"
)
DST_V1 = ROOT / "lib" / "a6research" / "quote_arrival_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_quote_arrival_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-arrival-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ quote-arrival-return-crosscorr-htf — lag-1 cross-corr of κ × *signed r*
    (here = mid-revision flag κ × *|r|*; quote-event × absolute move).
  - ≠ quote-revision-intensity-abs-return-crosscorr — ι × |r| (size, not flag).
  - ≠ quote-revision-intensity-return-crosscorr — ι × r.
  - ≠ quote-arrival-rate / quote-revision-intensity — climax on mean level.
  - ≠ TARC/TAARC λ×r/|r|; ≠ UVARC V×|r|; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of κ and |r|:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - κ_t = 1 if |Δm_t| / max(mid_{t−1}, ε) ≥ REV_FLOOR else 0
    (REV_FLOOR=1e-5 a priori — event indicator; size discarded).
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over QAARC_WIN (a priori = 24):
      ρ = mean((κ[k]−μ_κ)(|r|[k−1]−μ_|r|))
          / sqrt(mean((κ−μ_κ)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - QaarcFade → −d; QaarcWith → +d; QaarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-arrival-abs-return-crosscorr-htf

Upstream: quote-revision-intensity-abs-return-crosscorr (QRIARC ι×|r|) 0/24
FAMILY_EXHAUSTED (ι×{|r|,r} lattice done); claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of mid-revision arrival flag κ and abs
mid returns |r|; climax on |ρ| then fade -> QaarcFade/With/Both.
Not QARC κ×r; not QRIARC ι×|r|; not QRIRC ι×r; not QAR/QRI mean intensity;
not TARC/TAARC λ; not UVARC V×|r|; not Amihud; not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-arrival-"
    "abs-return-crosscorr (κ×{|r|,r} + ι×{|r|,r} quote lattice done): "
    "signed-quote-revision-return-crosscorr-htf — "
    "lag-1 cross-correlation of signed mid-revision δ=sign(Δmid) and signed mid returns r "
    "(!= QAARC κ×|r|; != QARC κ×r; != QRIARC ι×|r|; != QRIRC ι×r; "
    "!= QAR/QRI mean intensity; != TARC/TAARC; != Amihud; != Kyle; != OFI). "
    "Do NOT reopen quote-arrival-flag / revision-size × return isomorphic cells."
)'''

MECH = '''"mechanism": (
            "quote-arrival-abs-return-crosscorr "
            "(QAARC=lag-1 centered cross-corr of mid-revision flag kappa=1{|dmid|/mid>=floor} "
            "and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QaarcFade/With/Both); "
            "!= QARC kappa x signed-r; != QRIARC iota x |r|; != QRIRC iota x r; "
            "!= QAR/QRI mean intensity; != TARC/TAARC lambda x r/|r|; != UVARC V x |r|; "
            "!= Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def quote_arrival_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QAARC_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of mid-revision flag κ and abs mid returns |r|.

    κ[i] = 1 if |Δmid[i]| / max(mid[i−1], ε) ≥ rev_floor else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("qaarc win must be >= 4")

    mid = _mid_series(bars)
    n = len(mid)
    kappa = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            kappa[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
        rel = abs(m1 - m0) / max(abs(m0), EPS)
        kappa[i] = 1.0 if (np.isfinite(rel) and rel >= float(rev_floor) - EPS) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        kw = kappa[i - win + 1 : i + 1]
        mu_k = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_k += float(kw[j])
            mu_a += float(aabs[i - win + j])
        mu_k /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_k = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(kw[j]) - mu_k
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_k += aa * aa
            den_a += bb * bb
        den = (den_k * den_a) ** 0.5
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
def is_qaarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qaarc_fade(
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
        if not is_qaarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qaarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qaarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QaarcWith":
        return d
    if mode == "QaarcFade":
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
        ('MODE_NAMES = ("QarcFade", "QarcWith", "QarcBoth")',
         'MODE_NAMES = ("QaarcFade", "QaarcWith", "QaarcBoth")'),
        ("# Mid-revision-flag×return lag-1 crosscorr window / revision event floor.",
         "# Mid-revision-flag×abs-return lag-1 crosscorr window / revision event floor."),
        ("quote_arrival_return_crosscorr_htf", "quote_arrival_abs_return_crosscorr_htf"),
        ("quote_arrival_return_crosscorr_series", "quote_arrival_abs_return_crosscorr_series"),
        ("assert_quote_arrival_return_crosscorr_htf_geometry",
         "assert_quote_arrival_abs_return_crosscorr_htf_geometry"),
        ("register_quote_arrival_return_crosscorr_htf_runners",
         "register_quote_arrival_abs_return_crosscorr_htf_runners"),
        ("strat_quote_arrival_return_crosscorr_htf",
         "strat_quote_arrival_abs_return_crosscorr_htf"),
        ("is_qarc_climax", "is_qaarc_climax"),
        ("find_qarc_fade", "find_qaarc_fade"),
        ("qarc_side", "qaarc_side"),
        ('"QarcWith"', '"QaarcWith"'),
        ('"QarcFade"', '"QaarcFade"'),
        ('"QarcBoth"', '"QaarcBoth"'),
        ("QarcFade", "QaarcFade"),
        ("QarcWith", "QaarcWith"),
        ("QarcBoth", "QaarcBoth"),
        ("qarc win", "qaarc win"),
        ("qarc_win", "qaarc_win"),
        ('"QUOTE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         '"QUOTE_ARRIVAL_ABS_RETURN_CROSSCORR_HTF"'),
        ("expected qarc fade", "expected qaarc fade"),
        ("qarc climax", "qaarc climax"),
        ("qarc fade", "qaarc fade"),
        ("high quote-arrival-return-crosscorr regime",
         "high quote-arrival-abs-return-crosscorr regime"),
        ('reason="QUOTE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         'reason="QUOTE_ARRIVAL_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])QARC_WIN", "QAARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])QARC(?![A-Za-z_])", "QAARC", text)

    start = text.find("def quote_arrival_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_qaarc_climax(")
    if c0 < 0:
        raise SystemExit("is_qaarc_climax missing")
    c1 = text.find(
        "\ndef assert_quote_arrival_abs_return_crosscorr_htf_geometry(", c0
    )
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qaarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected qaarc fade at j=4 sign=+1 got side={side} j={j}")
    if qaarc_side(1, "QaarcFade") != -1:
        raise RuntimeError(
            "QaarcFade must fade high quote-arrival-abs-return-crosscorr regime"
        )
    if qaarc_side(1, "QaarcWith") != 1:
        raise RuntimeError(
            "QaarcWith must follow high quote-arrival-abs-return-crosscorr regime"
        )
    if qaarc_side(1, "QaarcBoth") != -1:
        raise RuntimeError("QaarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_qaarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg qaarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_qaarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+qaarc climax must fire")
    if not is_qaarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-qaarc climax must fire on |rho|")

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

    # κ=1 on large |move| bars; sign of move alternates → |r|≠signed-r link
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        mag = 1.0 if (i % 2) == 0 else 0.0  # zero move → κ=0 on odd
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=QAARC_WIN, rev_floor=REV_FLOOR
    )
    warm = QAARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("QAARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"QAARC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse large |revisions|
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        mag = 0.8 if (i % 3) == 0 else 0.0
        sgn = 1 if (i % 2) == 0 else -1
        step = sgn * mag
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = quote_arrival_abs_return_crosscorr_series(
        bars_alt, win=QAARC_WIN, rev_floor=REV_FLOOR
    )
    lo = warm
    qaarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(qaarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("QAARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"QAARC structured |rho| must be >0.05 got {alt_m}")

    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_revision_intensity_abs_return_crosscorr_htf_strats_v1 import (
        quote_revision_intensity_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.trade_arrival_abs_return_crosscorr_htf_strats_v1 import (
        trade_arrival_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )

    # ≠ QARC: κ tracks |r| while signed r alternates → QAARC≫0, QARC weak
    qaarc_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=QAARC_WIN, rev_floor=REV_FLOOR
    )
    qarc_hi, _ = quote_arrival_return_crosscorr_series(
        bars_hi, win=24, rev_floor=REV_FLOOR
    )
    ah = np.nan_to_num(qaarc_hi[lo:], nan=0.0)
    th = np.nan_to_num(qarc_hi[lo:], nan=0.0)
    if np.allclose(ah, th, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QAARC path must not equal QARC on |r|-link path")
    if float(np.max(np.abs(ah - th))) < 0.1:
        raise RuntimeError("QAARC must diverge from QARC when |r| vs signed-r differ")
    if float(np.nanmean(np.abs(qaarc_hi[lo:]))) < 0.05:
        raise RuntimeError("QAARC on |r|-link path must have nonzero |rho|")

    # ≠ QRIARC: always-revise path (κ≈1 flat) with size alternating → QRIARC structure, QAARC~0
    bars_sz = np.zeros(n, dtype=dtype)
    level_sz = float(base)
    for i in range(n):
        mag = 0.8 if (i % 2) == 0 else 0.05  # always revise → κ≈1
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_sz = level_sz + step
        bars_sz["time"][i] = i
        bars_sz["open"][i] = level_sz
        bars_sz["high"][i] = level_sz + half
        bars_sz["low"][i] = level_sz - half
        bars_sz["close"][i] = level_sz + half * 0.9
        bars_sz["tick_volume"][i] = 20000.0 if (i % 2) == 1 else 100.0

    qaarc_sz, _ = quote_arrival_abs_return_crosscorr_series(
        bars_sz, win=QAARC_WIN, rev_floor=REV_FLOOR
    )
    qriarc_sz, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_sz, win=24, flow_mult=1.5
    )
    qs = np.nan_to_num(qaarc_sz[lo:], nan=0.0)
    qi = np.nan_to_num(qriarc_sz[lo:], nan=0.0)
    if float(np.nanmean(np.abs(qriarc_sz[lo:]))) < 0.05:
        raise RuntimeError("QRIARC on size-vary path must have structure")
    if float(np.nanmean(np.abs(qaarc_sz[lo:]))) > 0.08:
        raise RuntimeError("QAARC on always-revise path must be near-zero (κ flat)")
    if np.allclose(qs, qi, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QAARC path must not equal QRIARC on size-vary path")

    # ≠ QAR / TAARC / UVARC on bars_hi
    qar_hi, _ = quote_arrival_rate_series(bars_hi, win=24, rev_floor=REV_FLOOR)
    taarc_hi, _ = trade_arrival_abs_return_crosscorr_series(bars_hi, win=24, vol_floor=1.0)
    uvarc_hi, _ = unsigned_volume_abs_return_crosscorr_series(bars_hi, win=24, vol_floor=1.0)
    for name, ser in (("QAR", qar_hi), ("TAARC", taarc_hi), ("UVARC", uvarc_hi)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QAARC path must not equal {name} path")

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
        other, _ = fn(bars_alt, win=24, vol_floor=1.0)
        if np.allclose(qaarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QAARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(qaarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("QAARC path must not equal Amihud path")
'''

    g0 = text.find(
        "def assert_quote_arrival_abs_return_crosscorr_htf_geometry() -> None:"
    )
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quote_arrival_abs_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"QARC_WIN"', '"QAARC_WIN"')
    text = text.replace(
        '"quote_arrival_return_crosscorr_series"',
        '"quote_arrival_abs_return_crosscorr_series"',
    )

    if "rolling_mean_mag" not in text:
        raise SystemExit("rolling_mean_mag missing")
    if "QaarcFade" not in text:
        raise SystemExit("QaarcFade missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___QAARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_quote_arrival_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    text = text.replace("UPSTREAM_TAARC", "UPSTREAM_QRIARC")
    UP_TOKEN = "thick_edge___QRIARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_QRIARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_QRIARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_trade_arrival_abs_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_trade_arrival_abs_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "quote_arrival_return_crosscorr_htf",
        "quote_arrival_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "quote-arrival-return-crosscorr-htf",
        "quote-arrival-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "quote-arrival-return-crosscorr",
        "quote-arrival-abs-return-crosscorr",
    )
    text = text.replace(
        "QUOTE_ARRIVAL_RETURN_CROSSCORR",
        "QUOTE_ARRIVAL_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_QARCHTF", "THICK_EDGE_QAARCHTF"),
        ("THICK_EDGE_QARC", "THICK_EDGE_QAARC"),
        ("H-QARC-", "H-QAARC-"),
        ("QARCHTF", "QAARCHTF"),
        ("qarc-", "qaarc-"),
        ("is_qarc_passer", "is_qaarc_passer"),
        ("QarcFade", "QaarcFade"),
        ("QarcWith", "QaarcWith"),
        ("QarcBoth", "QaarcBoth"),
        ("qarc_win", "qaarc_win"),
        ("QARC_WIN", "QAARC_WIN"),
        ("ortho_base_plus_qarc_admitted", "ortho_base_plus_qaarc_admitted"),
        ("admitted quote-arrival-return-crosscorr",
         "admitted quote-arrival-abs-return-crosscorr"),
        ("quote-arrival-return lag-1 crosscorr",
         "quote-arrival-abs-return lag-1 crosscorr"),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(
        OUT_SHIELD, "thick_edge_quote_arrival_abs_return_crosscorr_htf_2026_12_10"
    )
    text = text.replace(
        UP_TOKEN,
        "thick_edge_quote_revision_intensity_abs_return_crosscorr_htf_2026_12_10",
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
        'FAMILY = "quote-arrival-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "signed-quote-revision-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_quote_arrival_return_crosscorr" not in text:
        text = text.replace(
            '"not_trade_arrival_abs_return_crosscorr": True,',
            '"not_quote_arrival_return_crosscorr": True,\n'
            '            "quote_arrival_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_revision_intensity_abs_return_crosscorr": True,\n'
            '            "quote_revision_intensity_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_revision_intensity_return_crosscorr": True,\n'
            '            "not_trade_arrival_abs_return_crosscorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: quote-arrival-abs-return-crosscorr HTF (κ×|r| lag-1 + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.quote_arrival_abs_return_crosscorr_htf_v1 import main  # noqa: E402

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

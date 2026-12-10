"""One-shot: signed_quote_revision_return_crosscorr_* ->
signed_quote_revision_abs_return_crosscorr_*
(lag-1 cross-corr of δ=sign(Δmid) and |r|;
 ≠ SQRC δ×r; ≠ QAARC κ×|r|; ≠ QRIARC ι×|r|).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = (
    ROOT / "lib" / "a6research" / "signed_quote_revision_return_crosscorr_htf_strats_v1.py"
)
SRC_V1 = ROOT / "lib" / "a6research" / "signed_quote_revision_return_crosscorr_htf_v1.py"
DST_STRATS = (
    ROOT
    / "lib"
    / "a6research"
    / "signed_quote_revision_abs_return_crosscorr_htf_strats_v1.py"
)
DST_V1 = (
    ROOT / "lib" / "a6research" / "signed_quote_revision_abs_return_crosscorr_htf_v1.py"
)
DST_RUNNER = (
    ROOT
    / "lib"
    / "a6research"
    / "scripts"
    / "run_signed_quote_revision_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-quote-revision-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-quote-revision-return-crosscorr — δ × *signed r*
    (here = δ=sign(Δmid) × *|r|*; volatility-link).
  - ≠ quote-arrival-abs-return-crosscorr — κ × |r| (flag, not sign).
  - ≠ quote-revision-intensity-abs-return — ι × |r| (size, not sign).
  - ≠ QARC/QAARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC; ≠ paused / fake leverage.
  - Ban reopening κ/ι × r/|r| and SQRC δ×r isomorphic cells.

Mechanism (frozen before any cell result) — lag-1 cross-corr of δ and |r|:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - δ_t = sign(Δm_t) if |Δm_t|/max(mid_{t−1},ε) ≥ REV_FLOOR else 0.
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over SQARC_WIN (a priori = 24):
      ρ = mean((δ[k]−μ_δ)(|r|[k−1]−μ_|r|))
          / sqrt(mean((δ−μ_δ)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - SqarcFade → −d; SqarcWith → +d; SqarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-quote-revision-abs-return-crosscorr-htf

Upstream: signed-quote-revision-return-crosscorr (SQRC δ×r) 0/24
FAMILY_EXHAUSTED (strong fade but n_is/edge wall); claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of signed mid-revision δ=sign(Δmid)
and abs mid returns |r|; climax on |ρ| then fade -> SqarcFade/With/Both.
Not SQRC δ×r; not QAARC κ×|r|; not QARC κ×r; not QRIARC ι×|r|; not QRIRC ι×r;
not QAR/QRI; not TARC/TAARC; not Amihud; not Kyle/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-quote-"
    "revision-abs-return-crosscorr (δ×{|r|,r} signed-revision lattice done; "
    "κ/ι×r/|r| already closed): "
    "effective-spread-return-crosscorr-htf — "
    "lag-1 cross-correlation of effective/relative spread and signed mid returns r "
    "(!= SQARC δ×|r|; != SQRC δ×r; != QAARC/QARC; != QRIARC/QRIRC; "
    "!= QAR/QRI; != TARC/TAARC; != Amihud |r|/V; != Kyle; != OFI). "
    "Do NOT reopen quote-flag/size/sign × return isomorphic cells."
)'''

MECH = '''"mechanism": (
            "signed-quote-revision-abs-return-crosscorr "
            "(SQARC=lag-1 centered cross-corr of signed mid-revision delta=sign(dmid) "
            "and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SqarcFade/With/Both); "
            "!= SQRC delta x signed-r; != QAARC kappa x |r|; != QARC kappa x r; "
            "!= QRIARC iota x |r|; != QRIRC iota x r; != QAR/QRI mean intensity; "
            "!= TARC/TAARC lambda x r/|r|; != Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_quote_revision_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SQARC_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of signed mid-revision δ=sign(Δmid) and abs |r|.

    δ[i] = sign(Δmid[i]) if |Δmid|/mid ≥ rev_floor else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("sqarc win must be >= 4")

    mid = _mid_series(bars)
    n = len(mid)
    delta = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            delta[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
        dm = m1 - m0
        rel = abs(dm) / max(abs(m0), EPS)
        if not np.isfinite(rel) or rel < float(rev_floor) - EPS:
            delta[i] = 0.0
        elif abs(dm) <= EPS:
            delta[i] = 0.0
        else:
            delta[i] = 1.0 if dm > 0 else -1.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        dw = delta[i - win + 1 : i + 1]
        mu_d = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_d += float(dw[j])
            mu_a += float(aabs[i - win + j])
        mu_d /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_d = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(dw[j]) - mu_d
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_d += aa * aa
            den_a += bb * bb
        den = (den_d * den_a) ** 0.5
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
def is_sqarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_sqarc_fade(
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
        if not is_sqarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_sqarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def sqarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SqarcWith":
        return d
    if mode == "SqarcFade":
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
        ('MODE_NAMES = ("SqrcFade", "SqrcWith", "SqrcBoth")',
         'MODE_NAMES = ("SqarcFade", "SqarcWith", "SqarcBoth")'),
        ("# Signed-mid-revision×return lag-1 crosscorr window / revision event floor.",
         "# Signed-mid-revision×abs-return lag-1 crosscorr window / revision event floor."),
        ("signed_quote_revision_return_crosscorr_htf",
         "signed_quote_revision_abs_return_crosscorr_htf"),
        ("signed_quote_revision_return_crosscorr_series",
         "signed_quote_revision_abs_return_crosscorr_series"),
        ("assert_signed_quote_revision_return_crosscorr_htf_geometry",
         "assert_signed_quote_revision_abs_return_crosscorr_htf_geometry"),
        ("register_signed_quote_revision_return_crosscorr_htf_runners",
         "register_signed_quote_revision_abs_return_crosscorr_htf_runners"),
        ("strat_signed_quote_revision_return_crosscorr_htf",
         "strat_signed_quote_revision_abs_return_crosscorr_htf"),
        ("is_sqrc_climax", "is_sqarc_climax"),
        ("find_sqrc_fade", "find_sqarc_fade"),
        ("sqrc_side", "sqarc_side"),
        ('"SqrcWith"', '"SqarcWith"'),
        ('"SqrcFade"', '"SqarcFade"'),
        ('"SqrcBoth"', '"SqarcBoth"'),
        ("SqrcFade", "SqarcFade"),
        ("SqrcWith", "SqarcWith"),
        ("SqrcBoth", "SqarcBoth"),
        ("sqrc win", "sqarc win"),
        ("sqrc_win", "sqarc_win"),
        ('"SIGNED_QUOTE_REVISION_RETURN_CROSSCORR_HTF"',
         '"SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR_HTF"'),
        ("expected sqrc fade", "expected sqarc fade"),
        ("sqrc climax", "sqarc climax"),
        ("sqrc fade", "sqarc fade"),
        ("high signed-quote-revision-return-crosscorr regime",
         "high signed-quote-revision-abs-return-crosscorr regime"),
        ('reason="SIGNED_QUOTE_REVISION_RETURN_CROSSCORR_HTF"',
         'reason="SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    # SQRC_WIN -> SQARC_WIN carefully (avoid SQARCRC)
    text = re.sub(r"(?<![A-Za-z])SQRC_WIN", "SQARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SQRC(?![A-Za-z_])", "SQARC", text)

    start = text.find("def signed_quote_revision_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_sqarc_climax(")
    if c0 < 0:
        raise SystemExit("is_sqarc_climax missing")
    c1 = text.find(
        "\ndef assert_signed_quote_revision_abs_return_crosscorr_htf_geometry(", c0
    )
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_sqarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected sqarc fade at j=4 sign=+1 got side={side} j={j}")
    if sqarc_side(1, "SqarcFade") != -1:
        raise RuntimeError(
            "SqarcFade must fade high signed-quote-revision-abs-return-crosscorr regime"
        )
    if sqarc_side(1, "SqarcWith") != 1:
        raise RuntimeError(
            "SqarcWith must follow high signed-quote-revision-abs-return-crosscorr regime"
        )
    if sqarc_side(1, "SqarcBoth") != -1:
        raise RuntimeError("SqarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_sqarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg sqarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_sqarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+sqarc climax must fire")
    if not is_sqarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-sqarc climax must fire on |rho|")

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

    # Asymmetric: large ups / tiny downs → δ positively tracks |r|
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.8 if (i % 2) == 0 else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    warm = SQARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SQARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"SQARC hi |rho| must be >0.05 got {hi_abs}")

    # Block signed revisions (runs of + then −)
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_alt, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    lo = warm
    sqarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(sqarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SQARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"SQARC structured |rho| must be >0.02 got {alt_m}")

    from a6research.signed_quote_revision_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_return_crosscorr_series,
    )
    from a6research.quote_arrival_abs_return_crosscorr_htf_strats_v1 import (
        quote_arrival_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_revision_intensity_abs_return_crosscorr_htf_strats_v1 import (
        quote_revision_intensity_abs_return_crosscorr_series,
    )
    from a6research.trade_sign_abs_return_crosscorr_htf_strats_v1 import (
        trade_sign_abs_return_crosscorr_series,
    )

    # ≠ SQRC: fixed |r| alternating sign → SQRC high, SQARC≈0 (centered |r| flat)
    bars_fix = np.zeros(n, dtype=dtype)
    level_fix = float(base)
    for i in range(n):
        step = 0.005 * level_fix if (i % 2) == 0 else -0.005 * level_fix
        level_fix = level_fix + step
        bars_fix["time"][i] = i
        bars_fix["open"][i] = level_fix
        bars_fix["high"][i] = level_fix + half
        bars_fix["low"][i] = level_fix - half
        bars_fix["close"][i] = level_fix + half * 0.9
        bars_fix["tick_volume"][i] = 100.0

    sqarc_fix, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_fix, win=SQARC_WIN, rev_floor=REV_FLOOR
    )
    sqrc_fix, _ = signed_quote_revision_return_crosscorr_series(
        bars_fix, win=24, rev_floor=REV_FLOOR
    )
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    af = np.nan_to_num(sqarc_fix[lo:], nan=0.0)
    tf = np.nan_to_num(sqrc_fix[lo:], nan=0.0)
    if float(np.nanmean(np.abs(sqrc_fix[lo:]))) < 0.05:
        raise RuntimeError("SQRC on fixed-|r| path must have structure")
    if float(np.nanmean(np.abs(sqarc_fix[lo:]))) > 0.08:
        raise RuntimeError("SQARC on fixed-|r| path must be near-zero")
    if np.allclose(af, tf, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SQARC path must not equal SQRC on fixed-|r| path")
    if float(np.max(np.abs(af - tf))) < 0.1:
        raise RuntimeError("SQARC must diverge from SQRC when |r| vs signed-r differ")

    # ≠ QAARC / QARC / QRIARC / TSARC
    qaarc_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=REV_FLOOR
    )
    qarc_hi, _ = quote_arrival_return_crosscorr_series(bars_hi, win=24, rev_floor=REV_FLOOR)
    qriarc_hi, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_hi, win=24, flow_mult=1.5
    )
    tsarc_hi, _ = trade_sign_abs_return_crosscorr_series(bars_hi, win=24, vol_floor=1.0)
    for name, ser in (
        ("QAARC", qaarc_hi),
        ("QARC", qarc_hi),
        ("QRIARC", qriarc_hi),
        ("TSARC", tsarc_hi),
    ):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SQARC path must not equal {name} path")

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
        if np.allclose(sqarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SQARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(sqarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SQARC path must not equal Amihud path")
'''

    g0 = text.find(
        "def assert_signed_quote_revision_abs_return_crosscorr_htf_geometry() -> None:"
    )
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find(
        "\ndef strat_signed_quote_revision_abs_return_crosscorr_htf(", g_body
    )
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SQRC_WIN"', '"SQARC_WIN"')
    text = text.replace(
        '"signed_quote_revision_return_crosscorr_series"',
        '"signed_quote_revision_abs_return_crosscorr_series"',
    )

    if "rolling_mean_mag" not in text:
        raise SystemExit("rolling_mean_mag missing")
    if "SqarcFade" not in text:
        raise SystemExit("SqarcFade missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___SQARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_signed_quote_revision_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    text = text.replace("UPSTREAM_QAARC", "UPSTREAM_SQRC")
    UP_TOKEN = "thick_edge___SQRC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_SQRC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_SQRC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_quote_arrival_abs_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_quote_arrival_abs_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "signed_quote_revision_return_crosscorr_htf",
        "signed_quote_revision_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-quote-revision-return-crosscorr-htf",
        "signed-quote-revision-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "signed-quote-revision-return-crosscorr",
        "signed-quote-revision-abs-return-crosscorr",
    )
    text = text.replace(
        "SIGNED_QUOTE_REVISION_RETURN_CROSSCORR",
        "SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_SQRCHTF", "THICK_EDGE_SQARCHTF"),
        ("THICK_EDGE_SQRC", "THICK_EDGE_SQARC"),
        ("H-SQRC-", "H-SQARC-"),
        ("SQRCHTF", "SQARCHTF"),
        ("sqrc-", "sqarc-"),
        ("is_sqrc_passer", "is_sqarc_passer"),
        ("SqrcFade", "SqarcFade"),
        ("SqrcWith", "SqarcWith"),
        ("SqrcBoth", "SqarcBoth"),
        ("sqrc_win", "sqarc_win"),
        ("SQRC_WIN", "SQARC_WIN"),
        ("ortho_base_plus_sqrc_admitted", "ortho_base_plus_sqarc_admitted"),
        ("admitted signed-quote-revision-return-crosscorr",
         "admitted signed-quote-revision-abs-return-crosscorr"),
        ("signed-quote-revision-return lag-1 crosscorr",
         "signed-quote-revision-abs-return lag-1 crosscorr"),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(
        OUT_SHIELD,
        "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
    )
    text = text.replace(
        UP_TOKEN,
        "thick_edge_signed_quote_revision_return_crosscorr_htf_2026_12_10",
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
        'FAMILY = "signed-quote-revision-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "effective-spread-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_signed_quote_revision_return_crosscorr" not in text:
        text = text.replace(
            '"not_quote_arrival_abs_return_crosscorr": True,',
            '"not_signed_quote_revision_return_crosscorr": True,\n'
            '            "signed_quote_revision_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_arrival_abs_return_crosscorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-quote-revision-abs-return-crosscorr HTF (δ×|r| lag-1 + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_quote_revision_abs_return_crosscorr_htf_v1 import main  # noqa: E402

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

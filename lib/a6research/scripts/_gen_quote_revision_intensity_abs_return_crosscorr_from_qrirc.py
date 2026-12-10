"""One-shot: quote_revision_intensity_return_crosscorr_* ->
quote_revision_intensity_abs_return_crosscorr_*
(lag-1 cross-corr of flow-gated |Δmid|/mid size ι and |r|;
 ≠ QRIRC ι×r; ≠ QARC κ×r; ≠ QAR/QRI mean intensity).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = (
    ROOT / "lib" / "a6research" / "quote_revision_intensity_return_crosscorr_htf_strats_v1.py"
)
SRC_V1 = ROOT / "lib" / "a6research" / "quote_revision_intensity_return_crosscorr_htf_v1.py"
DST_STRATS = (
    ROOT
    / "lib"
    / "a6research"
    / "quote_revision_intensity_abs_return_crosscorr_htf_strats_v1.py"
)
DST_V1 = (
    ROOT / "lib" / "a6research" / "quote_revision_intensity_abs_return_crosscorr_htf_v1.py"
)
DST_RUNNER = (
    ROOT
    / "lib"
    / "a6research"
    / "scripts"
    / "run_quote_revision_intensity_abs_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-revision-intensity-abs-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ quote-revision-intensity-return-crosscorr-htf — lag-1 cross-corr of ι × *signed r*
    (here = flow-gated |Δmid|/mid size ι × *|r|*; volatility-link).
  - ≠ quote-arrival-return-crosscorr-htf — binary κ × signed r.
  - ≠ quote-revision-intensity-htf — climax on mean gated revision *level*.
  - ≠ quote-arrival-rate-htf — mean revision *count* rate.
  - ≠ TARC/TAARC λ×r/|r|; ≠ UVARC V×|r|; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of ι and |r|:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - s_t = signed volume (CLV·V); flow gate on prior bar:
      |s_{t−1}| ≥ FLOW_MULT · mean(|s|[t−W … t−1]) (FLOW_MULT=1.5; W=24).
  - Per-bar revision size:
      ι_t = |Δm_t| / max(mid_{t−1}, ε)  if flow gate; else 0.
  - Per-bar abs mid return |r|[i] = |(mid[i]−mid[i−1]) / mid[i−1]|.
  - Rolling centered lag-1 cross-corr over QRIARC_WIN (a priori = 24):
      ρ = mean((ι[k]−μ_ι)(|r|[k−1]−μ_|r|))
          / sqrt(mean((ι−μ_ι)²)·mean((|r|−μ_|r|)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - QriarcFade → −d; QriarcWith → +d; QriarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-revision-intensity-abs-return-crosscorr-htf

Upstream: quote-revision-intensity-return-crosscorr (QRIRC ι×r) 0/24
FAMILY_EXHAUSTED (strong fade but n_is/OOS wall); claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of flow-gated |Δmid|/mid revision size ι
and abs mid returns |r|; climax on |ρ| then fade -> QriarcFade/With/Both.
Not QRIRC ι×r; not QARC κ×r; not QAR/QRI mean intensity climax; not TARC/TAARC λ;
not UVARC V×|r|; not Amihud |r|/V; not Kyle/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-revision-"
    "intensity-abs-return-crosscorr (ι×{|r|,r} revision-size lattice done): "
    "quote-arrival-abs-return-crosscorr-htf — "
    "lag-1 cross-correlation of mid-revision arrival flag κ and abs mid returns |r| "
    "(!= QRIARC ι×|r|; != QRIRC ι×r; != QARC κ×r; != QAR/QRI mean intensity; "
    "!= TARC/TAARC; != UVARC V×|r|; != Amihud; != Kyle; != OFI). "
    "Do NOT reopen flow-gated revision-size × return isomorphic cells."
)'''

MECH = '''"mechanism": (
            "quote-revision-intensity-abs-return-crosscorr "
            "(QRIARC=lag-1 centered cross-corr of flow-gated |dmid|/mid size iota "
            "and abs mid returns |r|; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QriarcFade/With/Both); "
            "!= QRIRC iota x signed-r; != QARC kappa x r; != QAR/QRI mean intensity; "
            "!= TARC/TAARC lambda x r/|r|; != UVARC V x |r|; "
            "!= Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def quote_revision_intensity_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QRIARC_WIN,
    flow_mult: float = FLOW_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of flow-gated |Δmid|/mid size ι and abs |r|.

    ι[t] = |Δmid[t]|/mid[t−1] if |s[t−1]| ≥ FLOW_MULT·mean(|s|) else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("qriarc win must be >= 4")

    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series

    mid = _mid_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(mid)
    abs_s = np.abs(np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0))
    mean_abs_s = rolling_mean_mag(abs_s, win)

    iota = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            iota[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0
        s_prev = float(signed[i - 1]) if np.isfinite(signed[i - 1]) else 0.0
        mas = float(mean_abs_s[i - 1]) if np.isfinite(mean_abs_s[i - 1]) else 0.0
        if mas <= EPS or abs(s_prev) < float(flow_mult) * mas - EPS:
            iota[i] = 0.0
        else:
            rel = abs(m1 - m0) / max(abs(m0), EPS)
            iota[i] = rel if np.isfinite(rel) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        iw = iota[i - win + 1 : i + 1]
        mu_i = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_i += float(iw[j])
            mu_a += float(aabs[i - win + j])
        mu_i /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_i = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(iw[j]) - mu_i
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_i += aa * aa
            den_a += bb * bb
        den = (den_i * den_a) ** 0.5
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
def is_qriarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qriarc_fade(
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
        if not is_qriarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qriarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qriarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QriarcWith":
        return d
    if mode == "QriarcFade":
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
        ('MODE_NAMES = ("QrircFade", "QrircWith", "QrircBoth")',
         'MODE_NAMES = ("QriarcFade", "QriarcWith", "QriarcBoth")'),
        ("# Flow-gated revision-size×return lag-1 crosscorr window / flow gate.",
         "# Flow-gated revision-size×abs-return lag-1 crosscorr window / flow gate."),
        ("quote_revision_intensity_return_crosscorr_htf",
         "quote_revision_intensity_abs_return_crosscorr_htf"),
        ("quote_revision_intensity_return_crosscorr_series",
         "quote_revision_intensity_abs_return_crosscorr_series"),
        ("assert_quote_revision_intensity_return_crosscorr_htf_geometry",
         "assert_quote_revision_intensity_abs_return_crosscorr_htf_geometry"),
        ("register_quote_revision_intensity_return_crosscorr_htf_runners",
         "register_quote_revision_intensity_abs_return_crosscorr_htf_runners"),
        ("strat_quote_revision_intensity_return_crosscorr_htf",
         "strat_quote_revision_intensity_abs_return_crosscorr_htf"),
        ("is_qrirc_climax", "is_qriarc_climax"),
        ("find_qrirc_fade", "find_qriarc_fade"),
        ("qrirc_side", "qriarc_side"),
        ('"QrircWith"', '"QriarcWith"'),
        ('"QrircFade"', '"QriarcFade"'),
        ('"QrircBoth"', '"QriarcBoth"'),
        ("QrircFade", "QriarcFade"),
        ("QrircWith", "QriarcWith"),
        ("QrircBoth", "QriarcBoth"),
        ("qrirc win", "qriarc win"),
        ("qrirc_win", "qriarc_win"),
        ('"QUOTE_REVISION_INTENSITY_RETURN_CROSSCORR_HTF"',
         '"QUOTE_REVISION_INTENSITY_ABS_RETURN_CROSSCORR_HTF"'),
        ("expected qrirc fade", "expected qriarc fade"),
        ("qrirc climax", "qriarc climax"),
        ("qrirc fade", "qriarc fade"),
        ("high quote-revision-intensity-return-crosscorr regime",
         "high quote-revision-intensity-abs-return-crosscorr regime"),
        ('reason="QUOTE_REVISION_INTENSITY_RETURN_CROSSCORR_HTF"',
         'reason="QUOTE_REVISION_INTENSITY_ABS_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])QRIRC_WIN", "QRIARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])QRIRC(?![A-Za-z_])", "QRIARC", text)

    start = text.find("def quote_revision_intensity_abs_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_qriarc_climax(")
    if c0 < 0:
        raise SystemExit("is_qriarc_climax missing")
    c1 = text.find(
        "\ndef assert_quote_revision_intensity_abs_return_crosscorr_htf_geometry(", c0
    )
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qriarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected qriarc fade at j=4 sign=+1 got side={side} j={j}")
    if qriarc_side(1, "QriarcFade") != -1:
        raise RuntimeError(
            "QriarcFade must fade high quote-revision-intensity-abs-return-crosscorr regime"
        )
    if qriarc_side(1, "QriarcWith") != 1:
        raise RuntimeError(
            "QriarcWith must follow high quote-revision-intensity-abs-return-crosscorr regime"
        )
    if qriarc_side(1, "QriarcBoth") != -1:
        raise RuntimeError("QriarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_qriarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg qriarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_qriarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+qriarc climax must fire")
    if not is_qriarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-qriarc climax must fire on |rho|")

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

    # Large |moves| after spike signed flow; sign of move alternates → |r|≠signed-r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        mag = 0.8 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9  # buy CLV → +s
        bars_hi["tick_volume"][i] = 20000.0 if (i % 2) == 1 else 100.0

    rho_hi, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_hi, win=QRIARC_WIN, flow_mult=FLOW_MULT
    )
    warm = QRIARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("QRIARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"QRIARC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse large |revisions| after flow spikes
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        mag = 0.8 if (i % 3) == 0 else 0.02
        sgn = 1 if (i % 2) == 0 else -1
        step = sgn * mag
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 20000.0 if (i % 3) == 2 else 100.0

    rho_alt, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_alt, win=QRIARC_WIN, flow_mult=FLOW_MULT
    )
    lo = warm
    qriarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(qriarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("QRIARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.02):
        raise RuntimeError(f"QRIARC structured |rho| must be >0.02 got {alt_m}")

    from a6research.quote_revision_intensity_return_crosscorr_htf_strats_v1 import (
        quote_revision_intensity_return_crosscorr_series,
    )
    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )
    from a6research.trade_arrival_abs_return_crosscorr_htf_strats_v1 import (
        trade_arrival_abs_return_crosscorr_series,
    )
    from a6research.unsigned_volume_abs_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_abs_return_crosscorr_series,
    )

    # ≠ QRIRC: ι tracks |r| while signed r alternates → QRIARC≫0, QRIRC weak
    qriarc_hi, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_hi, win=QRIARC_WIN, flow_mult=FLOW_MULT
    )
    qrirc_hi, _ = quote_revision_intensity_return_crosscorr_series(
        bars_hi, win=24, flow_mult=FLOW_MULT
    )
    ah = np.nan_to_num(qriarc_hi[lo:], nan=0.0)
    th = np.nan_to_num(qrirc_hi[lo:], nan=0.0)
    if np.allclose(ah, th, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QRIARC path must not equal QRIRC on |r|-link path")
    if float(np.max(np.abs(ah - th))) < 0.1:
        raise RuntimeError("QRIARC must diverge from QRIRC when |r| vs signed-r differ")
    if float(np.nanmean(np.abs(qriarc_hi[lo:]))) < 0.05:
        raise RuntimeError("QRIARC on |r|-link path must have nonzero |rho|")

    # ≠ QARC / QRI / QAR / TAARC / UVARC on size-vary always-revise path
    bars_sz = np.zeros(n, dtype=dtype)
    level_sz = float(base)
    for i in range(n):
        mag = 0.8 if (i % 2) == 0 else 0.05
        sgn = 1 if (i % 4) < 2 else -1
        step = sgn * mag
        level_sz = level_sz + step
        bars_sz["time"][i] = i
        bars_sz["open"][i] = level_sz
        bars_sz["high"][i] = level_sz + half
        bars_sz["low"][i] = level_sz - half
        bars_sz["close"][i] = level_sz + half * 0.9
        bars_sz["tick_volume"][i] = 20000.0 if (i % 2) == 1 else 100.0

    qriarc_sz, _ = quote_revision_intensity_abs_return_crosscorr_series(
        bars_sz, win=QRIARC_WIN, flow_mult=FLOW_MULT
    )
    qarc_sz, _ = quote_arrival_return_crosscorr_series(bars_sz, win=24, rev_floor=1e-5)
    qri_sz, _ = quote_revision_intensity_series(bars_sz, win=24, flow_mult=FLOW_MULT)
    qar_sz, _ = quote_arrival_rate_series(bars_sz, win=24, rev_floor=1e-5)
    taarc_sz, _ = trade_arrival_abs_return_crosscorr_series(bars_sz, win=24, vol_floor=1.0)
    uvarc_sz, _ = unsigned_volume_abs_return_crosscorr_series(bars_sz, win=24, vol_floor=1.0)
    qs = np.nan_to_num(qriarc_sz[lo:], nan=0.0)
    if float(np.nanmean(np.abs(qriarc_sz[lo:]))) < 0.05:
        raise RuntimeError("QRIARC on size-vary path must have structure")
    for name, ser in (
        ("QARC", qarc_sz),
        ("QRI", qri_sz),
        ("QAR", qar_sz),
        ("TAARC", taarc_sz),
        ("UVARC", uvarc_sz),
    ):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(qs, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QRIARC path must not equal {name} path")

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
        if np.allclose(qriarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QRIARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(qriarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("QRIARC path must not equal Amihud path")
'''

    g0 = text.find(
        "def assert_quote_revision_intensity_abs_return_crosscorr_htf_geometry() -> None:"
    )
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find(
        "\ndef strat_quote_revision_intensity_abs_return_crosscorr_htf(", g_body
    )
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"QRIRC_WIN"', '"QRIARC_WIN"')
    text = text.replace(
        '"quote_revision_intensity_return_crosscorr_series"',
        '"quote_revision_intensity_abs_return_crosscorr_series"',
    )

    if "rolling_mean_mag" not in text:
        raise SystemExit("rolling_mean_mag missing")
    if "FLOW_MULT" not in text:
        raise SystemExit("FLOW_MULT missing")
    if "QriarcFade" not in text:
        raise SystemExit("QriarcFade missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___QRIARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_quote_revision_intensity_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    text = text.replace("UPSTREAM_QARC", "UPSTREAM_QRIRC")
    UP_TOKEN = "thick_edge___QRIRC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_QRIRC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_QRIRC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_quote_arrival_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_quote_arrival_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "quote_revision_intensity_return_crosscorr_htf",
        "quote_revision_intensity_abs_return_crosscorr_htf",
    )
    text = text.replace(
        "quote-revision-intensity-return-crosscorr-htf",
        "quote-revision-intensity-abs-return-crosscorr-htf",
    )
    text = text.replace(
        "quote-revision-intensity-return-crosscorr",
        "quote-revision-intensity-abs-return-crosscorr",
    )
    text = text.replace(
        "QUOTE_REVISION_INTENSITY_RETURN_CROSSCORR",
        "QUOTE_REVISION_INTENSITY_ABS_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_QRIRCHTF", "THICK_EDGE_QRIARCHTF"),
        ("THICK_EDGE_QRIRC", "THICK_EDGE_QRIARC"),
        ("H-QRIRC-", "H-QRIARC-"),
        ("QRIRCHTF", "QRIARCHTF"),
        ("qrirc-", "qriarc-"),
        ("is_qrirc_passer", "is_qriarc_passer"),
        ("QrircFade", "QriarcFade"),
        ("QrircWith", "QriarcWith"),
        ("QrircBoth", "QriarcBoth"),
        ("qrirc_win", "qriarc_win"),
        ("QRIRC_WIN", "QRIARC_WIN"),
        ("ortho_base_plus_qrirc_admitted", "ortho_base_plus_qriarc_admitted"),
        ("admitted quote-revision-intensity-return-crosscorr",
         "admitted quote-revision-intensity-abs-return-crosscorr"),
        ("quote-revision-intensity-return lag-1 crosscorr",
         "quote-revision-intensity-abs-return lag-1 crosscorr"),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(
        OUT_SHIELD,
        "thick_edge_quote_revision_intensity_abs_return_crosscorr_htf_2026_12_10",
    )
    text = text.replace(
        UP_TOKEN,
        "thick_edge_quote_revision_intensity_return_crosscorr_htf_2026_12_10",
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
        'FAMILY = "quote-revision-intensity-abs-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-arrival-abs-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_quote_revision_intensity_return_crosscorr" not in text:
        text = text.replace(
            '"not_quote_arrival_return_crosscorr": True,',
            '"not_quote_revision_intensity_return_crosscorr": True,\n'
            '            "quote_revision_intensity_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_arrival_return_crosscorr": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: quote-revision-intensity-abs-return-crosscorr HTF (ι×|r| lag-1 + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.quote_revision_intensity_abs_return_crosscorr_htf_v1 import main  # noqa: E402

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

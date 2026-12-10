"""One-shot: signed_quote_revision_abs_return_crosscorr_* ->
effective_spread_return_crosscorr_*
(lag-1 cross-corr of relative effective spread S=2|C−M|/M and signed mid r;
 ≠ SQARC δ×|r|; ≠ SQRC δ×r; ≠ ES−RS intensity; ≠ Amihud |r|/V; ≠ Roll cov).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = (
    ROOT / "lib" / "a6research" / "signed_quote_revision_abs_return_crosscorr_htf_strats_v1.py"
)
SRC_V1 = (
    ROOT / "lib" / "a6research" / "signed_quote_revision_abs_return_crosscorr_htf_v1.py"
)
DST_STRATS = (
    ROOT / "lib" / "a6research" / "effective_spread_return_crosscorr_htf_strats_v1.py"
)
DST_V1 = ROOT / "lib" / "a6research" / "effective_spread_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT
    / "lib"
    / "a6research"
    / "scripts"
    / "run_effective_spread_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: effective-spread-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-quote-revision-abs-return-crosscorr — δ × |r| (quote-sign lattice).
  - ≠ signed-quote-revision-return-crosscorr — δ × signed r.
  - ≠ QAARC/QARC/QRIARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC.
  - ≠ espread-rspread-htf — ES−RS *intensity* climax→fade (not crosscorr with r).
  - ≠ roll-effective-spread-htf — Roll (1984) serial-cov S only.
  - ≠ amihud-illiquidity-htf — |r|/V ILLIQ average.
  - ≠ Corwin–Schultz / Abdi–Ranaldo / FHT / EDGE / Effective Tick level S.
  - Ban reopening κ/ι/δ × r/|r| quote isomorphic cells; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of S and r:
  - mid M_t = (high+low)/2; close P_t = C_t.
  - Relative effective spread S_t = 2·|P_t − M_t| / max(|M_t|,ε)
    (OHLC effective-spread proxy; ≠ ES−RS; ≠ Roll cov; ≠ Amihud).
  - Signed mid return r_t = (M_t − M_{t−1}) / M_{t−1} (0 if invalid).
  - Rolling centered lag-1 cross-corr over ESRC_WIN (a priori = 24):
      ρ = mean((S[k]−μ_S)(r[k−1]−μ_r))
          / sqrt(mean((S−μ_S)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - EsrcFade → −d; EsrcWith → +d; EsrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — effective-spread-return-crosscorr-htf

Upstream: signed-quote-revision-abs-return-crosscorr (SQARC δ×|r|) 0/24
FAMILY_EXHAUSTED (strong fade but n_is/edge wall); κ/ι/δ × r/|r| quote lattice
exhausted. Claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of relative effective spread
S=2|C−M|/M and signed mid returns r; climax on |ρ| then fade ->
EsrcFade/With/Both.
Not SQARC δ×|r|; not SQRC δ×r; not QAARC/QARC; not QRIARC/QRIRC;
not QAR/QRI; not TARC/TAARC; not ES−RS intensity; not Amihud; not Roll;
not Kyle/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after effective-"
    "spread-return-crosscorr (relative ES × signed r; quote sign/flag/size "
    "× return lattice already closed): "
    "realized-spread-return-crosscorr-htf — "
    "lag-1 cross-correlation of realized spread RS=2q(P−M_{t+τ})/M and signed "
    "mid returns r "
    "(!= ESRC S×r; != ES−RS intensity; != SQARC/SQRC; != QAARC/QARC; "
    "!= QRIARC/QRIRC; != Amihud |r|/V; != Roll cov; != Kyle; != OFI). "
    "Do NOT reopen quote-flag/size/sign × return isomorphic cells."
)'''

MECH = '''"mechanism": (
            "effective-spread-return-crosscorr "
            "(ESRC=lag-1 centered cross-corr of relative effective spread "
            "S=2|C-M|/M and signed mid returns r; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> EsrcFade/With/Both); "
            "!= SQARC delta x |r|; != SQRC delta x signed-r; "
            "!= QAARC/QARC; != QRIARC/QRIRC; != QAR/QRI; "
            "!= TARC/TAARC; != ES-RS intensity; != Amihud |r|/V; != Roll cov; "
            "!= Kyle; != OFI; != RVOL; != HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def effective_spread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ESRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of relative effective spread S and signed r.

    S[i] = 2·|C[i] − M[i]| / max(|M[i]|,ε)
    r[i] = (M[i] − M[i−1]) / M[i−1]

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("esrc win must be >= 4")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    spread = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m1 = float(mid[i])
        c1 = float(close[i])
        if not (np.isfinite(m1) and np.isfinite(c1)) or abs(m1) <= EPS:
            spread[i] = 0.0
        else:
            s = 2.0 * abs(c1 - m1) / abs(m1)
            spread[i] = float(s) if np.isfinite(s) else 0.0
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = spread[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
            bb = float(ret[i - win + j]) - mu_r
            num += aa * bb
            den_s += aa * aa
            den_r += bb * bb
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

GEOM_BODY = '''
    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_esrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected esrc fade at j=4 sign=+1 got side={side} j={j}")
    if esrc_side(1, "EsrcFade") != -1:
        raise RuntimeError(
            "EsrcFade must fade high effective-spread-return-crosscorr regime"
        )
    if esrc_side(1, "EsrcWith") != 1:
        raise RuntimeError(
            "EsrcWith must follow high effective-spread-return-crosscorr regime"
        )
    if esrc_side(1, "EsrcBoth") != -1:
        raise RuntimeError("EsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_esrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg esrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_esrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+esrc climax must fire")
    if not is_esrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-esrc climax must fire on |rho|")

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

    # Structured: large relative ES co-moves with same-bar mid moves (then lag-1)
    # Alternate wide-close-off-mid with directional mid steps.
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.6 if (i % 2) == 0 else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        # Widen HL and park close near high when step large → large S
        hw = half * (8.0 if abs(step) > 0.2 else 1.0)
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        bars_hi["close"][i] = level + hw * 0.95 if step > 0 else level - hw * 0.95
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = effective_spread_return_crosscorr_series(bars_hi, win=ESRC_WIN)
    warm = ESRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("ESRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.03):
        raise RuntimeError(f"ESRC hi |rho| must be >0.03 got {hi_abs}")

    # Block mid moves with constant relative ES (close≈mid)
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt  # S≈0
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = effective_spread_return_crosscorr_series(bars_alt, win=ESRC_WIN)
    lo = warm
    esrc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(esrc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("ESRC must stay in [-1,1]")
    # S≈0 → rho≈0
    if float(np.nanmean(np.abs(rho_alt[warm:]))) > 0.08:
        raise RuntimeError("ESRC on near-zero S path must be near-zero")

    from a6research.signed_quote_revision_abs_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_abs_return_crosscorr_series,
    )
    from a6research.signed_quote_revision_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_return_crosscorr_series,
    )
    from a6research.quote_arrival_abs_return_crosscorr_htf_strats_v1 import (
        quote_arrival_abs_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.roll_effective_spread_htf_strats_v1 import (
        one_bar_delta,
        roll_effective_spread,
        roll_serial_cov,
    )

    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)

    # ≠ SQARC / SQRC on same bars_hi
    sqarc_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    sqrc_hi, _ = signed_quote_revision_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    for name, ser in (("SQARC", sqarc_hi), ("SQRC", sqrc_hi)):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(ah, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"ESRC path must not equal {name} path")
        if float(np.max(np.abs(ah - other))) < 0.05:
            raise RuntimeError(f"ESRC must diverge from {name}")

    qaarc_hi, _ = quote_arrival_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    other_q = np.nan_to_num(qaarc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_q, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal QAARC path")

    # ≠ ES−RS intensity (level, not crosscorr)
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    ers_v = np.nan_to_num(ers[lo:], nan=0.0)
    if np.allclose(ah, ers_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal ES-RS intensity path")

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal Amihud path")

    dp = one_bar_delta(bars_hi)
    g = roll_serial_cov(dp, cov_win=12)
    roll_s = roll_effective_spread(g)
    if np.allclose(ah, np.nan_to_num(roll_s[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("ESRC path must not equal Roll path")

    # Flat mid + varying S → ESRC near-zero (no return co-movement)
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        hw = half * (1.0 + (i % 5))
        bars_flat["high"][i] = base + hw
        bars_flat["low"][i] = base - hw
        bars_flat["close"][i] = base + hw * (0.9 if (i % 2) == 0 else -0.9)
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = effective_spread_return_crosscorr_series(bars_flat, win=ESRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("ESRC on flat-mid path must be weak")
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
        ("signed_quote_revision_abs_return_crosscorr_htf", "effective_spread_return_crosscorr_htf"),
        ("signed_quote_revision_abs_return_crosscorr_series", "effective_spread_return_crosscorr_series"),
        ("signed-quote-revision-abs-return-crosscorr", "effective-spread-return-crosscorr"),
        ("SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR", "EFFECTIVE_SPREAD_RETURN_CROSSCORR"),
        ("SqarcFade", "EsrcFade"),
        ("SqarcWith", "EsrcWith"),
        ("SqarcBoth", "EsrcBoth"),
        ("is_sqarc_climax", "is_esrc_climax"),
        ("find_sqarc_fade", "find_esrc_fade"),
        ("sqarc_side", "esrc_side"),
        ("sqarc_win", "esrc_win"),
        ("SQARC_WIN", "ESRC_WIN"),
        ("REV_FLOOR", "ESRC_WIN"),  # scrub leftover constant refs carefully later
    ]
    # Avoid REV_FLOOR -> ESRC_WIN collision: do REV_FLOOR removal after targeted replace
    pairs_safe = [p for p in pairs if p[0] != "REV_FLOOR"]
    text = _replace_pairs(text, pairs_safe)

    # Drop REV_FLOOR constant line; keep ESRC_WIN only
    text = re.sub(
        r"\n# Signed-mid-revision×abs-return lag-1 crosscorr window / revision event floor\.\n"
        r"ESRC_WIN = 24\nREV_FLOOR = 1e-5\n",
        "\n# Relative-effective-spread×signed-return lag-1 crosscorr window.\n"
        "ESRC_WIN = 24\n",
        text,
        count=1,
    )
    # If original comment already renamed oddly:
    text = re.sub(
        r"\n# [^\n]*lag-1 crosscorr window[^\n]*\nESRC_WIN = 24\nREV_FLOOR = 1e-5\n",
        "\n# Relative-effective-spread×signed-return lag-1 crosscorr window.\n"
        "ESRC_WIN = 24\n",
        text,
        count=1,
    )
    text = text.replace("REV_FLOOR = 1e-5\n", "")
    text = re.sub(r",\s*rev_floor: float = REV_FLOOR", "", text)
    text = re.sub(r",\s*rev_floor=REV_FLOOR", "", text)
    text = re.sub(r",\s*rev_floor=1e-5", "", text)

    # Replace series function body
    s0 = text.find("def effective_spread_return_crosscorr_series(")
    if s0 < 0:
        raise SystemExit("series fn missing after rename")
    s1 = text.find("\ndef bounce_signs(", s0)
    if s1 < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:s0] + SERIES_FN.lstrip("\n") + text[s1:]

    # Replace geometry assert body
    g0 = text.find("def assert_effective_spread_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_effective_spread_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + GEOM_BODY + "\n\n" + text[g1 + 1 :]

    # strat params: drop rev_floor usage
    text = re.sub(
        r"\n\s*rev_floor = float\(params\.get\(\"rev_floor\",[^\n]+\)\n",
        "\n",
        text,
    )
    text = text.replace(
        "effective_spread_return_crosscorr_series(\n"
        "        bars, win=esrc_win, rev_floor=rev_floor\n    )",
        "effective_spread_return_crosscorr_series(bars, win=esrc_win)",
    )
    text = text.replace(
        "effective_spread_return_crosscorr_series(bars, win=esrc_win, rev_floor=rev_floor)",
        "effective_spread_return_crosscorr_series(bars, win=esrc_win)",
    )

    # __all__ / exports cleanup if REV_FLOOR listed
    text = text.replace('"REV_FLOOR",\n', "")
    text = text.replace(", \"REV_FLOOR\"", "")

    if "EsrcFade" not in text:
        raise SystemExit("EsrcFade missing")
    if "S=2" not in text and "2·|P" not in STRATS_HEADER:
        pass
    if "effective_spread_return_crosscorr_series" not in text:
        raise SystemExit("series name missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___ESRC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    text = text.replace("UPSTREAM_SQRC", "UPSTREAM_SQARC")
    UP_TOKEN = "thick_edge___SQARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_SQARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_SQARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_signed_quote_revision_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_signed_quote_revision_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        # already shielded OUT may have broken; search abs path
        chunk2 = chunk
        raise SystemExit(f"UPSTREAM path not found: {chunk[:280]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "signed_quote_revision_abs_return_crosscorr_htf",
        "effective_spread_return_crosscorr_htf",
    )
    text = text.replace(
        "signed-quote-revision-abs-return-crosscorr-htf",
        "effective-spread-return-crosscorr-htf",
    )
    text = text.replace(
        "signed-quote-revision-abs-return-crosscorr",
        "effective-spread-return-crosscorr",
    )
    text = text.replace(
        "SIGNED_QUOTE_REVISION_ABS_RETURN_CROSSCORR",
        "EFFECTIVE_SPREAD_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_SQARCHTF", "THICK_EDGE_ESRCHTF"),
        ("THICK_EDGE_SQARC", "THICK_EDGE_ESRC"),
        ("H-SQARC-", "H-ESRC-"),
        ("SQARCHTF", "ESRCHTF"),
        ("sqarc-", "esrc-"),
        ("is_sqarc_passer", "is_esrc_passer"),
        ("SqarcFade", "EsrcFade"),
        ("SqarcWith", "EsrcWith"),
        ("SqarcBoth", "EsrcBoth"),
        ("sqarc_win", "esrc_win"),
        ("SQARC_WIN", "ESRC_WIN"),
        ("REV_FLOOR", "ESRC_WIN_PLACEHOLDER_DROP"),
        ("ortho_base_plus_sqarc_admitted", "ortho_base_plus_esrc_admitted"),
        (
            "admitted signed-quote-revision-abs-return-crosscorr",
            "admitted effective-spread-return-crosscorr",
        ),
        (
            "signed-quote-revision-abs-return lag-1 crosscorr",
            "effective-spread-return lag-1 crosscorr",
        ),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace("ESRC_WIN_PLACEHOLDER_DROP", "ESRC_WIN")
    # Remove duplicate ESRC_WIN if REV was mapped poorly in params dumps — leave as-is

    text = text.replace(
        OUT_SHIELD,
        "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10",
    )
    text = text.replace(
        UP_TOKEN,
        "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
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
        'FAMILY = "effective-spread-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "realized-spread-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_signed_quote_revision_abs_return_crosscorr" not in text:
        text = text.replace(
            '"not_signed_quote_revision_return_crosscorr": True,',
            '"not_signed_quote_revision_abs_return_crosscorr": True,\n'
            '            "signed_quote_revision_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_quote_revision_return_crosscorr": True,',
        )
    if "not_espread_rspread" not in text:
        text = text.replace(
            '"not_roll_effective_spread": True,',
            '"not_espread_rspread": True,\n'
            '            "espread_rspread_exhausted_honored": True,\n'
            '            "not_roll_effective_spread": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: effective-spread-return-crosscorr HTF (S×r lag-1 + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.effective_spread_return_crosscorr_htf_v1 import main  # noqa: E402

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

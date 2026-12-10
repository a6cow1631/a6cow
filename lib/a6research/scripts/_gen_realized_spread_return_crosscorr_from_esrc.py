"""One-shot: effective_spread_return_crosscorr_* ->
realized_spread_return_crosscorr_*
(lag-1 cross-corr of relative realized spread RS=2q(P−M_{t+τ})/M and signed r;
 ≠ ESRC S×r; ≠ ES−RS intensity; ≠ SQARC/SQRC; ≠ Amihud; ≠ Roll).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = (
    ROOT / "lib" / "a6research" / "effective_spread_return_crosscorr_htf_strats_v1.py"
)
SRC_V1 = ROOT / "lib" / "a6research" / "effective_spread_return_crosscorr_htf_v1.py"
DST_STRATS = (
    ROOT / "lib" / "a6research" / "realized_spread_return_crosscorr_htf_strats_v1.py"
)
DST_V1 = ROOT / "lib" / "a6research" / "realized_spread_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT
    / "lib"
    / "a6research"
    / "scripts"
    / "run_realized_spread_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: realized-spread-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ effective-spread-return-crosscorr — relative *effective* S=2|C−M|/M × r.
  - ≠ espread-rspread-htf — |ES−RS| *intensity* climax→fade (not crosscorr).
  - ≠ SQARC/SQRC; ≠ QAARC/QARC/QRIARC/QRIRC; ≠ QAR/QRI; ≠ TARC/TAARC.
  - ≠ roll-effective-spread-htf — Roll serial-cov S only.
  - ≠ amihud-illiquidity-htf — |r|/V ILLIQ average.
  - Ban reopening κ/ι/δ × r/|r| quote cells; ≠ paused / fake leverage.

Mechanism (frozen before any cell result) — lag-1 cross-corr of RS and r:
  - mid M_t = (high+low)/2; close P_t = C_t.
  - s_t = V·(2·CLV−1); q_t = sign(s_t) with last non-zero carry.
  - Horizon RS_TAU=1 (a priori): at bar i (≥τ) attribute trade k=i−τ:
      RS_rel[i] = 2·q_k·(P_k − M_i) / max(|M_k|,ε)
    (relative realized spread; known only when M_i arrives; ≠ ESRC |C−M|;
     ≠ |ES−RS| intensity).
  - Signed mid return r_t = (M_t − M_{t−1}) / M_{t−1}.
  - Rolling centered lag-1 cross-corr over RSRC_WIN (a priori = 24):
      ρ = mean((RS[k]−μ_RS)(r[k−1]−μ_r))
          / sqrt(mean((RS−μ_RS)²)·mean((r−μ_r)²))
    Warm → NaN (warm = win+tau+1). Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j]).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|.
  - RsrcFade → −d; RsrcWith → +d; RsrcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — realized-spread-return-crosscorr-htf

Upstream: effective-spread-return-crosscorr (ESRC S×r) 0/24
FAMILY_EXHAUSTED (strong fade but n_is/edge wall). Claimable session_order
maintains ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of relative realized spread
RS=2q(P−M_{t+τ})/M and signed mid returns r; climax on |ρ| then fade ->
RsrcFade/With/Both.
Not ESRC S×r; not ES−RS intensity; not SQARC/SQRC; not QAARC/QARC;
not QRIARC/QRIRC; not Amihud; not Roll; not Kyle/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after realized-"
    "spread-return-crosscorr (RS × signed r; ES×r already closed; quote "
    "sign/flag/size × return lattice closed): "
    "quoted-relative-spread-return-crosscorr-htf — "
    "lag-1 cross-correlation of quoted relative spread (H−L)/M and signed "
    "mid returns r "
    "(!= RSRC RS×r; != ESRC S×r; != ES−RS intensity; != SQARC/SQRC; "
    "!= Amihud |r|/V; != Roll cov; != Kyle; != OFI). "
    "Do NOT reopen quote-flag/size/sign × return isomorphic cells."
)'''

MECH = '''"mechanism": (
            "realized-spread-return-crosscorr "
            "(RSRC=lag-1 centered cross-corr of relative realized spread "
            "RS=2q(P-M_{t+tau})/M and signed mid returns r; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> RsrcFade/With/Both); "
            "!= ESRC S=2|C-M|/M x r; != ES-RS intensity; "
            "!= SQARC delta x |r|; != SQRC delta x signed-r; "
            "!= QAARC/QARC; != QRIARC/QRIRC; != QAR/QRI; "
            "!= TARC/TAARC; != Amihud |r|/V; != Roll cov; "
            "!= Kyle; != OFI; != RVOL; != HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def realized_spread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = RSRC_WIN,
    tau: int = RS_TAU,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of relative realized spread RS and signed r.

    At bar i (≥τ), trade k=i−τ:
      RS_rel[i] = 2·q_k·(P_k − M_i) / max(|M_k|,ε)
    r[i] = (M[i] − M[i−1]) / M[i−1]

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("rsrc win must be >= 4")
    if tau < 1:
        raise ValueError("rsrc tau must be >= 1")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)

    rs = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i >= tau:
            k = i - tau
            mk = float(mid[k])
            mi = float(mid[i])
            pk = float(close[k])
            qk = float(q[k])
            if (
                np.isfinite(mk)
                and np.isfinite(mi)
                and np.isfinite(pk)
                and np.isfinite(qk)
                and abs(mk) > EPS
                and abs(qk) > EPS
            ):
                val = 2.0 * qk * (pk - mi) / abs(mk)
                rs[i] = float(val) if np.isfinite(val) else 0.0
            else:
                rs[i] = 0.0
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + tau + 1
    for i in range(warm, n):
        sw = rs[i - win + 1 : i + 1]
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
    side, j = find_rsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected rsrc fade at j=4 sign=+1 got side={side} j={j}")
    if rsrc_side(1, "RsrcFade") != -1:
        raise RuntimeError(
            "RsrcFade must fade high realized-spread-return-crosscorr regime"
        )
    if rsrc_side(1, "RsrcWith") != 1:
        raise RuntimeError(
            "RsrcWith must follow high realized-spread-return-crosscorr regime"
        )
    if rsrc_side(1, "RsrcBoth") != -1:
        raise RuntimeError("RsrcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_rsrc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg rsrc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_rsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+rsrc climax must fire")
    if not is_rsrc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-rsrc climax must fire on |rho|")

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

    # Structured: directional mid moves + close biased with trade side → RS structure
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.5 if (i % 2) == 0 else -0.08
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        hw = half * 4.0
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        # Close near high on up steps → positive CLV / signed volume proxy
        bars_hi["close"][i] = level + hw * 0.9 if step > 0 else level - hw * 0.9
        bars_hi["tick_volume"][i] = 100.0

    rho_hi, _ = realized_spread_return_crosscorr_series(
        bars_hi, win=RSRC_WIN, tau=RS_TAU
    )
    warm = RSRC_WIN + RS_TAU + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("RSRC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.02):
        raise RuntimeError(f"RSRC hi |rho| must be >0.02 got {hi_abs}")

    # Flat mid → RS≈0 (M_i≈M_k) and r≈0 → rho≈0
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base + half * (0.5 if (i % 2) == 0 else -0.5)
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = realized_spread_return_crosscorr_series(
        bars_flat, win=RSRC_WIN, tau=RS_TAU
    )
    lo = warm
    flat_v = np.nan_to_num(rho_flat[lo:], nan=0.0)
    if float(np.max(np.abs(flat_v))) > 1.0 + 1e-6:
        raise RuntimeError("RSRC must stay in [-1,1]")
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("RSRC on flat-mid path must be weak")

    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.signed_quote_revision_abs_return_crosscorr_htf_strats_v1 import (
        signed_quote_revision_abs_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.roll_effective_spread_htf_strats_v1 import (
        one_bar_delta,
        roll_effective_spread,
        roll_serial_cov,
    )

    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)

    # ≠ ESRC on same bars
    esrc_hi, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    other_e = np.nan_to_num(esrc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_e, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal ESRC path")
    if float(np.max(np.abs(ah - other_e))) < 0.05:
        raise RuntimeError("RSRC must diverge from ESRC")

    # ≠ SQARC
    sqarc_hi, _ = signed_quote_revision_abs_return_crosscorr_series(
        bars_hi, win=24, rev_floor=1e-5
    )
    other_s = np.nan_to_num(sqarc_hi[lo:], nan=0.0)
    if np.allclose(ah, other_s, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal SQARC path")

    # ≠ ES−RS intensity
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    ers_v = np.nan_to_num(ers[lo:], nan=0.0)
    if np.allclose(ah, ers_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal ES-RS intensity path")

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal Amihud path")

    dp2 = one_bar_delta(bars_hi)
    g = roll_serial_cov(dp2, cov_win=12)
    roll_s = roll_effective_spread(g)
    if np.allclose(ah, np.nan_to_num(roll_s[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("RSRC path must not equal Roll path")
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

    # Ensure imports for q / signed volume
    if "trade_direction_from_signed" not in text:
        text = text.replace(
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
            "from a6research.glosten_harris_htf_strats_v1 import trade_direction_from_signed\n"
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
        )

    pairs = [
        ("effective_spread_return_crosscorr_htf", "realized_spread_return_crosscorr_htf"),
        ("effective_spread_return_crosscorr_series", "realized_spread_return_crosscorr_series"),
        ("effective-spread-return-crosscorr", "realized-spread-return-crosscorr"),
        ("EFFECTIVE_SPREAD_RETURN_CROSSCORR", "REALIZED_SPREAD_RETURN_CROSSCORR"),
        ("EsrcFade", "RsrcFade"),
        ("EsrcWith", "RsrcWith"),
        ("EsrcBoth", "RsrcBoth"),
        ("is_esrc_climax", "is_rsrc_climax"),
        ("find_esrc_fade", "find_rsrc_fade"),
        ("esrc_side", "rsrc_side"),
        ("esrc_win", "rsrc_win"),
        ("ESRC_WIN", "RSRC_WIN"),
    ]
    text = _replace_pairs(text, pairs)

    text = re.sub(
        r"\n# Relative-effective-spread×signed-return lag-1 crosscorr window\.\n"
        r"RSRC_WIN = 24\n",
        "\n# Relative-realized-spread×signed-return lag-1 crosscorr window / horizon.\n"
        "RSRC_WIN = 24\n"
        "RS_TAU = 1\n",
        text,
        count=1,
    )
    if "RS_TAU" not in text:
        text = text.replace(
            "RSRC_WIN = 24\n",
            "RSRC_WIN = 24\nRS_TAU = 1\n",
            1,
        )

    s0 = text.find("def realized_spread_return_crosscorr_series(")
    if s0 < 0:
        raise SystemExit("series fn missing after rename")
    s1 = text.find("\ndef bounce_signs(", s0)
    if s1 < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:s0] + SERIES_FN.lstrip("\n") + text[s1:]

    g0 = text.find("def assert_realized_spread_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_realized_spread_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + GEOM_BODY + "\n\n" + text[g1 + 1 :]

    # strat: add tau param; warm uses tau
    text = text.replace(
        'rsrc_win = int(params.get("rsrc_win", RSRC_WIN))\n',
        'rsrc_win = int(params.get("rsrc_win", RSRC_WIN))\n'
        '    rs_tau = int(params.get("rs_tau", RS_TAU))\n',
    )
    text = text.replace(
        "if look < 4 or fade_max < 1 or rsrc_win != RSRC_WIN:",
        "if look < 4 or fade_max < 1 or rsrc_win != RSRC_WIN or rs_tau != RS_TAU:",
    )
    text = text.replace(
        'raise ValueError("look/fade_max/esrc_win invalid")',
        'raise ValueError("look/fade_max/rsrc_win/rs_tau invalid")',
    )
    text = text.replace(
        'raise ValueError("look/fade_max/rsrc_win invalid")',
        'raise ValueError("look/fade_max/rsrc_win/rs_tau invalid")',
    )
    text = text.replace(
        "realized_spread_return_crosscorr_series(\n        bars, win=rsrc_win\n    )",
        "realized_spread_return_crosscorr_series(\n"
        "        bars, win=rsrc_win, tau=rs_tau\n    )",
    )
    text = text.replace(
        "realized_spread_return_crosscorr_series(bars, win=rsrc_win)",
        "realized_spread_return_crosscorr_series(bars, win=rsrc_win, tau=rs_tau)",
    )
    text = text.replace(
        "warm = max(look, atr_len, fade_max, rsrc_win) + 2",
        "warm = max(look, atr_len, fade_max, rsrc_win + rs_tau) + 2",
    )

    if '"RS_TAU"' not in text and "RS_TAU" in text:
        text = text.replace(
            '"RSRC_WIN",\n',
            '"RSRC_WIN",\n    "RS_TAU",\n',
        )

    if "RsrcFade" not in text:
        raise SystemExit("RsrcFade missing")
    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___RSRC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    text = text.replace("UPSTREAM_SQARC", "UPSTREAM_ESRC")
    UP_TOKEN = "thick_edge___ESRC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_ESRC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_ESRC missing")
    chunk = text[idx_u : idx_u + 500]
    if "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    elif "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:300]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 500 :]

    # Protect V1 header from later global replace of effective-spread...
    text = text.replace(
        "effective_spread_return_crosscorr_htf",
        "realized_spread_return_crosscorr_htf",
    )
    # Avoid corrupting header "Upstream: effective-spread..." — do kebab after shielding header
    header_end = text.find('from __future__')
    body = text[header_end:]
    head = text[:header_end]
    body = body.replace(
        "effective-spread-return-crosscorr-htf",
        "realized-spread-return-crosscorr-htf",
    )
    body = body.replace(
        "effective-spread-return-crosscorr",
        "realized-spread-return-crosscorr",
    )
    text = head + body
    text = text.replace(
        "EFFECTIVE_SPREAD_RETURN_CROSSCORR",
        "REALIZED_SPREAD_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_ESRCHTF", "THICK_EDGE_RSRCHTF"),
        ("THICK_EDGE_ESRC", "THICK_EDGE_RSRC"),
        ("H-ESRC-", "H-RSRC-"),
        ("ESRCHTF", "RSRCHTF"),
        ("esrc-", "rsrc-"),
        ("is_esrc_passer", "is_rsrc_passer"),
        ("EsrcFade", "RsrcFade"),
        ("EsrcWith", "RsrcWith"),
        ("EsrcBoth", "RsrcBoth"),
        ("esrc_win", "rsrc_win"),
        ("ESRC_WIN", "RSRC_WIN"),
        ("ortho_base_plus_esrc_admitted", "ortho_base_plus_rsrc_admitted"),
        (
            "admitted effective-spread-return-crosscorr",
            "admitted realized-spread-return-crosscorr",
        ),
        (
            "effective-spread-return lag-1 crosscorr",
            "realized-spread-return lag-1 crosscorr",
        ),
    ]
    text = _replace_pairs(text, pairs)

    text = text.replace(
        OUT_SHIELD,
        "thick_edge_realized_spread_return_crosscorr_htf_2026_12_10",
    )
    text = text.replace(
        UP_TOKEN,
        "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10",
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
        'FAMILY = "realized-spread-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quoted-relative-spread-return-crosscorr-htf"',
        text,
        count=1,
    )

    # Add rs_tau to TF specs
    text = text.replace(
        '"rsrc_win": RSRC_WIN,\n        "modes":',
        '"rsrc_win": RSRC_WIN,\n        "rs_tau": RS_TAU,\n        "modes":',
    )
    text = text.replace(
        '"rsrc_win": int(_tf["rsrc_win"]),\n                "mode_name":',
        '"rsrc_win": int(_tf["rsrc_win"]),\n'
        '                "rs_tau": int(_tf["rs_tau"]),\n'
        '                "mode_name":',
    )
    text = text.replace(
        "f\"-W{int(spec['rsrc_win'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['rsrc_win'])}\"\n"
        "        f\"-T{int(spec['rs_tau'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
    )

    # Import RS_TAU
    text = text.replace(
        "    RSRC_WIN,\n    MODE_NAMES,",
        "    RSRC_WIN,\n    RS_TAU,\n    MODE_NAMES,",
    )

    if "not_effective_spread_return_crosscorr" not in text:
        text = text.replace(
            '"not_signed_quote_revision_abs_return_crosscorr": True,',
            '"not_effective_spread_return_crosscorr": True,\n'
            '            "effective_spread_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_quote_revision_abs_return_crosscorr": True,',
        )

    # Patch remaining rev_floor-free param dumps to include rs_tau
    text = text.replace(
        '"rsrc_win": int(spec["rsrc_win"]),\n                        "retest_max":',
        '"rsrc_win": int(spec["rsrc_win"]),\n'
        '                        "rs_tau": int(spec["rs_tau"]),\n'
        '                        "retest_max":',
    )
    text = text.replace(
        "f\"rsrc_win={spec['rsrc_win']} mode={spec['mode_name']}; \"",
        "f\"rsrc_win={spec['rsrc_win']} rs_tau={spec['rs_tau']} mode={spec['mode_name']}; \"",
    )
    text = text.replace(
        '"rsrc_win": int(spec["rsrc_win"]),\n            "time_stop_bars":',
        '"rsrc_win": int(spec["rsrc_win"]),\n'
        '            "rs_tau": int(spec["rs_tau"]),\n'
        '            "time_stop_bars":',
    )
    text = text.replace(
        '"rsrc_win": RSRC_WIN,\n        "modes": list(MODE_NAMES),\n        "corr_max":',
        '"rsrc_win": RSRC_WIN,\n'
        '        "rs_tau": RS_TAU,\n'
        '        "modes": list(MODE_NAMES),\n'
        '        "corr_max":',
    )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: realized-spread-return-crosscorr HTF (RS×r lag-1 + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.realized_spread_return_crosscorr_htf_v1 import main  # noqa: E402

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

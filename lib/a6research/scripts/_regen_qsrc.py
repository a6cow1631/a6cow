"""Regenerate quote-slope-return-crosscorr from ESRSRC (QS λ × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/espread_rspread_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/espread_rspread_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/quote_slope_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/quote_slope_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_quote_slope_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-slope-return-crosscorr HTF.

Depth-proxy quote slope λ=((H−L)/mid)/log1p(V) × signed mid r lag-1 crosscorr climax→fade.
≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC;
≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ QS climax (λ level); ≠ Amihud |r|/V; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-slope-return-crosscorr-htf
Upstream: espread-rspread-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (ES−RS×{r,|r|} done).
QS λ×r lag-1; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ QS climax; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def quote_slope_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QSRC_WIN,
    qs_win: int = QS_WIN,
    qs_lag: int = QS_LAG,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of quote-slope intensity and signed mid r.

    QS intensity = rolling mean λ=((H−L)/mid)/log1p(V) (QS_WIN=24, QS_LAG=0).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ QS climax on λ level; ≠ ES−RS; ≠ Amihud |r|/V; ≠ MRR |λ|.
    """
    if win < 4:
        raise ValueError("qsrc win must be >= 4")
    if qs_win < 4:
        raise ValueError("qs_win must be >= 4")
    if qs_lag < 0:
        raise ValueError("qs_lag must be >= 0")

    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    mid = _mid_series(bars)
    qs = quote_slope_intensity(bars, win=qs_win, lag=qs_lag)
    n = len(mid)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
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
    warm = win + qs_win + qs_lag + 1
    for i in range(warm, n):
        sw = qs[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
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
            rr = max(-1.0, min(1.0, rr))
        rho[i] = rr
        shock_signs[i] = 0 if abs(rr) <= EPS else (1 if rr > 0 else -1)
    return rho, shock_signs
'''

GEOM = '''
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qsrc_side(1, "QsrcFade") != -1 or qsrc_side(1, "QsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_qsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Thin-book pulses with directional mid moves → QS co-moves with signed r
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        thin = (i % 20) < 6
        sign = 1.0 if (i // 20) % 2 == 0 else -1.0
        step = (0.55 if thin else 0.02) * sign
        mid = mid + step
        half = 0.80 if thin else 0.05
        vol = 8.0 if thin else 5000.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = mid + half * 0.6 * sign
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = quote_slope_return_crosscorr_series(
        bars_hi, win=QSRC_WIN, qs_win=QS_WIN, qs_lag=QS_LAG
    )
    warm = QSRC_WIN + QS_WIN + QS_LAG + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 1000.0
    rho_flat, _ = quote_slope_return_crosscorr_series(
        bars_flat, win=QSRC_WIN, qs_win=QS_WIN, qs_lag=QS_LAG
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.espread_rspread_return_crosscorr_htf_strats_v1 import (
        espread_rspread_return_crosscorr_series,
    )
    from a6research.espread_rspread_abs_return_crosscorr_htf_strats_v1 import (
        espread_rspread_abs_return_crosscorr_series,
    )
    from a6research.mrr_return_crosscorr_htf_strats_v1 import (
        mrr_return_crosscorr_series,
    )
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    esrsrc, _ = espread_rspread_return_crosscorr_series(
        bars_hi, win=24, er_win=24, er_tau=1
    )
    esrsarc, _ = espread_rspread_abs_return_crosscorr_series(
        bars_hi, win=24, er_win=24, er_tau=1
    )
    mrrc, _ = mrr_return_crosscorr_series(bars_hi, win=24, mrr_win=24)
    if np.allclose(ah, np.nan_to_num(esrsrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRSRC")
    if np.allclose(ah, np.nan_to_num(esrsarc[lo:], nan=0.0)):
        raise RuntimeError("=ESRSARC")
    if np.allclose(ah, np.nan_to_num(mrrc[lo:], nan=0.0)):
        raise RuntimeError("=MRRC")
    d = ah - np.nan_to_num(esrsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(esrsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ESRSRC")
    qs = quote_slope_intensity(bars_hi, win=QS_WIN, lag=QS_LAG)
    if np.allclose(ah, np.nan_to_num(qs[lo:], nan=0.0)):
        raise RuntimeError("=QS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("espread_rspread_return_crosscorr_htf", "quote_slope_return_crosscorr_htf"),
    ("espread_rspread_return_crosscorr_series", "quote_slope_return_crosscorr_series"),
    ("espread-rspread-return-crosscorr", "quote-slope-return-crosscorr"),
    ("ESPREAD_RSPREAD_RETURN_CROSSCORR", "QUOTE_SLOPE_RETURN_CROSSCORR"),
    ("EsrsrcFade", "QsrcFade"),
    ("EsrsrcWith", "QsrcWith"),
    ("EsrsrcBoth", "QsrcBoth"),
    ("is_esrsrc_climax", "is_qsrc_climax"),
    ("find_esrsrc_fade", "find_qsrc_fade"),
    ("esrsrc_side", "qsrc_side"),
    ("esrsrc_win", "qsrc_win"),
    ("ESRSRC_WIN", "QSRC_WIN"),
    ("ESRSRCHTF", "QSRCHTF"),
    ("THICK_EDGE_ESRSRCHTF", "THICK_EDGE_QSRCHTF"),
    ("THICK_EDGE_ESRSRC", "THICK_EDGE_QSRC"),
    ("er_win", "qs_win"),
    ("ER_WIN", "QS_WIN"),
    ("er_tau", "qs_lag"),
    ("ER_TAU", "QS_LAG"),
    ("esrsrc-", "qsrc-"),
    ("H-ESRSRC-", "H-QSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # QS_LAG defaults to 0 (was ER_TAU=1)
    text = text.replace("QS_LAG = 1\n", "QS_LAG = 0\n")
    if "QS_LAG = 0" not in text.split("QSRC_WIN")[0] and "QS_LAG =" not in text[:800]:
        text = text.replace(
            "QSRC_WIN = 24\nQS_WIN = 24\n",
            "QSRC_WIN = 24\nQS_WIN = 24\nQS_LAG = 0\n",
        )
    s0 = text.find("def quote_slope_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_quote_slope_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quote_slope_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Ensure strat validation allows qs_lag=0
    text = text.replace(
        "or qs_win != QS_WIN or qs_lag != QS_LAG",
        "or qs_win != QS_WIN or qs_lag != QS_LAG",
    )
    all0 = text.find("__all__ = [")
    if all0 >= 0:
        all1 = text.find("]", all0)
        text = (
            text[:all0]
            + "__all__ = [\n"
            '    "CLIMAX_MULT",\n'
            '    "FADE_FRAC",\n'
            '    "LOOK_H1",\n'
            '    "LOOK_H4",\n'
            '    "FADE_MAX_H1",\n'
            '    "FADE_MAX_H4",\n'
            '    "MODE_NAMES",\n'
            '    "RETEST_MAX_H1",\n'
            '    "RETEST_MAX_H4",\n'
            '    "QSRC_WIN",\n'
            '    "QS_WIN",\n'
            '    "QS_LAG",\n'
            '    "assert_quote_slope_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "quote_slope_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_qsrc_climax",\n'
            '    "find_qsrc_fade",\n'
            '    "qsrc_side",\n'
            '    "register_quote_slope_return_crosscorr_htf_runners",\n'
            '    "strat_quote_slope_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_espread_rspread_return_crosscorr_htf_2026_12_10",
        "thick_edge_quote_slope_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_MRARC", "UPSTREAM_ESRSARC")
    tv = tv.replace(
        "thick_edge_mrr_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_espread_rspread_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace("QS_LAG = 1\n", "QS_LAG = 0\n")
    # Fix constants if ER_TAU=1 became QS_LAG=1 via rename of a literal in TF_SPECS
    tv = tv.replace('"qs_lag": QS_LAG', '"qs_lag": QS_LAG')
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "quote-slope-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-slope-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after quote-slope-return-crosscorr "\n'
        '    "(ES−RS×{r,|r|} done; QS×r this layer): "\n'
        '    "quote-slope-abs-return-crosscorr-htf — depth-proxy quote slope × |r| "\n'
        '    "(!= QSRC; != QS climax; != ESRSARC/ESRSRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "quote-slope-return-crosscorr "\n'
        '            "(QSRC=lag-1 centered cross-corr of depth-proxy quote slope "\n'
        '            "λ=((H−L)/mid)/log1p(V) and signed mid r; |rho| climax then fade -> "\n'
        '            "QsrcFade/With/Both); != QS climax λ level; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud |r|/V; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_espread_rspread_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_espread_rspread_return_crosscorr": True,',
            '"not_espread_rspread_abs_return_crosscorr": True,\n'
            '            "espread_rspread_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_espread_rspread_return_crosscorr": True,',
        )
        if "not_espread_rspread_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"espread_rspread_return_crosscorr_exhausted_honored": True,',
                '"espread_rspread_return_crosscorr_exhausted_honored": True,\n'
                '            "not_espread_rspread_abs_return_crosscorr": True,\n'
                '            "espread_rspread_abs_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_esrsrc_admitted",
        "session_order_token_ortho_base_plus_qsrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_ESRSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_slope_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ESRSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_espread_rspread_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "espread_rspread_return_crosscorr_climax_then_fade",
        "quote_slope_return_crosscorr_climax_then_fade",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: quote-slope-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.quote_slope_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

"""Regenerate corwin-schultz-return-crosscorr from PSRC (CS spread × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/pastor_stambaugh_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/pastor_stambaugh_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_corwin_schultz_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: corwin-schultz-return-crosscorr HTF.

Corwin–Schultz (2012) two-bar HL effective spread S × signed mid r lag-1 crosscorr climax→fade.
≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC;
≠ Amihud/PS/CS climax; ≠ KLRC/KLARC; ≠ LTS/SLTS/LTCS/SLTCS×{r,|r|};
≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices; ≠ quote-revision lattices;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — corwin-schultz-return-crosscorr-htf
Upstream: pastor-stambaugh-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (PS L×{r,|r|} done; claim≈0.2782%/day).
CS S × r lag-1; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Amihud/PS/CS climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def corwin_schultz_return_crosscorr_series(
    bars: np.ndarray,
    win: int = CSRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Corwin–Schultz S and signed mid r.

    S from corwin_schultz_spread (two-bar HL; CS_PAIR=2 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ CS climax on S level; ≠ ESRC (|C−M|/M × r); ≠ PSRC (PS L×r).
    """
    if win < 4:
        raise ValueError("csrc win must be >= 4")

    from a6research.corwin_schultz_spread_htf_strats_v1 import corwin_schultz_spread

    mid = _mid_series(bars)
    S = corwin_schultz_spread(bars)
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
    warm = win + CS_PAIR + 1
    for i in range(warm, n):
        sw = S[i - win + 1 : i + 1]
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
    side, j = find_csrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if csrc_side(1, "CsrcFade") != -1 or csrc_side(1, "CsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_csrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Wide HL + directional mid moves → high CS S co-moves with |r| and signed r.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 80) % 2) == 0
        step = 0.5 if (i % 2) == 0 else -0.08
        if not hi:
            step = 0.0005
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        hw = half * (10.0 if hi else 1.0)
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        bars_hi["close"][i] = level + (0.4 * hw if step > 0 else -0.4 * hw)
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = corwin_schultz_return_crosscorr_series(bars_hi, win=CSRC_WIN)
    warm = CSRC_WIN + CS_PAIR + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.008:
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
        bars_flat["real_volume"][i] = 1000.0
    rho_flat, _ = corwin_schultz_return_crosscorr_series(bars_flat, win=CSRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.corwin_schultz_spread_htf_strats_v1 import corwin_schultz_spread
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.pastor_stambaugh_return_crosscorr_htf_strats_v1 import (
        pastor_stambaugh_return_crosscorr_series,
    )
    from a6research.amihud_return_crosscorr_htf_strats_v1 import (
        amihud_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    cs = corwin_schultz_spread(bars_hi)
    if np.allclose(ah, np.nan_to_num(cs[lo:], nan=0.0)):
        raise RuntimeError("=CS climax")
    esrc, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    psrc, _ = pastor_stambaugh_return_crosscorr_series(bars_hi, win=24, ps_win=20)
    if np.allclose(ah, np.nan_to_num(psrc[lo:], nan=0.0)):
        raise RuntimeError("=PSRC")
    amihudrc, _ = amihud_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudrc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDRC")
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    d = ah - np.nan_to_num(esrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(esrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ESRC")
'''

REPLS = [
    ("pastor_stambaugh_return_crosscorr_htf", "corwin_schultz_return_crosscorr_htf"),
    ("pastor_stambaugh_return_crosscorr_series", "corwin_schultz_return_crosscorr_series"),
    ("pastor-stambaugh-return-crosscorr", "corwin-schultz-return-crosscorr"),
    ("PASTOR_STAMBAUGH_RETURN_CROSSCORR", "CORWIN_SCHULTZ_RETURN_CROSSCORR"),
    ("PsrcFade", "CsrcFade"),
    ("PsrcWith", "CsrcWith"),
    ("PsrcBoth", "CsrcBoth"),
    ("is_psrc_climax", "is_csrc_climax"),
    ("find_psrc_fade", "find_csrc_fade"),
    ("psrc_side", "csrc_side"),
    ("psrc_win", "csrc_win"),
    ("ps_win", "cs_pair"),
    ("PSRC_WIN", "CSRC_WIN"),
    ("PS_WIN", "CS_PAIR"),
    ("PSRCHTF", "CSRCHTF"),
    ("THICK_EDGE_PSRCHTF", "THICK_EDGE_CSRCHTF"),
    ("THICK_EDGE_PSRC", "THICK_EDGE_CSRC"),
    ("psrc-", "csrc-"),
    ("H-PSRC-", "H-CSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Pastor–Stambaugh L=−γ × signed-return lag-1 crosscorr window (a priori).\n",
        "# Corwin–Schultz S × signed-return lag-1 crosscorr window (a priori).\n",
    )
    # CS_PAIR a priori is 2 (two-bar), not PS 20.
    text = text.replace("CS_PAIR = 20\n", "CS_PAIR = 2\n")
    if "CS_PAIR = 2" not in text:
        text = text.replace(
            "CSRC_WIN = 24\n",
            "CSRC_WIN = 24\nCS_PAIR = 2\n",
        )
    s0 = text.find("def corwin_schultz_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_corwin_schultz_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_corwin_schultz_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # strat still may call series with ps_win-like kw — fix to only win=
    text = re.sub(
        r"corwin_schultz_return_crosscorr_series\(\s*bars,\s*win=csrc_win,\s*ps_win=cs_pair\s*\)",
        "corwin_schultz_return_crosscorr_series(bars, win=csrc_win)",
        text,
    )
    text = re.sub(
        r"corwin_schultz_return_crosscorr_series\(\s*bars,\s*win=int\(csrc_win\),\s*ps_win=int\(cs_pair\)\s*\)",
        "corwin_schultz_return_crosscorr_series(bars, win=int(csrc_win))",
        text,
    )
    text = re.sub(
        r"corwin_schultz_return_crosscorr_series\(\s*bars,\s*win=csrc_win,\s*cs_pair=cs_pair\s*\)",
        "corwin_schultz_return_crosscorr_series(bars, win=csrc_win)",
        text,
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
            '    "CSRC_WIN",\n'
            '    "CS_PAIR",\n'
            '    "assert_corwin_schultz_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "corwin_schultz_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_csrc_climax",\n'
            '    "find_csrc_fade",\n'
            '    "csrc_side",\n'
            '    "register_corwin_schultz_return_crosscorr_htf_runners",\n'
            '    "strat_corwin_schultz_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace(
        "thick_edge_pastor_stambaugh_corwin_schultz_return_crosscorr_htf_2026_12_10",
        "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_corwin_schultz_corwin_schultz_return_crosscorr_htf_2026_12_10",
        "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "corwin-schultz-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "corwin-schultz-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after corwin-schultz-return-crosscorr "\n'
        '    "(PS L×{r,|r|} done; Amihud ILLIQ×{r,|r|} done; CS climax exhausted; this layer CS×r): "\n'
        '    "corwin-schultz-abs-return-crosscorr-htf — CS S × |r| "\n'
        '    "(!= CSRC; != PSRC/PSARC; != AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; "\n'
        '    "!= Amihud/PS/CS climax; != KLRC/KLARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "corwin-schultz-return-crosscorr "\n'
        '            "(CSRC=lag-1 centered cross-corr of Corwin–Schultz two-bar HL S "\n'
        '            "and signed mid r; |rho| climax then fade -> CsrcFade/With/Both); "\n'
        '            "!= CS climax level-S fade; != ESRC |C−M|/M×r; != PSRC/PSARC; "\n'
        '            "!= Amihud ILLIQ×r/|r|; != Kyle λ×r; != LTS/SLTS/LTCS/SLTCS×{r,|r|}; "\n'
        '            "!= TSD/TSS/TSK; != arrival/volume-sign/quote-revision lattices"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_STACK" not in tv:
        tv = tv.replace(
            "LINES_DIR = OUT_DIR / \"lines\"\n",
            "LINES_DIR = OUT_DIR / \"lines\"\n"
            "UPSTREAM_STACK = (\n"
            '    REPO_ROOT\n'
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"\n'
            ")\n",
        )
    tv = tv.replace(
        'UPSTREAM_AMIHUDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_amihud_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_PSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:PSARC|AMIHUDARC|PSRC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_PSARC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_psrc_admitted",
        "session_order_token_ortho_base_plus_csrc_admitted",
    )
    tv = tv.replace(
        "pastor_stambaugh_return_crosscorr_climax_then_fade",
        "corwin_schultz_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "corwin-schultz-return-crosscorr fade often clusters",
        "corwin-schultz-return-crosscorr fade often clusters",
    )
    # Fix leftover I20 from PS_WIN → I2 for CS_PAIR
    tv = tv.replace("-I20-", "-I2-")
    tv = tv.replace('"I20"', '"I2"')
    # Ensure CS_PAIR=2 in TF specs if still 20
    tv = re.sub(r'"cs_pair":\s*20\b', '"cs_pair": 2', tv)
    tv = re.sub(r'"cs_pair":\s*CS_PAIR', '"cs_pair": CS_PAIR', tv)
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: corwin-schultz-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.corwin_schultz_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

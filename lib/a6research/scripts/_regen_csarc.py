"""Regenerate corwin-schultz-abs-return-crosscorr from CSRC (CS S × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/corwin_schultz_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/corwin_schultz_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_corwin_schultz_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: corwin-schultz-abs-return-crosscorr HTF.

Corwin–Schultz (2012) two-bar HL effective spread S × abs mid |r| lag-1 crosscorr climax→fade.
≠ CSRC (S×r); ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC;
≠ Amihud/PS/CS climax; ≠ KLRC/KLARC; ≠ LTS/SLTS/LTCS/SLTCS×{r,|r|};
≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices; ≠ quote-revision lattices;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — corwin-schultz-abs-return-crosscorr-htf
Upstream: corwin-schultz-return-crosscorr 0/24 FAMILY_EXHAUSTED (CS S×r done; claim≈0.2782%/day).
CS S × |r| lag-1; ≠ CSRC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Amihud/PS/CS climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def corwin_schultz_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = CSARC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Corwin–Schultz S and abs mid |r|.

    S from corwin_schultz_spread (two-bar HL; CS_PAIR=2 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ CSRC (signed r); ≠ CS climax on S level; ≠ ESRC; ≠ AMIHUDARC.
    """
    if win < 4:
        raise ValueError("csarc win must be >= 4")

    from a6research.corwin_schultz_spread_htf_strats_v1 import corwin_schultz_spread

    mid = _mid_series(bars)
    S = corwin_schultz_spread(bars)
    n = len(mid)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            aabs[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + CS_PAIR + 1
    for i in range(warm, n):
        sw = S[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_s += aa * aa
            den_a += bb * bb
        den = (den_s * den_a) ** 0.5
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
    side, j = find_csarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if csarc_side(1, "CsarcFade") != -1 or csarc_side(1, "CsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_csarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Wide HL + large |moves| (signed r cancels) → high CS S co-moves with |r|.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 80) % 2) == 0
        step = 0.5 if (i % 2) == 0 else -0.45  # large |r| both signs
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
    rho_hi, _ = corwin_schultz_abs_return_crosscorr_series(bars_hi, win=CSARC_WIN)
    warm = CSARC_WIN + CS_PAIR + 1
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
    rho_flat, _ = corwin_schultz_abs_return_crosscorr_series(bars_flat, win=CSARC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.corwin_schultz_spread_htf_strats_v1 import corwin_schultz_spread
    from a6research.corwin_schultz_return_crosscorr_htf_strats_v1 import (
        corwin_schultz_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.amihud_abs_return_crosscorr_htf_strats_v1 import (
        amihud_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_abs_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_abs_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    cs = corwin_schultz_spread(bars_hi)
    if np.allclose(ah, np.nan_to_num(cs[lo:], nan=0.0)):
        raise RuntimeError("=CS climax")
    csrc, _ = corwin_schultz_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csrc[lo:], nan=0.0)):
        raise RuntimeError("=CSRC")
    esrc, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    amihudarc, _ = amihud_abs_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudarc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDARC")
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    d = ah - np.nan_to_num(csrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(csrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div CSRC")
'''

REPLS = [
    ("corwin_schultz_return_crosscorr_htf", "corwin_schultz_abs_return_crosscorr_htf"),
    ("corwin_schultz_return_crosscorr_series", "corwin_schultz_abs_return_crosscorr_series"),
    ("corwin-schultz-return-crosscorr", "corwin-schultz-abs-return-crosscorr"),
    ("CORWIN_SCHULTZ_RETURN_CROSSCORR", "CORWIN_SCHULTZ_ABS_RETURN_CROSSCORR"),
    ("CsrcFade", "CsarcFade"),
    ("CsrcWith", "CsarcWith"),
    ("CsrcBoth", "CsarcBoth"),
    ("is_csrc_climax", "is_csarc_climax"),
    ("find_csrc_fade", "find_csarc_fade"),
    ("csrc_side", "csarc_side"),
    ("csrc_win", "csarc_win"),
    ("CSRC_WIN", "CSARC_WIN"),
    ("CSRCHTF", "CSARCHTF"),
    ("THICK_EDGE_CSRCHTF", "THICK_EDGE_CSARCHTF"),
    ("THICK_EDGE_CSRC", "THICK_EDGE_CSARC"),
    ("csrc-", "csarc-"),
    ("H-CSRC-", "H-CSARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Corwin–Schultz S × signed-return lag-1 crosscorr window (a priori).\n",
        "# Corwin–Schultz S × abs-return lag-1 crosscorr window (a priori).\n",
    )
    if "CS_PAIR = 2" not in text:
        text = text.replace(
            "CSARC_WIN = 24\n",
            "CSARC_WIN = 24\nCS_PAIR = 2\n",
        )
    s0 = text.find("def corwin_schultz_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_corwin_schultz_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_corwin_schultz_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = re.sub(
        r"corwin_schultz_abs_return_crosscorr_series\(\s*bars,\s*win=csarc_win,\s*cs_pair=cs_pair\s*\)",
        "corwin_schultz_abs_return_crosscorr_series(bars, win=csarc_win)",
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
            '    "CSARC_WIN",\n'
            '    "CS_PAIR",\n'
            '    "assert_corwin_schultz_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "corwin_schultz_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_csarc_climax",\n'
            '    "find_csarc_fade",\n'
            '    "csarc_side",\n'
            '    "register_corwin_schultz_abs_return_crosscorr_htf_runners",\n'
            '    "strat_corwin_schultz_abs_return_crosscorr_htf",\n'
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
        "thick_edge_corwin_schultz_corwin_schultz_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "corwin-schultz-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "abdi-ranaldo-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after corwin-schultz-abs-return-crosscorr "\n'
        '    "(CS S×{r,|r|} done; PS L×{r,|r|} done; Amihud ILLIQ×{r,|r|} done; CS climax exhausted): "\n'
        '    "abdi-ranaldo-return-crosscorr-htf — AR mid-HL S × signed r "\n'
        '    "(!= CSARC/CSRC; != PSRC/PSARC; != AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; "\n'
        '    "!= Amihud/PS/CS/AR climax; != KLRC/KLARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "corwin-schultz-abs-return-crosscorr "\n'
        '            "(CSARC=lag-1 centered cross-corr of Corwin–Schultz two-bar HL S "\n'
        '            "and abs mid |r|; |rho| climax then fade -> CsarcFade/With/Both); "\n'
        '            "!= CSRC S×r; != CS climax level-S fade; != ESRC; != AMIHUDARC; "\n'
        '            "!= Kyle λ×|r|; != PSRC/PSARC; != LTS/SLTS/LTCS/SLTCS×{r,|r|}; "\n'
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
        'UPSTREAM_PSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_CSRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:CSRC|PSARC|PSRC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_CSRC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_csrc_admitted",
        "session_order_token_ortho_base_plus_csarc_admitted",
    )
    tv = tv.replace(
        "corwin_schultz_return_crosscorr_climax_then_fade",
        "corwin_schultz_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "corwin-schultz-return-crosscorr fade often clusters",
        "corwin-schultz-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: corwin-schultz-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.corwin_schultz_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

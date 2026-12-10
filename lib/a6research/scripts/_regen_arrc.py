"""Regenerate abdi-ranaldo-return-crosscorr from CSRC (AR mid-HL S × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/corwin_schultz_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/abdi_ranaldo_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/abdi_ranaldo_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_abdi_ranaldo_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: abdi-ranaldo-return-crosscorr HTF.

Abdi–Ranaldo (2017) mid-relative HL effective spread S × signed mid r lag-1 crosscorr climax→fade.
≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC;
≠ Amihud/PS/CS/AR climax; ≠ KLRC/KLARC; ≠ LTS/SLTS/LTCS/SLTCS×{r,|r|};
≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices; ≠ quote-revision lattices;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — abdi-ranaldo-return-crosscorr-htf
Upstream: corwin-schultz-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (CS S×{r,|r|} done; claim≈0.2782%/day).
AR S × r lag-1; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Amihud/PS/CS/AR climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def abdi_ranaldo_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ARRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Abdi–Ranaldo S and signed mid r.

    S from abdi_ranaldo_spread (mid-relative HL; AR_PAIR=2 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ AR climax on S level; ≠ CSRC (CS HL×r); ≠ ESRC (|C−M|/M × r).
    """
    if win < 4:
        raise ValueError("arrc win must be >= 4")

    from a6research.abdi_ranaldo_spread_htf_strats_v1 import abdi_ranaldo_spread

    mid = _mid_series(bars)
    S = abdi_ranaldo_spread(bars)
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
    warm = win + AR_PAIR + 1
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
    side, j = find_arrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if arrc_side(1, "ArrcFade") != -1 or arrc_side(1, "ArrcWith") != 1:
        raise RuntimeError("sides")
    if not is_arrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Wide HL + directional mid → high AR S co-moves with signed r.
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
        # close near mid → AR uses mid vs HL; park close at mid
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = abdi_ranaldo_return_crosscorr_series(bars_hi, win=ARRC_WIN)
    warm = ARRC_WIN + AR_PAIR + 1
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
    rho_flat, _ = abdi_ranaldo_return_crosscorr_series(bars_flat, win=ARRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.abdi_ranaldo_spread_htf_strats_v1 import abdi_ranaldo_spread
    from a6research.corwin_schultz_return_crosscorr_htf_strats_v1 import (
        corwin_schultz_return_crosscorr_series,
    )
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
    ar = abdi_ranaldo_spread(bars_hi)
    if np.allclose(ah, np.nan_to_num(ar[lo:], nan=0.0)):
        raise RuntimeError("=AR climax")
    csrc, _ = corwin_schultz_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csrc[lo:], nan=0.0)):
        raise RuntimeError("=CSRC")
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
    d = ah - np.nan_to_num(csrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(csrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div CSRC")
'''

REPLS = [
    ("corwin_schultz_return_crosscorr_htf", "abdi_ranaldo_return_crosscorr_htf"),
    ("corwin_schultz_return_crosscorr_series", "abdi_ranaldo_return_crosscorr_series"),
    ("corwin-schultz-return-crosscorr", "abdi-ranaldo-return-crosscorr"),
    ("CORWIN_SCHULTZ_RETURN_CROSSCORR", "ABDI_RANALDO_RETURN_CROSSCORR"),
    ("CsrcFade", "ArrcFade"),
    ("CsrcWith", "ArrcWith"),
    ("CsrcBoth", "ArrcBoth"),
    ("is_csrc_climax", "is_arrc_climax"),
    ("find_csrc_fade", "find_arrc_fade"),
    ("csrc_side", "arrc_side"),
    ("csrc_win", "arrc_win"),
    ("cs_pair", "ar_pair"),
    ("CSRC_WIN", "ARRC_WIN"),
    ("CS_PAIR", "AR_PAIR"),
    ("CSRCHTF", "ARRCHTF"),
    ("THICK_EDGE_CSRCHTF", "THICK_EDGE_ARRCHTF"),
    ("THICK_EDGE_CSRC", "THICK_EDGE_ARRC"),
    ("csrc-", "arrc-"),
    ("H-CSRC-", "H-ARRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Corwin–Schultz S × signed-return lag-1 crosscorr window (a priori).\n",
        "# Abdi–Ranaldo S × signed-return lag-1 crosscorr window (a priori).\n",
    )
    text = text.replace("AR_PAIR = 2\n", "AR_PAIR = 2\n")  # already 2 via CS_PAIR=2
    if "AR_PAIR = 2" not in text:
        text = text.replace(
            "ARRC_WIN = 24\n",
            "ARRC_WIN = 24\nAR_PAIR = 2\n",
        )
    s0 = text.find("def abdi_ranaldo_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_abdi_ranaldo_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_abdi_ranaldo_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = re.sub(
        r"abdi_ranaldo_return_crosscorr_series\(\s*bars,\s*win=arrc_win,\s*ar_pair=ar_pair\s*\)",
        "abdi_ranaldo_return_crosscorr_series(bars, win=arrc_win)",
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
            '    "ARRC_WIN",\n'
            '    "AR_PAIR",\n'
            '    "assert_abdi_ranaldo_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "abdi_ranaldo_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_arrc_climax",\n'
            '    "find_arrc_fade",\n'
            '    "arrc_side",\n'
            '    "register_abdi_ranaldo_return_crosscorr_htf_runners",\n'
            '    "strat_abdi_ranaldo_return_crosscorr_htf",\n'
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
        "thick_edge_corwin_schultz_abdi_ranaldo_return_crosscorr_htf_2026_12_10",
        "thick_edge_abdi_ranaldo_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_abdi_ranaldo_abdi_ranaldo_return_crosscorr_htf_2026_12_10",
        "thick_edge_abdi_ranaldo_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "abdi-ranaldo-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "abdi-ranaldo-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after abdi-ranaldo-return-crosscorr "\n'
        '    "(CS S×{r,|r|} done; PS/Amihud lattices done; AR climax admitted; this layer AR×r): "\n'
        '    "abdi-ranaldo-abs-return-crosscorr-htf — AR S × |r| "\n'
        '    "(!= ARRC; != CSRC/CSARC; != PSRC/PSARC; != AMIHUDARC/AMIHUDRC; "\n'
        '    "!= ESRC/RSRC/QRSRC; != Amihud/PS/CS/AR climax; != KLRC/KLARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "abdi-ranaldo-return-crosscorr "\n'
        '            "(ARRC=lag-1 centered cross-corr of Abdi–Ranaldo mid-relative HL S "\n'
        '            "and signed mid r; |rho| climax then fade -> ArrcFade/With/Both); "\n'
        '            "!= AR climax level-S fade; != CSRC CS HL×r; != ESRC |C−M|/M×r; "\n'
        '            "!= PSRC/PSARC; != Amihud ILLIQ×r; != Kyle λ×r; "\n'
        '            "!= LTS/SLTS/LTCS/SLTCS×{r,|r|}; != TSD/TSS/TSK"\n'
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
        'UPSTREAM_CSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    # Also handle if already UPSTREAM_CSRC from partial rename
    tv = tv.replace(
        'UPSTREAM_CSRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_CSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:CSARC|CSRC|PSARC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_CSARC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_csrc_admitted",
        "session_order_token_ortho_base_plus_arrc_admitted",
    )
    tv = tv.replace(
        "corwin_schultz_return_crosscorr_climax_then_fade",
        "abdi_ranaldo_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "abdi-ranaldo-return-crosscorr fade often clusters",
        "abdi-ranaldo-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: abdi-ranaldo-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.abdi_ranaldo_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

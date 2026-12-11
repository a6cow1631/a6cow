"""Regenerate holden-edge-abs-return-crosscorr from HERC (EDGE S × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/holden_edge_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/holden_edge_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/holden_edge_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/holden_edge_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_holden_edge_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: holden-edge-abs-return-crosscorr HTF.

Holden (2009) EDGE two-moment GMM effective spread × abs mid |r| lag-1 crosscorr climax→fade.
≠ HERC (S×r); ≠ ETRC/ETARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC;
≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC; ≠ EDGE/ET/Roll/Amihud/PS/CS/AR/FHT climax; ≠ KLRC/KLARC;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — holden-edge-abs-return-crosscorr-htf
Upstream: holden-edge-return-crosscorr 2/24 PASS_BELOW_0P61 (EDGE×r; stack dilutes; claim≈0.2782%/day).
EDGE S × |r| lag-1; ≠ HERC; ≠ ETRC/ETARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ EDGE/ET/Roll/Amihud/PS/CS/AR/FHT climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def holden_edge_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = HEARC_WIN,
    edge_win: int = EDGE_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Holden EDGE S and abs mid |r|.

    S from holden_edge_spread over edge_win (EDGE_WIN=24 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ HERC (signed r); ≠ EDGE climax on S level; ≠ ETARC; ≠ ROLARC.
    """
    if win < 4:
        raise ValueError("hearc win must be >= 4")
    if edge_win < 8:
        raise ValueError("edge_win must be >= 8")

    from a6research.holden_edge_htf_strats_v1 import holden_edge_spread

    mid = _mid_series(bars)
    S = holden_edge_spread(bars, win=edge_win)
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
    warm = win + edge_win + 1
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
    side, j = find_hearc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if hearc_side(1, "HearcFade") != -1 or hearc_side(1, "HearcWith") != 1:
        raise RuntimeError("sides")
    if not is_hearc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 800
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating bounce (high EDGE) vs flat; |r| co-moves with bounce mag.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 100) % 2) == 0
        if hi:
            step = 0.35 if (i % 2) == 0 else -0.35
            level = level + step
        else:
            level = level + 0.0004
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = holden_edge_abs_return_crosscorr_series(
        bars_hi, win=HEARC_WIN, edge_win=EDGE_WIN
    )
    warm = HEARC_WIN + EDGE_WIN + 1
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
    rho_flat, _ = holden_edge_abs_return_crosscorr_series(
        bars_flat, win=HEARC_WIN, edge_win=EDGE_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.holden_edge_htf_strats_v1 import holden_edge_spread
    from a6research.holden_edge_return_crosscorr_htf_strats_v1 import (
        holden_edge_return_crosscorr_series,
    )
    from a6research.effective_tick_abs_return_crosscorr_htf_strats_v1 import (
        effective_tick_abs_return_crosscorr_series,
    )
    from a6research.roll_abs_return_crosscorr_htf_strats_v1 import (
        roll_abs_return_crosscorr_series,
    )
    from a6research.amihud_abs_return_crosscorr_htf_strats_v1 import (
        amihud_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_abs_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_abs_return_crosscorr_series,
    )
    from a6research.corwin_schultz_abs_return_crosscorr_htf_strats_v1 import (
        corwin_schultz_abs_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    edge = holden_edge_spread(bars_hi, win=EDGE_WIN)
    if np.allclose(ah, np.nan_to_num(edge[lo:], nan=0.0)):
        raise RuntimeError("=EDGE climax")
    herc, _ = holden_edge_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(herc[lo:], nan=0.0)):
        raise RuntimeError("=HERC")
    etarc, _ = effective_tick_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(etarc[lo:], nan=0.0)):
        raise RuntimeError("=ETARC")
    rolarc, _ = roll_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rolarc[lo:], nan=0.0)):
        raise RuntimeError("=ROLARC")
    amihudarc, _ = amihud_abs_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudarc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDARC")
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    csarc, _ = corwin_schultz_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csarc[lo:], nan=0.0)):
        raise RuntimeError("=CSARC")
    d = ah - np.nan_to_num(herc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(herc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div HERC")
'''

REPLS = [
    ("holden_edge_return_crosscorr_htf", "holden_edge_abs_return_crosscorr_htf"),
    ("holden_edge_return_crosscorr_series", "holden_edge_abs_return_crosscorr_series"),
    ("holden-edge-return-crosscorr", "holden-edge-abs-return-crosscorr"),
    ("HOLDEN_EDGE_RETURN_CROSSCORR", "HOLDEN_EDGE_ABS_RETURN_CROSSCORR"),
    ("HercFade", "HearcFade"),
    ("HercWith", "HearcWith"),
    ("HercBoth", "HearcBoth"),
    ("is_herc_climax", "is_hearc_climax"),
    ("find_herc_fade", "find_hearc_fade"),
    ("herc_side", "hearc_side"),
    ("herc_win", "hearc_win"),
    ("HERC_WIN", "HEARC_WIN"),
    ("HERCHTF", "HEARCHTF"),
    ("THICK_EDGE_HERCHTF", "THICK_EDGE_HEARCHTF"),
    ("THICK_EDGE_HERC", "THICK_EDGE_HEARC"),
    ("herc-", "hearc-"),
    ("H-HERC-", "H-HEARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Holden EDGE S × signed-return lag-1 crosscorr window (a priori).\n",
        "# Holden EDGE S × abs-return lag-1 crosscorr window (a priori).\n",
    )
    if "EDGE_WIN = 24" not in text:
        text = text.replace(
            "HEARC_WIN = 24\n",
            "HEARC_WIN = 24\nEDGE_WIN = 24\n",
        )
    s0 = text.find("def holden_edge_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_holden_edge_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_holden_edge_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = re.sub(
        r"holden_edge_abs_return_crosscorr_series\(\s*bars,\s*win=hearc_win,\s*edge_win=edge_win\s*\)",
        "holden_edge_abs_return_crosscorr_series(bars, win=hearc_win, edge_win=edge_win)",
        text,
    )
    text = re.sub(
        r"holden_edge_abs_return_crosscorr_series\(\s*bars,\s*win=hearc_win\s*\)",
        "holden_edge_abs_return_crosscorr_series(bars, win=hearc_win, edge_win=edge_win)",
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
            '    "HEARC_WIN",\n'
            '    "EDGE_WIN",\n'
            '    "assert_holden_edge_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "holden_edge_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_hearc_climax",\n'
            '    "find_hearc_fade",\n'
            '    "hearc_side",\n'
            '    "register_holden_edge_abs_return_crosscorr_htf_runners",\n'
            '    "strat_holden_edge_abs_return_crosscorr_htf",\n'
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
        "thick_edge_holden_edge_holden_edge_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_holden_edge_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "holden-edge-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "hasbrouck-gibbs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after holden-edge-abs-return-crosscorr "\n'
        '    "(EDGE S×{r,|r|} done; ET/Roll/FHT/AR/CS/PS/Amihud lattices done; EDGE climax exhausted): "\n'
        '    "hasbrouck-gibbs-return-crosscorr-htf — Hasbrouck–Gibbs latent-q × signed r "\n'
        '    "(!= HEARC/HERC; != ETRC/ETARC; != ROLRC/ROLARC; != FHTRC/FHTARC; != ARRC/ARARC; != CSRC/CSARC; != PSRC/PSARC; "\n'
        '    "!= AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; != EDGE/ET/Roll/Gibbs/Amihud/PS/CS/AR/FHT climax)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "holden-edge-abs-return-crosscorr "\n'
        '            "(HEARC=lag-1 centered cross-corr of Holden EDGE S "\n'
        '            "and abs mid |r|; |rho| climax then fade -> HearcFade/With/Both); "\n'
        '            "!= HERC S×r; != EDGE climax level-S fade; != ETARC; != ROLARC; "\n'
        '            "!= AMIHUDARC; != Kyle λ×|r|; != PSRC/PSARC; "\n'
        '            "!= LTS/SLTS/LTCS/SLTCS×{r,|r|}; != TSD/TSS/TSK"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_STACK" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_STACK = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"\n'
            ")\n",
        )
    tv = re.sub(
        r'UPSTREAM_(?:HERC|ETARC|ETRC|ROLARC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
        (
            "UPSTREAM_HERC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_holden_edge_return_crosscorr_htf_2026_12_10"\n'
            ")"
        ),
        tv,
        count=1,
        flags=re.S,
    )
    if "thick_edge_holden_edge_return_crosscorr_htf_2026_12_10" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_HERC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_holden_edge_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_herc_admitted",
        "session_order_token_ortho_base_plus_hearc_admitted",
    )
    tv = tv.replace(
        "holden_edge_return_crosscorr_climax_then_fade",
        "holden_edge_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "holden-edge-return-crosscorr fade often clusters",
        "holden-edge-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: holden-edge-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.holden_edge_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

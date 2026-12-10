"""Regenerate fht-abs-return-crosscorr from FHTRC (FHT S × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/fht_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/fht_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/fht_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/fht_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_fht_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: fht-abs-return-crosscorr HTF.

FHT (Fong–Holden–Trzcinka) zero-return spread × abs mid |r| lag-1 crosscorr climax→fade.
≠ FHTRC (S×r); ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC;
≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC; ≠ Amihud/PS/CS/AR/FHT climax; ≠ KLRC/KLARC;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — fht-abs-return-crosscorr-htf
Upstream: fht-return-crosscorr 0/24 FAMILY_EXHAUSTED (FHT S×r done; claim≈0.2782%/day).
FHT S × |r| lag-1; ≠ FHTRC; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Amihud/PS/CS/AR/FHT climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def fht_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = FHTARC_WIN,
    fht_win: int = FHT_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of FHT zero-return spread and abs mid |r|.

    S from fht_zero_return_spread over fht_win (FHT_WIN=12 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ FHTRC (signed r); ≠ FHT climax on S level; ≠ ARARC; ≠ AMIHUDARC.
    """
    if win < 4:
        raise ValueError("fhtarc win must be >= 4")
    if fht_win < 4:
        raise ValueError("fht_win must be >= 4")

    from a6research.fht_zero_return_spread_htf_strats_v1 import fht_zero_return_spread

    mid = _mid_series(bars)
    S = fht_zero_return_spread(bars, win=fht_win)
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
    warm = win + fht_win + 1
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
    side, j = find_fhtarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if fhtarc_side(1, "FhtarcFade") != -1 or fhtarc_side(1, "FhtarcWith") != 1:
        raise RuntimeError("sides")
    if not is_fhtarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 800
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating zero-return clusters (high FHT) vs active |moves|; |r| co-moves.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 100) % 2) == 0
        if hi:
            if (i % 5) == 0:
                level = level + (0.4 if (i // 5) % 2 == 0 else -0.35)
        else:
            level = level + 0.0004
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = fht_abs_return_crosscorr_series(bars_hi, win=FHTARC_WIN, fht_win=FHT_WIN)
    warm = FHTARC_WIN + FHT_WIN + 1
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
    rho_flat, _ = fht_abs_return_crosscorr_series(bars_flat, win=FHTARC_WIN, fht_win=FHT_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.fht_zero_return_spread_htf_strats_v1 import fht_zero_return_spread
    from a6research.fht_return_crosscorr_htf_strats_v1 import (
        fht_return_crosscorr_series,
    )
    from a6research.abdi_ranaldo_abs_return_crosscorr_htf_strats_v1 import (
        abdi_ranaldo_abs_return_crosscorr_series,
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
    fht = fht_zero_return_spread(bars_hi, win=FHT_WIN)
    if np.allclose(ah, np.nan_to_num(fht[lo:], nan=0.0)):
        raise RuntimeError("=FHT climax")
    fhtrc, _ = fht_return_crosscorr_series(bars_hi, win=24, fht_win=FHT_WIN)
    if np.allclose(ah, np.nan_to_num(fhtrc[lo:], nan=0.0)):
        raise RuntimeError("=FHTRC")
    ararc, _ = abdi_ranaldo_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(ararc[lo:], nan=0.0)):
        raise RuntimeError("=ARARC")
    amihudarc, _ = amihud_abs_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudarc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDARC")
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    csarc, _ = corwin_schultz_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csarc[lo:], nan=0.0)):
        raise RuntimeError("=CSARC")
    d = ah - np.nan_to_num(fhtrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(fhtrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div FHTRC")
'''

REPLS = [
    ("fht_return_crosscorr_htf", "fht_abs_return_crosscorr_htf"),
    ("fht_return_crosscorr_series", "fht_abs_return_crosscorr_series"),
    ("fht-return-crosscorr", "fht-abs-return-crosscorr"),
    ("FHT_RETURN_CROSSCORR", "FHT_ABS_RETURN_CROSSCORR"),
    ("FhtrcFade", "FhtarcFade"),
    ("FhtrcWith", "FhtarcWith"),
    ("FhtrcBoth", "FhtarcBoth"),
    ("is_fhtrc_climax", "is_fhtarc_climax"),
    ("find_fhtrc_fade", "find_fhtarc_fade"),
    ("fhtrc_side", "fhtarc_side"),
    ("fhtrc_win", "fhtarc_win"),
    ("FHTRC_WIN", "FHTARC_WIN"),
    ("FHTRCHTF", "FHTARCHTF"),
    ("THICK_EDGE_FHTRCHTF", "THICK_EDGE_FHTARCHTF"),
    ("THICK_EDGE_FHTRC", "THICK_EDGE_FHTARC"),
    ("fhtrc-", "fhtarc-"),
    ("H-FHTRC-", "H-FHTARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# FHT zero-return S × signed-return lag-1 crosscorr window (a priori).\n",
        "# FHT zero-return S × abs-return lag-1 crosscorr window (a priori).\n",
    )
    if "FHT_WIN = 12" not in text:
        text = text.replace(
            "FHTARC_WIN = 24\n",
            "FHTARC_WIN = 24\nFHT_WIN = 12\n",
        )
    s0 = text.find("def fht_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_fht_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_fht_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = re.sub(
        r"fht_abs_return_crosscorr_series\(\s*bars,\s*win=fhtarc_win\s*\)",
        "fht_abs_return_crosscorr_series(bars, win=fhtarc_win, fht_win=fht_win)",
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
            '    "FHTARC_WIN",\n'
            '    "FHT_WIN",\n'
            '    "assert_fht_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "fht_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_fhtarc_climax",\n'
            '    "find_fhtarc_fade",\n'
            '    "fhtarc_side",\n'
            '    "register_fht_abs_return_crosscorr_htf_runners",\n'
            '    "strat_fht_abs_return_crosscorr_htf",\n'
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
        "thick_edge_fht_fht_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_fht_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "fht-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "roll-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after fht-abs-return-crosscorr "\n'
        '    "(FHT S×{r,|r|} done; AR/CS/PS/Amihud lattices done; FHT climax exhausted): "\n'
        '    "roll-return-crosscorr-htf — Roll effective spread × signed r "\n'
        '    "(!= FHTARC/FHTRC; != ARRC/ARARC; != CSRC/CSARC; != PSRC/PSARC; "\n'
        '    "!= AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; != Amihud/PS/CS/AR/FHT/Roll climax)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "fht-abs-return-crosscorr "\n'
        '            "(FHTARC=lag-1 centered cross-corr of FHT zero-return spread "\n'
        '            "and abs mid |r|; |rho| climax then fade -> FhtarcFade/With/Both); "\n'
        '            "!= FHTRC S×r; != FHT climax level-S fade; != ARARC; != AMIHUDARC; "\n'
        '            "!= CSARC; != Kyle λ×|r|; != PSRC/PSARC; "\n'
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
        'UPSTREAM_ARARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_FHTRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_fht_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_fht_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:FHTRC|ARARC|ARRC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_FHTRC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_fht_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_fhtrc_admitted",
        "session_order_token_ortho_base_plus_fhtarc_admitted",
    )
    tv = tv.replace(
        "fht_return_crosscorr_climax_then_fade",
        "fht_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "fht-return-crosscorr fade often clusters",
        "fht-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: fht-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.fht_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

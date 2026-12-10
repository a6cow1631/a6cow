"""Regenerate fht-return-crosscorr from ARRC (FHT zero-return spread × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/abdi_ranaldo_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/abdi_ranaldo_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/fht_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/fht_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_fht_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: fht-return-crosscorr HTF.

FHT (Fong–Holden–Trzcinka) zero-return spread × signed mid r lag-1 crosscorr climax→fade.
≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC;
≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC; ≠ Amihud/PS/CS/AR/FHT climax; ≠ KLRC/KLARC;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — fht-return-crosscorr-htf
Upstream: abdi-ranaldo-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (AR S×{r,|r|} done; claim≈0.2782%/day).
FHT S × r lag-1; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Amihud/PS/CS/AR/FHT climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def fht_return_crosscorr_series(
    bars: np.ndarray,
    win: int = FHTRC_WIN,
    fht_win: int = FHT_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of FHT zero-return spread and signed mid r.

    S from fht_zero_return_spread over fht_win (FHT_WIN=12 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ FHT climax on S level; ≠ ARRC (AR×r); ≠ ESRC (|C−M|/M × r).
    """
    if win < 4:
        raise ValueError("fhtrc win must be >= 4")
    if fht_win < 4:
        raise ValueError("fht_win must be >= 4")

    from a6research.fht_zero_return_spread_htf_strats_v1 import fht_zero_return_spread

    mid = _mid_series(bars)
    S = fht_zero_return_spread(bars, win=fht_win)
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
    warm = win + fht_win + 1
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
    side, j = find_fhtrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if fhtrc_side(1, "FhtrcFade") != -1 or fhtrc_side(1, "FhtrcWith") != 1:
        raise RuntimeError("sides")
    if not is_fhtrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 800
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating zero-return clusters (high FHT) vs active moves; signed r co-moves.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 100) % 2) == 0
        if hi:
            # many flat closes → high zero-return rate → high FHT S
            if (i % 5) == 0:
                level = level + (0.4 if (i // 5) % 2 == 0 else -0.08)
            # else flat
        else:
            level = level + 0.0004
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = fht_return_crosscorr_series(bars_hi, win=FHTRC_WIN, fht_win=FHT_WIN)
    warm = FHTRC_WIN + FHT_WIN + 1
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
    rho_flat, _ = fht_return_crosscorr_series(bars_flat, win=FHTRC_WIN, fht_win=FHT_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.fht_zero_return_spread_htf_strats_v1 import fht_zero_return_spread
    from a6research.abdi_ranaldo_return_crosscorr_htf_strats_v1 import (
        abdi_ranaldo_return_crosscorr_series,
    )
    from a6research.corwin_schultz_return_crosscorr_htf_strats_v1 import (
        corwin_schultz_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.amihud_return_crosscorr_htf_strats_v1 import (
        amihud_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    fht = fht_zero_return_spread(bars_hi, win=FHT_WIN)
    if np.allclose(ah, np.nan_to_num(fht[lo:], nan=0.0)):
        raise RuntimeError("=FHT climax")
    arrc, _ = abdi_ranaldo_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(arrc[lo:], nan=0.0)):
        raise RuntimeError("=ARRC")
    csrc, _ = corwin_schultz_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csrc[lo:], nan=0.0)):
        raise RuntimeError("=CSRC")
    esrc, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    amihudrc, _ = amihud_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudrc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDRC")
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    d = ah - np.nan_to_num(arrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(arrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ARRC")
'''

REPLS = [
    ("abdi_ranaldo_return_crosscorr_htf", "fht_return_crosscorr_htf"),
    ("abdi_ranaldo_return_crosscorr_series", "fht_return_crosscorr_series"),
    ("abdi-ranaldo-return-crosscorr", "fht-return-crosscorr"),
    ("ABDI_RANALDO_RETURN_CROSSCORR", "FHT_RETURN_CROSSCORR"),
    ("ArrcFade", "FhtrcFade"),
    ("ArrcWith", "FhtrcWith"),
    ("ArrcBoth", "FhtrcBoth"),
    ("is_arrc_climax", "is_fhtrc_climax"),
    ("find_arrc_fade", "find_fhtrc_fade"),
    ("arrc_side", "fhtrc_side"),
    ("arrc_win", "fhtrc_win"),
    ("ar_pair", "fht_win"),
    ("ARRC_WIN", "FHTRC_WIN"),
    ("AR_PAIR", "FHT_WIN"),
    ("ARRCHTF", "FHTRCHTF"),
    ("THICK_EDGE_ARRCHTF", "THICK_EDGE_FHTRCHTF"),
    ("THICK_EDGE_ARRC", "THICK_EDGE_FHTRC"),
    ("arrc-", "fhtrc-"),
    ("H-ARRC-", "H-FHTRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Abdi–Ranaldo S × signed-return lag-1 crosscorr window (a priori).\n",
        "# FHT zero-return S × signed-return lag-1 crosscorr window (a priori).\n",
    )
    # FHT_WIN a priori is 12 (not AR_PAIR=2).
    text = text.replace("FHT_WIN = 2\n", "FHT_WIN = 12\n")
    if "FHT_WIN = 12" not in text:
        text = text.replace(
            "FHTRC_WIN = 24\n",
            "FHTRC_WIN = 24\nFHT_WIN = 12\n",
        )
    s0 = text.find("def fht_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_fht_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_fht_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Fix series call to pass fht_win
    text = re.sub(
        r"fht_return_crosscorr_series\(\s*bars,\s*win=fhtrc_win\s*\)",
        "fht_return_crosscorr_series(bars, win=fhtrc_win, fht_win=fht_win)",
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
            '    "FHTRC_WIN",\n'
            '    "FHT_WIN",\n'
            '    "assert_fht_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "fht_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_fhtrc_climax",\n'
            '    "find_fhtrc_fade",\n'
            '    "fhtrc_side",\n'
            '    "register_fht_return_crosscorr_htf_runners",\n'
            '    "strat_fht_return_crosscorr_htf",\n'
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
        "thick_edge_abdi_ranaldo_fht_return_crosscorr_htf_2026_12_10",
        "thick_edge_fht_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_fht_fht_return_crosscorr_htf_2026_12_10",
        "thick_edge_fht_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "fht-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "fht-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after fht-return-crosscorr "\n'
        '    "(AR S×{r,|r|} done; CS/PS/Amihud lattices done; FHT climax exhausted; this layer FHT×r): "\n'
        '    "fht-abs-return-crosscorr-htf — FHT S × |r| "\n'
        '    "(!= FHTRC; != ARRC/ARARC; != CSRC/CSARC; != PSRC/PSARC; "\n'
        '    "!= AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; != Amihud/PS/CS/AR/FHT climax)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "fht-return-crosscorr "\n'
        '            "(FHTRC=lag-1 centered cross-corr of FHT zero-return spread "\n'
        '            "and signed mid r; |rho| climax then fade -> FhtrcFade/With/Both); "\n'
        '            "!= FHT climax level-S fade; != ARRC AR×r; != ESRC |C−M|/M×r; "\n'
        '            "!= CSRC/CSARC; != PSRC/PSARC; != Amihud ILLIQ×r; != Kyle λ×r; "\n'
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
        'UPSTREAM_CSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ARARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        'UPSTREAM_ARRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_abdi_ranaldo_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ARARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:ARARC|ARRC|CSARC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_ARARC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_arrc_admitted",
        "session_order_token_ortho_base_plus_fhtrc_admitted",
    )
    tv = tv.replace(
        "abdi_ranaldo_return_crosscorr_climax_then_fade",
        "fht_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "fht-return-crosscorr fade often clusters",
        "fht-return-crosscorr fade often clusters",
    )
    # Fix leftover I2 from AR_PAIR → I12 for FHT_WIN
    tv = tv.replace("-I2-", "-I12-")
    tv = tv.replace('"I2"', '"I12"')
    tv = re.sub(r'"fht_win":\s*2\b', '"fht_win": 12', tv)
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: fht-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.fht_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

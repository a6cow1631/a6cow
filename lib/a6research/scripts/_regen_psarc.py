"""Regenerate pastor-stambaugh-abs-return-crosscorr from PSRC (PS L=−γ × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/pastor_stambaugh_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/pastor_stambaugh_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/pastor_stambaugh_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/pastor_stambaugh_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_pastor_stambaugh_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: pastor-stambaugh-abs-return-crosscorr HTF.

Pastor–Stambaugh (2003) L=−γ × abs mid |r| lag-1 crosscorr climax→fade.
≠ PSRC (L×r); ≠ AMIHUDARC/AMIHUDRC; ≠ Amihud/PS climax; ≠ KLRC/KLARC;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision/spread lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — pastor-stambaugh-abs-return-crosscorr-htf
Upstream: pastor-stambaugh-return-crosscorr 0/24 FAMILY_EXHAUSTED (PS L×r done; claim≈0.2782%/day).
PS L=−γ × |r| lag-1; ≠ PSRC; ≠ AMIHUDARC/AMIHUDRC; ≠ Amihud/PS climax; ≠ Kyle; ≠ share/size-moment.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def pastor_stambaugh_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = PSARC_WIN,
    ps_win: int = PS_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of PS illiquidity L=−γ and abs mid |r|.

    L from Pastor–Stambaugh OLS γ over ps_win (PS_WIN=20 a priori); L=−γ.
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ PSRC (signed r); ≠ PS climax on L level; ≠ Amihud ILLIQ×|r|.
    """
    if win < 4:
        raise ValueError("psarc win must be >= 4")
    if ps_win < 8:
        raise ValueError("ps_win must be >= 8")

    from a6research.pastor_stambaugh_liquidity_htf_strats_v1 import ps_illiquidity

    mid = _mid_series(bars)
    L = ps_illiquidity(bars, win=ps_win)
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
    warm = win + ps_win + 1
    for i in range(warm, n):
        sw = L[i - win + 1 : i + 1]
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
    side, j = find_psarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if psarc_side(1, "PsarcFade") != -1 or psarc_side(1, "PsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_psarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 800
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating liquidity regimes: thin+large |moves| vs thick quiet.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        hi = ((i // 100) % 2) == 0
        step = i // 25
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if hi:
            # large move then reverse next bar → negative γ / high L; |r| stays large
            if (i % 2) == 0:
                m = base + 0.06 * step * sgn
                close = m + 0.05 * sgn
            else:
                m = base + 0.06 * step * sgn
                close = m - 0.04 * sgn
            vol = 120.0
        else:
            m = base + 0.0004 * i
            vol = 4000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = pastor_stambaugh_abs_return_crosscorr_series(
        bars_hi, win=PSARC_WIN, ps_win=PS_WIN
    )
    warm = PSARC_WIN + PS_WIN + 1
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
    rho_flat, _ = pastor_stambaugh_abs_return_crosscorr_series(
        bars_flat, win=PSARC_WIN, ps_win=PS_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.pastor_stambaugh_liquidity_htf_strats_v1 import ps_illiquidity
    from a6research.pastor_stambaugh_return_crosscorr_htf_strats_v1 import (
        pastor_stambaugh_return_crosscorr_series,
    )
    from a6research.amihud_abs_return_crosscorr_htf_strats_v1 import (
        amihud_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_abs_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_abs_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    L = ps_illiquidity(bars_hi, win=PS_WIN)
    if np.allclose(ah, np.nan_to_num(L[lo:], nan=0.0)):
        raise RuntimeError("=PS climax")
    psrc, _ = pastor_stambaugh_return_crosscorr_series(bars_hi, win=24, ps_win=PS_WIN)
    if np.allclose(ah, np.nan_to_num(psrc[lo:], nan=0.0)):
        raise RuntimeError("=PSRC")
    amihudarc, _ = amihud_abs_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudarc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDARC")
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    d = ah - np.nan_to_num(psrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(psrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div PSRC")
'''

REPLS = [
    ("pastor_stambaugh_return_crosscorr_htf", "pastor_stambaugh_abs_return_crosscorr_htf"),
    ("pastor_stambaugh_return_crosscorr_series", "pastor_stambaugh_abs_return_crosscorr_series"),
    ("pastor-stambaugh-return-crosscorr", "pastor-stambaugh-abs-return-crosscorr"),
    ("PASTOR_STAMBAUGH_RETURN_CROSSCORR", "PASTOR_STAMBAUGH_ABS_RETURN_CROSSCORR"),
    ("PsrcFade", "PsarcFade"),
    ("PsrcWith", "PsarcWith"),
    ("PsrcBoth", "PsarcBoth"),
    ("is_psrc_climax", "is_psarc_climax"),
    ("find_psrc_fade", "find_psarc_fade"),
    ("psrc_side", "psarc_side"),
    ("psrc_win", "psarc_win"),
    ("PSRC_WIN", "PSARC_WIN"),
    ("PSRCHTF", "PSARCHTF"),
    ("THICK_EDGE_PSRCHTF", "THICK_EDGE_PSARCHTF"),
    ("THICK_EDGE_PSRC", "THICK_EDGE_PSARC"),
    ("psrc-", "psarc-"),
    ("H-PSRC-", "H-PSARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Pastor–Stambaugh L=−γ × signed-return lag-1 crosscorr window (a priori).\n",
        "# Pastor–Stambaugh L=−γ × abs-return lag-1 crosscorr window (a priori).\n",
    )
    if "PS_WIN = 20" not in text:
        text = text.replace(
            "PSARC_WIN = 24\n",
            "PSARC_WIN = 24\nPS_WIN = 20\n",
        )
    s0 = text.find("def pastor_stambaugh_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_pastor_stambaugh_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_pastor_stambaugh_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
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
            '    "PSARC_WIN",\n'
            '    "PS_WIN",\n'
            '    "assert_pastor_stambaugh_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "pastor_stambaugh_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_psarc_climax",\n'
            '    "find_psarc_fade",\n'
            '    "psarc_side",\n'
            '    "register_pastor_stambaugh_abs_return_crosscorr_htf_runners",\n'
            '    "strat_pastor_stambaugh_abs_return_crosscorr_htf",\n'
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
        "thick_edge_pastor_stambaugh_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "pastor-stambaugh-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "corwin-schultz-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after pastor-stambaugh-abs-return-crosscorr "\n'
        '    "(PS L×{r,|r|} done; Amihud ILLIQ×{r,|r|} done; PS/Amihud climax exhausted): "\n'
        '    "corwin-schultz-return-crosscorr-htf — CS spread × signed r "\n'
        '    "(!= PSARC/PSRC; != AMIHUDARC/AMIHUDRC; != Amihud/PS/CS climax; "\n'
        '    "!= KLRC/KLARC; != share/size-moment lattices)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "pastor-stambaugh-abs-return-crosscorr "\n'
        '            "(PSARC=lag-1 centered cross-corr of Pastor–Stambaugh L=−γ "\n'
        '            "and abs mid |r|; |rho| climax then fade -> PsarcFade/With/Both); "\n'
        '            "!= PSRC L×r; != PS climax level-L fade; != Amihud ILLIQ×|r|; "\n'
        '            "!= Kyle λ×|r|; != LTS/SLTS/LTCS/SLTCS×{r,|r|}; != TSD/TSS/TSK; "\n'
        '            "!= arrival/volume-sign/quote-revision/spread lattices"\n'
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
    # Point family upstream at PSRC evidence (may already be UPSTREAM_AMIHUDARC via REPLS no-op).
    tv = tv.replace(
        'UPSTREAM_AMIHUDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_amihud_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_PSRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pastor_stambaugh_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    if "thick_edge_pastor_stambaugh_return_crosscorr_htf_2026_12_10" not in tv:
        tv = re.sub(
            r'UPSTREAM_(?:PSRC|AMIHUDARC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
            (
                "UPSTREAM_PSRC = (\n"
                '    REPO_ROOT\n'
                '    / "research"\n'
                '    / "evidence"\n'
                '    / "thick_edge_pastor_stambaugh_return_crosscorr_htf_2026_12_10"\n'
                ")"
            ),
            tv,
            count=1,
            flags=re.S,
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_psrc_admitted",
        "session_order_token_ortho_base_plus_psarc_admitted",
    )
    tv = tv.replace(
        "pastor_stambaugh_return_crosscorr_climax_then_fade",
        "pastor_stambaugh_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "pastor-stambaugh-return-crosscorr fade often clusters",
        "pastor-stambaugh-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: pastor-stambaugh-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.pastor_stambaugh_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

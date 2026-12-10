"""Regenerate effective-tick-abs-return-crosscorr from ETRC (ET S × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/effective_tick_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/effective_tick_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/effective_tick_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/effective_tick_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_effective_tick_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: effective-tick-abs-return-crosscorr HTF.

Holden (2009) Effective Tick price-clustering spread × abs mid |r| lag-1 crosscorr climax→fade.
≠ ETRC (S×r); ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC;
≠ ESRC/RSRC/QRSRC/ESRSARC/ESRSRC; ≠ Roll/ET/Amihud/PS/CS/AR/FHT climax; ≠ KLRC/KLARC;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — effective-tick-abs-return-crosscorr-htf
Upstream: effective-tick-return-crosscorr 0/24 FAMILY_EXHAUSTED (ET S×r done; claim≈0.2782%/day).
ET S × |r| lag-1; ≠ ETRC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC; ≠ ARRC/ARARC; ≠ CSRC/CSARC; ≠ PSRC/PSARC; ≠ AMIHUDARC/AMIHUDRC; ≠ ESRC/RSRC/QRSRC; ≠ Roll/ET/Amihud/PS/CS/AR/FHT climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def effective_tick_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ETARC_WIN,
    et_win: int = ET_WIN,
    tick_look: int = TICK_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Effective Tick S and abs mid |r|.

    S from effective_tick_spread over et_win (ET_WIN=24 a priori; TICK_LOOK=96).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ ETRC (signed r); ≠ ET climax on S level; ≠ ROLARC; ≠ AMIHUDARC.
    """
    if win < 4:
        raise ValueError("etarc win must be >= 4")
    if et_win < 4:
        raise ValueError("et_win must be >= 4")
    if tick_look < 8:
        raise ValueError("tick_look must be >= 8")

    from a6research.effective_tick_htf_strats_v1 import effective_tick_spread

    mid = _mid_series(bars)
    S = effective_tick_spread(bars, win=et_win, tick_look=tick_look)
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
    warm = win + max(et_win, tick_look) + 1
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
    side, j = find_etarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if etarc_side(1, "EtarcFade") != -1 or etarc_side(1, "EtarcWith") != 1:
        raise RuntimeError("sides")
    if not is_etarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 800
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    tick = 0.01
    # Odd-tick clustering (high ET) alternating with fine fills; |r| co-moves with moves.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    level = float(base)
    for i in range(n):
        hi = ((i // 100) % 2) == 0
        if hi:
            level = base + ((i % 17) * 2 + 1) * tick
            if (i % 7) == 0:
                level = level + (0.08 if (i // 7) % 2 == 0 else -0.05)
        else:
            level = level + 0.0004
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
        bars_hi["real_volume"][i] = 100.0
    rho_hi, _ = effective_tick_abs_return_crosscorr_series(
        bars_hi, win=ETARC_WIN, et_win=ET_WIN, tick_look=TICK_LOOK
    )
    warm = ETARC_WIN + max(ET_WIN, TICK_LOOK) + 1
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
    rho_flat, _ = effective_tick_abs_return_crosscorr_series(
        bars_flat, win=ETARC_WIN, et_win=ET_WIN, tick_look=TICK_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.15:
        raise RuntimeError("flat must be weak")
    from a6research.effective_tick_htf_strats_v1 import effective_tick_spread
    from a6research.effective_tick_return_crosscorr_htf_strats_v1 import (
        effective_tick_return_crosscorr_series,
    )
    from a6research.roll_abs_return_crosscorr_htf_strats_v1 import (
        roll_abs_return_crosscorr_series,
    )
    from a6research.fht_abs_return_crosscorr_htf_strats_v1 import (
        fht_abs_return_crosscorr_series,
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
    et = effective_tick_spread(bars_hi, win=ET_WIN, tick_look=TICK_LOOK)
    if np.allclose(ah, np.nan_to_num(et[lo:], nan=0.0)):
        raise RuntimeError("=ET climax")
    etrc, _ = effective_tick_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(etrc[lo:], nan=0.0)):
        raise RuntimeError("=ETRC")
    rolarc, _ = roll_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rolarc[lo:], nan=0.0)):
        raise RuntimeError("=ROLARC")
    fhtarc, _ = fht_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(fhtarc[lo:], nan=0.0)):
        raise RuntimeError("=FHTARC")
    amihudarc, _ = amihud_abs_return_crosscorr_series(bars_hi, win=24, amihud_win=12)
    if np.allclose(ah, np.nan_to_num(amihudarc[lo:], nan=0.0)):
        raise RuntimeError("=AMIHUDARC")
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    csarc, _ = corwin_schultz_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(csarc[lo:], nan=0.0)):
        raise RuntimeError("=CSARC")
    d = ah - np.nan_to_num(etrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(etrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ETRC")
'''

REPLS = [
    ("effective_tick_return_crosscorr_htf", "effective_tick_abs_return_crosscorr_htf"),
    ("effective_tick_return_crosscorr_series", "effective_tick_abs_return_crosscorr_series"),
    ("effective-tick-return-crosscorr", "effective-tick-abs-return-crosscorr"),
    ("EFFECTIVE_TICK_RETURN_CROSSCORR", "EFFECTIVE_TICK_ABS_RETURN_CROSSCORR"),
    ("EtrcFade", "EtarcFade"),
    ("EtrcWith", "EtarcWith"),
    ("EtrcBoth", "EtarcBoth"),
    ("is_etrc_climax", "is_etarc_climax"),
    ("find_etrc_fade", "find_etarc_fade"),
    ("etrc_side", "etarc_side"),
    ("etrc_win", "etarc_win"),
    ("ETRC_WIN", "ETARC_WIN"),
    ("ETRCHTF", "ETARCHTF"),
    ("THICK_EDGE_ETRCHTF", "THICK_EDGE_ETARCHTF"),
    ("THICK_EDGE_ETRC", "THICK_EDGE_ETARC"),
    ("etrc-", "etarc-"),
    ("H-ETRC-", "H-ETARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# Effective Tick S × signed-return lag-1 crosscorr window (a priori).\n",
        "# Effective Tick S × abs-return lag-1 crosscorr window (a priori).\n",
    )
    if "ET_WIN = 24" not in text:
        text = text.replace(
            "ETARC_WIN = 24\n",
            "ETARC_WIN = 24\nET_WIN = 24\n",
        )
    if "TICK_LOOK = 96" not in text:
        text = text.replace(
            "ET_WIN = 24\n",
            "ET_WIN = 24\nTICK_LOOK = 96\n",
            1,
        )
    s0 = text.find("def effective_tick_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_effective_tick_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_effective_tick_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = re.sub(
        r"effective_tick_abs_return_crosscorr_series\(\s*bars,\s*win=etarc_win,\s*et_win=et_win\s*\)",
        "effective_tick_abs_return_crosscorr_series(bars, win=etarc_win, et_win=et_win, tick_look=tick_look)",
        text,
    )
    text = re.sub(
        r"effective_tick_abs_return_crosscorr_series\(\s*bars,\s*win=etarc_win\s*\)",
        "effective_tick_abs_return_crosscorr_series(bars, win=etarc_win, et_win=et_win, tick_look=tick_look)",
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
            '    "ETARC_WIN",\n'
            '    "ET_WIN",\n'
            '    "TICK_LOOK",\n'
            '    "assert_effective_tick_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "effective_tick_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_etarc_climax",\n'
            '    "find_etarc_fade",\n'
            '    "etarc_side",\n'
            '    "register_effective_tick_abs_return_crosscorr_htf_runners",\n'
            '    "strat_effective_tick_abs_return_crosscorr_htf",\n'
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
        "thick_edge_effective_tick_effective_tick_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_effective_tick_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "effective-tick-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "holden-edge-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after effective-tick-abs-return-crosscorr "\n'
        '    "(ET S×{r,|r|} done; Roll/FHT/AR/CS/PS/Amihud lattices done; ET climax exhausted): "\n'
        '    "holden-edge-return-crosscorr-htf — Holden EDGE × signed r "\n'
        '    "(!= ETARC/ETRC; != ROLRC/ROLARC; != FHTRC/FHTARC; != ARRC/ARARC; != CSRC/CSARC; != PSRC/PSARC; "\n'
        '    "!= AMIHUDARC/AMIHUDRC; != ESRC/RSRC/QRSRC; != Roll/ET/EDGE/Amihud/PS/CS/AR/FHT climax)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "effective-tick-abs-return-crosscorr "\n'
        '            "(ETARC=lag-1 centered cross-corr of Holden Effective Tick S "\n'
        '            "and abs mid |r|; |rho| climax then fade -> EtarcFade/With/Both); "\n'
        '            "!= ETRC S×r; != ET climax level-S fade; != ROLARC; != AMIHUDARC; "\n'
        '            "!= CSARC; != Kyle λ×|r|; != PSRC/PSARC; "\n'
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
        r'UPSTREAM_(?:ETRC|ROLARC|ROLRC|FHTARC) = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
        (
            "UPSTREAM_ETRC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_effective_tick_return_crosscorr_htf_2026_12_10"\n'
            ")"
        ),
        tv,
        count=1,
        flags=re.S,
    )
    if "thick_edge_effective_tick_return_crosscorr_htf_2026_12_10" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_ETRC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_effective_tick_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_etrc_admitted",
        "session_order_token_ortho_base_plus_etarc_admitted",
    )
    tv = tv.replace(
        "effective_tick_return_crosscorr_climax_then_fade",
        "effective_tick_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "effective-tick-return-crosscorr fade often clusters",
        "effective-tick-abs-return-crosscorr fade often clusters",
    )
    # Ensure TICK_LOOK imported
    if "TICK_LOOK," not in tv[tv.find("from a6research.effective_tick_abs"):tv.find("from a6research.pass_below")]:
        tv = tv.replace(
            "    ET_WIN,\n",
            "    ET_WIN,\n    TICK_LOOK,\n",
            1,
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: effective-tick-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.effective_tick_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

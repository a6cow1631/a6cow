"""Regenerate impact-term-structure-abs-return-crosscorr from ITSRC (ITS × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/impact_term_structure_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/impact_term_structure_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/impact_term_structure_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/impact_term_structure_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_impact_term_structure_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: impact-term-structure-abs-return-crosscorr HTF.

Impact term-structure |τ|=|mean(π_S−π_L)| (ITS) × abs mid |r| lag-1 crosscorr climax→fade.
≠ ITSRC (ITS×r); ≠ ITS climax; ≠ ICX climax; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC;
≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC;
≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC;
≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ Amihud; ≠ Kyle permanent λ; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — impact-term-structure-abs-return-crosscorr-htf
Upstream: impact-term-structure-return-crosscorr 0/24 FAMILY_EXHAUSTED (ITS×r done; claim≈0.2782%/day).
ITS×|r| lag-1; ≠ ITSRC; ≠ ITS climax; ≠ ICXARC/ICXRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def impact_term_structure_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ITSARC_WIN,
    its_win: int = ITS_WIN,
    h_short: int = H_SHORT_H1,
    h_long: int = H_LONG_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of ITS intensity and abs mid |r|.

    ITS = |mean(π_S − π_L)| short/long permanent residual share gap after
    signed-volume shocks (ITS_WIN=24; H1 Hs=4/Hl=12; H4 Hs=2/Hl=6 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ ITSRC (signed r); ≠ ITS climax on intensity level; ≠ ICX; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("itsarc win must be >= 4")
    if its_win < 4:
        raise ValueError("its_win must be >= 4")
    if h_short < 1 or h_long <= h_short:
        raise ValueError("need 1 <= h_short < h_long")

    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    mid = _mid_series(bars)
    its, _ = impact_term_structure_series(
        bars,
        win=its_win,
        h_short=h_short,
        h_long=h_long,
        shock_mult=shock_mult,
    )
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
    warm = win + its_win + h_long + 1
    for i in range(warm, n):
        sw = its[i - win + 1 : i + 1]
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
    side, j = find_itsarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if itsarc_side(1, "ItsarcFade") != -1 or itsarc_side(1, "ItsarcWith") != 1:
        raise RuntimeError("sides")
    if not is_itsarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Steep-TS blocks (high |τ|) + larger |mid moves| co-move with |r|.
    # Flat-TS blocks (low |τ|, tiny |r|). ≠ ITSRC/ICXARC/ICXRC/ITS climax/Amihud.
    bars_hi = np.zeros(n, dtype=dtype)
    mids = np.full(n, base, dtype=np.float64)
    vols = np.full(n, 1000.0, dtype=np.float64)
    closes = np.full(n, base, dtype=np.float64)
    shocks = []
    for block in range(0, n, 80):
        steep = ((block // 80) % 2) == 0
        j = block + 36
        count = 0
        spacing = H_LONG_H1 + 3
        while j + H_LONG_H1 + 2 < min(block + 80, n) and count < (4 if steep else 1):
            shocks.append((j, True if steep else False, 4.0 if steep else 2.0, block, steep))
            count += 1
            j += spacing
    shock_set = {sj for sj, _, _, _, _ in shocks}
    for j0, up, vmult, block, steep in shocks:
        amp = 1.0 if up else -1.0
        loc = base + (0.12 * (block // 80) if steep else 0.02 * (block // 80))
        for k in range(1, H_LONG_H1 + 1):
            i = j0 + k
            if i >= n or i in shock_set:
                continue
            if steep:
                if k <= H_SHORT_H1:
                    mids[i] = loc + amp
                else:
                    frac = (k - H_SHORT_H1) / float(H_LONG_H1 - H_SHORT_H1)
                    mids[i] = loc + amp * (1.0 - frac)
            else:
                mids[i] = loc + amp * (1.0 - k / float(H_LONG_H1))
            closes[i] = mids[i]
        end_i = j0 + H_LONG_H1
        if end_i < n and end_i not in shock_set:
            mids[end_i] = loc
            closes[end_i] = loc
        if j0 - 1 >= 0 and (j0 - 1) not in shock_set:
            mids[j0 - 1] = loc
            closes[j0 - 1] = loc
            vols[j0 - 1] = 1000.0
        mids[j0] = loc + amp
        vols[j0] = 1000.0 * float(vmult)
        closes[j0] = mids[j0] + (0.05 if up else -0.05)
    for i in range(n):
        steep = ((i // 80) % 2) == 0
        if steep and i not in shock_set:
            mids[i] = mids[i] + 0.002 * (i % 80)
            closes[i] = mids[i]
    half = 0.10
    for i in range(n):
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mids[i]
        bars_hi["high"][i] = mids[i] + half
        bars_hi["low"][i] = mids[i] - half
        bars_hi["close"][i] = closes[i]
        bars_hi["tick_volume"][i] = vols[i]
        bars_hi["real_volume"][i] = vols[i]
    rho_hi, _ = impact_term_structure_abs_return_crosscorr_series(
        bars_hi, win=ITSARC_WIN, its_win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    warm = ITSARC_WIN + ITS_WIN + H_LONG_H1 + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.010:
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
    rho_flat, _ = impact_term_structure_abs_return_crosscorr_series(
        bars_flat, win=ITSARC_WIN, its_win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.impact_term_structure_return_crosscorr_htf_strats_v1 import (
        impact_term_structure_return_crosscorr_series,
    )
    from a6research.impact_convexity_abs_return_crosscorr_htf_strats_v1 import (
        impact_convexity_abs_return_crosscorr_series,
    )
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    itsrc, _ = impact_term_structure_return_crosscorr_series(
        bars_hi, win=24, its_win=24, h_short=4, h_long=12
    )
    icxarc, _ = impact_convexity_abs_return_crosscorr_series(
        bars_hi, win=24, icx_win=24, perm_h=12
    )
    if np.allclose(ah, np.nan_to_num(itsrc[lo:], nan=0.0)):
        raise RuntimeError("=ITSRC")
    if np.allclose(ah, np.nan_to_num(icxarc[lo:], nan=0.0)):
        raise RuntimeError("=ICXARC")
    d = ah - np.nan_to_num(itsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(itsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ITSRC")
    its, _ = impact_term_structure_series(
        bars_hi, win=ITS_WIN, h_short=H_SHORT_H1, h_long=H_LONG_H1
    )
    if np.allclose(ah, np.nan_to_num(its[lo:], nan=0.0)):
        raise RuntimeError("=ITS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("impact_term_structure_return_crosscorr_htf", "impact_term_structure_abs_return_crosscorr_htf"),
    ("impact_term_structure_return_crosscorr_series", "impact_term_structure_abs_return_crosscorr_series"),
    ("impact-term-structure-return-crosscorr", "impact-term-structure-abs-return-crosscorr"),
    ("IMPACT_TERM_STRUCTURE_RETURN_CROSSCORR", "IMPACT_TERM_STRUCTURE_ABS_RETURN_CROSSCORR"),
    ("ItsrcFade", "ItsarcFade"),
    ("ItsrcWith", "ItsarcWith"),
    ("ItsrcBoth", "ItsarcBoth"),
    ("is_itsrc_climax", "is_itsarc_climax"),
    ("find_itsrc_fade", "find_itsarc_fade"),
    ("itsrc_side", "itsarc_side"),
    ("itsrc_win", "itsarc_win"),
    ("ITSRC_WIN", "ITSARC_WIN"),
    ("ITSRCHTF", "ITSARCHTF"),
    ("THICK_EDGE_ITSRCHTF", "THICK_EDGE_ITSARCHTF"),
    ("THICK_EDGE_ITSRC", "THICK_EDGE_ITSARC"),
    ("itsrc-", "itsarc-"),
    ("H-ITSRC-", "H-ITSARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# ITS×signed-return lag-1 crosscorr window (a priori).",
        "# ITS×abs-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def impact_term_structure_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_impact_term_structure_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_impact_term_structure_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = text.replace(
        "bars, win=itsarc_win, its_win=its_win, h_short=h_short, h_long=h_long\n",
        "bars, win=itsarc_win, its_win=its_win, h_short=h_short, h_long=h_long, shock_mult=SHOCK_MULT\n",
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
            '    "ITSARC_WIN",\n'
            '    "ITS_WIN",\n'
            '    "H_SHORT_H1",\n'
            '    "H_LONG_H1",\n'
            '    "H_SHORT_H4",\n'
            '    "H_LONG_H4",\n'
            '    "SHOCK_MULT",\n'
            '    "assert_impact_term_structure_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "impact_term_structure_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_itsarc_climax",\n'
            '    "find_itsarc_fade",\n'
            '    "itsarc_side",\n'
            '    "register_impact_term_structure_abs_return_crosscorr_htf_runners",\n'
            '    "strat_impact_term_structure_abs_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_impact_term_structure_return_crosscorr_htf_2026_12_10",
        "thick_edge_impact_term_structure_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ICXARC", "UPSTREAM_ITSRC")
    tv = tv.replace(
        "thick_edge_impact_convexity_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_impact_term_structure_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "impact-term-structure-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "trade-quote-ratio-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after impact-term-structure-abs-return-crosscorr "\n'
        '    "(ITS×{r,|r|} done; impact-share geometry crosscorr lattice done): "\n'
        '    "trade-quote-ratio-return-crosscorr-htf — TQR × r "\n'
        '    "(!= ITSARC; != ITSRC; != ITS climax; != QRI×{r,|r|}; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "impact-term-structure-abs-return-crosscorr "\n'
        '            "(ITSARC=lag-1 centered cross-corr of impact term-structure "\n'
        '            "|tau|=|mean(pi_S-pi_L)| ITS and abs mid |r|; |rho| climax then "\n'
        '            "fade -> ItsarcFade/With/Both); != ITSRC ITS×r; != ITS climax; "\n'
        '            "!= ICXARC/ICXRC; != ICX climax; != IASARC/IASRC; "\n'
        '            "!= PTISARC/PTISRC; != TIDARC/TIDRC; != DRARC/DRRC; "\n'
        '            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud |r|/V; != Kyle permanent λ"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_impact_term_structure_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_impact_convexity_abs_return_crosscorr": True,',
            '"not_impact_term_structure_return_crosscorr": True,\n'
            '            "impact_term_structure_return_crosscorr_exhausted_honored": True,\n'
            '            "not_impact_convexity_abs_return_crosscorr": True,',
        )
        if "not_impact_term_structure_return_crosscorr" not in tv:
            tv = tv.replace(
                '"impact_convexity_abs_return_crosscorr_exhausted_honored": True,',
                '"impact_convexity_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_impact_term_structure_return_crosscorr": True,\n'
                '            "impact_term_structure_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_itsrc_admitted",
        "session_order_token_ortho_base_plus_itsarc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_ITSRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_term_structure_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ITSRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_term_structure_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "impact_term_structure_return_crosscorr_climax_then_fade",
        "impact_term_structure_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "impact-term-structure-return-crosscorr fade often clusters",
        "impact-term-structure-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: impact-term-structure-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.impact_term_structure_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

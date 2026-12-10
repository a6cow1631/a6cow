"""Regenerate impact-convexity-return-crosscorr from IASRC (ICX × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/impact_asymmetry_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/impact_asymmetry_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/impact_convexity_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/impact_convexity_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_impact_convexity_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: impact-convexity-return-crosscorr HTF.

Impact convexity |κ| (ICX) × signed mid r lag-1 crosscorr climax→fade.
≠ IASARC/IASRC; ≠ IAS climax; ≠ ICX climax; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC;
≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC;
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ Kyle permanent λ;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — impact-convexity-return-crosscorr-htf
Upstream: impact-asymmetry-abs-return-crosscorr 1/24 PASS_BELOW_0P61 (IAS×{r,|r|} done; claim≈0.2782%/day).
ICX×r lag-1; ≠ IASARC/IASRC; ≠ ICX climax; ≠ IAS climax; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def impact_convexity_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ICXRC_WIN,
    icx_win: int = ICX_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of ICX intensity and signed mid r.

    ICX = |κ| curvature of permanent residual share vs shock size after
    signed-volume shocks (ICX_WIN=24; PERM_H H1=12/H4=6 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ ICX climax on intensity level; ≠ IAS asymmetry; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("icxrc win must be >= 4")
    if icx_win < 4:
        raise ValueError("icx_win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")

    from a6research.impact_convexity_htf_strats_v1 import (
        impact_convexity_series,
    )

    mid = _mid_series(bars)
    icx, _ = impact_convexity_series(
        bars, win=icx_win, perm_h=perm_h, shock_mult=shock_mult
    )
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
    warm = win + icx_win + perm_h + 1
    for i in range(warm, n):
        sw = icx[i - win + 1 : i + 1]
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
    side, j = find_icxrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if icxrc_side(1, "IcxrcFade") != -1 or icxrc_side(1, "IcxrcWith") != 1:
        raise RuntimeError("sides")
    if not is_icxrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High-|κ| blocks: dense small-temp / large-perm shocks (ICX climax pattern)
    # + slow signed drift so ICX intensity co-moves with signed r.
    # Weak blocks: sparse tiny temps → low |κ|, tiny r. ≠ IAS / Amihud / ICX level.
    bars_hi = np.zeros(n, dtype=dtype)
    mids = np.full(n, base, dtype=np.float64)
    vols = np.full(n, 1000.0, dtype=np.float64)
    closes = np.full(n, base, dtype=np.float64)
    shocks = []
    for block in range(0, n, 80):
        high = ((block // 80) % 2) == 0
        j = block + 40
        toggle = True
        count = 0
        while j + PERM_H_H1 + 2 < min(block + 80, n) and count < 6:
            if high:
                if toggle:
                    shocks.append((j, True, False, 2.2, block))
                else:
                    shocks.append((j, True, True, 5.5, block))
            else:
                if count % 3 == 0:
                    shocks.append((j, False, False, 2.0, block))
            toggle = not toggle
            count += 1
            j += 5
    shock_set = {sj for sj, _, _, _, _ in shocks}
    for j0, up, perm, vmult, block in shocks:
        amp = 1.0 if up else -1.0
        high = ((block // 80) % 2) == 0
        loc_base = base + (0.15 * (block // 80) if high else 0.02 * (block // 80))
        for k in range(1, PERM_H_H1 + 1):
            i = j0 + k
            if i >= n or i in shock_set:
                continue
            if perm:
                mids[i] = loc_base + amp
            else:
                mids[i] = loc_base + amp * (1.0 - k / float(PERM_H_H1))
            closes[i] = mids[i]
    for j0, up, perm, vmult, block in shocks:
        amp = 1.0 if up else -1.0
        high = ((block // 80) % 2) == 0
        loc_base = base + (0.15 * (block // 80) if high else 0.02 * (block // 80))
        end_i = j0 + PERM_H_H1
        if end_i < n and end_i not in shock_set:
            mids[end_i] = (loc_base + amp) if perm else loc_base
            closes[end_i] = mids[end_i]
        if j0 - 1 >= 0 and (j0 - 1) not in shock_set:
            mids[j0 - 1] = loc_base
            closes[j0 - 1] = loc_base
            vols[j0 - 1] = 1000.0
        mids[j0] = loc_base + amp
        vols[j0] = 1000.0 * float(vmult)
        closes[j0] = mids[j0] + (0.05 if up else -0.05)
    for i in range(n):
        high = ((i // 80) % 2) == 0
        if high and i not in shock_set:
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
    rho_hi, _ = impact_convexity_return_crosscorr_series(
        bars_hi, win=ICXRC_WIN, icx_win=ICX_WIN, perm_h=PERM_H_H1
    )
    warm = ICXRC_WIN + ICX_WIN + PERM_H_H1 + 1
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
    rho_flat, _ = impact_convexity_return_crosscorr_series(
        bars_flat, win=ICXRC_WIN, icx_win=ICX_WIN, perm_h=PERM_H_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.impact_asymmetry_return_crosscorr_htf_strats_v1 import (
        impact_asymmetry_return_crosscorr_series,
    )
    from a6research.impact_asymmetry_abs_return_crosscorr_htf_strats_v1 import (
        impact_asymmetry_abs_return_crosscorr_series,
    )
    from a6research.impact_convexity_htf_strats_v1 import (
        impact_convexity_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    iasrc, _ = impact_asymmetry_return_crosscorr_series(
        bars_hi, win=24, ias_win=24, perm_h=12
    )
    iasarc, _ = impact_asymmetry_abs_return_crosscorr_series(
        bars_hi, win=24, ias_win=24, perm_h=12
    )
    if np.allclose(ah, np.nan_to_num(iasrc[lo:], nan=0.0)):
        raise RuntimeError("=IASRC")
    if np.allclose(ah, np.nan_to_num(iasarc[lo:], nan=0.0)):
        raise RuntimeError("=IASARC")
    d = ah - np.nan_to_num(iasrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(iasrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div IASRC")
    icx, _ = impact_convexity_series(
        bars_hi, win=ICX_WIN, perm_h=PERM_H_H1
    )
    if np.allclose(ah, np.nan_to_num(icx[lo:], nan=0.0)):
        raise RuntimeError("=ICX climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("impact_asymmetry_return_crosscorr_htf", "impact_convexity_return_crosscorr_htf"),
    ("impact_asymmetry_return_crosscorr_series", "impact_convexity_return_crosscorr_series"),
    ("impact-asymmetry-return-crosscorr", "impact-convexity-return-crosscorr"),
    ("IMPACT_ASYMMETRY_RETURN_CROSSCORR", "IMPACT_CONVEXITY_RETURN_CROSSCORR"),
    ("IasrcFade", "IcxrcFade"),
    ("IasrcWith", "IcxrcWith"),
    ("IasrcBoth", "IcxrcBoth"),
    ("is_iasrc_climax", "is_icxrc_climax"),
    ("find_iasrc_fade", "find_icxrc_fade"),
    ("iasrc_side", "icxrc_side"),
    ("iasrc_win", "icxrc_win"),
    ("IASRC_WIN", "ICXRC_WIN"),
    ("IASRCHTF", "ICXRCHTF"),
    ("THICK_EDGE_IASRCHTF", "THICK_EDGE_ICXRCHTF"),
    ("THICK_EDGE_IASRC", "THICK_EDGE_ICXRC"),
    ("ias_win", "icx_win"),
    ("IAS_WIN", "ICX_WIN"),
    ("iasrc-", "icxrc-"),
    ("H-IASRC-", "H-ICXRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# IAS×signed-return lag-1 crosscorr window (a priori).",
        "# ICX×signed-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def impact_convexity_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_impact_convexity_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_impact_convexity_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = text.replace(
        "bars, win=icxrc_win, icx_win=icx_win, perm_h=perm_h\n",
        "bars, win=icxrc_win, icx_win=icx_win, perm_h=perm_h, shock_mult=SHOCK_MULT\n",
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
            '    "ICXRC_WIN",\n'
            '    "ICX_WIN",\n'
            '    "PERM_H_H1",\n'
            '    "PERM_H_H4",\n'
            '    "SHOCK_MULT",\n'
            '    "assert_impact_convexity_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "impact_convexity_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_icxrc_climax",\n'
            '    "find_icxrc_fade",\n'
            '    "icxrc_side",\n'
            '    "register_impact_convexity_return_crosscorr_htf_runners",\n'
            '    "strat_impact_convexity_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_impact_asymmetry_return_crosscorr_htf_2026_12_10",
        "thick_edge_impact_convexity_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_PTISARC", "UPSTREAM_IASARC")
    tv = tv.replace(
        "thick_edge_perm_temp_impact_share_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_impact_asymmetry_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "impact-convexity-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "impact-convexity-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after impact-convexity-return-crosscorr "\n'
        '    "(IAS×{r,|r|} done; ICX×r this layer): "\n'
        '    "impact-convexity-abs-return-crosscorr-htf — ICX × |r| "\n'
        '    "(!= ICXRC; != ICX climax; != IASARC/IASRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "impact-convexity-return-crosscorr "\n'
        '            "(ICXRC=lag-1 centered cross-corr of impact convexity |kappa| "\n'
        '            "ICX and signed mid r; |rho| climax then fade -> "\n'
        '            "IcxrcFade/With/Both); != ICX climax level; != IASARC/IASRC; "\n'
        '            "!= IAS climax; != PTISARC/PTISRC; != TIDARC/TIDRC; "\n'
        '            "!= DRARC/DRRC; != RHARC/RHRC; != QSARC/QSRC; "\n'
        '            "!= ESRSARC/ESRSRC; != MRARC/MRRC; != HSARC/HSRC; "\n'
        '            "!= HGARC/HGRC; != GHRC/GHARC; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; "\n'
        '            "!= OFIRC/OFIARC; != Amihud |r|/V; != Kyle permanent λ"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_impact_asymmetry_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_impact_asymmetry_return_crosscorr": True,',
            '"not_impact_asymmetry_abs_return_crosscorr": True,\n'
            '            "impact_asymmetry_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_impact_asymmetry_return_crosscorr": True,',
        )
        if "not_impact_asymmetry_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"impact_asymmetry_return_crosscorr_exhausted_honored": True,',
                '"impact_asymmetry_return_crosscorr_exhausted_honored": True,\n'
                '            "not_impact_asymmetry_abs_return_crosscorr": True,\n'
                '            "impact_asymmetry_abs_return_crosscorr_exhausted_honored": True,',
            )
    if "not_impact_convexity_climax" not in tv:
        tv = tv.replace(
            '"not_impact_asymmetry_climax": True,',
            '"not_impact_asymmetry_climax": True,\n'
            '            "not_impact_convexity_climax": True,\n'
            '            "impact_convexity_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_iasrc_admitted",
        "session_order_token_ortho_base_plus_icxrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_IASARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_convexity_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_IASARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_impact_asymmetry_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "impact_asymmetry_return_crosscorr_climax_then_fade",
        "impact_convexity_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "impact-asymmetry-return-crosscorr fade often clusters",
        "impact-convexity-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: impact-convexity-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.impact_convexity_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

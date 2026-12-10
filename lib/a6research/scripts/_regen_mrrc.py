"""Regenerate mrr-return-crosscorr from HSRC (MRR |λ| × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/huang_stoll_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/huang_stoll_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/mrr_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/mrr_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_mrr_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: mrr-return-crosscorr HTF.

Madhavan–Richardson–Roomans (1997) |λ| × signed mid r lag-1 crosscorr climax→fade.
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ MRR climax (λ level);
≠ Hasbrouck climax; ≠ HS climax; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — mrr-return-crosscorr-htf
Upstream: huang-stoll-abs-return-crosscorr PASS_BELOW (HS×{r,|r|} done; claimable flat).
MRR |λ|×r lag-1; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PIN/AB/VPIN/Kyle/OFI;
≠ MRR climax; ≠ Hasbrouck/HS climax. ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def mrr_return_crosscorr_series(
    bars: np.ndarray,
    win: int = MRRC_WIN,
    mrr_win: int = MRR_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of MRR |λ| and signed mid r.

    |λ| from MRR_WIN=24 rolling (a priori) via mrr_lambda_intensity.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ MRR climax on |λ| level; ≠ HS three-way S; ≠ GH |λ|; ≠ Gibbs latent-q.
    """
    if win < 4:
        raise ValueError("mrrc win must be >= 4")
    if mrr_win < 8:
        raise ValueError("mrr_win must be >= 8")

    from a6research.mrr_htf_strats_v1 import mrr_lambda_intensity

    mid = _mid_series(bars)
    lam = mrr_lambda_intensity(bars, win=mrr_win)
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
    warm = win + mrr_win + 1
    for i in range(warm, n):
        sw = lam[i - win + 1 : i + 1]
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
    side, j = find_mrrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if mrrc_side(1, "MrrcFade") != -1 or mrrc_side(1, "MrrcWith") != 1:
        raise RuntimeError("sides")
    if not is_mrrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Pulse adverse-selection blocks: large mid moves on thin vol then quiet thick vol
    # → MRR |λ|×r strong and ≠ HS S×r / GH |λ|×r (same bars would collapse to HSRC)
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        pulse = (i % 20) < 4
        if pulse:
            step = 0.9 if (i // 20) % 2 == 0 else -0.9
            vol = 20.0
        else:
            step = 0.02 * ((i % 2) * 2 - 1)
            vol = 150.0
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if step > 0 else level - half * 0.95
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = mrr_return_crosscorr_series(
        bars_hi, win=MRRC_WIN, mrr_win=MRR_WIN
    )
    warm = MRRC_WIN + MRR_WIN + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = mrr_return_crosscorr_series(
        bars_flat, win=MRRC_WIN, mrr_win=MRR_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.huang_stoll_return_crosscorr_htf_strats_v1 import (
        huang_stoll_return_crosscorr_series,
    )
    from a6research.huang_stoll_abs_return_crosscorr_htf_strats_v1 import (
        huang_stoll_abs_return_crosscorr_series,
    )
    from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (
        glosten_harris_return_crosscorr_series,
    )
    from a6research.glosten_harris_abs_return_crosscorr_htf_strats_v1 import (
        glosten_harris_abs_return_crosscorr_series,
    )
    from a6research.mrr_htf_strats_v1 import mrr_lambda_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    hsrc, _ = huang_stoll_return_crosscorr_series(bars_hi, win=24, hs_win=24)
    hsarc, _ = huang_stoll_abs_return_crosscorr_series(bars_hi, win=24, hs_win=24)
    ghrc, _ = glosten_harris_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    gharc, _ = glosten_harris_abs_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    if np.allclose(ah, np.nan_to_num(hsrc[lo:], nan=0.0)):
        raise RuntimeError("=HSRC")
    if np.allclose(ah, np.nan_to_num(hsarc[lo:], nan=0.0)):
        raise RuntimeError("=HSARC")
    if np.allclose(ah, np.nan_to_num(ghrc[lo:], nan=0.0)):
        raise RuntimeError("=GHRC")
    if np.allclose(ah, np.nan_to_num(gharc[lo:], nan=0.0)):
        raise RuntimeError("=GHARC")
    d = ah - np.nan_to_num(hsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(hsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div HSRC")
    mrr_s = mrr_lambda_intensity(bars_hi, win=MRR_WIN)
    if np.allclose(ah, np.nan_to_num(mrr_s[lo:], nan=0.0)):
        raise RuntimeError("=MRR climax λ")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("huang_stoll_return_crosscorr_htf", "mrr_return_crosscorr_htf"),
    ("huang_stoll_return_crosscorr_series", "mrr_return_crosscorr_series"),
    ("huang-stoll-return-crosscorr", "mrr-return-crosscorr"),
    ("HUANG_STOLL_RETURN_CROSSCORR", "MRR_RETURN_CROSSCORR"),
    ("HsrcFade", "MrrcFade"),
    ("HsrcWith", "MrrcWith"),
    ("HsrcBoth", "MrrcBoth"),
    ("is_hsrc_climax", "is_mrrc_climax"),
    ("find_hsrc_fade", "find_mrrc_fade"),
    ("hsrc_side", "mrrc_side"),
    ("hsrc_win", "mrrc_win"),
    ("HSRC_WIN", "MRRC_WIN"),
    ("HSRCHTF", "MRRCHTF"),
    ("THICK_EDGE_HSRCHTF", "THICK_EDGE_MRRCHTF"),
    ("THICK_EDGE_HSRC", "THICK_EDGE_MRRC"),
    ("hs_win", "mrr_win"),
    ("HS_WIN", "MRR_WIN"),
    ("hsrc-", "mrrc-"),
    ("H-HSRC-", "H-MRRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def mrr_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_mrr_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_mrr_return_crosscorr_htf(", g_body)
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
            '    "MRRC_WIN",\n'
            '    "MRR_WIN",\n'
            '    "assert_mrr_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "mrr_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_mrrc_climax",\n'
            '    "find_mrrc_fade",\n'
            '    "mrrc_side",\n'
            '    "register_mrr_return_crosscorr_htf_runners",\n'
            '    "strat_mrr_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_huang_stoll_return_crosscorr_htf_2026_12_10",
        "thick_edge_mrr_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_HGARC", "UPSTREAM_HSARC")
    tv = tv.replace(
        "thick_edge_hasbrouck_gibbs_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_huang_stoll_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "mrr-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "mrr-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after mrr-return-crosscorr "\n'
        '    "(HS×{r,|r|} done; MRR×r this layer): "\n'
        '    "mrr-abs-return-crosscorr-htf — Madhavan–Richardson–Roomans |λ| × |r| "\n'
        '    "(!= MRRC; != MRR climax; != HSARC/HSRC; != GHARC/GHRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "mrr-return-crosscorr "\n'
        '            "(MRRC=lag-1 centered cross-corr of Madhavan–Richardson–Roomans "\n'
        '            "|λ| (from β1=λ+φ, β2=−(λρ+φ)) and signed mid r; |rho| climax then "\n'
        '            "fade -> MrrcFade/With/Both); != MRR climax |λ| level; "\n'
        '            "!= HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; "\n'
        '            "!= OFIRC/OFIARC; != Hasbrouck climax; != HS climax; "\n'
        '            "!= Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_huang_stoll_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_hasbrouck_gibbs_abs_return_crosscorr": True,',
            '"not_huang_stoll_abs_return_crosscorr": True,\n'
            '            "huang_stoll_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_huang_stoll_return_crosscorr": True,\n'
            '            "huang_stoll_return_crosscorr_exhausted_honored": True,\n'
            '            "not_hasbrouck_gibbs_abs_return_crosscorr": True,',
        )
        if "not_huang_stoll_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"hasbrouck_gibbs_abs_return_crosscorr_exhausted_honored": True,',
                '"hasbrouck_gibbs_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_huang_stoll_abs_return_crosscorr": True,\n'
                '            "huang_stoll_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_huang_stoll_return_crosscorr": True,\n'
                '            "huang_stoll_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_hsrc_admitted",
        "session_order_token_ortho_base_plus_mrrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_HSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_mrr_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_HSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_huang_stoll_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "huang_stoll_return_crosscorr_climax_then_fade",
        "mrr_return_crosscorr_climax_then_fade",
    )
    # Fix any leftover HS_WIN rename collisions if MRR_WIN already existed as string in comments
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: mrr-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.mrr_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

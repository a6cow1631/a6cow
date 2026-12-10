"""Regenerate glosten-harris-abs-return-crosscorr from GHRC (GH |λ| × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/glosten_harris_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/glosten_harris_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_glosten_harris_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: glosten-harris-abs-return-crosscorr HTF.

GH |λ| (OLS adverse-selection) × |r| lag-1 crosscorr climax→fade.
≠ GHRC |λ|×r; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ GH climax (S level); ≠ Kyle λ; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — glosten-harris-abs-return-crosscorr-htf
Upstream: glosten-harris-return-crosscorr 0/24 FAMILY_EXHAUSTED (GH×r done).
GH |λ|×|r| lag-1; ≠ GHRC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ GH climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def glosten_harris_lambda_series(bars: np.ndarray, win: int = GH_WIN) -> np.ndarray:
    """
    Causal rolling |λ| from GH OLS r=α+λ·s+ψ·Δq on window ending at i.
    Index < win → NaN; invalid → 0. ≠ GH spread S; ≠ Kyle |dP|/|sum s|.
    """
    if win < 8:
        raise ValueError("gh win must be >= 8")
    from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta
    from a6research.glosten_harris_htf_strats_v1 import (
        _ols_gh_lambda_psi,
        trade_direction_from_signed,
    )

    r = one_bar_delta(bars)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    dq = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        dq[i] = float(q[i]) - float(q[i - 1])
    for i in range(win, n):
        j0 = i - win + 1
        if j0 < 1:
            out[i] = 0.0
            continue
        lam, psi = _ols_gh_lambda_psi(r[j0 : i + 1], signed[j0 : i + 1], dq[j0 : i + 1])
        if not (np.isfinite(lam) and np.isfinite(psi)):
            out[i] = 0.0
            continue
        out[i] = float(abs(lam))
    return out


def glosten_harris_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = GHARC_WIN,
    gh_win: int = GH_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of GH |λ| and abs mid |r|.

    |λ| from rolling GH OLS (GH_WIN a priori 24).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ GHRC (signed r); ≠ GH climax on S level; ≠ PIN; ≠ Kyle λ.
    """
    if win < 4:
        raise ValueError("gharc win must be >= 4")
    if gh_win < 8:
        raise ValueError("gh_win must be >= 8")

    mid = _mid_series(bars)
    lam = glosten_harris_lambda_series(bars, win=gh_win)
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
    warm = win + gh_win + 1
    for i in range(warm, n):
        sw = lam[i - win + 1 : i + 1]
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
    side, j = find_gharc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if gharc_side(1, "GharcFade") != -1 or gharc_side(1, "GharcWith") != 1:
        raise RuntimeError("sides")
    if not is_gharc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # High-|λ| blocks with large |mid moves| of alternating sign
    # → GHARC (|λ|×|r|) strong; GHRC (|λ|×signed r) weaker / opposite
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        hi = (i // 24) % 2 == 0
        if hi:
            step = -0.8 if (i % 2) == 0 else 0.8
            level = level + step
            close = level + half * 0.9
            vol = 15.0
        else:
            step = 0.01
            level = level + step
            close = level + half * 0.9 if (i % 2) == 0 else level - half * 0.9
            vol = 180.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level - abs(step) * 0.5
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = glosten_harris_abs_return_crosscorr_series(
        bars_hi, win=GHARC_WIN, gh_win=GH_WIN
    )
    warm = GHARC_WIN + GH_WIN + 1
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
    rho_flat, _ = glosten_harris_abs_return_crosscorr_series(
        bars_flat, win=GHARC_WIN, gh_win=GH_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (
        glosten_harris_return_crosscorr_series,
    )
    from a6research.kyle_lambda_abs_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_abs_return_crosscorr_series,
    )
    from a6research.pin_abs_return_crosscorr_htf_strats_v1 import (
        pin_abs_return_crosscorr_series,
    )
    from a6research.ofi_abs_return_crosscorr_htf_strats_v1 import (
        ofi_abs_return_crosscorr_series,
    )
    from a6research.glosten_harris_htf_strats_v1 import glosten_harris_spread
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ghrc, _ = glosten_harris_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    pinarc, _ = pin_abs_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    ofiarc, _ = ofi_abs_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    if np.allclose(ah, np.nan_to_num(ghrc[lo:], nan=0.0)):
        raise RuntimeError("=GHRC")
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    if np.allclose(ah, np.nan_to_num(pinarc[lo:], nan=0.0)):
        raise RuntimeError("=PINARC")
    if np.allclose(ah, np.nan_to_num(ofiarc[lo:], nan=0.0)):
        raise RuntimeError("=OFIARC")
    d = ah - np.nan_to_num(ghrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ghrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div GHRC")
    gh_s = glosten_harris_spread(bars_hi, win=GH_WIN)
    if np.allclose(ah, np.nan_to_num(gh_s[lo:], nan=0.0)):
        raise RuntimeError("=GH climax S")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("glosten_harris_return_crosscorr_htf", "glosten_harris_abs_return_crosscorr_htf"),
    ("glosten_harris_return_crosscorr_series", "glosten_harris_abs_return_crosscorr_series"),
    ("glosten-harris-return-crosscorr", "glosten-harris-abs-return-crosscorr"),
    ("GLOSTEN_HARRIS_RETURN_CROSSCORR", "GLOSTEN_HARRIS_ABS_RETURN_CROSSCORR"),
    ("GhrcFade", "GharcFade"),
    ("GhrcWith", "GharcWith"),
    ("GhrcBoth", "GharcBoth"),
    ("is_ghrc_climax", "is_gharc_climax"),
    ("find_ghrc_fade", "find_gharc_fade"),
    ("ghrc_side", "gharc_side"),
    ("ghrc_win", "gharc_win"),
    ("GHRC_WIN", "GHARC_WIN"),
    ("GHRCHTF", "GHARCHTF"),
    ("THICK_EDGE_GHRCHTF", "THICK_EDGE_GHARCHTF"),
    ("THICK_EDGE_GHRC", "THICK_EDGE_GHARC"),
    ("ghrc-", "gharc-"),
    ("H-GHRC-", "H-GHARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Replace lambda+series block
    s0 = text.find("def glosten_harris_lambda_series(")
    if s0 < 0:
        s0 = text.find("def glosten_harris_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_glosten_harris_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_glosten_harris_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10",
        "thick_edge_glosten_harris_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_PINARC", "UPSTREAM_GHRC")
    tv = tv.replace(
        "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "glosten-harris-abs-return-crosscorr-htf"',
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
        '    "Next after glosten-harris-abs-return-crosscorr "\n'
        '    "(PIN×{r,|r|} + GH×{r,|r|} done): "\n'
        '    "hasbrouck-gibbs-return-crosscorr-htf — lag-1 Hasbrouck Gibbs latent-q × r "\n'
        '    "(!= GHARC; != GHRC; != GH climax; != PINARC/PINRC; != KLRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "glosten-harris-abs-return-crosscorr "\n'
        '            "(GHARC=lag-1 centered cross-corr of GH |lambda| from OLS "\n'
        '            "r=a+λ·s+ψ·Δq and abs mid |r|; |rho| climax then fade -> "\n'
        '            "GharcFade/With/Both); != GHRC |λ|×r; != GH climax S level; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_glosten_harris_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_pin_abs_return_crosscorr": True,',
            '"not_glosten_harris_return_crosscorr": True,\n'
            '            "glosten_harris_return_crosscorr_exhausted_honored": True,\n'
            '            "not_pin_abs_return_crosscorr": True,',
        )
        if "not_glosten_harris_return_crosscorr" not in tv:
            tv = tv.replace(
                '"pin_abs_return_crosscorr_exhausted_honored": True,',
                '"pin_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_glosten_harris_return_crosscorr": True,\n'
                '            "glosten_harris_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ghrc_admitted",
        "session_order_token_ortho_base_plus_gharc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_GHRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_glosten_harris_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_GHRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: glosten-harris-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.glosten_harris_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

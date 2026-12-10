"""Regenerate glosten-harris-return-crosscorr from PINRC (GH |λ| × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/pin_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/pin_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_glosten_harris_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: glosten-harris-return-crosscorr HTF.

GH |λ| (OLS adverse-selection on r=α+λ·s+ψ·Δq) × signed mid r lag-1 crosscorr climax→fade.
≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ GH climax (S=2(|λ|mean|s|+|ψ|) level); ≠ Kyle λ; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — glosten-harris-return-crosscorr-htf
Upstream: pin-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (PIN×{r,|r|} done).
GH |λ|×r lag-1; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ GH climax.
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


def glosten_harris_return_crosscorr_series(
    bars: np.ndarray,
    win: int = GHRC_WIN,
    gh_win: int = GH_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of GH |λ| and signed mid r.

    |λ| from rolling GH OLS (GH_WIN a priori 24). r[i]=(M[i]−M[i−1])/M[i−1].
    Crosscorr window = win (a priori 24).
    ≠ GH climax on S level; ≠ PIN; ≠ Kyle λ; ≠ ABRC α.
    """
    if win < 4:
        raise ValueError("ghrc win must be >= 4")
    if gh_win < 8:
        raise ValueError("gh_win must be >= 8")

    mid = _mid_series(bars)
    lam = glosten_harris_lambda_series(bars, win=gh_win)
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
    warm = win + gh_win + 1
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
    side, j = find_ghrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ghrc_side(1, "GhrcFade") != -1 or ghrc_side(1, "GhrcWith") != 1:
        raise RuntimeError("sides")
    if not is_ghrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # High-impact: large mid steps + thin vol → |λ|↑ co-moving with r;
    # quiet: tiny steps + thick vol + alternating closes → |λ|↓
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        hi = (i // 24) % 2 == 0
        step = 0.8 if hi else 0.01
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level - step * 0.5
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        if hi:
            bars_hi["close"][i] = level + half * 0.9
            bars_hi["tick_volume"][i] = 15.0
        else:
            bars_hi["close"][i] = (
                level + half * 0.9 if (i % 2) == 0 else level - half * 0.9
            )
            bars_hi["tick_volume"][i] = 180.0
    rho_hi, _ = glosten_harris_return_crosscorr_series(
        bars_hi, win=GHRC_WIN, gh_win=GH_WIN
    )
    warm = GHRC_WIN + GH_WIN + 1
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
    rho_flat, _ = glosten_harris_return_crosscorr_series(
        bars_flat, win=GHRC_WIN, gh_win=GH_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.pin_return_crosscorr_htf_strats_v1 import (
        pin_return_crosscorr_series,
    )
    from a6research.pin_abs_return_crosscorr_htf_strats_v1 import (
        pin_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.glosten_harris_htf_strats_v1 import glosten_harris_spread
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    pinrc, _ = pin_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    pinarc, _ = pin_abs_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    if np.allclose(ah, np.nan_to_num(pinrc[lo:], nan=0.0)):
        raise RuntimeError("=PINRC")
    if np.allclose(ah, np.nan_to_num(pinarc[lo:], nan=0.0)):
        raise RuntimeError("=PINARC")
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    d = ah - np.nan_to_num(klrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(klrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div KLRC")
    # ≠ GH climax spread level
    gh_s = glosten_harris_spread(bars_hi, win=GH_WIN)
    if np.allclose(ah, np.nan_to_num(gh_s[lo:], nan=0.0)):
        raise RuntimeError("=GH climax S")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("pin_return_crosscorr_htf", "glosten_harris_return_crosscorr_htf"),
    ("pin_return_crosscorr_series", "glosten_harris_return_crosscorr_series"),
    ("pin-return-crosscorr", "glosten-harris-return-crosscorr"),
    ("PIN_RETURN_CROSSCORR", "GLOSTEN_HARRIS_RETURN_CROSSCORR"),
    ("PinrcFade", "GhrcFade"),
    ("PinrcWith", "GhrcWith"),
    ("PinrcBoth", "GhrcBoth"),
    ("is_pinrc_climax", "is_ghrc_climax"),
    ("find_pinrc_fade", "find_ghrc_fade"),
    ("pinrc_side", "ghrc_side"),
    ("pinrc_win", "ghrc_win"),
    ("PINRC_WIN", "GHRC_WIN"),
    ("PINRCHTF", "GHRCHTF"),
    ("THICK_EDGE_PINRCHTF", "THICK_EDGE_GHRCHTF"),
    ("THICK_EDGE_PINRC", "THICK_EDGE_GHRC"),
    ("pin_block", "gh_win"),
    ("PIN_BLOCK", "GH_WIN"),
    ("pin_win", "gh_win_dup"),  # temp; cleaned below
    ("PIN_WIN", "GH_WIN_DUP"),
    ("pinrc-", "ghrc-"),
    ("H-PINRC-", "H-GHRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Clean duplicate GH_WIN from PIN_WIN/PIN_BLOCK dual replace
    text = text.replace(
        "GHRC_WIN = 24\nGH_WIN_DUP = 24\nGH_WIN = 4\nEPS = 1e-12\n",
        "GHRC_WIN = 24\nGH_WIN = 24\nEPS = 1e-12\n",
    )
    text = text.replace(
        "GHRC_WIN = 24\nGH_WIN = 24\nGH_WIN = 4\nEPS = 1e-12\n",
        "GHRC_WIN = 24\nGH_WIN = 24\nEPS = 1e-12\n",
    )
    # Fix leftover pin-style dual params
    text = text.replace("gh_win_dup", "gh_win")
    text = text.replace("GH_WIN_DUP", "GH_WIN")
    # Collapse duplicate gh_win assignments in strat
    text = re.sub(
        r'gh_win = int\(params\.get\("gh_win", GH_WIN\)\)\n'
        r'\s*gh_win = int\(params\.get\("gh_win", GH_WIN\)\)\n',
        'gh_win = int(params.get("gh_win", GH_WIN))\n',
        text,
    )
    text = text.replace(
        "if look < 4 or fade_max < 1 or ghrc_win != GHRC_WIN or gh_win != GH_WIN or gh_win != GH_WIN:",
        "if look < 4 or fade_max < 1 or ghrc_win != GHRC_WIN or gh_win != GH_WIN:",
    )
    text = text.replace(
        "glosten_harris_return_crosscorr_series(\n"
        "        bars, win=ghrc_win, gh_win=gh_win, gh_win=gh_win\n"
        "    )",
        "glosten_harris_return_crosscorr_series(\n"
        "        bars, win=ghrc_win, gh_win=gh_win\n"
        "    )",
    )
    text = text.replace(
        "glosten_harris_return_crosscorr_series(bars, win=ghrc_win, gh_win=gh_win, gh_win=gh_win)",
        "glosten_harris_return_crosscorr_series(bars, win=ghrc_win, gh_win=gh_win)",
    )
    text = text.replace(
        "warm = max(look, atr_len, fade_max, ghrc_win + gh_win) + 2",
        "warm = max(look, atr_len, fade_max, ghrc_win + gh_win) + 2",
    )
    # Remove PIN_WIN from __all__ if leftover
    text = text.replace('"GH_WIN_DUP",\n', "")
    text = text.replace('"PIN_WIN",\n', "")
    s0 = text.find("def glosten_harris_return_crosscorr_series(")
    # SERIES includes lambda helper BEFORE series — insert at first series def
    # Actually SERIES starts with glosten_harris_lambda_series then series
    # Find insertion point: after _volume_series / before old series
    s0 = text.find("def glosten_harris_lambda_series(")
    if s0 < 0:
        s0 = text.find("def glosten_harris_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    # If lambda not yet in text (replaced name from pin series only), find series
    if s0 < 0 or "def glosten_harris_lambda_series" not in text[s0 : s0 + 80]:
        s0 = text.find("def glosten_harris_return_crosscorr_series(")
        s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    # Dedupe if SERIES was inserted but old series remnant — already replaced
    g0 = text.find("def assert_glosten_harris_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_glosten_harris_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    if '"glosten_harris_lambda_series"' not in text:
        text = text.replace(
            '"glosten_harris_return_crosscorr_series",',
            '"glosten_harris_lambda_series",\n    "glosten_harris_return_crosscorr_series",',
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_pin_return_crosscorr_htf_2026_12_10",
        "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ABARC", "UPSTREAM_PINARC")
    tv = tv.replace(
        "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace("gh_win_dup", "gh_win")
    tv = tv.replace("GH_WIN_DUP", "GH_WIN")
    tv = tv.replace(
        "GHRC_WIN = 24\nGH_WIN_DUP = 24\nGH_WIN = 4\n",
        "GHRC_WIN = 24\nGH_WIN = 24\n",
    )
    tv = tv.replace(
        "GHRC_WIN = 24\nGH_WIN = 24\nGH_WIN = 4\n",
        "GHRC_WIN = 24\nGH_WIN = 24\n",
    )
    # Fix TF specs: pin had pin_block=4 pin_win=24 → gh_win should be 24
    tv = tv.replace('"gh_win": 4,', '"gh_win": 24,')
    tv = tv.replace('"gh_win": 4, "gh_win": 24,', '"gh_win": 24,')
    tv = re.sub(
        r'"gh_win": 24, "gh_win": 24,',
        '"gh_win": 24,',
        tv,
    )
    # Fix imports
    tv = tv.replace(
        "from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    GHRC_WIN,\n"
        "    GH_WIN,\n"
        "    MODE_NAMES,\n",
        "from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (  # type: ignore  # noqa: E402\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    GHRC_WIN,\n"
        "    GH_WIN,\n"
        "    MODE_NAMES,\n",
    )
    # Remove duplicate GH_WIN in import if PIN_WIN left a second
    tv = re.sub(
        r"(    GH_WIN,\n)(?:    GH_WIN,\n)+",
        r"\1",
        tv,
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "glosten-harris-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "glosten-harris-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after glosten-harris-return-crosscorr "\n'
        '    "(PIN×{r,|r|} + GH×r done): "\n'
        '    "glosten-harris-abs-return-crosscorr-htf — lag-1 GH |λ| × |r| "\n'
        '    "(!= GHRC; != GH climax; != PINARC/PINRC; != KLRC/KLARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "glosten-harris-return-crosscorr "\n'
        '            "(GHRC=lag-1 centered cross-corr of GH |lambda| from OLS "\n'
        '            "r=a+λ·s+ψ·Δq and signed mid r; |rho| climax then fade -> "\n'
        '            "GhrcFade/With/Both); != GH climax S level; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_pin_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_pin_return_crosscorr": True,',
            '"not_pin_abs_return_crosscorr": True,\n'
            '            "pin_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_pin_return_crosscorr": True,',
        )
        if "not_pin_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"pin_return_crosscorr_exhausted_honored": True,',
                '"pin_return_crosscorr_exhausted_honored": True,\n'
                '            "not_pin_abs_return_crosscorr": True,\n'
                '            "pin_abs_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_pinrc_admitted",
        "session_order_token_ortho_base_plus_ghrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_PINARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_PINARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    # cell_id I{gh_win} should be I24
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: glosten-harris-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.glosten_harris_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

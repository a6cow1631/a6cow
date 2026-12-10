"""Regenerate absorption-abs-return-crosscorr from ABRC (α × |r|; keep ABSORB_LOOK)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/absorption_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/absorption_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/absorption_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/absorption_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_absorption_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: absorption-abs-return-crosscorr HTF.

α=(|s|/mean_|s|) / max(rng/mean_rng,ε) × |r| lag-1 crosscorr climax→fade.
≠ ABRC α×r; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ absorption climax (binary effort∧compress gate); ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — absorption-abs-return-crosscorr-htf
Upstream: absorption-return-crosscorr 0/24 FAMILY_EXHAUSTED (absorb×r done).
α×|r| lag-1; ≠ ABRC α×r; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ absorption climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def absorption_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ABARC_WIN,
    absorb_look: int = ABSORB_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of continuous absorption score α and abs mid |r|.

    mag=|s|, rng=high−low; α=(mag/mean_mag) / max(rng/mean_rng, ε) over absorb_look.
    High α = high effort + compressed range (continuous; ≠ binary absorption climax).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ ABRC (signed r).
    """
    if win < 4:
        raise ValueError("abarc win must be >= 4")
    if absorb_look < 4:
        raise ValueError("absorb_look must be >= 4")

    from a6research.absorption_delta_htf_strats_v1 import bar_range_series
    from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag

    mid = _mid_series(bars)
    signed, _vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    mag = np.abs(s)
    rng = bar_range_series(bars)
    mean_mag = rolling_mean_mag(mag, look=absorb_look)
    mean_rng = rolling_mean_mag(rng, look=absorb_look)
    n = len(mid)
    alpha = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        mm = float(mean_mag[i]) if np.isfinite(mean_mag[i]) else 0.0
        mr = float(mean_rng[i]) if np.isfinite(mean_rng[i]) else 0.0
        mi = float(mag[i]) if np.isfinite(mag[i]) else 0.0
        ri = float(rng[i]) if np.isfinite(rng[i]) else 0.0
        if mm > EPS and mr > EPS:
            effort_z = mi / mm
            range_z = ri / mr
            alpha[i] = effort_z / max(range_z, EPS)
        else:
            alpha[i] = 0.0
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
    warm = win + absorb_look + 1
    for i in range(warm, n):
        sw = alpha[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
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
    side, j = find_abarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if abarc_side(1, "AbarcFade") != -1 or abarc_side(1, "AbarcWith") != 1:
        raise RuntimeError("sides")
    if not is_abarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High effort + compressed range co-moving with large |mid moves| of alternating sign
    # → ABARC (α×|r|) strong; ABRC (α×signed r) weaker / opposite
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        absorb = (i // 10) % 2 == 0
        # alternate mid direction inside absorb so signed r cancels, |r| stays large
        step = ((-0.35 if (i % 2) == 0 else 0.35) if absorb else -0.05)
        level = level + step
        half = 0.02 if absorb else 0.25
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if absorb else level
        bars_hi["tick_volume"][i] = 200.0 if absorb else 40.0
    rho_hi, _ = absorption_abs_return_crosscorr_series(
        bars_hi, win=ABARC_WIN, absorb_look=ABSORB_LOOK
    )
    warm = ABARC_WIN + ABSORB_LOOK + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + 0.05
        bars_flat["low"][i] = base - 0.05
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = absorption_abs_return_crosscorr_series(
        bars_flat, win=ABARC_WIN, absorb_look=ABSORB_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.absorption_return_crosscorr_htf_strats_v1 import (
        absorption_return_crosscorr_series,
    )
    from a6research.ofi_abs_return_crosscorr_htf_strats_v1 import (
        ofi_abs_return_crosscorr_series,
    )
    from a6research.vpin_abs_return_crosscorr_htf_strats_v1 import (
        vpin_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_abs_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_abs_return_crosscorr_series,
    )
    from a6research.absorption_delta_htf_strats_v1 import (
        bar_range_series,
        find_absorption,
        EFFORT_MULT,
        RANGE_FRAC,
    )
    from a6research.volume_delta_exhaustion_htf_strats_v1 import signed_bar_signs
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    abrc, _ = absorption_return_crosscorr_series(bars_hi, win=24, absorb_look=24)
    ofiarc, _ = ofi_abs_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    vpinarc, _ = vpin_abs_return_crosscorr_series(bars_hi, win=24, bucket_bars=5)
    klarc, _ = kyle_lambda_abs_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(abrc[lo:], nan=0.0)):
        raise RuntimeError("=ABRC")
    if np.allclose(ah, np.nan_to_num(ofiarc[lo:], nan=0.0)):
        raise RuntimeError("=OFIARC")
    if np.allclose(ah, np.nan_to_num(vpinarc[lo:], nan=0.0)):
        raise RuntimeError("=VPINARC")
    if np.allclose(ah, np.nan_to_num(klarc[lo:], nan=0.0)):
        raise RuntimeError("=KLARC")
    d = ah - np.nan_to_num(abrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(abrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ABRC")
    # ≠ binary absorption climax indicator
    signed, _ = signed_volume_series(bars_hi)
    mag = np.abs(signed)
    rng = bar_range_series(bars_hi)
    signs = signed_bar_signs(signed)
    mean_mag = rolling_mean_mag(mag, look=ABSORB_LOOK)
    mean_rng = rolling_mean_mag(rng, look=ABSORB_LOOK)
    binary = np.zeros(n, dtype=np.float64)
    for i in range(n):
        binary[i] = float(
            abs(
                find_absorption(
                    mag, rng, signs, mean_mag, mean_rng, i, EFFORT_MULT, RANGE_FRAC
                )
            )
        )
    if np.allclose(ah, binary[lo:]):
        raise RuntimeError("=absorption climax binary")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("absorption_return_crosscorr_htf", "absorption_abs_return_crosscorr_htf"),
    ("absorption_return_crosscorr_series", "absorption_abs_return_crosscorr_series"),
    ("absorption-return-crosscorr", "absorption-abs-return-crosscorr"),
    ("ABSORPTION_RETURN_CROSSCORR", "ABSORPTION_ABS_RETURN_CROSSCORR"),
    ("AbrcFade", "AbarcFade"),
    ("AbrcWith", "AbarcWith"),
    ("AbrcBoth", "AbarcBoth"),
    ("is_abrc_climax", "is_abarc_climax"),
    ("find_abrc_fade", "find_abarc_fade"),
    ("abrc_side", "abarc_side"),
    ("abrc_win", "abarc_win"),
    ("ABRC_WIN", "ABARC_WIN"),
    ("ABRCHTF", "ABARCHTF"),
    ("THICK_EDGE_ABRCHTF", "THICK_EDGE_ABARCHTF"),
    ("THICK_EDGE_ABRC", "THICK_EDGE_ABARC"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def absorption_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_absorption_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_absorption_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_absorption_return_crosscorr_htf_2026_12_10",
        "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_VPINARC", "UPSTREAM_ABRC")
    # Fix path that ABRC incorrectly pointed at itself under UPSTREAM_VPINARC name
    tv = tv.replace(
        'UPSTREAM_ABRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ABRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_absorption_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "absorption-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "pin-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after absorption-abs-return-crosscorr "\n'
        '    "(VPIN×{r,|r|} + absorb×{r,|r|} done): "\n'
        '    "pin-return-crosscorr-htf — lag-1 PIN/EKOP toxicity × signed mid r "\n'
        '    "(!= ABARC; != ABRC; != absorption climax; != VPINARC/VPINRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "absorption-abs-return-crosscorr "\n'
        '            "(ABARC=lag-1 centered cross-corr of continuous absorption alpha "\n'
        '            "and abs mid |r|; |rho| climax then fade -> AbarcFade/With/Both); "\n'
        '            "!= ABRC α×r; != VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= absorption climax binary; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_absorption_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_vpin_abs_return_crosscorr": True,',
            '"not_absorption_return_crosscorr": True,\n'
            '            "absorption_return_crosscorr_exhausted_honored": True,\n'
            '            "not_vpin_abs_return_crosscorr": True,',
        )
        # Also handle if ABRC already used different key
        if "not_absorption_return_crosscorr" not in tv:
            tv = tv.replace(
                '"vpin_abs_return_crosscorr_exhausted_honored": True,',
                '"vpin_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_absorption_return_crosscorr": True,\n'
                '            "absorption_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_abrc_admitted",
        "session_order_token_ortho_base_plus_abarc_admitted",
    )
    tv = tv.replace("abrc-", "abarc-")
    tv = tv.replace("H-ABRC-", "H-ABARC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: absorption-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.absorption_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

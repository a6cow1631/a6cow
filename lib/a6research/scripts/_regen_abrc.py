"""Regenerate absorption-return-crosscorr from OFIRC (α=effort/range × r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/ofi_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/ofi_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/absorption_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/absorption_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_absorption_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: absorption-return-crosscorr HTF.

α=(|s|/mean_|s|) / max(rng/mean_rng,ε) × signed mid r lag-1 crosscorr climax→fade.
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ absorption climax (binary effort∧compress gate); ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — absorption-return-crosscorr-htf
Upstream: vpin-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (VPIN×{r,|r|} done).
α×r lag-1; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ absorption climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def absorption_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ABRC_WIN,
    absorb_look: int = ABSORB_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of continuous absorption score α and signed mid r.

    mag=|s|, rng=high−low; α=(mag/mean_mag) / max(rng/mean_rng, ε) over absorb_look.
    High α = high effort + compressed range (continuous; ≠ binary absorption climax).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    """
    if win < 4:
        raise ValueError("abrc win must be >= 4")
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
    ret = np.zeros(n, dtype=np.float64)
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
    warm = win + absorb_look + 1
    for i in range(warm, n):
        sw = alpha[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_s += float(sw[j])
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(sw[j]) - mu_s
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
    side, j = find_abrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if abrc_side(1, "AbrcFade") != -1 or abrc_side(1, "AbrcWith") != 1:
        raise RuntimeError("sides")
    if not is_abrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High effort (close at extreme) + compressed range co-moving with mid r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        absorb = (i // 10) % 2 == 0
        step = 0.35 if absorb else -0.05
        level = level + step
        half = 0.02 if absorb else 0.25  # compress range on absorb blocks
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if absorb else level
        bars_hi["tick_volume"][i] = 200.0 if absorb else 40.0
    rho_hi, _ = absorption_return_crosscorr_series(
        bars_hi, win=ABRC_WIN, absorb_look=ABSORB_LOOK
    )
    warm = ABRC_WIN + ABSORB_LOOK + 1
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
    rho_flat, _ = absorption_return_crosscorr_series(
        bars_flat, win=ABRC_WIN, absorb_look=ABSORB_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.vpin_return_crosscorr_htf_strats_v1 import (
        vpin_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.absorption_delta_htf_strats_v1 import (
        bar_range_series,
        find_absorption,
        EFFORT_MULT,
        RANGE_FRAC,
    )
    from a6research.volume_delta_exhaustion_htf_strats_v1 import signed_bar_signs
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    # rolling_mean_mag already imported at module top — do not rebind locally

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    vpirc, _ = vpin_return_crosscorr_series(bars_hi, win=24, bucket_bars=5)
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    if np.allclose(ah, np.nan_to_num(vpirc[lo:], nan=0.0)):
        raise RuntimeError("=VPINRC")
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    d = ah - np.nan_to_num(ofirc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ofirc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div OFIRC")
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
    ("ofi_return_crosscorr_htf", "absorption_return_crosscorr_htf"),
    ("ofi_return_crosscorr_series", "absorption_return_crosscorr_series"),
    ("ofi-return-crosscorr", "absorption-return-crosscorr"),
    ("OFI_RETURN_CROSSCORR", "ABSORPTION_RETURN_CROSSCORR"),
    ("OfircFade", "AbrcFade"),
    ("OfircWith", "AbrcWith"),
    ("OfircBoth", "AbrcBoth"),
    ("is_ofirc_climax", "is_abrc_climax"),
    ("find_ofirc_fade", "find_abrc_fade"),
    ("ofirc_side", "abrc_side"),
    ("ofirc_win", "abrc_win"),
    ("OFIRC_WIN", "ABRC_WIN"),
    ("OFIRCHTF", "ABRCHTF"),
    ("THICK_EDGE_OFIRCHTF", "THICK_EDGE_ABRCHTF"),
    ("THICK_EDGE_OFIRC", "THICK_EDGE_ABRC"),
    ("ofi_look", "absorb_look"),
    ("OFI_LOOK", "ABSORB_LOOK"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Force ABSORB_LOOK=24 (match LOOK_H1), not leftover OFI_LOOK=12
    text = text.replace(
        "ABRC_WIN = 24\nABSORB_LOOK = 12\nEPS = 1e-12\n",
        "ABRC_WIN = 24\nABSORB_LOOK = 24\nEPS = 1e-12\n",
    )
    s0 = text.find("def absorption_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_absorption_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_absorption_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_ofi_return_crosscorr_htf_2026_12_10",
        "thick_edge_absorption_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_KLRC", "UPSTREAM_VPINARC")
    tv = tv.replace(
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
        "thick_edge_vpin_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace(
        "ABRC_WIN = 24\nABSORB_LOOK = 12\n",
        "ABRC_WIN = 24\nABSORB_LOOK = 24\n",
    )
    tv = tv.replace('"absorb_look": 12,', '"absorb_look": 24,')
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "absorption-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "absorption-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after absorption-return-crosscorr (VPIN×{r,|r|} + absorb×r done): "\n'
        '    "absorption-abs-return-crosscorr-htf — lag-1 absorption α × |r| "\n'
        '    "(!= ABRC; != absorption climax; != VPINARC/OFIRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "absorption-return-crosscorr "\n'
        '            "(ABRC=lag-1 centered cross-corr of continuous absorption "\n'
        '            "alpha=(|s|/mean_|s|)/max(rng/mean_rng,eps) and signed mid r; "\n'
        '            "|rho| climax then fade -> AbrcFade/With/Both); "\n'
        '            "!= absorption climax binary; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_vpin_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_kyle_lambda_return_crosscorr": True,',
            '"not_vpin_abs_return_crosscorr": True,\n'
            '            "vpin_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_absorption_climax_binary": True,\n'
            '            "not_kyle_lambda_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ofirc_admitted",
        "session_order_token_ortho_base_plus_abrc_admitted",
    )
    tv = tv.replace("ofirc-", "abrc-")
    tv = tv.replace("H-OFIRC-", "H-ABRC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: absorption-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.absorption_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

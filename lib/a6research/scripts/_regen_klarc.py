"""Regenerate kyle-lambda-abs-return-crosscorr from KLRC (λ × |r|; keep IMPACT_WIN)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/kyle_lambda_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/kyle_lambda_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_kyle_lambda_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: kyle-lambda-abs-return-crosscorr HTF.

λ=|ΔP|/|Σs| × |r| lag-1 crosscorr climax→fade.
≠ KLRC λ×r; ≠ OFIRC/OFIARC; ≠ QRSRC/ESRC/RSRC;
≠ Kyle intensity climax; ≠ Amihud; ≠ Roll; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — kyle-lambda-abs-return-crosscorr-htf
Upstream: ofi-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (OFI×{r,|r|} done).
λ=|ΔP|/|Σs| × |r| lag-1; ≠ KLRC λ×r; ≠ OFIRC/OFIARC; ≠ QRSRC/ESRC/RSRC; ≠ Kyle climax/Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def kyle_lambda_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = KLARC_WIN,
    impact_win: int = IMPACT_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Kyle λ=|ΔP|/|Σs| and abs mid |r|.

    IMPACT_WIN W: ΔP_i=close[i]−close[i−W]; Σs=sum(s[i−W+1…i]); λ=|ΔP|/|Σs|.
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ KLRC (signed r); ≠ Kyle intensity level; ≠ Amihud |r|/V.
    """
    if win < 4:
        raise ValueError("klarc win must be >= 4")
    if impact_win < 1:
        raise ValueError("impact_win must be >= 1")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    signed, _vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    n = len(mid)
    lam = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
    csum = np.cumsum(s)
    for i in range(n):
        if i >= impact_win:
            a = float(close[i])
            b = float(close[i - impact_win])
            j0 = i - impact_win + 1
            sum_s = float(csum[i] - (csum[j0 - 1] if j0 > 0 else 0.0))
            if np.isfinite(a) and np.isfinite(b) and abs(sum_s) > EPS:
                lam[i] = abs(a - b) / abs(sum_s)
            else:
                lam[i] = 0.0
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
    warm = win + impact_win + 1
    for i in range(warm, n):
        sw = lam[i - win + 1 : i + 1]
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
    side, j = find_klarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if klarc_side(1, "KlarcFade") != -1 or klarc_side(1, "KlarcWith") != 1:
        raise RuntimeError("sides")
    if not is_klarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 240
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # High-λ blocks (large |dP|, thin signed flow) with large |mid moves| of alternating sign
    # → KLARC (λ×|r|) strong; KLRC (λ×signed r) weaker / opposite
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base) + 40.0
    for i in range(n):
        hi_lam = (i // 8) % 2 == 0
        # alternate mid direction inside high-λ so signed r cancels, |r| stays large
        step = (-0.55 if (i % 2) == 0 else 0.55) if hi_lam else 0.02
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9 if step > 0 else level - half * 0.9
        bars_hi["tick_volume"][i] = 15.0 if hi_lam else 200.0
    rho_hi, _ = kyle_lambda_abs_return_crosscorr_series(
        bars_hi, win=KLARC_WIN, impact_win=IMPACT_WIN
    )
    warm = KLARC_WIN + IMPACT_WIN + 1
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
    rho_flat, _ = kyle_lambda_abs_return_crosscorr_series(
        bars_flat, win=KLARC_WIN, impact_win=IMPACT_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.ofi_abs_return_crosscorr_htf_strats_v1 import (
        ofi_abs_return_crosscorr_series,
    )
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        window_price_delta,
        window_sum_signed,
        kyle_lambda_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series as _sv
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    ofiarc, _ = ofi_abs_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    if np.allclose(ah, np.nan_to_num(ofiarc[lo:], nan=0.0)):
        raise RuntimeError("=OFIARC")
    d = ah - np.nan_to_num(klrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(klrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div KLRC")
    signed, _ = _sv(bars_hi)
    dp = window_price_delta(bars_hi, IMPACT_WIN)
    ss = window_sum_signed(signed, IMPACT_WIN)
    kyl = kyle_lambda_series(dp, ss)
    if np.allclose(ah, np.nan_to_num(kyl[lo:], nan=0.0)):
        raise RuntimeError("=Kyle intensity")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("kyle_lambda_return_crosscorr_htf", "kyle_lambda_abs_return_crosscorr_htf"),
    ("kyle_lambda_return_crosscorr_series", "kyle_lambda_abs_return_crosscorr_series"),
    ("kyle-lambda-return-crosscorr", "kyle-lambda-abs-return-crosscorr"),
    ("KYLE_LAMBDA_RETURN_CROSSCORR", "KYLE_LAMBDA_ABS_RETURN_CROSSCORR"),
    ("KlrcFade", "KlarcFade"),
    ("KlrcWith", "KlarcWith"),
    ("KlrcBoth", "KlarcBoth"),
    ("is_klrc_climax", "is_klarc_climax"),
    ("find_klrc_fade", "find_klarc_fade"),
    ("klrc_side", "klarc_side"),
    ("klrc_win", "klarc_win"),
    ("KLRC_WIN", "KLARC_WIN"),
    ("KLRCHTF", "KLARCHTF"),
    ("THICK_EDGE_KLRCHTF", "THICK_EDGE_KLARCHTF"),
    ("THICK_EDGE_KLRC", "THICK_EDGE_KLARC"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def kyle_lambda_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_kyle_lambda_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_kyle_lambda_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
        "thick_edge_kyle_lambda_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_QRSRC", "UPSTREAM_OFIARC")
    tv = tv.replace(
        "thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10",
        "thick_edge_ofi_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "kyle-lambda-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "vpin-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after kyle-lambda-abs-return-crosscorr "\n'
        '    "(Kyle λ×{r,|r|} + OFI×{r,|r|} + spread×r done): "\n'
        '    "vpin-return-crosscorr-htf — lag-1 VPIN × signed mid r "\n'
        '    "(!= KLARC; != KLRC; != OFIARC/OFIRC; != VPIN climax)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "kyle-lambda-abs-return-crosscorr "\n'
        '            "(KLARC=lag-1 centered cross-corr of Kyle lambda |dP|/|sum s| "\n'
        '            "and abs mid |r|; |rho| climax then fade -> KlarcFade/With/Both); "\n'
        '            "!= KLRC λ×r; != OFIRC/OFIARC; != QRSRC/ESRC/RSRC; "\n'
        '            "!= Kyle intensity climax; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_kyle_lambda_return_crosscorr" not in tv or "kyle_lambda_return_crosscorr_exhausted" not in tv:
        tv = tv.replace(
            '"not_quoted_relative_spread_return_crosscorr": True,',
            '"not_kyle_lambda_return_crosscorr": True,\n'
            '            "kyle_lambda_return_crosscorr_exhausted_honored": True,\n'
            '            "not_ofi_abs_return_crosscorr": True,\n'
            '            "ofi_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quoted_relative_spread_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_esrc_admitted",
        "session_order_token_ortho_base_plus_klarc_admitted",
    )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_klrc_admitted",
        "session_order_token_ortho_base_plus_klarc_admitted",
    )
    tv = tv.replace("klrc-", "klarc-")
    tv = tv.replace("H-KLRC-", "H-KLARC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: kyle-lambda-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.kyle_lambda_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

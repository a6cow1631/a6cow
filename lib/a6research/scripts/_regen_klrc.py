"""Regenerate kyle-lambda-return-crosscorr from QRSRC (λ=|dP|/|sum s| x r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/quoted_relative_spread_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/quoted_relative_spread_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_kyle_lambda_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: kyle-lambda-return-crosscorr HTF.

λ=|ΔP|/|Σs| × signed mid r lag-1 crosscorr climax→fade.
≠ QRSRC Q×r; ≠ ESRC S×r; ≠ RSRC RS×r; ≠ Kyle intensity climax (proxy);
≠ Amihud |r|/V; ≠ Roll; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — kyle-lambda-return-crosscorr-htf
Upstream: quoted-relative-spread-return-crosscorr 0/24 FAMILY_EXHAUSTED.
λ=|ΔP|/|Σs| × r lag-1; ≠ QRSRC/ESRC/RSRC; ≠ Kyle intensity; ≠ Amihud/Roll.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def kyle_lambda_return_crosscorr_series(
    bars: np.ndarray,
    win: int = KLRC_WIN,
    impact_win: int = IMPACT_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Kyle λ=|ΔP|/|Σs| and signed mid r.

    IMPACT_WIN W: ΔP_i=close[i]−close[i−W]; Σs=sum(s[i−W+1…i]); λ=|ΔP|/|Σs|.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    """
    if win < 4:
        raise ValueError("klrc win must be >= 4")
    if impact_win < 1:
        raise ValueError("impact_win must be >= 1")

    mid = _mid_series(bars)
    close = np.asarray(bars["close"], dtype=np.float64)
    signed, _vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    n = len(mid)
    lam = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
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
    warm = win + impact_win + 1
    for i in range(warm, n):
        sw = lam[i - win + 1 : i + 1]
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
    side, j = find_klrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if klrc_side(1, "KlrcFade") != -1 or klrc_side(1, "KlrcWith") != 1:
        raise RuntimeError("sides")
    if not is_klrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 240
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Structured: large price moves with thin signed flow → high λ co-moving with r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.8 if (i % 2) == 0 else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9 if step > 0 else level - half * 0.9
        bars_hi["tick_volume"][i] = 20.0 if abs(step) > 0.2 else 200.0
    rho_hi, _ = kyle_lambda_return_crosscorr_series(
        bars_hi, win=KLRC_WIN, impact_win=IMPACT_WIN
    )
    warm = KLRC_WIN + IMPACT_WIN + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.02:
        raise RuntimeError("hi |rho|")
    # Flat close path → λ≈0 → rho weak
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = kyle_lambda_return_crosscorr_series(
        bars_flat, win=KLRC_WIN, impact_win=IMPACT_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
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
    qrs, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    es, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(qrs[lo:], nan=0.0)):
        raise RuntimeError("=QRSRC")
    if np.allclose(ah, np.nan_to_num(es[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    if float(np.max(np.abs(ah - np.nan_to_num(qrs[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div QRSRC")
    # ≠ Kyle intensity level series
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
    ("quoted_relative_spread_return_crosscorr_htf", "kyle_lambda_return_crosscorr_htf"),
    ("quoted_relative_spread_return_crosscorr_series", "kyle_lambda_return_crosscorr_series"),
    ("quoted-relative-spread-return-crosscorr", "kyle-lambda-return-crosscorr"),
    ("QUOTED_RELATIVE_SPREAD_RETURN_CROSSCORR", "KYLE_LAMBDA_RETURN_CROSSCORR"),
    ("QrsrcFade", "KlrcFade"),
    ("QrsrcWith", "KlrcWith"),
    ("QrsrcBoth", "KlrcBoth"),
    ("is_qrsrc_climax", "is_klrc_climax"),
    ("find_qrsrc_fade", "find_klrc_fade"),
    ("qrsrc_side", "klrc_side"),
    ("qrsrc_win", "klrc_win"),
    ("QRSRC_WIN", "KLRC_WIN"),
    ("QRSRCHTF", "KLRCHTF"),
    ("THICK_EDGE_QRSRCHTF", "THICK_EDGE_KLRCHTF"),
    ("THICK_EDGE_QRSRC", "THICK_EDGE_KLRC"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Ensure signed_volume import
    if "signed_volume_series" not in text.split("def kyle_lambda")[0]:
        text = text.replace(
            "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag\n",
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n"
            "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag\n",
        )
    # Add IMPACT_WIN constant
    text = text.replace(
        "KLRC_WIN = 24\nEPS = 1e-12\n",
        "KLRC_WIN = 24\nIMPACT_WIN = 4\nEPS = 1e-12\n",
    )
    s0 = text.find("def kyle_lambda_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_kyle_lambda_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_kyle_lambda_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # strat: impact_win param
    text = text.replace(
        'klrc_win = int(params.get("klrc_win", KLRC_WIN))\n',
        'klrc_win = int(params.get("klrc_win", KLRC_WIN))\n'
        '    impact_win = int(params.get("impact_win", IMPACT_WIN))\n',
    )
    text = text.replace(
        "if look < 4 or fade_max < 1 or klrc_win != KLRC_WIN:",
        "if look < 4 or fade_max < 1 or klrc_win != KLRC_WIN or impact_win != IMPACT_WIN:",
    )
    text = text.replace(
        "kyle_lambda_return_crosscorr_series(\n        bars, win=klrc_win\n    )",
        "kyle_lambda_return_crosscorr_series(\n"
        "        bars, win=klrc_win, impact_win=impact_win\n    )",
    )
    text = text.replace(
        "kyle_lambda_return_crosscorr_series(bars, win=klrc_win)",
        "kyle_lambda_return_crosscorr_series(bars, win=klrc_win, impact_win=impact_win)",
    )
    text = text.replace(
        "warm = max(look, atr_len, fade_max, klrc_win) + 2",
        "warm = max(look, atr_len, fade_max, klrc_win + impact_win) + 2",
    )
    if '"IMPACT_WIN"' not in text:
        text = text.replace('"KLRC_WIN",\n', '"KLRC_WIN",\n    "IMPACT_WIN",\n')
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10",
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_RSRC", "UPSTREAM_QRSRC")
    tv = tv.replace(
        "thick_edge_realized_spread_return_crosscorr_htf_2026_12_10",
        "thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "kyle-lambda-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "ofi-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after kyle-lambda-return-crosscorr (spread×r lattice + Kyle λ×r done): "\n'
        '    "ofi-return-crosscorr-htf — lag-1 OFI × signed mid r "\n'
        '    "(!= KLRC; != Kyle intensity; != OFI climax; != QRSRC/ESRC/RSRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "kyle-lambda-return-crosscorr "\n'
        '            "(KLRC=lag-1 centered cross-corr of Kyle lambda |dP|/|sum s| "\n'
        '            "and signed mid r; |rho| climax then fade -> KlrcFade/With/Both); "\n'
        '            "!= QRSRC; != ESRC; != RSRC; != Kyle intensity climax; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    # IMPACT_WIN in TF specs
    tv = tv.replace(
        "    KLRC_WIN,\n    MODE_NAMES,",
        "    KLRC_WIN,\n    IMPACT_WIN,\n    MODE_NAMES,",
    )
    tv = tv.replace(
        '"klrc_win": KLRC_WIN,\n        "modes":',
        '"klrc_win": KLRC_WIN,\n        "impact_win": IMPACT_WIN,\n        "modes":',
    )
    tv = tv.replace(
        '"klrc_win": int(_tf["klrc_win"]),\n                "mode_name":',
        '"klrc_win": int(_tf["klrc_win"]),\n'
        '                "impact_win": int(_tf["impact_win"]),\n'
        '                "mode_name":',
    )
    tv = tv.replace(
        "f\"-W{int(spec['klrc_win'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-W{int(spec['klrc_win'])}\"\n"
        "        f\"-I{int(spec['impact_win'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
    )
    tv = tv.replace(
        '"klrc_win": int(spec["klrc_win"]),\n                        "retest_max":',
        '"klrc_win": int(spec["klrc_win"]),\n'
        '                        "impact_win": int(spec["impact_win"]),\n'
        '                        "retest_max":',
    )
    tv = tv.replace(
        "f\"klrc_win={spec['klrc_win']} mode={spec['mode_name']}; \"",
        "f\"klrc_win={spec['klrc_win']} impact_win={spec['impact_win']} mode={spec['mode_name']}; \"",
    )
    tv = tv.replace(
        '"klrc_win": int(spec["klrc_win"]),\n            "time_stop_bars":',
        '"klrc_win": int(spec["klrc_win"]),\n'
        '            "impact_win": int(spec["impact_win"]),\n'
        '            "time_stop_bars":',
    )
    tv = tv.replace(
        '"klrc_win": KLRC_WIN,\n        "modes": list(MODE_NAMES),\n        "corr_max":',
        '"klrc_win": KLRC_WIN,\n'
        '        "impact_win": IMPACT_WIN,\n'
        '        "modes": list(MODE_NAMES),\n'
        '        "corr_max":',
    )
    if "not_quoted_relative_spread_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_realized_spread_return_crosscorr": True,',
            '"not_quoted_relative_spread_return_crosscorr": True,\n'
            '            "quoted_relative_spread_return_crosscorr_exhausted_honored": True,\n'
            '            "not_kyle_lambda_proxy_intensity": True,\n'
            '            "not_realized_spread_return_crosscorr": True,',
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: kyle-lambda-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.kyle_lambda_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

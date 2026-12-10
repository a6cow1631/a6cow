"""Regenerate quoted-relative-spread-return-crosscorr from ESRC."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/effective_spread_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/effective_spread_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/quoted_relative_spread_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/quoted_relative_spread_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_quoted_relative_spread_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quoted-relative-spread-return-crosscorr HTF.
Q=(H-L)/M x signed mid r lag-1 crosscorr climax->fade.
!= ESRC; != RSRC; != ES-RS; != Amihud; != Roll; != paused.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quoted-relative-spread-return-crosscorr-htf
Upstream: realized-spread-return-crosscorr 0/24 FAMILY_EXHAUSTED.
Q=(H-L)/M x r; != RSRC/ESRC/ES-RS/Amihud/Roll. ENABLE=false.
"""
'''

SERIES = '''
def quoted_relative_spread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QRSRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    if win < 4:
        raise ValueError("qrsrc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    n = len(mid)
    qspr = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        m1 = float(mid[i])
        hi = float(high[i])
        lo = float(low[i])
        if not (np.isfinite(m1) and np.isfinite(hi) and np.isfinite(lo)) or abs(m1) <= EPS:
            qspr[i] = 0.0
        else:
            qv = (hi - lo) / abs(m1)
            qspr[i] = float(qv) if np.isfinite(qv) and qv >= 0.0 else 0.0
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0
    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        sw = qspr[i - win + 1 : i + 1]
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
    side, j = find_qrsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qrsrc_side(1, "QrsrcFade") != -1 or qrsrc_side(1, "QrsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_qrsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 200
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.6 if (i % 2) == 0 else -0.05
        level = level + step
        hw = half * (10.0 if abs(step) > 0.2 else 1.0)
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + hw
        bars_hi["low"][i] = level - hw
        bars_hi["close"][i] = level
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=QRSRC_WIN)
    warm = QRSRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.03:
        raise RuntimeError("hi rho")
    bars_fq = np.zeros(n, dtype=dtype)
    level_f = float(base)
    for i in range(n):
        step = 0.4 if (i % 8) < 4 else -0.4
        level_f = level_f + step
        hw = abs(level_f) * 0.001
        bars_fq["time"][i] = i
        bars_fq["open"][i] = level_f
        bars_fq["high"][i] = level_f + hw
        bars_fq["low"][i] = level_f - hw
        bars_fq["close"][i] = level_f
        bars_fq["tick_volume"][i] = 100.0
    rho_fq, _ = quoted_relative_spread_return_crosscorr_series(bars_fq, win=QRSRC_WIN)
    if float(np.nanmean(np.abs(rho_fq[warm:]))) > 0.10:
        raise RuntimeError("const Q")
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    es, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    rs, _ = realized_spread_return_crosscorr_series(bars_hi, win=24, tau=1)
    if np.allclose(ah, np.nan_to_num(es[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    if np.allclose(ah, np.nan_to_num(rs[lo:], nan=0.0)):
        raise RuntimeError("=RSRC")
    if float(np.max(np.abs(ah - np.nan_to_num(es[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div ESRC")
    if float(np.max(np.abs(ah - np.nan_to_num(rs[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div RSRC")
    ers = espread_rspread_intensity(bars_hi, win=24, tau=1)
    if np.allclose(ah, np.nan_to_num(ers[lo:], nan=0.0)):
        raise RuntimeError("=ESRS")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("effective_spread_return_crosscorr_htf", "quoted_relative_spread_return_crosscorr_htf"),
    ("effective_spread_return_crosscorr_series", "quoted_relative_spread_return_crosscorr_series"),
    ("effective-spread-return-crosscorr", "quoted-relative-spread-return-crosscorr"),
    ("EFFECTIVE_SPREAD_RETURN_CROSSCORR", "QUOTED_RELATIVE_SPREAD_RETURN_CROSSCORR"),
    ("EsrcFade", "QrsrcFade"),
    ("EsrcWith", "QrsrcWith"),
    ("EsrcBoth", "QrsrcBoth"),
    ("is_esrc_climax", "is_qrsrc_climax"),
    ("find_esrc_fade", "find_qrsrc_fade"),
    ("esrc_side", "qrsrc_side"),
    ("esrc_win", "qrsrc_win"),
    ("ESRC_WIN", "QRSRC_WIN"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def quoted_relative_spread_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_quoted_relative_spread_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quoted_relative_spread_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_effective_spread_return_crosscorr_htf_2026_12_10",
        "thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_SQARC", "UPSTREAM_RSRC")
    tv = tv.replace(
        "thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_realized_spread_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(r'FAMILY = "[^"]+"', 'FAMILY = "quoted-relative-spread-return-crosscorr-htf"', tv, count=1)
    tv = re.sub(r'NEXT_FAMILY = "[^"]+"', 'NEXT_FAMILY = "kyle-lambda-return-crosscorr-htf"', tv, count=1)
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after quoted-relative-spread-return-crosscorr (spreadxr lattice done): "\n'
        '    "kyle-lambda-return-crosscorr-htf — lag-1 Kyle |dP|/|sum s| x signed r."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "quoted-relative-spread-return-crosscorr "\n'
        '            "(QRSRC=lag-1 Q=(H-L)/M x signed mid r climax->fade); "\n'
        '            "!= ESRC; != RSRC; != ES-RS; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_realized_spread_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_signed_quote_revision_abs_return_crosscorr": True,',
            '"not_realized_spread_return_crosscorr": True,\n'
            '            "realized_spread_return_crosscorr_exhausted_honored": True,\n'
            '            "not_effective_spread_return_crosscorr": True,\n'
            '            "effective_spread_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_quote_revision_abs_return_crosscorr": True,',
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: quoted-relative-spread-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.quoted_relative_spread_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

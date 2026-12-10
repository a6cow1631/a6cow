"""Regenerate ofi-return-crosscorr from KLRC (OFI=Σs/ΣV × r; drop IMPACT_WIN)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/ofi_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/ofi_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_ofi_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: ofi-return-crosscorr HTF.

OFI=Σs/ΣV × signed mid r lag-1 crosscorr climax→fade.
≠ KLRC λ×r; ≠ QRSRC Q×r; ≠ ESRC S×r; ≠ RSRC RS×r;
≠ Kyle intensity climax; ≠ OFI climax (level); ≠ Amihud; ≠ Roll;
≠ TSRC σ×r; ≠ SVRC s×r; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — ofi-return-crosscorr-htf
Upstream: kyle-lambda-return-crosscorr 0/24 FAMILY_EXHAUSTED.
OFI=Σs/ΣV × r lag-1; ≠ KLRC/QRSRC/ESRC/RSRC; ≠ Kyle intensity; ≠ OFI climax; ≠ Amihud/Roll.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def ofi_return_crosscorr_series(
    bars: np.ndarray,
    win: int = OFIRC_WIN,
    ofi_look: int = OFI_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of rolling OFI=Σs/ΣV and signed mid r.

    OFI_LOOK L: ofi[i]=sum(s[i−L+1…i])/sum(V[i−L+1…i]) (CLV signed-volume ratio).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ OFI climax on |ofi|; ≠ Kyle λ; ≠ TSRC sign(s); ≠ SVRC s.
    """
    if win < 4:
        raise ValueError("ofirc win must be >= 4")
    if ofi_look < 4:
        raise ValueError("ofi_look must be >= 4")

    mid = _mid_series(bars)
    signed, vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    v = np.nan_to_num(vol.astype(np.float64), nan=0.0)
    n = len(mid)
    ofi = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    csum_s = np.cumsum(s)
    csum_v = np.cumsum(v)
    for i in range(n):
        if i + 1 >= ofi_look:
            j0 = i - ofi_look + 1
            sum_s = float(csum_s[i] - (csum_s[j0 - 1] if j0 > 0 else 0.0))
            sum_v = float(csum_v[i] - (csum_v[j0 - 1] if j0 > 0 else 0.0))
            if sum_v > EPS:
                ofi[i] = sum_s / sum_v
            else:
                ofi[i] = 0.0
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
    warm = win + ofi_look + 1
    for i in range(warm, n):
        sw = ofi[i - win + 1 : i + 1]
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
    side, j = find_ofirc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ofirc_side(1, "OfircFade") != -1 or ofirc_side(1, "OfircWith") != 1:
        raise RuntimeError("sides")
    if not is_ofirc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 240
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Alternating buy-pressure / sell-pressure blocks co-moving with mid moves
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        buy = (i // 8) % 2 == 0
        step = 0.35 if buy else -0.35
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        # close near high on buy → +CLV; near low on sell → −CLV
        bars_hi["close"][i] = level + half * 0.9 if buy else level - half * 0.9
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = ofi_return_crosscorr_series(
        bars_hi, win=OFIRC_WIN, ofi_look=OFI_LOOK
    )
    warm = OFIRC_WIN + OFI_LOOK + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.02:
        raise RuntimeError("hi |rho|")
    # Flat mid + mid-close → ofi≈0 → rho weak
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base  # mid-close → CLV≈0
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = ofi_return_crosscorr_series(
        bars_flat, win=OFIRC_WIN, ofi_look=OFI_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    kl, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    qrs, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    tsrc, _ = trade_sign_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(kl[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    if np.allclose(ah, np.nan_to_num(qrs[lo:], nan=0.0)):
        raise RuntimeError("=QRSRC")
    if np.allclose(ah, np.nan_to_num(tsrc[lo:], nan=0.0)):
        raise RuntimeError("=TSRC")
    if float(np.max(np.abs(ah - np.nan_to_num(kl[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div KLRC")
    # ≠ raw OFI level series
    signed, vol = signed_volume_series(bars_hi)
    raw_ofi = rolling_ofi_ratio(signed, vol, OFI_LOOK)
    if np.allclose(ah, np.nan_to_num(raw_ofi[lo:], nan=0.0)):
        raise RuntimeError("=OFI climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("kyle_lambda_return_crosscorr_htf", "ofi_return_crosscorr_htf"),
    ("kyle_lambda_return_crosscorr_series", "ofi_return_crosscorr_series"),
    ("kyle-lambda-return-crosscorr", "ofi-return-crosscorr"),
    ("KYLE_LAMBDA_RETURN_CROSSCORR", "OFI_RETURN_CROSSCORR"),
    ("KlrcFade", "OfircFade"),
    ("KlrcWith", "OfircWith"),
    ("KlrcBoth", "OfircBoth"),
    ("is_klrc_climax", "is_ofirc_climax"),
    ("find_klrc_fade", "find_ofirc_fade"),
    ("klrc_side", "ofirc_side"),
    ("klrc_win", "ofirc_win"),
    ("KLRC_WIN", "OFIRC_WIN"),
    ("KLRCHTF", "OFIRCHTF"),
    ("THICK_EDGE_KLRCHTF", "THICK_EDGE_OFIRCHTF"),
    ("THICK_EDGE_KLRC", "THICK_EDGE_OFIRC"),
    ("impact_win", "ofi_look"),
    ("IMPACT_WIN", "OFI_LOOK"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # OFI_LOOK default 12 (≠ IMPACT_WIN=4 leftover)
    text = text.replace(
        "OFIRC_WIN = 24\nOFI_LOOK = 4\nEPS = 1e-12\n",
        "OFIRC_WIN = 24\nOFI_LOOK = 12\nEPS = 1e-12\n",
    )
    s0 = text.find("def ofi_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_ofi_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_ofi_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Fix warm / series call leftovers if any still say impact
    text = text.replace(
        "warm = max(look, atr_len, fade_max, ofirc_win + ofi_look) + 2",
        "warm = max(look, atr_len, fade_max, ofirc_win + ofi_look) + 2",
    )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
        "thick_edge_ofi_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_QRSRC", "UPSTREAM_KLRC")
    tv = tv.replace(
        "thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10",
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # OFI_LOOK = 12 in imports from strats
    tv = tv.replace(
        "OFIRC_WIN = 24\nOFI_LOOK = 4\n",
        "OFIRC_WIN = 24\nOFI_LOOK = 12\n",
    )
    # Also fix if import already expanded
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "ofi-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "ofi-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after ofi-return-crosscorr (spread×r + Kyle λ×r + OFI×r done): "\n'
        '    "ofi-abs-return-crosscorr-htf — lag-1 OFI × |r| "\n'
        '    "(!= OFIRC; != KLRC; != OFI climax; != QRSRC/ESRC/RSRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "ofi-return-crosscorr "\n'
        '            "(OFIRC=lag-1 centered cross-corr of rolling OFI=sum(s)/sum(V) "\n'
        '            "and signed mid r; |rho| climax then fade -> OfircFade/With/Both); "\n'
        '            "!= KLRC; != QRSRC; != ESRC; != RSRC; != Kyle intensity; "\n'
        '            "!= OFI climax; != TSRC; != SVRC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    # Force ofi_look=12 in TF specs if still 4 from IMPACT
    tv = tv.replace('"ofi_look": OFI_LOOK,', '"ofi_look": OFI_LOOK,')
    tv = tv.replace(
        '"ofi_look": 4,',
        '"ofi_look": 12,',
    )
    if "not_kyle_lambda_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_quoted_relative_spread_return_crosscorr": True,',
            '"not_kyle_lambda_return_crosscorr": True,\n'
            '            "kyle_lambda_return_crosscorr_exhausted_honored": True,\n'
            '            "not_ofi_climax_level": True,\n'
            '            "not_quoted_relative_spread_return_crosscorr": True,',
        )
    # Fix primary_scheme leftover
    tv = tv.replace(
        "session_order_token_ortho_base_plus_esrc_admitted",
        "session_order_token_ortho_base_plus_ofirc_admitted",
    )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_klrc_admitted",
        "session_order_token_ortho_base_plus_ofirc_admitted",
    )
    # Sleeve id prefix
    tv = tv.replace("klrc-", "ofirc-")
    tv = tv.replace("H-KLRC-", "H-OFIRC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: ofi-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.ofi_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

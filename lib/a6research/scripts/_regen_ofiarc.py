"""Regenerate ofi-abs-return-crosscorr from OFIRC (OFI × |r|; keep OFI_LOOK)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/ofi_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/ofi_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/ofi_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/ofi_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_ofi_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: ofi-abs-return-crosscorr HTF.

OFI=Σs/ΣV × |r| lag-1 crosscorr climax→fade.
≠ OFIRC OFI×r; ≠ KLRC λ×r; ≠ QRSRC/ESRC/RSRC;
≠ Kyle intensity; ≠ OFI climax; ≠ Amihud; ≠ Roll;
≠ TSRC/SVRC/TSARC/SVARC; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — ofi-abs-return-crosscorr-htf
Upstream: ofi-return-crosscorr 0/24 FAMILY_EXHAUSTED.
OFI=Σs/ΣV × |r| lag-1; ≠ OFIRC OFI×r; ≠ KLRC/QRSRC/ESRC/RSRC; ≠ Kyle/Amihud/Roll.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def ofi_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = OFIARC_WIN,
    ofi_look: int = OFI_LOOK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of rolling OFI=Σs/ΣV and abs mid |r|.

    OFI_LOOK L: ofi[i]=sum(s[i−L+1…i])/sum(V[i−L+1…i]).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ OFIRC (signed r); ≠ OFI climax on |ofi|; ≠ Kyle λ; ≠ SVARC.
    """
    if win < 4:
        raise ValueError("ofiarc win must be >= 4")
    if ofi_look < 4:
        raise ValueError("ofi_look must be >= 4")

    mid = _mid_series(bars)
    signed, vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    v = np.nan_to_num(vol.astype(np.float64), nan=0.0)
    n = len(mid)
    ofi = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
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
    warm = win + ofi_look + 1
    for i in range(warm, n):
        sw = ofi[i - win + 1 : i + 1]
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
    side, j = find_ofiarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ofiarc_side(1, "OfiarcFade") != -1 or ofiarc_side(1, "OfiarcWith") != 1:
        raise RuntimeError("sides")
    if not is_ofiarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 240
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Buy-pressure (high OFI) with LARGE DOWN mid moves → |r| high, signed r negative
    # → OFIARC (OFI×|r|) strong; OFIRC (OFI×r) opposite / weaker
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base) + 40.0
    for i in range(n):
        buy = (i // 8) % 2 == 0
        step = -0.65 if buy else 0.05  # buy → down; sell → tiny up
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9 if buy else level - half * 0.9
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = ofi_abs_return_crosscorr_series(
        bars_hi, win=OFIARC_WIN, ofi_look=OFI_LOOK
    )
    warm = OFIARC_WIN + OFI_LOOK + 1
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
    rho_flat, _ = ofi_abs_return_crosscorr_series(
        bars_flat, win=OFIARC_WIN, ofi_look=OFI_LOOK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.signed_volume_abs_return_crosscorr_htf_strats_v1 import (
        signed_volume_abs_return_crosscorr_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    kl, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    svarc, _ = signed_volume_abs_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    if np.allclose(ah, np.nan_to_num(kl[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    if np.allclose(ah, np.nan_to_num(svarc[lo:], nan=0.0)):
        raise RuntimeError("=SVARC")
    d = ah - np.nan_to_num(ofirc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ofirc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div OFIRC")
    signed, vol = signed_volume_series(bars_hi)
    raw_ofi = rolling_ofi_ratio(signed, vol, OFI_LOOK)
    if np.allclose(ah, np.nan_to_num(raw_ofi[lo:], nan=0.0)):
        raise RuntimeError("=OFI climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("ofi_return_crosscorr_htf", "ofi_abs_return_crosscorr_htf"),
    ("ofi_return_crosscorr_series", "ofi_abs_return_crosscorr_series"),
    ("ofi-return-crosscorr", "ofi-abs-return-crosscorr"),
    ("OFI_RETURN_CROSSCORR", "OFI_ABS_RETURN_CROSSCORR"),
    ("OfircFade", "OfiarcFade"),
    ("OfircWith", "OfiarcWith"),
    ("OfircBoth", "OfiarcBoth"),
    ("is_ofirc_climax", "is_ofiarc_climax"),
    ("find_ofirc_fade", "find_ofiarc_fade"),
    ("ofirc_side", "ofiarc_side"),
    ("ofirc_win", "ofiarc_win"),
    ("OFIRC_WIN", "OFIARC_WIN"),
    ("OFIRCHTF", "OFIARCHTF"),
    ("THICK_EDGE_OFIRCHTF", "THICK_EDGE_OFIARCHTF"),
    ("THICK_EDGE_OFIRC", "THICK_EDGE_OFIARC"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def ofi_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_ofi_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_ofi_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_ofi_return_crosscorr_htf_2026_12_10",
        "thick_edge_ofi_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_KLRC", "UPSTREAM_OFIRC")
    tv = tv.replace(
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
        "thick_edge_ofi_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "ofi-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "kyle-lambda-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after ofi-abs-return-crosscorr (OFI×{r,|r|} lattice done): "\n'
        '    "kyle-lambda-abs-return-crosscorr-htf — lag-1 Kyle λ × |r| "\n'
        '    "(!= OFIARC; != KLRC λ×r; != OFIRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "ofi-abs-return-crosscorr "\n'
        '            "(OFIARC=lag-1 centered cross-corr of rolling OFI=sum(s)/sum(V) "\n'
        '            "and abs mid |r|; |rho| climax then fade -> OfiarcFade/With/Both); "\n'
        '            "!= OFIRC OFI×r; != KLRC; != QRSRC/ESRC/RSRC; != Kyle intensity; "\n'
        '            "!= OFI climax; != SVARC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_ofi_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_kyle_lambda_return_crosscorr": True,',
            '"not_ofi_return_crosscorr": True,\n'
            '            "ofi_return_crosscorr_exhausted_honored": True,\n'
            '            "not_kyle_lambda_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ofirc_admitted",
        "session_order_token_ortho_base_plus_ofiarc_admitted",
    )
    tv = tv.replace("ofirc-", "ofiarc-")
    tv = tv.replace("H-OFIRC-", "H-OFIARC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: ofi-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.ofi_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

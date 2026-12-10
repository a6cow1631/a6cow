"""Regenerate vpin-return-crosscorr from OFIRC (volume-bucket τ × r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/ofi_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/ofi_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/vpin_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/vpin_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_vpin_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: vpin-return-crosscorr HTF.

Volume-bucket VPIN τ=|Σs|/ΣV × signed mid r lag-1 crosscorr climax→fade.
≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ QRSRC/ESRC/RSRC;
≠ VPIN climax (τ level); ≠ Kyle intensity; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — vpin-return-crosscorr-htf
Upstream: kyle-lambda-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (Kyle/OFI/spread×r done).
VPIN τ×r lag-1; ≠ KLRC/KLARC/OFIRC/OFIARC; ≠ VPIN climax; ≠ QRSRC/ESRC/RSRC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def vpin_return_crosscorr_series(
    bars: np.ndarray,
    win: int = VPINRC_WIN,
    bucket_bars: int = BUCKET_BARS,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of volume-bucket VPIN τ and signed mid r.

    Equal-volume buckets (V_bucket=median(V)·bucket_bars): τ=|Σs|/ΣV on close.
    Forward-fill τ onto bars. r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr win a priori 24.
    ≠ VPIN climax on τ level; ≠ OFI fixed-bar Σs/ΣV; ≠ Kyle λ.
    """
    if win < 4:
        raise ValueError("vpinrc win must be >= 4")
    if bucket_bars < 1:
        raise ValueError("bucket_bars must be >= 1")

    from a6research.vpin_toxicity_proxy_htf_strats_v1 import (
        volume_bucket_target,
        build_volume_buckets,
    )

    mid = _mid_series(bars)
    signed, vol = signed_volume_series(bars)
    s = np.nan_to_num(signed.astype(np.float64), nan=0.0)
    v = np.nan_to_num(vol.astype(np.float64), nan=0.0)
    n = len(mid)
    v_bucket = volume_bucket_target(v, bucket_bars)
    ends, taus, _signs = build_volume_buckets(s, v, v_bucket)
    tau_bar = np.zeros(n, dtype=np.float64)
    last = 0.0
    ei = 0
    for i in range(n):
        while ei < len(ends) and int(ends[ei]) == i:
            last = float(taus[ei]) if np.isfinite(taus[ei]) else 0.0
            ei += 1
        tau_bar[i] = last

    ret = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + max(bucket_bars, 4) + 1
    for i in range(warm, n):
        sw = tau_bar[i - win + 1 : i + 1]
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
    side, j = find_vpirc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if vpirc_side(1, "VpircFade") != -1 or vpirc_side(1, "VpircWith") != 1:
        raise RuntimeError("sides")
    if not is_vpirc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 320
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Toxic one-sided flow blocks co-moving with mid returns
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        toxic = (i // 20) % 2 == 0
        step = 0.40 if toxic else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        # close at high on toxic → +CLV; mid-close on quiet → τ↓
        bars_hi["close"][i] = level + half * 0.95 if toxic else level
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = vpin_return_crosscorr_series(
        bars_hi, win=VPINRC_WIN, bucket_bars=BUCKET_BARS
    )
    warm = VPINRC_WIN + max(BUCKET_BARS, 4) + 1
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
    rho_flat, _ = vpin_return_crosscorr_series(
        bars_flat, win=VPINRC_WIN, bucket_bars=BUCKET_BARS
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.vpin_toxicity_proxy_htf_strats_v1 import (
        volume_bucket_target,
        build_volume_buckets,
        map_buckets_to_bars,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    d = ah - np.nan_to_num(ofirc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ofirc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div OFIRC")
    # ≠ raw VPIN τ level (sparse on ends → not allclose to dense rho)
    signed, vol = signed_volume_series(bars_hi)
    vb = volume_bucket_target(vol, BUCKET_BARS)
    ends, taus, signs = build_volume_buckets(signed, vol, vb)
    tau_b, _ = map_buckets_to_bars(n, ends, taus, signs)
    tau_ff = np.nan_to_num(tau_b, nan=0.0)
    # forward fill for compare
    last = 0.0
    for i in range(n):
        if np.isfinite(tau_b[i]):
            last = float(tau_b[i])
        tau_ff[i] = last
    if np.allclose(ah, tau_ff[lo:]):
        raise RuntimeError("=VPIN climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("ofi_return_crosscorr_htf", "vpin_return_crosscorr_htf"),
    ("ofi_return_crosscorr_series", "vpin_return_crosscorr_series"),
    ("ofi-return-crosscorr", "vpin-return-crosscorr"),
    ("OFI_RETURN_CROSSCORR", "VPIN_RETURN_CROSSCORR"),
    ("OfircFade", "VpircFade"),
    ("OfircWith", "VpircWith"),
    ("OfircBoth", "VpircBoth"),
    ("is_ofirc_climax", "is_vpirc_climax"),
    ("find_ofirc_fade", "find_vpirc_fade"),
    ("ofirc_side", "vpirc_side"),
    ("ofirc_win", "vpinrc_win"),
    ("OFIRC_WIN", "VPINRC_WIN"),
    ("OFIRCHTF", "VPINRCHTF"),
    ("THICK_EDGE_OFIRCHTF", "THICK_EDGE_VPINRCHTF"),
    ("THICK_EDGE_OFIRC", "THICK_EDGE_VPINRC"),
    ("ofi_look", "bucket_bars"),
    ("OFI_LOOK", "BUCKET_BARS"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Force BUCKET_BARS=5 (from VPIN climax), not leftover OFI_LOOK=12
    text = text.replace(
        "VPINRC_WIN = 24\nBUCKET_BARS = 12\nEPS = 1e-12\n",
        "VPINRC_WIN = 24\nBUCKET_BARS = 5\nEPS = 1e-12\n",
    )
    s0 = text.find("def vpin_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_vpin_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_vpin_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_ofi_return_crosscorr_htf_2026_12_10",
        "thick_edge_vpin_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_KLRC", "UPSTREAM_KLARC")
    tv = tv.replace(
        "thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10",
        "thick_edge_kyle_lambda_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace(
        "VPINRC_WIN = 24\nBUCKET_BARS = 12\n",
        "VPINRC_WIN = 24\nBUCKET_BARS = 5\n",
    )
    tv = tv.replace('"bucket_bars": 12,', '"bucket_bars": 5,')
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "vpin-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "vpin-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after vpin-return-crosscorr "\n'
        '    "(Kyle/OFI/spread×r + VPIN×r done): "\n'
        '    "vpin-abs-return-crosscorr-htf — lag-1 VPIN τ × |r| "\n'
        '    "(!= VPINRC; != VPIN climax; != KLARC/OFIRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "vpin-return-crosscorr "\n'
        '            "(VPINRC=lag-1 centered cross-corr of volume-bucket VPIN "\n'
        '            "tau=|sum s|/sum V (forward-filled) and signed mid r; "\n'
        '            "|rho| climax then fade -> VpircFade/With/Both); "\n'
        '            "!= VPIN climax; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= QRSRC/ESRC/RSRC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_kyle_lambda_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_kyle_lambda_return_crosscorr": True,',
            '"not_kyle_lambda_abs_return_crosscorr": True,\n'
            '            "kyle_lambda_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_vpin_climax_level": True,\n'
            '            "not_kyle_lambda_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ofirc_admitted",
        "session_order_token_ortho_base_plus_vpirc_admitted",
    )
    tv = tv.replace("ofirc-", "vpirc-")
    tv = tv.replace("H-OFIRC-", "H-VPINRC-")
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: vpin-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.vpin_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

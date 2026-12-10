"""Regenerate large-trade-share-return-crosscorr from TSRC (LTS × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/trade_size_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/trade_size_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/large_trade_share_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/large_trade_share_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_large_trade_share_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: large-trade-share-return-crosscorr HTF.

Large-trade volume share LTS=sum(V|V≥k·μ)/sum(V) × signed mid r lag-1 crosscorr climax→fade.
≠ TSARC/TSRC; ≠ LTS climax; ≠ TS climax; ≠ TD climax; ≠ TDARC/TDRC;
≠ trade-size-dispersion/skew/kurtosis; ≠ QDARC/QDRC; ≠ QARARC/QARRC;
≠ TQRARC/TQRRC; ≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC;
≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC;
≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC;
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — large-trade-share-return-crosscorr-htf
Upstream: trade-size-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (TS×{r,|r|} done; claim≈0.2782%/day).
LTS×r lag-1; ≠ TSARC/TSRC; ≠ LTS/TS/TD climax; ≠ TDARC/TDRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def large_trade_share_return_crosscorr_series(
    bars: np.ndarray,
    win: int = LTSRC_WIN,
    lts_win: int = LTS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of LTS intensity and signed mid r.

    LTS = sum(V | V≥large_k·μ) / sum(V) on trade-event bars over lts_win
    (LTS_WIN=24; VOL_FLOOR=1.0; LARGE_K=1.5 a priori). Share dual of TS mean.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ LTS climax on share level; ≠ TS mean×r; ≠ Amihud |r|/V.
    """
    if win < 4:
        raise ValueError("ltsrc win must be >= 4")
    if lts_win < 4:
        raise ValueError("lts_win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1")

    from a6research.large_trade_share_htf_strats_v1 import (
        large_trade_share_series,
    )

    mid = _mid_series(bars)
    lts, _ = large_trade_share_series(
        bars, win=lts_win, vol_floor=vol_floor, large_k=large_k
    )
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
    warm = win + lts_win + 2
    for i in range(warm, n):
        sw = lts[i - win + 1 : i + 1]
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
    side, j = find_ltsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ltsrc_side(1, "LtsrcFade") != -1 or ltsrc_side(1, "LtsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_ltsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High-LTS blocks: sparse fat prints co-move with signed drift.
    # Low-LTS: uniform small every bar. Every bar trades → TD≈1; mean size
    # varies less than share → ≠ TSRC/TSARC on ranking.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        hi_share = ((i // 80) % 2) == 0
        step = i // 20
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if hi_share:
            m = base + 0.08 * step * sgn
            vol = 8000.0 if (i % 12) == 0 else 100.0
            close = m + 0.02 * sgn
        else:
            m = base + 0.0005 * i
            vol = 100.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = large_trade_share_return_crosscorr_series(
        bars_hi, win=LTSRC_WIN, lts_win=LTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    warm = LTSRC_WIN + LTS_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.010:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 1000.0
        bars_flat["real_volume"][i] = 1000.0
    rho_flat, _ = large_trade_share_return_crosscorr_series(
        bars_flat, win=LTSRC_WIN, lts_win=LTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.trade_size_return_crosscorr_htf_strats_v1 import (
        trade_size_return_crosscorr_series,
    )
    from a6research.trade_size_abs_return_crosscorr_htf_strats_v1 import (
        trade_size_abs_return_crosscorr_series,
    )
    from a6research.trade_duration_return_crosscorr_htf_strats_v1 import (
        trade_duration_return_crosscorr_series,
    )
    from a6research.large_trade_share_htf_strats_v1 import (
        large_trade_share_series,
    )
    from a6research.trade_size_htf_strats_v1 import (
        trade_size_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tsrc, _ = trade_size_return_crosscorr_series(
        bars_hi, win=24, ts_win=24, vol_floor=VOL_FLOOR
    )
    tsarc, _ = trade_size_abs_return_crosscorr_series(
        bars_hi, win=24, ts_win=24, vol_floor=VOL_FLOOR
    )
    tdrc, _ = trade_duration_return_crosscorr_series(
        bars_hi, win=24, td_win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(ah, np.nan_to_num(tsrc[lo:], nan=0.0)):
        raise RuntimeError("=TSRC")
    if np.allclose(ah, np.nan_to_num(tsarc[lo:], nan=0.0)):
        raise RuntimeError("=TSARC")
    if np.allclose(ah, np.nan_to_num(tdrc[lo:], nan=0.0)):
        raise RuntimeError("=TDRC")
    d = ah - np.nan_to_num(tsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TSRC")
    lts, _ = large_trade_share_series(
        bars_hi, win=LTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(lts[lo:], nan=0.0)):
        raise RuntimeError("=LTS climax")
    ts, _ = trade_size_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(ah, np.nan_to_num(ts[lo:], nan=0.0)):
        raise RuntimeError("=TS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("trade_size_return_crosscorr_htf", "large_trade_share_return_crosscorr_htf"),
    ("trade_size_return_crosscorr_series", "large_trade_share_return_crosscorr_series"),
    ("trade-size-return-crosscorr", "large-trade-share-return-crosscorr"),
    ("TRADE_SIZE_RETURN_CROSSCORR", "LARGE_TRADE_SHARE_RETURN_CROSSCORR"),
    ("TsrcFade", "LtsrcFade"),
    ("TsrcWith", "LtsrcWith"),
    ("TsrcBoth", "LtsrcBoth"),
    ("is_tsrc_climax", "is_ltsrc_climax"),
    ("find_tsrc_fade", "find_ltsrc_fade"),
    ("tsrc_side", "ltsrc_side"),
    ("tsrc_win", "ltsrc_win"),
    ("TSRC_WIN", "LTSRC_WIN"),
    ("TSRCHTF", "LTSRCHTF"),
    ("THICK_EDGE_TSRCHTF", "THICK_EDGE_LTSRCHTF"),
    ("THICK_EDGE_TSRC", "THICK_EDGE_LTSRC"),
    ("ts_win", "lts_win"),
    ("TS_WIN", "LTS_WIN"),
    ("tsrc-", "ltsrc-"),
    ("H-TSRC-", "H-LTSRC-"),
]


def _fix_large_k(text: str) -> str:
    """Inject LARGE_K=1.5 alongside VOL_FLOOR and wire strat params."""
    text = text.replace(
        "LTS_WIN = 24\nVOL_FLOOR = 1.0\n",
        "LTS_WIN = 24\nVOL_FLOOR = 1.0\nLARGE_K = 1.5\n",
    )
    # strat params
    text = text.replace(
        'lts_win = int(params.get("lts_win", LTS_WIN))\n'
        '    vol_floor = float(params.get("vol_floor", VOL_FLOOR))\n',
        'lts_win = int(params.get("lts_win", LTS_WIN))\n'
        '    vol_floor = float(params.get("vol_floor", VOL_FLOOR))\n'
        '    large_k = float(params.get("large_k", LARGE_K))\n',
    )
    text = text.replace(
        "if abs(float(vol_floor) - float(VOL_FLOOR)) > 1e-15:\n"
        '        raise ValueError("vol_floor invalid")\n',
        "if abs(float(vol_floor) - float(VOL_FLOOR)) > 1e-15:\n"
        '        raise ValueError("vol_floor invalid")\n'
        "    if abs(float(large_k) - float(LARGE_K)) > 1e-12:\n"
        '        raise ValueError("large_k must stay frozen at LARGE_K")\n',
    )
    text = text.replace(
        "bars, win=ltsrc_win, lts_win=lts_win, vol_floor=vol_floor\n",
        "bars, win=ltsrc_win, lts_win=lts_win, vol_floor=vol_floor, large_k=large_k\n",
    )
    return text


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# TS×signed-return lag-1 crosscorr window (a priori).",
        "# LTS×signed-return lag-1 crosscorr window (a priori).",
    )
    text = text.replace(
        "# Trade-size rolling window (a priori).",
        "# Large-trade-share rolling window (a priori).",
    )
    s0 = text.find("def large_trade_share_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_large_trade_share_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_large_trade_share_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = _fix_large_k(text)
    all0 = text.find("__all__ = [")
    if all0 >= 0:
        all1 = text.find("]", all0)
        text = (
            text[:all0]
            + "__all__ = [\n"
            '    "CLIMAX_MULT",\n'
            '    "FADE_FRAC",\n'
            '    "LOOK_H1",\n'
            '    "LOOK_H4",\n'
            '    "FADE_MAX_H1",\n'
            '    "FADE_MAX_H4",\n'
            '    "MODE_NAMES",\n'
            '    "RETEST_MAX_H1",\n'
            '    "RETEST_MAX_H4",\n'
            '    "LTSRC_WIN",\n'
            '    "LTS_WIN",\n'
            '    "VOL_FLOOR",\n'
            '    "LARGE_K",\n'
            '    "assert_large_trade_share_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "large_trade_share_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_ltsrc_climax",\n'
            '    "find_ltsrc_fade",\n'
            '    "ltsrc_side",\n'
            '    "register_large_trade_share_return_crosscorr_htf_runners",\n'
            '    "strat_large_trade_share_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_trade_size_return_crosscorr_htf_2026_12_10",
        "thick_edge_large_trade_share_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_TDARC", "UPSTREAM_TSARC")
    tv = tv.replace(
        "thick_edge_trade_duration_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_size_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # LARGE_K in imports/constants
    tv = tv.replace("    VOL_FLOOR,\n", "    VOL_FLOOR,\n    LARGE_K,\n")
    tv = tv.replace('"vol_floor": VOL_FLOOR', '"vol_floor": VOL_FLOOR,\n            "large_k": LARGE_K')
    tv = tv.replace(
        '"vol_floor": float(_tf.get("vol_floor", VOL_FLOOR))',
        '"vol_floor": float(_tf.get("vol_floor", VOL_FLOOR)),\n'
        '            "large_k": float(_tf.get("large_k", LARGE_K))',
    )
    # Avoid double large_k if already present from replace_all-ish
    tv = re.sub(
        r'("large_k": LARGE_K,\s*)+"large_k": LARGE_K',
        '"large_k": LARGE_K',
        tv,
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "large-trade-share-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "large-trade-share-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after large-trade-share-return-crosscorr "\n'
        '    "(TS×{r,|r|} done; LTS×r this layer; LTS/TS climax already exhausted): "\n'
        '    "large-trade-share-abs-return-crosscorr-htf — LTS × |r| "\n'
        '    "(!= LTSRC; != TSARC/TSRC; != LTS/TS/TD climax; != TDARC/TDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "large-trade-share-return-crosscorr "\n'
        '            "(LTSRC=lag-1 centered cross-corr of large-trade "\n'
        '            "volume share LTS=sum(V|V>=k*mu)/sum(V) and signed mid r; "\n'
        '            "|rho| climax then fade -> LtsrcFade/With/Both); != LTS climax; "\n'
        '            "!= TS mean×r; != TSARC/TSRC; != TDARC/TDRC; "\n'
        '            "!= QDARC/QDRC; != QARARC/QARRC; != TQRARC/TQRRC; "\n'
        '            "!= ITSARC/ITSRC; != ICXARC/ICXRC; != IASARC/IASRC; "\n'
        '            "!= PTISARC/PTISRC; != TIDARC/TIDRC; != DRARC/DRRC; "\n'
        '            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud |r|/V"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_trade_size_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_trade_duration_abs_return_crosscorr": True,',
            '"not_trade_size_abs_return_crosscorr": True,\n'
            '            "trade_size_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_size_return_crosscorr": True,\n'
            '            "trade_size_return_crosscorr_exhausted_honored": True,\n'
            '            "not_large_trade_share_climax": True,\n'
            '            "large_trade_share_climax_exhausted_honored": True,\n'
            '            "not_trade_duration_abs_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_tsrc_admitted",
        "session_order_token_ortho_base_plus_ltsrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_TSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_large_trade_share_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_TSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_size_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "trade_size_return_crosscorr_climax_then_fade",
        "large_trade_share_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "trade-size-return-crosscorr fade often clusters",
        "large-trade-share-return-crosscorr fade often clusters",
    )
    tv = tv.replace('"lts_win": LTS_WIN', '"lts_win": LTS_WIN,\n            "large_k": LARGE_K')
    # dedupe accidental double large_k lines near lts_win
    tv = re.sub(
        r'("large_k": LARGE_K,\s*\n\s*)+"large_k": LARGE_K',
        '"large_k": LARGE_K',
        tv,
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: large-trade-share-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.large_trade_share_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

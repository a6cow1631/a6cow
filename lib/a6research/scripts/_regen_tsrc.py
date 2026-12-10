"""Regenerate trade-size-return-crosscorr from TDRC (mean(V|trade) × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/trade_duration_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/trade_duration_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/trade_size_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/trade_size_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_trade_size_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-return-crosscorr HTF.

Conditional mean trade size TS=mean(V|trade-event) × signed mid r lag-1 crosscorr climax→fade.
≠ TDARC/TDRC; ≠ TD climax; ≠ trade-size climax/dispersion/skew/kurtosis;
≠ QDARC/QDRC; ≠ QARARC/QARRC; ≠ TQRARC/TQRRC; ≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC;
≠ IASARC/IASRC; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC;
≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC;
≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC;
≠ OFIRC/OFIARC; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-size-return-crosscorr-htf
Upstream: trade-duration-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (TD×{r,|r|} done; claim≈0.2782%/day).
TS×r lag-1; ≠ TDARC/TDRC; ≠ TD/TS climax; ≠ TSD/TSS/TSK; ≠ QDARC/QDRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def trade_size_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TSRC_WIN,
    ts_win: int = TS_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of TS intensity and signed mid r.

    TS = mean(V | trade-event bars) over ts_win
    (TS_WIN=24; VOL_FLOOR=1.0 a priori). Conditional size dual of TD wait.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ TS climax on size level; ≠ TD wait×r; ≠ Amihud |r|/V.
    """
    if win < 4:
        raise ValueError("tsrc win must be >= 4")
    if ts_win < 4:
        raise ValueError("ts_win must be >= 4")

    from a6research.trade_size_htf_strats_v1 import (
        trade_size_series,
    )

    mid = _mid_series(bars)
    ts, _ = trade_size_series(
        bars, win=ts_win, vol_floor=vol_floor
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
    warm = win + ts_win + 2
    for i in range(warm, n):
        sw = ts[i - win + 1 : i + 1]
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
    side, j = find_tsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if tsrc_side(1, "TsrcFade") != -1 or tsrc_side(1, "TsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_tsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Fat-size blocks co-move with signed drift; lean-size blocks quiet.
    # Every bar trades → TD≈1 while TS varies → ≠ TDRC/TDARC/TD climax.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        fat = ((i // 80) % 2) == 0
        step = i // 20
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if fat:
            m = base + 0.08 * step * sgn
            vol = 8000.0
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
    rho_hi, _ = trade_size_return_crosscorr_series(
        bars_hi, win=TSRC_WIN, ts_win=TS_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSRC_WIN + TS_WIN + 2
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
    rho_flat, _ = trade_size_return_crosscorr_series(
        bars_flat, win=TSRC_WIN, ts_win=TS_WIN, vol_floor=VOL_FLOOR
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.trade_duration_return_crosscorr_htf_strats_v1 import (
        trade_duration_return_crosscorr_series,
    )
    from a6research.trade_duration_abs_return_crosscorr_htf_strats_v1 import (
        trade_duration_abs_return_crosscorr_series,
    )
    from a6research.quote_duration_return_crosscorr_htf_strats_v1 import (
        quote_duration_return_crosscorr_series,
    )
    from a6research.trade_size_htf_strats_v1 import (
        trade_size_series,
    )
    from a6research.trade_duration_htf_strats_v1 import (
        trade_duration_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tdrc, _ = trade_duration_return_crosscorr_series(
        bars_hi, win=24, td_win=24, vol_floor=VOL_FLOOR
    )
    tdarc, _ = trade_duration_abs_return_crosscorr_series(
        bars_hi, win=24, td_win=24, vol_floor=VOL_FLOOR
    )
    qdrc, _ = quote_duration_return_crosscorr_series(
        bars_hi, win=24, qd_win=24, rev_floor=1e-5
    )
    if np.allclose(ah, np.nan_to_num(tdrc[lo:], nan=0.0)):
        raise RuntimeError("=TDRC")
    if np.allclose(ah, np.nan_to_num(tdarc[lo:], nan=0.0)):
        raise RuntimeError("=TDARC")
    if np.allclose(ah, np.nan_to_num(qdrc[lo:], nan=0.0)):
        raise RuntimeError("=QDRC")
    d = ah - np.nan_to_num(tdrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tdrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TDRC")
    ts, _ = trade_size_series(bars_hi, win=TS_WIN, vol_floor=VOL_FLOOR)
    if np.allclose(ah, np.nan_to_num(ts[lo:], nan=0.0)):
        raise RuntimeError("=TS climax")
    td, _ = trade_duration_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(ah, np.nan_to_num(td[lo:], nan=0.0)):
        raise RuntimeError("=TD climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("trade_duration_return_crosscorr_htf", "trade_size_return_crosscorr_htf"),
    ("trade_duration_return_crosscorr_series", "trade_size_return_crosscorr_series"),
    ("trade-duration-return-crosscorr", "trade-size-return-crosscorr"),
    ("TRADE_DURATION_RETURN_CROSSCORR", "TRADE_SIZE_RETURN_CROSSCORR"),
    ("TdrcFade", "TsrcFade"),
    ("TdrcWith", "TsrcWith"),
    ("TdrcBoth", "TsrcBoth"),
    ("is_tdrc_climax", "is_tsrc_climax"),
    ("find_tdrc_fade", "find_tsrc_fade"),
    ("tdrc_side", "tsrc_side"),
    ("tdrc_win", "tsrc_win"),
    ("TDRC_WIN", "TSRC_WIN"),
    ("TDRCHTF", "TSRCHTF"),
    ("THICK_EDGE_TDRCHTF", "THICK_EDGE_TSRCHTF"),
    ("THICK_EDGE_TDRC", "THICK_EDGE_TSRC"),
    ("td_win", "ts_win"),
    ("TD_WIN", "TS_WIN"),
    ("tdrc-", "tsrc-"),
    ("H-TDRC-", "H-TSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# TD×signed-return lag-1 crosscorr window (a priori).",
        "# TS×signed-return lag-1 crosscorr window (a priori).",
    )
    # After REPLS, TD_WIN→TS_WIN already; ensure comment/name for size win
    text = text.replace(
        "# Trade-duration rolling window (a priori).",
        "# Trade-size rolling window (a priori).",
    )
    s0 = text.find("def trade_size_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_trade_size_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_size_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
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
            '    "TSRC_WIN",\n'
            '    "TS_WIN",\n'
            '    "VOL_FLOOR",\n'
            '    "assert_trade_size_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "trade_size_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_tsrc_climax",\n'
            '    "find_tsrc_fade",\n'
            '    "tsrc_side",\n'
            '    "register_trade_size_return_crosscorr_htf_runners",\n'
            '    "strat_trade_size_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_trade_duration_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_size_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_QDARC", "UPSTREAM_TDARC")
    tv = tv.replace(
        "thick_edge_quote_duration_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_duration_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-size-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "trade-size-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after trade-size-return-crosscorr "\n'
        '    "(TD×{r,|r|} done; TS×r this layer; TS climax/disp/skew/kurt already exhausted): "\n'
        '    "trade-size-abs-return-crosscorr-htf — mean(V|trade) × |r| "\n'
        '    "(!= TSRC; != TDARC/TDRC; != TD/TS climax; != QDARC/QDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "trade-size-return-crosscorr "\n'
        '            "(TSRC=lag-1 centered cross-corr of conditional mean "\n'
        '            "trade size TS=mean(V|event) and signed mid r; |rho| "\n'
        '            "climax then fade -> TsrcFade/With/Both); != TS climax; "\n'
        '            "!= TD wait×r; != TDARC/TDRC; != QDARC/QDRC; "\n'
        '            "!= QARARC/QARRC; != TQRARC/TQRRC; != ITSARC/ITSRC; "\n'
        '            "!= ICXARC/ICXRC; != IASARC/IASRC; != PTISARC/PTISRC; "\n'
        '            "!= TIDARC/TIDRC; != DRARC/DRRC; != RHARC/RHRC; "\n'
        '            "!= QSARC/QSRC; != ESRSARC/ESRSRC; != MRARC/MRRC; "\n'
        '            "!= HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud |r|/V"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    # Orthogonality flags for TDARC/TDRC
    if "not_trade_duration_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_quote_duration_abs_return_crosscorr": True,',
            '"not_trade_duration_abs_return_crosscorr": True,\n'
            '            "trade_duration_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_duration_return_crosscorr": True,\n'
            '            "trade_duration_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_size_climax": True,\n'
            '            "trade_size_climax_exhausted_honored": True,\n'
            '            "not_trade_size_dispersion": True,\n'
            '            "not_trade_size_skew": True,\n'
            '            "not_trade_size_kurtosis": True,\n'
            '            "not_quote_duration_abs_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_tdrc_admitted",
        "session_order_token_ortho_base_plus_tsrc_admitted",
    )
    # UPSTREAM_TDARC path may have been rewritten by REPLS to trade_size...
    tv = tv.replace(
        'UPSTREAM_TDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_size_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_TDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_duration_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "trade_duration_return_crosscorr_climax_then_fade",
        "trade_size_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "trade-duration-return-crosscorr fade often clusters",
        "trade-size-return-crosscorr fade often clusters",
    )
    # Fix residual td_* that became wrong in scope/spec if any
    tv = tv.replace('"td_win": TS_WIN', '"ts_win": TS_WIN')
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: trade-size-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.trade_size_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

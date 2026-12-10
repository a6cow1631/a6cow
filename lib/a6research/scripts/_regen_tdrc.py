"""Regenerate trade-duration-return-crosscorr from QDRC (TD × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/quote_duration_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/quote_duration_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/trade_duration_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/trade_duration_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_trade_duration_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-duration-return-crosscorr HTF.

Mean wait between trade events TD=mean(completed gaps)/open-wait × signed mid r lag-1 crosscorr climax→fade.
≠ QDARC/QDRC; ≠ QD climax; ≠ TD climax; ≠ QARARC/QARRC; ≠ TQRARC/TQRRC;
≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC;
≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC;
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-duration-return-crosscorr-htf
Upstream: quote-duration-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (QD×{r,|r|} done; claim≈0.2782%/day).
TD×r lag-1; ≠ QDARC/QDRC; ≠ QD/TD climax; ≠ QARARC/QARRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def trade_duration_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TDRC_WIN,
    td_win: int = TD_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of TD intensity and signed mid r.

    TD = mean(completed inter-trade gaps) else open wait over td_win
    (TD_WIN=24; VOL_FLOOR=1.0 a priori). Trade-event waiting dual of QD.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ TD climax on duration level; ≠ QD wait×r; ≠ QAR count×r; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("tdrc win must be >= 4")
    if td_win < 4:
        raise ValueError("td_win must be >= 4")

    from a6research.trade_duration_htf_strats_v1 import (
        trade_duration_series,
    )

    mid = _mid_series(bars)
    td, _ = trade_duration_series(
        bars, win=td_win, vol_floor=vol_floor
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
    warm = win + td_win + 2
    for i in range(warm, n):
        sw = td[i - win + 1 : i + 1]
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
    side, j = find_tdrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if tdrc_side(1, "TdrcFade") != -1 or tdrc_side(1, "TdrcWith") != 1:
        raise RuntimeError("sides")
    if not is_tdrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Long-wait blocks: sparse trades (V≥floor every 20 bars) + signed drift → high TD×r.
    # Short-wait: every-bar trades. Mid always revises so ≠ QD; volume pattern ≠ QAR.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        long_wait = ((i // 80) % 2) == 0
        m = base + 0.02 * i  # every-bar mid revision → QD low while TD varies
        if long_wait:
            vol = 5000.0 if (i % 20) == 0 else 0.0
            close = m + 0.02
        else:
            vol = 5000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = trade_duration_return_crosscorr_series(
        bars_hi, win=TDRC_WIN, td_win=TD_WIN, vol_floor=VOL_FLOOR
    )
    warm = TDRC_WIN + TD_WIN + 2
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
    rho_flat, _ = trade_duration_return_crosscorr_series(
        bars_flat, win=TDRC_WIN, td_win=TD_WIN, vol_floor=VOL_FLOOR
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quote_duration_return_crosscorr_htf_strats_v1 import (
        quote_duration_return_crosscorr_series,
    )
    from a6research.quote_duration_abs_return_crosscorr_htf_strats_v1 import (
        quote_duration_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_return_crosscorr_htf_strats_v1 import (
        quote_arrival_rate_return_crosscorr_series,
    )
    from a6research.trade_duration_htf_strats_v1 import (
        trade_duration_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    qdrc, _ = quote_duration_return_crosscorr_series(
        bars_hi, win=24, qd_win=24, rev_floor=1e-5
    )
    qdarc, _ = quote_duration_abs_return_crosscorr_series(
        bars_hi, win=24, qd_win=24, rev_floor=1e-5
    )
    qarrc, _ = quote_arrival_rate_return_crosscorr_series(
        bars_hi, win=24, qar_win=24, rev_floor=1e-5
    )
    if np.allclose(ah, np.nan_to_num(qdrc[lo:], nan=0.0)):
        raise RuntimeError("=QDRC")
    if np.allclose(ah, np.nan_to_num(qdarc[lo:], nan=0.0)):
        raise RuntimeError("=QDARC")
    if np.allclose(ah, np.nan_to_num(qarrc[lo:], nan=0.0)):
        raise RuntimeError("=QARRC")
    d = ah - np.nan_to_num(qdrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(qdrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div QDRC")
    td, _ = trade_duration_series(bars_hi, win=TD_WIN, vol_floor=VOL_FLOOR)
    if np.allclose(ah, np.nan_to_num(td[lo:], nan=0.0)):
        raise RuntimeError("=TD climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("quote_duration_return_crosscorr_htf", "trade_duration_return_crosscorr_htf"),
    ("quote_duration_return_crosscorr_series", "trade_duration_return_crosscorr_series"),
    ("quote-duration-return-crosscorr", "trade-duration-return-crosscorr"),
    ("QUOTE_DURATION_RETURN_CROSSCORR", "TRADE_DURATION_RETURN_CROSSCORR"),
    ("QdrcFade", "TdrcFade"),
    ("QdrcWith", "TdrcWith"),
    ("QdrcBoth", "TdrcBoth"),
    ("is_qdrc_climax", "is_tdrc_climax"),
    ("find_qdrc_fade", "find_tdrc_fade"),
    ("qdrc_side", "tdrc_side"),
    ("qdrc_win", "tdrc_win"),
    ("QDRC_WIN", "TDRC_WIN"),
    ("QDRCHTF", "TDRCHTF"),
    ("THICK_EDGE_QDRCHTF", "THICK_EDGE_TDRCHTF"),
    ("THICK_EDGE_QDRC", "THICK_EDGE_TDRC"),
    ("qd_win", "td_win"),
    ("QD_WIN", "TD_WIN"),
    ("qdrc-", "tdrc-"),
    ("H-QDRC-", "H-TDRC-"),
]


def _fix_vol_floor(text: str) -> str:
    """Replace REV_FLOOR with VOL_FLOOR for trade-duration params."""
    text = text.replace(
        "TD_WIN = 24\nREV_FLOOR = 1e-5\n",
        "TD_WIN = 24\nVOL_FLOOR = 1.0\n",
    )
    text = text.replace(
        'td_win = int(params.get("td_win", TD_WIN))\n'
        '    rev_floor = float(params.get("rev_floor", REV_FLOOR))\n',
        'td_win = int(params.get("td_win", TD_WIN))\n'
        '    vol_floor = float(params.get("vol_floor", VOL_FLOOR))\n',
    )
    text = text.replace(
        "if abs(float(rev_floor) - float(REV_FLOOR)) > 1e-15:\n"
        '        raise ValueError("rev_floor invalid")\n',
        "if abs(float(vol_floor) - float(VOL_FLOOR)) > 1e-15:\n"
        '        raise ValueError("vol_floor invalid")\n',
    )
    text = text.replace(
        "bars, win=tdrc_win, td_win=td_win, rev_floor=rev_floor\n",
        "bars, win=tdrc_win, td_win=td_win, vol_floor=vol_floor\n",
    )
    text = text.replace('"REV_FLOOR"', '"VOL_FLOOR"')
    text = text.replace(
        '    "REV_FLOOR",\n',
        '    "VOL_FLOOR",\n',
    )
    return text


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# QD×signed-return lag-1 crosscorr window (a priori).",
        "# TD×signed-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def trade_duration_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_trade_duration_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_duration_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    text = _fix_vol_floor(text)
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
            '    "TDRC_WIN",\n'
            '    "TD_WIN",\n'
            '    "VOL_FLOOR",\n'
            '    "assert_trade_duration_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "trade_duration_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_tdrc_climax",\n'
            '    "find_tdrc_fade",\n'
            '    "tdrc_side",\n'
            '    "register_trade_duration_return_crosscorr_htf_runners",\n'
            '    "strat_trade_duration_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_quote_duration_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_duration_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_QARARC", "UPSTREAM_QDARC")
    tv = tv.replace(
        "thick_edge_quote_arrival_rate_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_quote_duration_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # Fix REV_FLOOR → VOL_FLOOR in v1
    tv = tv.replace("    REV_FLOOR,\n", "    VOL_FLOOR,\n")
    tv = tv.replace('"rev_floor": REV_FLOOR', '"vol_floor": VOL_FLOOR')
    tv = tv.replace(
        '"rev_floor": float(_tf.get("rev_floor", REV_FLOOR))',
        '"vol_floor": float(_tf.get("vol_floor", VOL_FLOOR))',
    )
    tv = tv.replace(
        '"rev_floor": float(spec.get("rev_floor", REV_FLOOR))',
        '"vol_floor": float(spec.get("vol_floor", VOL_FLOOR))',
    )
    tv = tv.replace('f"-RF"', 'f"-VF"')
    tv = tv.replace("rev_floor={spec['rev_floor']}", "vol_floor={spec['vol_floor']}")
    tv = tv.replace('"rev_floor": REV_FLOOR,', '"vol_floor": VOL_FLOOR,')
    # leftover
    tv = tv.replace("REV_FLOOR", "VOL_FLOOR")
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-duration-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "trade-duration-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after trade-duration-return-crosscorr "\n'
        '    "(QD×{r,|r|} done; TD×r this layer): "\n'
        '    "trade-duration-abs-return-crosscorr-htf — TD × |r| "\n'
        '    "(!= TDRC; != TD/QD climax; != QDARC/QDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "trade-duration-return-crosscorr "\n'
        '            "(TDRC=lag-1 centered cross-corr of mean inter-trade "\n'
        '            "wait TD and signed mid r; |rho| climax then fade -> "\n'
        '            "TdrcFade/With/Both); != TD climax level; != QD wait×r; "\n'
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
    if "not_quote_duration_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_quote_arrival_rate_abs_return_crosscorr": True,',
            '"not_quote_duration_abs_return_crosscorr": True,\n'
            '            "quote_duration_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_duration_return_crosscorr": True,\n'
            '            "quote_duration_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_arrival_rate_abs_return_crosscorr": True,',
        )
        if "not_quote_duration_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"quote_arrival_rate_abs_return_crosscorr_exhausted_honored": True,',
                '"quote_arrival_rate_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_quote_duration_abs_return_crosscorr": True,\n'
                '            "quote_duration_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_quote_duration_return_crosscorr": True,\n'
                '            "quote_duration_return_crosscorr_exhausted_honored": True,',
            )
    if "not_trade_duration_climax" not in tv:
        tv = tv.replace(
            '"not_quote_duration_climax": True,',
            '"not_quote_duration_climax": True,\n'
            '            "not_trade_duration_climax": True,\n'
            '            "trade_duration_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_qdrc_admitted",
        "session_order_token_ortho_base_plus_tdrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_QDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_duration_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_QDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_duration_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "quote_duration_return_crosscorr_climax_then_fade",
        "trade_duration_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "quote-duration-return-crosscorr fade often clusters",
        "trade-duration-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: trade-duration-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.trade_duration_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

"""Regenerate quote-duration-return-crosscorr from QARRC (QD × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/quote_arrival_rate_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/quote_arrival_rate_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/quote_duration_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/quote_duration_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_quote_duration_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-duration-return-crosscorr HTF.

Mean wait between mid revisions QD=mean(completed gaps)/open-wait × signed mid r lag-1 crosscorr climax→fade.
≠ QARARC/QARRC; ≠ QAR climax; ≠ QD climax; ≠ QARC κ×r; ≠ TQRARC/TQRRC;
≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC;
≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC;
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-duration-return-crosscorr-htf
Upstream: quote-arrival-rate-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (QAR×{r,|r|} done; claim≈0.2782%/day).
QD×r lag-1; ≠ QARARC/QARRC; ≠ QAR/QD climax; ≠ QARC; ≠ TQRARC/TQRRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def quote_duration_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QDRC_WIN,
    qd_win: int = QD_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of QD intensity and signed mid r.

    QD = mean(completed inter-revision gaps) else open wait over qd_win
    (QD_WIN=24; REV_FLOOR=1e-5 a priori). Waiting-time dual of QAR count rate.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ QD climax on duration level; ≠ QAR count rate×r; ≠ QARC binary κ×r; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("qdrc win must be >= 4")
    if qd_win < 4:
        raise ValueError("qd_win must be >= 4")

    from a6research.quote_duration_htf_strats_v1 import (
        quote_duration_series,
    )

    mid = _mid_series(bars)
    qd, _ = quote_duration_series(
        bars, win=qd_win, rev_floor=rev_floor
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
    warm = win + qd_win + 2
    for i in range(warm, n):
        sw = qd[i - win + 1 : i + 1]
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
    side, j = find_qdrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qdrc_side(1, "QdrcFade") != -1 or qdrc_side(1, "QdrcWith") != 1:
        raise RuntimeError("sides")
    if not is_qdrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Long-wait blocks: sparse mid revisions + signed drift → high QD co-moves with r.
    # Short-wait blocks: every-bar revisions. ≠ QARRC/QARARC/QARC/QD climax/Amihud.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        long_wait = ((i // 80) % 2) == 0
        if long_wait:
            # Sparse revisions every 20 bars with signed drift
            step = i // 20
            m = base + 0.05 * step
            vol = 5000.0
            close = m + 0.02
        else:
            # Dense revisions every bar, tiny drift
            m = base + 0.0005 * i
            vol = 5000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = quote_duration_return_crosscorr_series(
        bars_hi, win=QDRC_WIN, qd_win=QD_WIN, rev_floor=REV_FLOOR
    )
    warm = QDRC_WIN + QD_WIN + 2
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
    rho_flat, _ = quote_duration_return_crosscorr_series(
        bars_flat, win=QDRC_WIN, qd_win=QD_WIN, rev_floor=REV_FLOOR
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quote_arrival_rate_return_crosscorr_htf_strats_v1 import (
        quote_arrival_rate_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_abs_return_crosscorr_htf_strats_v1 import (
        quote_arrival_rate_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_duration_htf_strats_v1 import (
        quote_duration_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    qarrc, _ = quote_arrival_rate_return_crosscorr_series(
        bars_hi, win=24, qar_win=24, rev_floor=REV_FLOOR
    )
    qararc, _ = quote_arrival_rate_abs_return_crosscorr_series(
        bars_hi, win=24, qar_win=24, rev_floor=REV_FLOOR
    )
    qarc, _ = quote_arrival_return_crosscorr_series(
        bars_hi, win=24, rev_floor=REV_FLOOR
    )
    if np.allclose(ah, np.nan_to_num(qarrc[lo:], nan=0.0)):
        raise RuntimeError("=QARRC")
    if np.allclose(ah, np.nan_to_num(qararc[lo:], nan=0.0)):
        raise RuntimeError("=QARARC")
    if np.allclose(ah, np.nan_to_num(qarc[lo:], nan=0.0)):
        raise RuntimeError("=QARC")
    d = ah - np.nan_to_num(qarrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(qarrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div QARRC")
    qd, _ = quote_duration_series(bars_hi, win=QD_WIN, rev_floor=REV_FLOOR)
    if np.allclose(ah, np.nan_to_num(qd[lo:], nan=0.0)):
        raise RuntimeError("=QD climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("quote_arrival_rate_return_crosscorr_htf", "quote_duration_return_crosscorr_htf"),
    ("quote_arrival_rate_return_crosscorr_series", "quote_duration_return_crosscorr_series"),
    ("quote-arrival-rate-return-crosscorr", "quote-duration-return-crosscorr"),
    ("QUOTE_ARRIVAL_RATE_RETURN_CROSSCORR", "QUOTE_DURATION_RETURN_CROSSCORR"),
    ("QarrcFade", "QdrcFade"),
    ("QarrcWith", "QdrcWith"),
    ("QarrcBoth", "QdrcBoth"),
    ("is_qarrc_climax", "is_qdrc_climax"),
    ("find_qarrc_fade", "find_qdrc_fade"),
    ("qarrc_side", "qdrc_side"),
    ("qarrc_win", "qdrc_win"),
    ("QARRC_WIN", "QDRC_WIN"),
    ("QARRCHTF", "QDRCHTF"),
    ("THICK_EDGE_QARRCHTF", "THICK_EDGE_QDRCHTF"),
    ("THICK_EDGE_QARRC", "THICK_EDGE_QDRC"),
    ("qar_win", "qd_win"),
    ("QAR_WIN", "QD_WIN"),
    ("qarrc-", "qdrc-"),
    ("H-QARRC-", "H-QDRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# QAR×signed-return lag-1 crosscorr window (a priori).",
        "# QD×signed-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def quote_duration_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_quote_duration_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quote_duration_return_crosscorr_htf(", g_body)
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
            '    "QDRC_WIN",\n'
            '    "QD_WIN",\n'
            '    "REV_FLOOR",\n'
            '    "assert_quote_duration_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "quote_duration_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_qdrc_climax",\n'
            '    "find_qdrc_fade",\n'
            '    "qdrc_side",\n'
            '    "register_quote_duration_return_crosscorr_htf_runners",\n'
            '    "strat_quote_duration_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_quote_arrival_rate_return_crosscorr_htf_2026_12_10",
        "thick_edge_quote_duration_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_TQRARC", "UPSTREAM_QARARC")
    tv = tv.replace(
        "thick_edge_trade_quote_ratio_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_quote_arrival_rate_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "quote-duration-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-duration-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after quote-duration-return-crosscorr "\n'
        '    "(QAR×{r,|r|} done; QD×r this layer): "\n'
        '    "quote-duration-abs-return-crosscorr-htf — QD × |r| "\n'
        '    "(!= QDRC; != QD/QAR climax; != QARARC/QARRC; != QARC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "quote-duration-return-crosscorr "\n'
        '            "(QDRC=lag-1 centered cross-corr of mean inter-revision "\n'
        '            "wait QD and signed mid r; |rho| climax then fade -> "\n'
        '            "QdrcFade/With/Both); != QD climax level; != QAR count×r; "\n'
        '            "!= QARARC/QARRC; != QARC binary kappa x r; "\n'
        '            "!= TQRARC/TQRRC; != TQR climax; != ITSARC/ITSRC; "\n'
        '            "!= ICXARC/ICXRC; != IASARC/IASRC; != PTISARC/PTISRC; "\n'
        '            "!= TIDARC/TIDRC; != DRARC/DRRC; != RHARC/RHRC; "\n'
        '            "!= QSARC/QSRC; != ESRSARC/ESRSRC; != MRARC/MRRC; "\n'
        '            "!= HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud |r|/V"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_quote_arrival_rate_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_trade_quote_ratio_abs_return_crosscorr": True,',
            '"not_quote_arrival_rate_abs_return_crosscorr": True,\n'
            '            "quote_arrival_rate_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_arrival_rate_return_crosscorr": True,\n'
            '            "quote_arrival_rate_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_quote_ratio_abs_return_crosscorr": True,',
        )
        if "not_quote_arrival_rate_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"trade_quote_ratio_abs_return_crosscorr_exhausted_honored": True,',
                '"trade_quote_ratio_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_quote_arrival_rate_abs_return_crosscorr": True,\n'
                '            "quote_arrival_rate_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_quote_arrival_rate_return_crosscorr": True,\n'
                '            "quote_arrival_rate_return_crosscorr_exhausted_honored": True,',
            )
    if "not_quote_duration_climax" not in tv:
        tv = tv.replace(
            '"not_quote_arrival_rate_climax": True,',
            '"not_quote_arrival_rate_climax": True,\n'
            '            "not_quote_duration_climax": True,\n'
            '            "quote_duration_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_qarrc_admitted",
        "session_order_token_ortho_base_plus_qdrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_QARARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_duration_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_QARARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_arrival_rate_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "quote_arrival_rate_return_crosscorr_climax_then_fade",
        "quote_duration_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "quote-arrival-rate-return-crosscorr fade often clusters",
        "quote-duration-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: quote-duration-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.quote_duration_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

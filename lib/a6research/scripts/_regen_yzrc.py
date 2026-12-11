"""Regenerate yang-zhang-return-crosscorr from GKRC (YZ OHLC+overnight vol × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/garman_klass_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/garman_klass_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/yang_zhang_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/yang_zhang_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_yang_zhang_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: yang-zhang-return-crosscorr HTF.

Yang–Zhang (2000) OHLC+overnight vol σ̂
  σ² = o² + k·c² + (1−k)·RS
  o=ln(O_t/C_{t−1}); c=ln(C_t/O_t);
  RS=ln(H/C)ln(H/O)+ln(L/C)ln(L/O);
  k=0.34/(1.34+(n+1)/(n−1)) with n=YZRC_WIN
× signed mid r lag-1 crosscorr climax→fade.
≠ GKRC/GKARC (no overnight; GK intraday only); ≠ Parkinson≅QRSRC;
≠ QRSRC ((H−L)/M); ≠ ESRC/RSRC/ESRSARC/ESRSRC; ≠ HERC/HEARC; ≠ HGRC/HGARC;
≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC; ≠ Amihud/PS/CS/AR/FHT/EDGE/ET;
≠ KLRC/KLARC; ≠ LTS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — yang-zhang-return-crosscorr-htf
Upstream: garman-klass-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (GK σ×{r,|r|} done; Parkinson≅QRSRC skipped; claim≈0.2782%/day).
Yang–Zhang OHLC+overnight vol × r lag-1; ≠ GKARC/GKRC; ≠ QRSRC/Parkinson; ≠ ESRC/RSRC; ≠ HGRC/HGARC; ≠ HERC/HEARC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def _yz_k(n: int) -> float:
    """Yang–Zhang mixing weight for sample size n (>=2)."""
    nn = max(int(n), 2)
    return 0.34 / (1.34 + float(nn + 1) / float(nn - 1))


def yang_zhang_return_crosscorr_series(
    bars: np.ndarray,
    win: int = YZRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Yang–Zhang OHLC+overnight vol σ and signed mid r.

    Per-bar σ² = o² + k·c² + (1−k)·RS with o=ln(O/C_prev), c=ln(C/O),
    RS=ln(H/C)ln(H/O)+ln(L/C)ln(L/O), k=YZ k(win); σ=sqrt(max(σ²,0)).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ GKRC (no overnight); ≠ QRSRC ((H−L)/M); ≠ Parkinson HL-only; ≠ ESRC; ≠ CS.
    """
    if win < 4:
        raise ValueError("yzrc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    opn = np.asarray(bars["open"], dtype=np.float64)
    cls = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    k = _yz_k(win)
    one_mk = 1.0 - k
    sig = np.zeros(n, dtype=np.float64)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(high[i])
        lo = float(low[i])
        o = float(opn[i])
        c = float(cls[i])
        ok = (
            np.isfinite(hi)
            and np.isfinite(lo)
            and np.isfinite(o)
            and np.isfinite(c)
            and hi > 0.0
            and lo > 0.0
            and o > 0.0
            and c > 0.0
            and hi >= lo
        )
        if not ok:
            sig[i] = 0.0
        else:
            # Overnight (needs prior close); bar 0 → o=0.
            if i == 0:
                o2 = 0.0
            else:
                cprev = float(cls[i - 1])
                if np.isfinite(cprev) and cprev > 0.0:
                    lo_n = math.log(o / cprev)
                    o2 = lo_n * lo_n
                else:
                    o2 = 0.0
            lc = math.log(c / o) if o > 0.0 and c > 0.0 else 0.0
            c2 = lc * lc
            # Rogers–Satchell intraday.
            if hi >= max(o, c) and lo <= min(o, c) and hi > 0.0 and lo > 0.0:
                rs = math.log(hi / c) * math.log(hi / o) + math.log(lo / c) * math.log(lo / o)
                if not np.isfinite(rs):
                    rs = 0.0
            else:
                rs = 0.0
            v = o2 + k * c2 + one_mk * rs
            sig[i] = math.sqrt(v) if v > 0.0 and np.isfinite(v) else 0.0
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
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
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
    side, j = find_yzrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if yzrc_side(1, "YzrcFade") != -1 or yzrc_side(1, "YzrcWith") != 1:
        raise RuntimeError("sides")
    if not is_yzrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Path A: identical within-bar OHLC shape, but alternate large/small overnight gaps.
    # GK (no overnight) intensity nearly constant; YZ must move via o² → proves ≠ GKRC.
    bars_gap = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        signed = 1.0 if (i % 2) == 0 else -1.0
        level = max(40.0, level + 0.15 * signed)
        # Within-bar body small & fixed range so GK≈Parkinson≈const-ish.
        o = level
        c = level + 0.02 * signed
        hi = max(o, c) + 1.5
        lo_px = min(o, c) - 1.5
        if i > 0 and ((i // 12) % 2) == 0:
            # Large overnight gap: open far from prior close while range fixed.
            gap = 4.0 if (i % 2) == 0 else -4.0
            o = float(bars_gap["close"][i - 1]) + gap
            c = o + 0.02 * signed
            hi = max(o, c) + 1.5
            lo_px = min(o, c) - 1.5
            level = float(c)
        bars_gap["time"][i] = i
        bars_gap["open"][i] = o
        bars_gap["high"][i] = hi
        bars_gap["low"][i] = max(1.0, lo_px)
        bars_gap["close"][i] = c
        bars_gap["tick_volume"][i] = 100.0
    rho_gap, _ = yang_zhang_return_crosscorr_series(bars_gap, win=YZRC_WIN)
    warm = YZRC_WIN + 2
    if np.any(np.isfinite(rho_gap[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_gap[warm:]))) < 0.008:
        raise RuntimeError("gap |rho|")
    # Intensity divergence vs GK under gap path.
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
        _GK_OC_COEF,
    )
    import math as _m
    yz_int = np.zeros(n, dtype=np.float64)
    gk_int = np.zeros(n, dtype=np.float64)
    k = _yz_k(YZRC_WIN)
    for i in range(n):
        hi = float(bars_gap["high"][i])
        lo_v = float(bars_gap["low"][i])
        o = float(bars_gap["open"][i])
        c = float(bars_gap["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            if i == 0:
                o2 = 0.0
            else:
                cprev = float(bars_gap["close"][i - 1])
                lo_n = _m.log(o / cprev) if cprev > 0 else 0.0
                o2 = lo_n * lo_n
            lc = _m.log(c / o)
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            v = o2 + k * (lc * lc) + (1.0 - k) * rs
            yz_int[i] = _m.sqrt(v) if v > 0 else 0.0
            lr = _m.log(hi / lo_v)
            loc = _m.log(c / o)
            gv = 0.5 * (lr * lr) - _GK_OC_COEF * (loc * loc)
            gk_int[i] = _m.sqrt(gv) if gv > 0 else 0.0
    yz_cv = float(np.std(yz_int[1:]) / max(float(np.mean(yz_int[1:])), 1e-12))
    gk_cv = float(np.std(gk_int[1:]) / max(float(np.mean(gk_int[1:])), 1e-12))
    if yz_cv < 0.12 or yz_cv < 2.0 * gk_cv:
        raise RuntimeError("YZ must move under overnight-gap path vs GK")
    rho_gk, _ = garman_klass_return_crosscorr_series(bars_gap, win=24)
    lo = warm
    ah = np.nan_to_num(rho_gap[lo:], nan=0.0)
    gk = np.nan_to_num(rho_gk[lo:], nan=0.0)
    if float(np.max(np.abs(ah - gk))) < 0.05:
        raise RuntimeError("div GKRC rho")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = yang_zhang_return_crosscorr_series(bars_flat, win=YZRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.corwin_schultz_return_crosscorr_htf_strats_v1 import (
        corwin_schultz_return_crosscorr_series,
    )
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_gap, win=24)
    qn = np.nan_to_num(qrsrc[lo:], nan=0.0)
    if float(np.max(np.abs(ah - qn))) < 0.05:
        raise RuntimeError("div QRSRC rho")
    mid = _mid_series(bars_gap)
    q_int = (bars_gap["high"] - bars_gap["low"]) / np.maximum(np.abs(mid), 1e-12)
    q_cv = float(np.std(q_int) / max(float(np.mean(q_int)), 1e-12))
    if yz_cv < 0.15 or yz_cv < 1.5 * q_cv:
        raise RuntimeError("YZ must dominate QRSRC CV under gap path")
    esrc, _ = effective_spread_return_crosscorr_series(bars_gap, win=24)
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    csrc, _ = corwin_schultz_return_crosscorr_series(bars_gap, win=24)
    if np.allclose(ah, np.nan_to_num(csrc[lo:], nan=0.0)):
        raise RuntimeError("=CSRC")
'''

REPLS = [
    ("garman_klass_return_crosscorr_htf", "yang_zhang_return_crosscorr_htf"),
    ("garman_klass_return_crosscorr_series", "yang_zhang_return_crosscorr_series"),
    ("garman-klass-return-crosscorr", "yang-zhang-return-crosscorr"),
    ("GARMAN_KLASS_RETURN_CROSSCORR", "YANG_ZHANG_RETURN_CROSSCORR"),
    ("GkrcFade", "YzrcFade"),
    ("GkrcWith", "YzrcWith"),
    ("GkrcBoth", "YzrcBoth"),
    ("is_gkrc_climax", "is_yzrc_climax"),
    ("find_gkrc_fade", "find_yzrc_fade"),
    ("gkrc_side", "yzrc_side"),
    ("gkrc_win", "yzrc_win"),
    ("GKRC_WIN", "YZRC_WIN"),
    ("GKRCHTF", "YZRCHTF"),
    ("THICK_EDGE_GKRCHTF", "THICK_EDGE_YZRCHTF"),
    ("THICK_EDGE_GKRC", "THICK_EDGE_YZRC"),
    ("gkrc-", "yzrc-"),
    ("H-GKRC-", "H-YZRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    if "import math" not in text:
        text = text.replace(
            "from __future__ import annotations\n",
            "from __future__ import annotations\n\nimport math\n",
            1,
        )
    # Drop leftover GK coef if present.
    text = re.sub(r"^_GK_OC_COEF = .*\n", "", text, count=1, flags=re.M)
    s0 = text.find("def yang_zhang_return_crosscorr_series(")
    # Prefer start at any leftover helper just before def.
    s_prev = text.rfind("\n\n", 0, s0 if s0 >= 0 else None)
    if s0 >= 0 and s_prev >= 0 and s0 - s_prev < 120:
        # keep finding the series def
        pass
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_yang_zhang_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_yang_zhang_return_crosscorr_htf(", g_body)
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
            '    "YZRC_WIN",\n'
            '    "assert_yang_zhang_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "yang_zhang_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_yzrc_climax",\n'
            '    "find_yzrc_fade",\n'
            '    "yzrc_side",\n'
            '    "register_yang_zhang_return_crosscorr_htf_runners",\n'
            '    "strat_yang_zhang_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_garman_klass_return_crosscorr_htf_2026_12_10",
        "thick_edge_yang_zhang_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_yang_zhang_yang_zhang_return_crosscorr_htf_2026_12_10",
        "thick_edge_yang_zhang_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "yang-zhang-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "yang-zhang-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after yang-zhang-return-crosscorr "\n'
        '    "(GK σ×{r,|r|} lattice done; Parkinson≅QRSRC skipped; this layer YZ×r): "\n'
        '    "yang-zhang-abs-return-crosscorr-htf — Yang–Zhang OHLC+overnight vol × |r| "\n'
        '    "(!= YZRC; != GKARC/GKRC; != QRSRC/Parkinson; != HGRC/HGARC; != HERC/HEARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "yang-zhang-return-crosscorr "\n'
        '            "(YZRC=lag-1 centered cross-corr of Yang-Zhang OHLC+overnight vol sigma "\n'
        '            "and signed mid r; |rho| climax then fade -> YzrcFade/With/Both); "\n'
        '            "!= GKRC/GKARC (no overnight); != QRSRC (H-L)/M; != Parkinson HL-only; "\n'
        '            "!= ESRC/RSRC; != HGRC/HGARC; != HERC/HEARC"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    tv = tv.replace(
        "session_order_token_ortho_base_plus_gkrc_admitted",
        "session_order_token_ortho_base_plus_yzrc_admitted",
    )
    tv = tv.replace(
        "garman_klass_return_crosscorr_climax_then_fade",
        "yang_zhang_return_crosscorr_climax_then_fade",
    )
    if "UPSTREAM_GKARC" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_GKARC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_garman_klass_abs_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: yang-zhang-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "from pathlib import Path\n"
        "import sys\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.yang_zhang_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    summary = main()\n"
        '    hit = bool((summary or {}).get("success_claim_3y_100x"))\n'
        "    raise SystemExit(0 if hit else 1)\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

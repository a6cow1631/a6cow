"""Regenerate rogers-satchell-return-crosscorr from YZRC (RS intraday vol × signed r).

Token ROSATRC / Rosat* avoids collision with realized-spread RSRC / Rsrc*.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/yang_zhang_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/yang_zhang_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/rogers_satchell_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/rogers_satchell_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_rogers_satchell_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: rogers-satchell-return-crosscorr HTF.

Rogers–Satchell (1991) intraday vol σ̂=√max(ln(H/C)ln(H/O)+ln(L/C)ln(L/O), 0)
× signed mid r lag-1 crosscorr climax→fade.
Token ROSATRC / Rosat* — ≠ realized-spread RSRC / Rsrc*.
≠ YZRC/YZARC (YZ has overnight + OC mix); ≠ GKRC/GKARC (GK OC/HL mix);
≠ Parkinson≅QRSRC; ≠ QRSRC ((H−L)/M); ≠ ESRC/RSRC(realized)/ESRSARC/ESRSRC;
≠ HERC/HEARC; ≠ HGRC/HGARC; ≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC;
≠ Amihud/PS/CS/AR/FHT/EDGE/ET; ≠ KLRC/KLARC; ≠ LTS×{r,|r|};
≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — rogers-satchell-return-crosscorr-htf
Upstream: yang-zhang-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (YZ σ×{r,|r|} done; GK done; Parkinson≅QRSRC skipped; claim≈0.2782%/day).
Rogers–Satchell intraday vol × r lag-1; ≠ YZARC/YZRC; ≠ GKARC/GKRC; ≠ QRSRC/Parkinson; ≠ RSRC(realized-spread); ≠ HGRC/HGARC; ≠ HERC/HEARC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def rogers_satchell_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ROSATRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Rogers–Satchell intraday vol σ and signed mid r.

    Per-bar σ² = ln(H/C)ln(H/O)+ln(L/C)ln(L/O); σ=sqrt(max(σ²,0)).
    No overnight term (≠ YZ). r[i]=(M[i]−M[i−1])/M[i−1].
    Crosscorr window = win (a priori 24).
    ≠ YZRC/YZARC; ≠ GKRC/GKARC; ≠ QRSRC/Parkinson; ≠ RSRC(realized-spread).
    """
    if win < 4:
        raise ValueError("rosatrc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    opn = np.asarray(bars["open"], dtype=np.float64)
    cls = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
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
            if hi >= max(o, c) and lo <= min(o, c):
                rs = math.log(hi / c) * math.log(hi / o) + math.log(lo / c) * math.log(lo / o)
                if not np.isfinite(rs):
                    rs = 0.0
            else:
                rs = 0.0
            sig[i] = math.sqrt(rs) if rs > 0.0 else 0.0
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
    side, j = find_rosatrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if rosatrc_side(1, "RosatFade") != -1 or rosatrc_side(1, "RosatWith") != 1:
        raise RuntimeError("sides")
    if not is_rosatrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Path: fixed intraday wick geometry (⇒ RS nearly regime-stable) but alternate
    # large overnight gaps — YZ must move via o² while RS stays flat-ish → ≠ YZRC.
    bars_gap = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        signed = 1.0 if (i % 2) == 0 else -1.0
        level = max(40.0, level + 0.2 * signed)
        o = level
        c = level + 0.03 * signed
        # Fixed wick envelope around body → RS moderate & stable.
        hi = max(o, c) + 2.0
        lo_px = min(o, c) - 2.0
        if i > 0 and ((i // 12) % 2) == 0:
            gap = 5.0 if (i % 2) == 0 else -5.0
            o = float(bars_gap["close"][i - 1]) + gap
            c = o + 0.03 * signed
            hi = max(o, c) + 2.0
            lo_px = min(o, c) - 2.0
            level = float(c)
        bars_gap["time"][i] = i
        bars_gap["open"][i] = o
        bars_gap["high"][i] = hi
        bars_gap["low"][i] = max(1.0, lo_px)
        bars_gap["close"][i] = c
        bars_gap["tick_volume"][i] = 100.0
    rho_gap, _ = rogers_satchell_return_crosscorr_series(bars_gap, win=ROSATRC_WIN)
    warm = ROSATRC_WIN + 2
    if np.any(np.isfinite(rho_gap[:warm])):
        raise RuntimeError("warm")
    # Path where RS moves vs GK: full-span body (RS≈0, GK>0) coupled to +drift;
    # mid doji (RS>0) coupled to −drift → σ×r diverges from GK/YZ/QRSRC.
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        body = ((i // 24) % 2) == 0
        step = 1.4 if body else -1.4
        level = max(40.0, level + step)
        hi = level + 3.0
        lo_px = max(1.0, level - 3.0)
        if body:
            o = lo_px + 0.02
            c = hi - 0.02
        else:
            o = level
            c = level - 0.02
        bars_hi["time"][i] = i
        bars_hi["open"][i] = o
        bars_hi["high"][i] = hi
        bars_hi["low"][i] = lo_px
        bars_hi["close"][i] = c
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = rogers_satchell_return_crosscorr_series(bars_hi, win=ROSATRC_WIN)
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.008:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = rogers_satchell_return_crosscorr_series(bars_flat, win=ROSATRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.yang_zhang_return_crosscorr_htf_strats_v1 import (
        yang_zhang_return_crosscorr_series,
        _yz_k,
    )
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
        _GK_OC_COEF,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    import math as _m
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    # Intensity CV: under overnight-gap path, YZ must dominate RS.
    rs_int = np.zeros(n, dtype=np.float64)
    yz_int = np.zeros(n, dtype=np.float64)
    k = _yz_k(24)
    for i in range(n):
        hi = float(bars_gap["high"][i])
        lo_v = float(bars_gap["low"][i])
        o = float(bars_gap["open"][i])
        c = float(bars_gap["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            rs_int[i] = _m.sqrt(rs) if rs > 0 else 0.0
            if i == 0:
                o2 = 0.0
            else:
                cprev = float(bars_gap["close"][i - 1])
                lo_n = _m.log(o / cprev) if cprev > 0 else 0.0
                o2 = lo_n * lo_n
            lc = _m.log(c / o)
            v = o2 + k * (lc * lc) + (1.0 - k) * rs
            yz_int[i] = _m.sqrt(v) if v > 0 else 0.0
    yz_cv = float(np.std(yz_int[1:]) / max(float(np.mean(yz_int[1:])), 1e-12))
    rs_cv = float(np.std(rs_int[1:]) / max(float(np.mean(rs_int[1:])), 1e-12))
    if yz_cv < 0.12 or yz_cv < 2.0 * rs_cv:
        raise RuntimeError("YZ must move vs RS under overnight-gap path")
    yzrc, _ = yang_zhang_return_crosscorr_series(bars_gap, win=24)
    if float(np.max(np.abs(np.nan_to_num(rho_gap[lo:], nan=0.0) - np.nan_to_num(yzrc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div YZRC rho")
    # Under full-body/doji path, RS must diverge from GK / QRSRC / realized-spread.
    gkrc, _ = garman_klass_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(gkrc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div GKRC rho")
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(qrsrc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div QRSRC rho")
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC(realized)")
    yzrc_hi, _ = yang_zhang_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(yzrc_hi[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div YZRC rho (body path)")
    # RS intensity must swing: full-span body ⇒ RS≈0; doji ⇒ RS>0.
    rs_hi = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(bars_hi["high"][i])
        lo_v = float(bars_hi["low"][i])
        o = float(bars_hi["open"][i])
        c = float(bars_hi["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            rs_hi[i] = _m.sqrt(rs) if rs > 0 else 0.0
    rs_hi_cv = float(np.std(rs_hi) / max(float(np.mean(rs_hi)), 1e-12))
    if rs_hi_cv < 0.40:
        raise RuntimeError("RS must swing under body/doji path")
'''

REPLS = [
    ("yang_zhang_return_crosscorr_htf", "rogers_satchell_return_crosscorr_htf"),
    ("yang_zhang_return_crosscorr_series", "rogers_satchell_return_crosscorr_series"),
    ("yang-zhang-return-crosscorr", "rogers-satchell-return-crosscorr"),
    ("YANG_ZHANG_RETURN_CROSSCORR", "ROGERS_SATCHELL_RETURN_CROSSCORR"),
    ("YzrcFade", "RosatFade"),
    ("YzrcWith", "RosatWith"),
    ("YzrcBoth", "RosatBoth"),
    ("is_yzrc_climax", "is_rosatrc_climax"),
    ("find_yzrc_fade", "find_rosatrc_fade"),
    ("yzrc_side", "rosatrc_side"),
    ("yzrc_win", "rosatrc_win"),
    ("YZRC_WIN", "ROSATRC_WIN"),
    ("YZRCHTF", "ROSATCHTF"),
    ("THICK_EDGE_YZRCHTF", "THICK_EDGE_ROSATCHTF"),
    ("THICK_EDGE_YZRC", "THICK_EDGE_ROSATRC"),
    ("yzrc-", "rosatrc-"),
    ("H-YZRC-", "H-ROSATRC-"),
    ("is_yzrc_passer", "is_rosatrc_passer"),
    (
        "session_order_token_ortho_base_plus_yzrc_admitted",
        "session_order_token_ortho_base_plus_rosatrc_admitted",
    ),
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
    # Drop leftover YZ helpers if still present after rename miss.
    text = re.sub(r"^def _yz_k\(.*?(?=\ndef )", "", text, count=1, flags=re.S | re.M)
    s0 = text.find("def rogers_satchell_return_crosscorr_series(")
    if s0 < 0:
        raise RuntimeError("series def missing after replace")
    # Prefer start at any leftover _yz_k renamed wrongly
    s_prev = text.rfind("\ndef ", 0, s0)
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_rogers_satchell_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_rogers_satchell_return_crosscorr_htf(", g_body)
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
            '    "ROSATRC_WIN",\n'
            '    "assert_rogers_satchell_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "rogers_satchell_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_rosatrc_climax",\n'
            '    "find_rosatrc_fade",\n'
            '    "rosatrc_side",\n'
            '    "register_rogers_satchell_return_crosscorr_htf_runners",\n'
            '    "strat_rogers_satchell_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_yang_zhang_return_crosscorr_htf_2026_12_10",
        "thick_edge_rogers_satchell_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_rogers_satchell_rogers_satchell_return_crosscorr_htf_2026_12_10",
        "thick_edge_rogers_satchell_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "rogers-satchell-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "rogers-satchell-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after rogers-satchell-return-crosscorr "\n'
        '    "(YZ σ×{r,|r|} + GK done; Parkinson≅QRSRC skipped; this layer RS×r): "\n'
        '    "rogers-satchell-abs-return-crosscorr-htf — Rogers–Satchell intraday vol × |r| "\n'
        '    "(!= ROSATRC; != YZARC/YZRC; != GKARC/GKRC; != QRSRC/Parkinson; != RSRC realized)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "rogers-satchell-return-crosscorr "\n'
        '            "(ROSATRC=lag-1 centered cross-corr of Rogers-Satchell intraday vol sigma "\n'
        '            "and signed mid r; |rho| climax then fade -> RosatFade/With/Both); "\n'
        '            "!= YZRC/YZARC (overnight); != GKRC/GKARC; != QRSRC/Parkinson; "\n'
        '            "!= RSRC(realized-spread); != HGRC/HGARC; != HERC/HEARC"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_YZARC" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_YZARC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_yang_zhang_abs_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: rogers-satchell-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "from pathlib import Path\n"
        "import sys\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.rogers_satchell_return_crosscorr_htf_v1 import main\n"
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

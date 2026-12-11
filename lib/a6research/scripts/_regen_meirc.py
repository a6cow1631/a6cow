"""Regenerate meilijson-return-crosscorr from ROSATRC (Meilijson OHLC vol × signed r).

Meilijson (2009): σ² = 0.241(u²+d²) − 0.045 c²
with u=ln(H/O), d=ln(L/O), c=ln(C/O); σ=√max(σ²,0).
Token MEIRC / Meirc* — ≠ ROSATRC/ROSATARC; ≠ RSRC realized.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/rogers_satchell_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/rogers_satchell_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/meilijson_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/meilijson_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_meilijson_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: meilijson-return-crosscorr HTF.

Meilijson (2009) OHLC vol σ̂=√max(0.241(u²+d²)−0.045 c², 0)
with u=ln(H/O), d=ln(L/O), c=ln(C/O)
× signed mid r lag-1 crosscorr climax→fade.
≠ ROSATRC/ROSATARC (Rogers–Satchell); ≠ YZRC/YZARC; ≠ GKRC/GKARC;
≠ Parkinson≅QRSRC; ≠ QRSRC; ≠ ESRC/RSRC(realized)/ESRSARC/ESRSRC;
≠ HERC/HEARC; ≠ HGRC/HGARC; ≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC;
≠ Amihud/PS/CS/AR/FHT/EDGE/ET; ≠ KLRC/KLARC; ≠ LTS×{r,|r|};
≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — meilijson-return-crosscorr-htf
Upstream: rogers-satchell-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (RS σ×{r,|r|} done; YZ/GK done; Parkinson≅QRSRC skipped; claim≈0.2782%/day).
Meilijson OHLC vol × r lag-1; ≠ ROSATARC/ROSATRC; ≠ YZARC/YZRC; ≠ GKARC/GKRC; ≠ QRSRC/Parkinson; ≠ RSRC(realized); ≠ HGRC/HGARC; ≠ HERC/HEARC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
# Meilijson (2009) coefficients for σ² = a(u²+d²) + b c².
_MEI_A = 0.241
_MEI_B = -0.045


def meilijson_return_crosscorr_series(
    bars: np.ndarray,
    win: int = MEIRC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Meilijson OHLC vol σ and signed mid r.

    Per-bar σ² = 0.241(u²+d²) − 0.045 c² with u=ln(H/O), d=ln(L/O), c=ln(C/O);
    σ=sqrt(max(σ²,0)). r[i]=(M[i]−M[i−1])/M[i−1].
    Crosscorr window = win (a priori 24).
    ≠ ROSATRC/ROSATARC; ≠ YZRC/YZARC; ≠ GKRC/GKARC; ≠ QRSRC/Parkinson; ≠ RSRC(realized).
    """
    if win < 4:
        raise ValueError("meirc win must be >= 4")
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
            u = math.log(hi / o)
            d = math.log(lo / o)
            cc = math.log(c / o)
            v = _MEI_A * (u * u + d * d) + _MEI_B * (cc * cc)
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
    side, j = find_meirc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if meirc_side(1, "MeircFade") != -1 or meirc_side(1, "MeircWith") != 1:
        raise RuntimeError("sides")
    if not is_meirc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Full-span body (RS≈0, Meilijson>0) coupled to +drift; mid-doji (both>0) to −drift
    # → ME ≠ ROSATRC; also ≠ GK / QRSRC / YZ / RSRC(realized).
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
    rho_hi, _ = meilijson_return_crosscorr_series(bars_hi, win=MEIRC_WIN)
    warm = MEIRC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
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
    rho_flat, _ = meilijson_return_crosscorr_series(bars_flat, win=MEIRC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.rogers_satchell_return_crosscorr_htf_strats_v1 import (
        rogers_satchell_return_crosscorr_series,
    )
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
    )
    from a6research.yang_zhang_return_crosscorr_htf_strats_v1 import (
        yang_zhang_return_crosscorr_series,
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
    rosatrc, _ = rogers_satchell_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(rosatrc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div ROSATRC")
    gkrc, _ = garman_klass_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(gkrc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div GKRC")
    yzrc, _ = yang_zhang_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(yzrc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div YZRC")
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(qrsrc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div QRSRC")
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC(realized)")
    # Intensity: full-span body ⇒ RS≈0 but Meilijson>0.
    mei_int = np.zeros(n, dtype=np.float64)
    rs_int = np.zeros(n, dtype=np.float64)
    for i in range(n):
        hi = float(bars_hi["high"][i])
        lo_v = float(bars_hi["low"][i])
        o = float(bars_hi["open"][i])
        c = float(bars_hi["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            u = _m.log(hi / o)
            d = _m.log(lo_v / o)
            cc = _m.log(c / o)
            v = _MEI_A * (u * u + d * d) + _MEI_B * (cc * cc)
            mei_int[i] = _m.sqrt(v) if v > 0 else 0.0
            rs = _m.log(hi / c) * _m.log(hi / o) + _m.log(lo_v / c) * _m.log(lo_v / o)
            rs_int[i] = _m.sqrt(rs) if rs > 0 else 0.0
    # Body regime mean Meilijson should exceed RS (RS≈0 on full-span).
    body_m = float(np.mean(mei_int[0:24]))
    body_r = float(np.mean(rs_int[0:24]))
    if body_m < 0.01 or body_m < 3.0 * max(body_r, 1e-12):
        raise RuntimeError("Meilijson must dominate RS on full-span body")
'''

REPLS = [
    ("rogers_satchell_return_crosscorr_htf", "meilijson_return_crosscorr_htf"),
    ("rogers_satchell_return_crosscorr_series", "meilijson_return_crosscorr_series"),
    ("rogers-satchell-return-crosscorr", "meilijson-return-crosscorr"),
    ("ROGERS_SATCHELL_RETURN_CROSSCORR", "MEILIJSON_RETURN_CROSSCORR"),
    ("RosatFade", "MeircFade"),
    ("RosatWith", "MeircWith"),
    ("RosatBoth", "MeircBoth"),
    ("is_rosatrc_climax", "is_meirc_climax"),
    ("find_rosatrc_fade", "find_meirc_fade"),
    ("rosatrc_side", "meirc_side"),
    ("rosatrc_win", "meirc_win"),
    ("ROSATRC_WIN", "MEIRC_WIN"),
    ("ROSATCHTF", "MEIRCHTF"),
    ("THICK_EDGE_ROSATCHTF", "THICK_EDGE_MEIRCHTF"),
    ("THICK_EDGE_ROSATRC", "THICK_EDGE_MEIRC"),
    ("rosatrc-", "meirc-"),
    ("H-ROSATRC-", "H-MEIRC-"),
    ("is_rosatrc_passer", "is_meirc_passer"),
    (
        "session_order_token_ortho_base_plus_rosatrc_admitted",
        "session_order_token_ortho_base_plus_meirc_admitted",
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
    s0 = text.find("def meilijson_return_crosscorr_series(")
    if s0 < 0:
        raise RuntimeError("series def missing after replace")
    # Prefer start before any leftover helpers just above series
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_meilijson_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_meilijson_return_crosscorr_htf(", g_body)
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
            '    "MEIRC_WIN",\n'
            '    "assert_meilijson_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "meilijson_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_meirc_climax",\n'
            '    "find_meirc_fade",\n'
            '    "meirc_side",\n'
            '    "register_meilijson_return_crosscorr_htf_runners",\n'
            '    "strat_meilijson_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_rogers_satchell_return_crosscorr_htf_2026_12_10",
        "thick_edge_meilijson_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_meilijson_meilijson_return_crosscorr_htf_2026_12_10",
        "thick_edge_meilijson_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "meilijson-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "meilijson-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after meilijson-return-crosscorr "\n'
        '    "(RS σ×{r,|r|} + YZ/GK done; Parkinson≅QRSRC skipped; this layer Meilijson×r): "\n'
        '    "meilijson-abs-return-crosscorr-htf — Meilijson OHLC vol × |r| "\n'
        '    "(!= MEIRC; != ROSATARC/ROSATRC; != YZARC/YZRC; != GKARC/GKRC; != QRSRC/Parkinson; != RSRC realized)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "meilijson-return-crosscorr "\n'
        '            "(MEIRC=lag-1 centered cross-corr of Meilijson OHLC vol sigma "\n'
        '            "and signed mid r; |rho| climax then fade -> MeircFade/With/Both); "\n'
        '            "!= ROSATRC/ROSATARC; != YZRC/YZARC; != GKRC/GKARC; != QRSRC/Parkinson; "\n'
        '            "!= RSRC(realized-spread); != HGRC/HGARC; != HERC/HEARC"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_ROSATARC" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_ROSATARC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_rogers_satchell_abs_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: meilijson-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "from pathlib import Path\n"
        "import sys\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.meilijson_return_crosscorr_htf_v1 import main\n"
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

"""Regenerate meilijson-abs-return-crosscorr from MEIRC (Meilijson σ × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/meilijson_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/meilijson_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/meilijson_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/meilijson_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_meilijson_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: meilijson-abs-return-crosscorr HTF.

Meilijson (2009) OHLC vol σ̂ × abs mid |r| lag-1 crosscorr climax→fade.
≠ MEIRC (σ×r); ≠ ROSATRC/ROSATARC; ≠ YZRC/YZARC; ≠ GKRC/GKARC;
≠ Parkinson≅QRSRC; ≠ QRSRC; ≠ ESRC/RSRC(realized)/ESRSARC/ESRSRC;
≠ HERC/HEARC; ≠ HGRC/HGARC; ≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC;
≠ Amihud/PS/CS/AR/FHT/EDGE/ET; ≠ KLRC/KLARC; ≠ LTS×{r,|r|};
≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — meilijson-abs-return-crosscorr-htf
Upstream: meilijson-return-crosscorr 0/24 FAMILY_EXHAUSTED (Meilijson×r done; RS/YZ/GK done; Parkinson≅QRSRC skipped; claim≈0.2782%/day).
Meilijson OHLC vol × |r| lag-1; ≠ MEIRC; ≠ ROSATARC/ROSATRC; ≠ YZARC/YZRC; ≠ GKARC/GKRC; ≠ QRSRC/Parkinson; ≠ RSRC(realized); ≠ HGRC/HGARC; ≠ HERC/HEARC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
# Meilijson (2009) coefficients for σ² = a(u²+d²) + b c².
_MEI_A = 0.241
_MEI_B = -0.045


def meilijson_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = MEIARC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Meilijson OHLC vol σ and abs mid |r|.

    Per-bar σ² = 0.241(u²+d²) − 0.045 c² with u=ln(H/O), d=ln(L/O), c=ln(C/O);
    σ=sqrt(max(σ²,0)). |r|[i]=|(M[i]−M[i−1])/M[i−1]|.
    Crosscorr window = win (a priori 24).
    ≠ MEIRC (signed r); ≠ ROSATRC/ROSATARC; ≠ YZRC/YZARC; ≠ GKRC/GKARC; ≠ QRSRC; ≠ RSRC(realized).
    """
    if win < 4:
        raise ValueError("meiarc win must be >= 4")
    mid = _mid_series(bars)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    opn = np.asarray(bars["open"], dtype=np.float64)
    cls = np.asarray(bars["close"], dtype=np.float64)
    n = len(mid)
    sig = np.zeros(n, dtype=np.float64)
    aabs = np.zeros(n, dtype=np.float64)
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
    warm = win + 2
    for i in range(warm, n):
        sw = sig[i - win + 1 : i + 1]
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
    side, j = find_meiarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if meiarc_side(1, "MeiarcFade") != -1 or meiarc_side(1, "MeiarcWith") != 1:
        raise RuntimeError("sides")
    if not is_meiarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Couple full-span body to +drift and mid-doji to −drift so σ×|r| diverges from σ×r.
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
    rho_hi, _ = meilijson_abs_return_crosscorr_series(bars_hi, win=MEIARC_WIN)
    warm = MEIARC_WIN + 2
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
    rho_flat, _ = meilijson_abs_return_crosscorr_series(bars_flat, win=MEIARC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.meilijson_return_crosscorr_htf_strats_v1 import (
        meilijson_return_crosscorr_series,
    )
    from a6research.rogers_satchell_abs_return_crosscorr_htf_strats_v1 import (
        rogers_satchell_abs_return_crosscorr_series,
    )
    from a6research.yang_zhang_abs_return_crosscorr_htf_strats_v1 import (
        yang_zhang_abs_return_crosscorr_series,
    )
    from a6research.garman_klass_abs_return_crosscorr_htf_strats_v1 import (
        garman_klass_abs_return_crosscorr_series,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    meirc, _ = meilijson_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(meirc[lo:], nan=0.0)))) < 0.08:
        raise RuntimeError("div MEIRC")
    rosatarc, _ = rogers_satchell_abs_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(rosatarc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div ROSATARC")
    yzarc, _ = yang_zhang_abs_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(yzarc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div YZARC")
    gkarc, _ = garman_klass_abs_return_crosscorr_series(bars_hi, win=24)
    if float(np.max(np.abs(ah - np.nan_to_num(gkarc[lo:], nan=0.0)))) < 0.05:
        raise RuntimeError("div GKARC")
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(qrsrc[lo:], nan=0.0)):
        raise RuntimeError("=QRSRC")
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC(realized)")
'''

REPLS = [
    ("meilijson_return_crosscorr_htf", "meilijson_abs_return_crosscorr_htf"),
    ("meilijson_return_crosscorr_series", "meilijson_abs_return_crosscorr_series"),
    ("meilijson-return-crosscorr", "meilijson-abs-return-crosscorr"),
    ("MEILIJSON_RETURN_CROSSCORR", "MEILIJSON_ABS_RETURN_CROSSCORR"),
    ("MeircFade", "MeiarcFade"),
    ("MeircWith", "MeiarcWith"),
    ("MeircBoth", "MeiarcBoth"),
    ("is_meirc_climax", "is_meiarc_climax"),
    ("find_meirc_fade", "find_meiarc_fade"),
    ("meirc_side", "meiarc_side"),
    ("meirc_win", "meiarc_win"),
    ("MEIRC_WIN", "MEIARC_WIN"),
    ("MEIRCHTF", "MEIARCHTF"),
    ("THICK_EDGE_MEIRCHTF", "THICK_EDGE_MEIARCHTF"),
    ("THICK_EDGE_MEIRC", "THICK_EDGE_MEIARC"),
    ("meirc-", "meiarc-"),
    ("H-MEIRC-", "H-MEIARC-"),
    ("is_meirc_passer", "is_meiarc_passer"),
    (
        "session_order_token_ortho_base_plus_meirc_admitted",
        "session_order_token_ortho_base_plus_meiarc_admitted",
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
    # Drop leftover Meilijson coefs if SERIES reinserts them.
    text = re.sub(r"^_MEI_A = .*\n", "", text, count=1, flags=re.M)
    text = re.sub(r"^_MEI_B = .*\n", "", text, count=1, flags=re.M)
    s0 = text.find("def meilijson_abs_return_crosscorr_series(")
    s_coef = text.rfind("# Meilijson", 0, s0 if s0 >= 0 else None)
    if s_coef >= 0 and s0 >= 0 and s0 - s_coef < 200:
        s0 = s_coef
    if s0 < 0:
        raise RuntimeError("series def missing after replace")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_meilijson_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_meilijson_abs_return_crosscorr_htf(", g_body)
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
            '    "MEIARC_WIN",\n'
            '    "assert_meilijson_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "meilijson_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_meiarc_climax",\n'
            '    "find_meiarc_fade",\n'
            '    "meiarc_side",\n'
            '    "register_meilijson_abs_return_crosscorr_htf_runners",\n'
            '    "strat_meilijson_abs_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_meilijson_return_crosscorr_htf_2026_12_10",
        "thick_edge_meilijson_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_meilijson_abs_meilijson_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_meilijson_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "meilijson-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "alizadeh-brandt-diebold-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after meilijson-abs-return-crosscorr "\n'
        '    "(Meilijson σ×{r,|r|} lattice; RS/YZ/GK done; Parkinson≅QRSRC skipped): "\n'
        '    "alizadeh-brandt-diebold-return-crosscorr-htf — ABD log-range vol × r "\n'
        '    "(!= MEIARC/MEIRC; != ROSATARC/ROSATRC; != YZARC/YZRC; != GKARC/GKRC; != QRSRC/Parkinson; != RSRC realized)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "meilijson-abs-return-crosscorr "\n'
        '            "(MEIARC=lag-1 centered cross-corr of Meilijson OHLC vol sigma "\n'
        '            "and abs mid |r|; |rho| climax then fade -> MeiarcFade/With/Both); "\n'
        '            "!= MEIRC (signed r); != ROSATRC/ROSATARC; != YZRC/YZARC; != GKRC/GKARC; "\n'
        '            "!= QRSRC/Parkinson; != RSRC(realized-spread); != HGRC/HGARC; != HERC/HEARC"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_MEIRC" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_MEIRC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_meilijson_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: meilijson-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "from pathlib import Path\n"
        "import sys\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.meilijson_abs_return_crosscorr_htf_v1 import main\n"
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

"""Regenerate garman-klass-abs-return-crosscorr from GKRC (GK σ × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/garman_klass_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/garman_klass_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/garman_klass_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/garman_klass_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_garman_klass_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: garman-klass-abs-return-crosscorr HTF.

Garman–Klass (1980) OHLC-vol σ × abs mid |r| lag-1 crosscorr climax→fade.
≠ GKRC (σ×r); ≠ Parkinson≅QRSRC; ≠ QRSRC; ≠ ESRC/RSRC/ESRSARC/ESRSRC;
≠ HERC/HEARC; ≠ HGRC/HGARC; ≠ CSRC/CSARC; ≠ ROLRC/ROLARC; ≠ FHTRC/FHTARC;
≠ Amihud/PS/CS/AR/FHT/EDGE/ET/HG climax; ≠ KLRC/KLARC;
≠ LTS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — garman-klass-abs-return-crosscorr-htf
Upstream: garman-klass-return-crosscorr 0/24 FAMILY_EXHAUSTED (GK σ×r done; Parkinson skipped≅QRSRC; claim≈0.2782%/day).
Garman–Klass σ × |r| lag-1; ≠ GKRC; ≠ QRSRC/Parkinson; ≠ ESRC/RSRC; ≠ HGRC/HGARC; ≠ HERC/HEARC.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
_GK_OC_COEF = 2.0 * math.log(2.0) - 1.0


def garman_klass_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = GKARC_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Garman–Klass OHLC-vol σ and abs mid |r|.

    σ²=0.5·(ln(H/L))² − (2ln2−1)·(ln(C/O))²; σ=sqrt(max(σ²,0)).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ GKRC (signed r); ≠ QRSRC ((H−L)/M); ≠ Parkinson HL-only; ≠ ESRC; ≠ CS.
    """
    if win < 4:
        raise ValueError("gkarc win must be >= 4")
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
        ok_hl = np.isfinite(hi) and np.isfinite(lo) and hi > 0.0 and lo > 0.0 and hi >= lo
        ok_oc = np.isfinite(o) and np.isfinite(c) and o > 0.0 and c > 0.0
        if not ok_hl:
            sig[i] = 0.0
        else:
            lr = math.log(hi / lo) if hi > lo else 0.0
            hl2 = 0.5 * (lr * lr)
            if ok_oc:
                loc = math.log(c / o)
                v = hl2 - _GK_OC_COEF * (loc * loc)
            else:
                v = hl2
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
    side, j = find_gkarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if gkarc_side(1, "GkarcFade") != -1 or gkarc_side(1, "GkarcWith") != 1:
        raise RuntimeError("sides")
    if not is_gkarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        # Couple body/doji regime to signed drift: full-body → large +steps;
        # doji → large −steps. |r| similar across regimes but r flips with GK,
        # so σ×r diverges from σ×|r|.
        body_regime = ((i // 24) % 2) == 0
        step = 1.4 if body_regime else -1.4
        level = max(40.0, level + step)
        hi = level + 3.0
        lo_px = max(1.0, level - 3.0)
        if body_regime:
            o = lo_px + 0.05
            c = hi - 0.05
        else:
            o = level
            c = level - 0.02
        bars_hi["time"][i] = i
        bars_hi["open"][i] = o
        bars_hi["high"][i] = hi
        bars_hi["low"][i] = lo_px
        bars_hi["close"][i] = c
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = garman_klass_abs_return_crosscorr_series(bars_hi, win=GKARC_WIN)
    warm = GKARC_WIN + 2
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
    rho_flat, _ = garman_klass_abs_return_crosscorr_series(bars_flat, win=GKARC_WIN)
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.garman_klass_return_crosscorr_htf_strats_v1 import (
        garman_klass_return_crosscorr_series,
    )
    from a6research.quoted_relative_spread_return_crosscorr_htf_strats_v1 import (
        quoted_relative_spread_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    gkrc, _ = garman_klass_return_crosscorr_series(bars_hi, win=24)
    gn = np.nan_to_num(gkrc[lo:], nan=0.0)
    if float(np.max(np.abs(ah - gn))) < 0.08:
        raise RuntimeError("div GKRC")
    qrsrc, _ = quoted_relative_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(qrsrc[lo:], nan=0.0)):
        raise RuntimeError("=QRSRC")
    # Same H/L ⇒ Q nearly constant; GK must still vary via OC.
    import math as _m
    mid = _mid_series(bars_hi)
    q_int = (bars_hi["high"] - bars_hi["low"]) / np.maximum(np.abs(mid), 1e-12)
    gk_int = np.zeros(n, dtype=np.float64)
    coef = 2.0 * _m.log(2.0) - 1.0
    for i in range(n):
        hi = float(bars_hi["high"][i])
        lo_v = float(bars_hi["low"][i])
        o = float(bars_hi["open"][i])
        c = float(bars_hi["close"][i])
        if hi > lo_v > 0 and o > 0 and c > 0:
            lr = _m.log(hi / lo_v)
            loc = _m.log(c / o)
            v = 0.5 * (lr * lr) - coef * (loc * loc)
            gk_int[i] = _m.sqrt(v) if v > 0 else 0.0
    q_cv = float(np.std(q_int) / max(float(np.mean(q_int)), 1e-12))
    gk_cv = float(np.std(gk_int) / max(float(np.mean(gk_int)), 1e-12))
    if gk_cv < 0.15 or gk_cv < 3.0 * q_cv:
        raise RuntimeError("GK must move under fixed-Q envelope")
    esrc, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
'''

REPLS = [
    ("garman_klass_return_crosscorr_htf", "garman_klass_abs_return_crosscorr_htf"),
    ("garman_klass_return_crosscorr_series", "garman_klass_abs_return_crosscorr_series"),
    ("garman-klass-return-crosscorr", "garman-klass-abs-return-crosscorr"),
    ("GARMAN_KLASS_RETURN_CROSSCORR", "GARMAN_KLASS_ABS_RETURN_CROSSCORR"),
    ("GkrcFade", "GkarcFade"),
    ("GkrcWith", "GkarcWith"),
    ("GkrcBoth", "GkarcBoth"),
    ("is_gkrc_climax", "is_gkarc_climax"),
    ("find_gkrc_fade", "find_gkarc_fade"),
    ("gkrc_side", "gkarc_side"),
    ("gkrc_win", "gkarc_win"),
    ("GKRC_WIN", "GKARC_WIN"),
    ("GKRCHTF", "GKARCHTF"),
    ("THICK_EDGE_GKRCHTF", "THICK_EDGE_GKARCHTF"),
    ("THICK_EDGE_GKRC", "THICK_EDGE_GKARC"),
    ("gkrc-", "gkarc-"),
    ("H-GKRC-", "H-GKARC-"),
    ("is_gkrc_passer", "is_gkarc_passer"),
    (
        "session_order_token_ortho_base_plus_gkrc_admitted",
        "session_order_token_ortho_base_plus_gkarc_admitted",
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
    # Drop duplicated _GK_OC_COEF if SERIES inserts another.
    text = re.sub(r"^_GK_OC_COEF = .*\n", "", text, count=1, flags=re.M)
    s0 = text.find("def garman_klass_abs_return_crosscorr_series(")
    # Prefer start at _GK_OC if present before def
    s_coef = text.rfind("_GK_OC_COEF = ", 0, s0 if s0 >= 0 else None)
    if s_coef >= 0 and s0 >= 0 and s0 - s_coef < 80:
        s0 = s_coef
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_garman_klass_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_garman_klass_abs_return_crosscorr_htf(", g_body)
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
            '    "GKARC_WIN",\n'
            '    "assert_garman_klass_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "garman_klass_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_gkarc_climax",\n'
            '    "find_gkarc_fade",\n'
            '    "gkarc_side",\n'
            '    "register_garman_klass_abs_return_crosscorr_htf_runners",\n'
            '    "strat_garman_klass_abs_return_crosscorr_htf",\n'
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
        "thick_edge_garman_klass_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace(
        "thick_edge_garman_klass_abs_garman_klass_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_garman_klass_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "garman-klass-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "yang-zhang-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after garman-klass-abs-return-crosscorr "\n'
        '    "(GK σ×{r,|r|} lattice; Parkinson skipped≅QRSRC; HGRC/HGARC banned): "\n'
        '    "yang-zhang-return-crosscorr-htf — Yang–Zhang OHLC+overnight vol × r "\n'
        '    "(!= GKARC/GKRC; != QRSRC/Parkinson; != ESRC/RSRC; != HGRC/HGARC; != HERC/HEARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "garman-klass-abs-return-crosscorr "\n'
        '            "(GKARC=lag-1 centered cross-corr of Garman-Klass OHLC-vol sigma "\n'
        '            "and abs mid |r|; |rho| climax then fade -> GkarcFade/With/Both); "\n'
        '            "!= GKRC (signed r); != QRSRC (H-L)/M; != Parkinson HL-only; "\n'
        '            "!= ESRC/RSRC; != HGRC/HGARC; != HERC/HEARC"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "UPSTREAM_GKRC" not in tv:
        tv = tv.replace(
            'LINES_DIR = OUT_DIR / "lines"\n',
            'LINES_DIR = OUT_DIR / "lines"\n'
            "UPSTREAM_GKRC = (\n"
            "    REPO_ROOT\n"
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_garman_klass_return_crosscorr_htf_2026_12_10"\n'
            ")\n",
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: garman-klass-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "from pathlib import Path\n"
        "import sys\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.garman_klass_abs_return_crosscorr_htf_v1 import main\n"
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

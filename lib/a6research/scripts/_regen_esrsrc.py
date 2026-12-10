"""Regenerate espread-rspread-return-crosscorr from MRRC ((ES−RS)×signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/mrr_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/mrr_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/espread_rspread_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/espread_rspread_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_espread_rspread_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: espread-rspread-return-crosscorr HTF.

(ES−RS) adverse-selection intensity × signed mid r lag-1 crosscorr climax→fade.
≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC;
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ ESRC/RSRC (standalone ES or RS × r); ≠ ES−RS climax (intensity level);
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — espread-rspread-return-crosscorr-htf
Upstream: mrr-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (MRR×{r,|r|} done).
(ES−RS)×r lag-1; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ ESRC/RSRC standalone;
≠ ES−RS climax. ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def espread_rspread_return_crosscorr_series(
    bars: np.ndarray,
    win: int = ESRSRC_WIN,
    er_win: int = ER_WIN,
    er_tau: int = ER_TAU,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of |ES−RS| intensity and signed mid r.

    Intensity = rolling mean |ES−RS| (ER_WIN=24, ER_TAU=1 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ ES−RS climax on intensity level; ≠ ESRC (ES×r); ≠ RSRC (RS×r); ≠ MRR |λ|.
    """
    if win < 4:
        raise ValueError("esrsrc win must be >= 4")
    if er_win < 4:
        raise ValueError("er_win must be >= 4")
    if er_tau < 1:
        raise ValueError("er_tau must be >= 1")

    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity

    mid = _mid_series(bars)
    intens = espread_rspread_intensity(bars, win=er_win, tau=er_tau)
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
    warm = win + er_win + er_tau + 1
    for i in range(warm, n):
        sw = intens[i - win + 1 : i + 1]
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
    side, j = find_esrsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if esrsrc_side(1, "EsrsrcFade") != -1 or esrsrc_side(1, "EsrsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_esrsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.10
    # Pulse adverse mid moves aligned with buy/sell CLV → |ES−RS| co-moves with r
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        pulse = (i % 20) < 6
        sign = 1.0 if (i // 20) % 2 == 0 else -1.0
        step = (0.7 if pulse else 0.03) * sign
        mid = mid + step
        if sign > 0:
            close = mid + half - 0.01  # buy
        else:
            close = mid - half + 0.01  # sell
        vol = 30.0 if pulse else 150.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = espread_rspread_return_crosscorr_series(
        bars_hi, win=ESRSRC_WIN, er_win=ER_WIN, er_tau=ER_TAU
    )
    warm = ESRSRC_WIN + ER_WIN + ER_TAU + 1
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
    rho_flat, _ = espread_rspread_return_crosscorr_series(
        bars_flat, win=ESRSRC_WIN, er_win=ER_WIN, er_tau=ER_TAU
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.mrr_return_crosscorr_htf_strats_v1 import (
        mrr_return_crosscorr_series,
    )
    from a6research.mrr_abs_return_crosscorr_htf_strats_v1 import (
        mrr_abs_return_crosscorr_series,
    )
    from a6research.effective_spread_return_crosscorr_htf_strats_v1 import (
        effective_spread_return_crosscorr_series,
    )
    from a6research.realized_spread_return_crosscorr_htf_strats_v1 import (
        realized_spread_return_crosscorr_series,
    )
    from a6research.espread_rspread_htf_strats_v1 import espread_rspread_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    mrrc, _ = mrr_return_crosscorr_series(bars_hi, win=24, mrr_win=24)
    mrarc, _ = mrr_abs_return_crosscorr_series(bars_hi, win=24, mrr_win=24)
    esrc, _ = effective_spread_return_crosscorr_series(bars_hi, win=24)
    rsrc, _ = realized_spread_return_crosscorr_series(bars_hi, win=24, tau=1)
    if np.allclose(ah, np.nan_to_num(mrrc[lo:], nan=0.0)):
        raise RuntimeError("=MRRC")
    if np.allclose(ah, np.nan_to_num(mrarc[lo:], nan=0.0)):
        raise RuntimeError("=MRARC")
    if np.allclose(ah, np.nan_to_num(esrc[lo:], nan=0.0)):
        raise RuntimeError("=ESRC")
    if np.allclose(ah, np.nan_to_num(rsrc[lo:], nan=0.0)):
        raise RuntimeError("=RSRC")
    d = ah - np.nan_to_num(esrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(esrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div ESRC")
    ers = espread_rspread_intensity(bars_hi, win=ER_WIN, tau=ER_TAU)
    if np.allclose(ah, np.nan_to_num(ers[lo:], nan=0.0)):
        raise RuntimeError("=ES−RS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("mrr_return_crosscorr_htf", "espread_rspread_return_crosscorr_htf"),
    ("mrr_return_crosscorr_series", "espread_rspread_return_crosscorr_series"),
    ("mrr-return-crosscorr", "espread-rspread-return-crosscorr"),
    ("MRR_RETURN_CROSSCORR", "ESPREAD_RSPREAD_RETURN_CROSSCORR"),
    ("MrrcFade", "EsrsrcFade"),
    ("MrrcWith", "EsrsrcWith"),
    ("MrrcBoth", "EsrsrcBoth"),
    ("is_mrrc_climax", "is_esrsrc_climax"),
    ("find_mrrc_fade", "find_esrsrc_fade"),
    ("mrrc_side", "esrsrc_side"),
    ("mrrc_win", "esrsrc_win"),
    ("MRRC_WIN", "ESRSRC_WIN"),
    ("MRRCHTF", "ESRSRCHTF"),
    ("THICK_EDGE_MRRCHTF", "THICK_EDGE_ESRSRCHTF"),
    ("THICK_EDGE_MRRC", "THICK_EDGE_ESRSRC"),
    ("mrr_win", "er_win"),
    ("MRR_WIN", "ER_WIN"),
    ("mrrc-", "esrsrc-"),
    ("H-MRRC-", "H-ESRSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Ensure ER_TAU constant present (MRR had only MRR_WIN → ER_WIN)
    if "ER_TAU" not in text.split("ESRSRC_WIN")[0]:
        text = text.replace(
            "ESRSRC_WIN = 24\nER_WIN = 24\n",
            "ESRSRC_WIN = 24\nER_WIN = 24\nER_TAU = 1\n",
        )
        if "ER_TAU = 1" not in text:
            text = text.replace(
                "ESRSRC_WIN = 24\n",
                "ESRSRC_WIN = 24\nER_WIN = 24\nER_TAU = 1\n",
                1,
            )
    s0 = text.find("def espread_rspread_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_espread_rspread_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_espread_rspread_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Patch strat params for er_tau if still mrr-shaped
    text = text.replace(
        'er_win = int(params.get("er_win", ER_WIN))',
        'er_win = int(params.get("er_win", ER_WIN))\n'
        '    er_tau = int(params.get("er_tau", ER_TAU))',
    )
    # Avoid double-insert
    while text.count('er_tau = int(params.get("er_tau", ER_TAU))') > 1:
        # keep first only by simple split join
        parts = text.split('er_tau = int(params.get("er_tau", ER_TAU))\n')
        text = parts[0] + 'er_tau = int(params.get("er_tau", ER_TAU))\n' + "".join(parts[1:])
        break
    text = text.replace(
        "espread_rspread_return_crosscorr_series(\n"
        "        bars, win=esrsrc_win, er_win=er_win\n"
        "    )",
        "espread_rspread_return_crosscorr_series(\n"
        "        bars, win=esrsrc_win, er_win=er_win, er_tau=er_tau\n"
        "    )",
    )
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
            '    "ESRSRC_WIN",\n'
            '    "ER_WIN",\n'
            '    "ER_TAU",\n'
            '    "assert_espread_rspread_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "espread_rspread_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_esrsrc_climax",\n'
            '    "find_esrsrc_fade",\n'
            '    "esrsrc_side",\n'
            '    "register_espread_rspread_return_crosscorr_htf_runners",\n'
            '    "strat_espread_rspread_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_mrr_return_crosscorr_htf_2026_12_10",
        "thick_edge_espread_rspread_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_HSARC", "UPSTREAM_MRARC")
    tv = tv.replace(
        "thick_edge_huang_stoll_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_mrr_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "espread-rspread-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "espread-rspread-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after espread-rspread-return-crosscorr "\n'
        '    "(MRR×{r,|r|} done; ES−RS×r this layer): "\n'
        '    "espread-rspread-abs-return-crosscorr-htf — (ES−RS) × |r| "\n'
        '    "(!= ESRSRC; != ESRC/RSRC; != ES−RS climax; != MRARC/MRRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "espread-rspread-return-crosscorr "\n'
        '            "(ESRSRC=lag-1 centered cross-corr of |ES−RS| adverse-selection "\n'
        '            "intensity and signed mid r; |rho| climax then fade -> "\n'
        '            "EsrsrcFade/With/Both); != ES−RS climax intensity level; "\n'
        '            "!= ESRC (ES×r); != RSRC (RS×r); != MRARC/MRRC; "\n'
        '            "!= HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_mrr_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_huang_stoll_abs_return_crosscorr": True,',
            '"not_mrr_abs_return_crosscorr": True,\n'
            '            "mrr_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_mrr_return_crosscorr": True,\n'
            '            "mrr_return_crosscorr_exhausted_honored": True,\n'
            '            "not_huang_stoll_abs_return_crosscorr": True,',
        )
        if "not_mrr_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"huang_stoll_abs_return_crosscorr_exhausted_honored": True,',
                '"huang_stoll_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_mrr_abs_return_crosscorr": True,\n'
                '            "mrr_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_mrr_return_crosscorr": True,\n'
                '            "mrr_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_mrrc_admitted",
        "session_order_token_ortho_base_plus_esrsrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_MRARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_espread_rspread_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_MRARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_mrr_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "mrr_return_crosscorr_climax_then_fade",
        "espread_rspread_return_crosscorr_climax_then_fade",
    )
    # Ensure cell specs carry er_tau
    tv = tv.replace(
        '"er_win": ER_WIN,',
        '"er_win": ER_WIN,\n                "er_tau": ER_TAU,',
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: espread-rspread-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.espread_rspread_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

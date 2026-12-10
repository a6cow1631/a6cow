"""Regenerate pin-abs-return-crosscorr from PINRC (PIN × |r|; keep PIN_WIN/BLOCK)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/pin_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/pin_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/pin_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/pin_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_pin_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: pin-abs-return-crosscorr HTF.

EKOP moment PIN (time-block B/S) × |r| lag-1 crosscorr climax→fade.
≠ PINRC PIN×r; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ PIN climax (PIN level); ≠ VPIN; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — pin-abs-return-crosscorr-htf
Upstream: pin-return-crosscorr 0/24 FAMILY_EXHAUSTED (PIN×r done).
PIN×|r| lag-1; ≠ PINRC PIN×r; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ PIN climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def pin_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = PINARC_WIN,
    pin_win: int = PIN_WIN,
    pin_block: int = PIN_BLOCK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of EKOP moment PIN and abs mid |r|.

    PIN from pin_ekop_intensity (time-block B/S counts; PIN_WIN/PIN_BLOCK a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ PINRC (signed r); ≠ PIN climax on PIN level; ≠ VPIN τ; ≠ ABRC α.
    """
    if win < 4:
        raise ValueError("pinarc win must be >= 4")
    if pin_win < 8:
        raise ValueError("pin_win must be >= 8")
    if pin_block < 2 or pin_win % pin_block != 0:
        raise ValueError("pin_block must divide pin_win and be >= 2")

    from a6research.pin_ekop_htf_strats_v1 import pin_ekop_intensity

    mid = _mid_series(bars)
    pin = pin_ekop_intensity(bars, win=pin_win, block=pin_block)
    n = len(mid)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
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
    warm = win + pin_win + 1
    for i in range(warm, n):
        sw = pin[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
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
    side, j = find_pinarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if pinarc_side(1, "PinarcFade") != -1 or pinarc_side(1, "PinarcWith") != 1:
        raise RuntimeError("sides")
    if not is_pinarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 400
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.08
    # Toxic: buy-signed + zig-zag mid (|r|↑, signed r cancels); quiet: alternate
    # B/S closes so PIN↓. PIN varies → PINARC (PIN×|r|) ≫ PINRC (PIN×signed r).
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        toxic = (i // 20) % 2 == 0
        if toxic:
            step = -0.6 if (i % 2) == 0 else 0.6
            level = level + step
            close = level + half * 0.98
            vol = 150.0
        else:
            step = 0.02
            level = level + step
            close = (level + half * 0.95) if (i % 2) == 0 else (level - half * 0.95)
            vol = 50.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
    rho_hi, _ = pin_abs_return_crosscorr_series(
        bars_hi, win=PINARC_WIN, pin_win=PIN_WIN, pin_block=PIN_BLOCK
    )
    warm = PINARC_WIN + PIN_WIN + 1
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
    rho_flat, _ = pin_abs_return_crosscorr_series(
        bars_flat, win=PINARC_WIN, pin_win=PIN_WIN, pin_block=PIN_BLOCK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.pin_return_crosscorr_htf_strats_v1 import (
        pin_return_crosscorr_series,
    )
    from a6research.vpin_abs_return_crosscorr_htf_strats_v1 import (
        vpin_abs_return_crosscorr_series,
    )
    from a6research.absorption_abs_return_crosscorr_htf_strats_v1 import (
        absorption_abs_return_crosscorr_series,
    )
    from a6research.ofi_abs_return_crosscorr_htf_strats_v1 import (
        ofi_abs_return_crosscorr_series,
    )
    from a6research.pin_ekop_htf_strats_v1 import pin_ekop_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    pinrc, _ = pin_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    vpinarc, _ = vpin_abs_return_crosscorr_series(bars_hi, win=24, bucket_bars=5)
    abarc, _ = absorption_abs_return_crosscorr_series(bars_hi, win=24, absorb_look=24)
    ofiarc, _ = ofi_abs_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    if np.allclose(ah, np.nan_to_num(pinrc[lo:], nan=0.0)):
        raise RuntimeError("=PINRC")
    if np.allclose(ah, np.nan_to_num(vpinarc[lo:], nan=0.0)):
        raise RuntimeError("=VPINARC")
    if np.allclose(ah, np.nan_to_num(abarc[lo:], nan=0.0)):
        raise RuntimeError("=ABARC")
    if np.allclose(ah, np.nan_to_num(ofiarc[lo:], nan=0.0)):
        raise RuntimeError("=OFIARC")
    d = ah - np.nan_to_num(pinrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(pinrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div PINRC")
    pin_lv = pin_ekop_intensity(bars_hi, win=PIN_WIN, block=PIN_BLOCK)
    if np.allclose(ah, np.nan_to_num(pin_lv[lo:], nan=0.0)):
        raise RuntimeError("=PIN climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("pin_return_crosscorr_htf", "pin_abs_return_crosscorr_htf"),
    ("pin_return_crosscorr_series", "pin_abs_return_crosscorr_series"),
    ("pin-return-crosscorr", "pin-abs-return-crosscorr"),
    ("PIN_RETURN_CROSSCORR", "PIN_ABS_RETURN_CROSSCORR"),
    ("PinrcFade", "PinarcFade"),
    ("PinrcWith", "PinarcWith"),
    ("PinrcBoth", "PinarcBoth"),
    ("is_pinrc_climax", "is_pinarc_climax"),
    ("find_pinrc_fade", "find_pinarc_fade"),
    ("pinrc_side", "pinarc_side"),
    ("pinrc_win", "pinarc_win"),
    ("PINRC_WIN", "PINARC_WIN"),
    ("PINRCHTF", "PINARCHTF"),
    ("THICK_EDGE_PINRCHTF", "THICK_EDGE_PINARCHTF"),
    ("THICK_EDGE_PINRC", "THICK_EDGE_PINARC"),
    ("pinrc-", "pinarc-"),
    ("H-PINRC-", "H-PINARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def pin_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_pin_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_pin_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_pin_return_crosscorr_htf_2026_12_10",
        "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ABARC", "UPSTREAM_PINRC")
    tv = tv.replace(
        "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_pin_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "pin-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "glosten-harris-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after pin-abs-return-crosscorr "\n'
        '    "(absorb×{r,|r|} + PIN×{r,|r|} done): "\n'
        '    "glosten-harris-return-crosscorr-htf — lag-1 GH lambda × signed mid r "\n'
        '    "(!= PINARC; != PINRC; != PIN climax; != ABRC/ABARC; != VPINARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "pin-abs-return-crosscorr "\n'
        '            "(PINARC=lag-1 centered cross-corr of EKOP moment PIN "\n'
        '            "time-block B/S and abs mid |r|; |rho| climax then fade -> "\n'
        '            "PinarcFade/With/Both); != PINRC PIN×r; != PIN climax level; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_pin_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_absorption_abs_return_crosscorr": True,',
            '"not_pin_return_crosscorr": True,\n'
            '            "pin_return_crosscorr_exhausted_honored": True,\n'
            '            "not_absorption_abs_return_crosscorr": True,',
        )
        if "not_pin_return_crosscorr" not in tv:
            tv = tv.replace(
                '"absorption_abs_return_crosscorr_exhausted_honored": True,',
                '"absorption_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_pin_return_crosscorr": True,\n'
                '            "pin_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_pinrc_admitted",
        "session_order_token_ortho_base_plus_pinarc_admitted",
    )
    # Ensure UPSTREAM_PINRC points at PINRC evidence (not self)
    tv = tv.replace(
        'UPSTREAM_PINRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_PINRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: pin-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.pin_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()

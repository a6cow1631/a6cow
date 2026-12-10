"""One-shot: trade_arrival_return_crosscorr_htf_* -> quote_arrival_return_crosscorr_htf_*
(lag-1 cross-corr of mid-revision flag κ and signed r; ≠ TARC λ×r; ≠ QAR mean rate).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_arrival_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_arrival_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "quote_arrival_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "quote_arrival_return_crosscorr_htf_v1.py"
DST_RUNNER = (
    ROOT / "lib" / "a6research" / "scripts" / "run_quote_arrival_return_crosscorr_htf_v1.py"
)

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-arrival-return-crosscorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-arrival-return/abs-return-crosscorr — trade-flag λ × r/|r|
    (here = *mid-revision flag κ* × signed r; quote event, not trade event).
  - ≠ quote-arrival-rate-htf — climax on mean revision *rate* (not |ρ| of κ×r).
  - ≠ UVRC V×r; ≠ TAI/STAI/SVAI/VAI; ≠ UVAC/SVAC/TSA; ≠ Amihud/Kyle/OFI.
  - Ban reopening isomorphic trade-arrival-flag × return lattice.

Mechanism (frozen before any cell result) — lag-1 cross-corr of κ and r:
  - mid_t = (high+low)/2; Δm_t = mid_t − mid_{t−1}.
  - κ_t = 1 if |Δm_t| / max(mid_{t−1}, ε) ≥ REV_FLOOR else 0
    (REV_FLOOR=1e-5 a priori — event indicator; size discarded).
  - Per-bar mid return r[i] = (mid[i]−mid[i−1]) / mid[i−1].
  - Rolling centered lag-1 cross-corr over QARC_WIN (a priori = 24):
      ρ = mean((κ[k]−μ_κ)(r[k−1]−μ_r))
          / sqrt(mean((κ−μ_κ)²)·mean((r−μ_r)²))
    Warm → NaN. Soft-clamp ≈[−1,1].
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - QarcFade → −d; QarcWith → +d; QarcBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-arrival-return-crosscorr-htf

Upstream: trade-arrival-abs-return-crosscorr (TAARC λ×|r|) 0/24 FAMILY_EXHAUSTED
(HTF λ sat twin of TARC); trade-arrival-flag×return lattice closed.
Claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure. ENABLE=false; no gate relax.

Mechanism: lag-1 centered cross-corr of mid-revision flag κ=1{|Δm|/mid≥REV_FLOOR}
and signed mid returns r; climax on |ρ| then fade -> QarcFade/With/Both.
Not TARC/TAARC λ×r/|r|; not QAR mean revision intensity; not UVRC V×r;
not TAI; not UVAC/SVAC/TSA; not Amihud |r|/V; not Kyle/OFI;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after quote-arrival-"
    "return-crosscorr (κ×signed-r; if HTF κ-sat, skip remaining quote-flag×return): "
    "quote-revision-intensity-return-crosscorr-htf — "
    "lag-1 cross-correlation of |Δmid|/mid revision *size intensity* and signed r "
    "(!= QARC κ×r; != QAR/QRI mean intensity climax; != TARC/TAARC λ; "
    "!= UVRC V×r; != Amihud; != Kyle; != OFI). "
    "Do NOT reopen isomorphic trade-arrival-flag × return variants."
)'''

MECH = '''"mechanism": (
            "quote-arrival-return-crosscorr "
            "(QARC=lag-1 centered cross-corr of mid-revision flag "
            "kappa=1{|dmid|/mid>=REV_FLOOR} and signed mid returns r; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> QarcFade/With/Both); "
            "!= TARC/TAARC lambda x r/|r|; != QAR mean revision rate; "
            "!= UVRC V x r; != TAI; != UVAC/SVAC/TSA autocorr; "
            "!= Amihud |r|/V; != Kyle; != OFI; != RVOL; "
            "!= HIGHER_MOMENT_JUMP; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def quote_arrival_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QARC_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of mid-revision flag κ and signed mid returns r.

    κ[i] = 1 if |Δmid[i]| / max(mid[i−1], ε) ≥ rev_floor else 0.

    Returns
    -------
    rho : lag-1 cross-corr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("qarc win must be >= 4")

    mid = _mid_series(bars)
    n = len(mid)
    kappa = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for i in range(1, n):
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            r[i] = 0.0
            kappa[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        r[i] = rr if np.isfinite(rr) else 0.0
        rel = abs(m1 - m0) / max(abs(m0), EPS)
        if np.isfinite(rel) and rel >= float(rev_floor) - EPS:
            kappa[i] = 1.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        kw = kappa[i - win + 1 : i + 1]
        mu_k = 0.0
        mu_r = 0.0
        for j in range(win):
            mu_k += float(kw[j])
            mu_r += float(r[i - win + j])
        mu_k /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_k = 0.0
        den_r = 0.0
        for j in range(win):
            aa = float(kw[j]) - mu_k
            bb = float(r[i - win + j]) - mu_r
            num += aa * bb
            den_k += aa * aa
            den_r += bb * bb
        den = (den_k * den_r) ** 0.5
        if den <= EPS:
            rr = 0.0
        else:
            rr = float(num / den)
            if not np.isfinite(rr):
                rr = 0.0
            if rr > 1.0:
                rr = 1.0
            elif rr < -1.0:
                rr = -1.0
        rho[i] = rr
        if abs(rr) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if rr > 0 else -1
    return rho, shock_signs
'''

CLIMAX_FADE_BLOCK = '''
def is_qarc_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_qarc_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_qarc_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_qarc_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def qarc_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "QarcWith":
        return d
    if mode == "QarcFade":
        return -d
    return -d
'''


def _replace_pairs(text: str, pairs: list[tuple[str, str]]) -> str:
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def gen_strats() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("strats: no future import")
    text = STRATS_HEADER + raw[idx:]

    # Insert REV_FLOOR after TARC_WIN / VOL_FLOOR block once renamed
    pairs = [
        ('MODE_NAMES = ("TarcFade", "TarcWith", "TarcBoth")',
         'MODE_NAMES = ("QarcFade", "QarcWith", "QarcBoth")'),
        ("# Trade-arrival-flag×return lag-1 crosscorr window / volume event floor.",
         "# Mid-revision-flag×return lag-1 crosscorr window / revision event floor."),
        ("trade_arrival_return_crosscorr_htf", "quote_arrival_return_crosscorr_htf"),
        ("trade_arrival_return_crosscorr_series", "quote_arrival_return_crosscorr_series"),
        ("assert_trade_arrival_return_crosscorr_htf_geometry",
         "assert_quote_arrival_return_crosscorr_htf_geometry"),
        ("register_trade_arrival_return_crosscorr_htf_runners",
         "register_quote_arrival_return_crosscorr_htf_runners"),
        ("strat_trade_arrival_return_crosscorr_htf",
         "strat_quote_arrival_return_crosscorr_htf"),
        ("is_tarc_climax", "is_qarc_climax"),
        ("find_tarc_fade", "find_qarc_fade"),
        ("tarc_side", "qarc_side"),
        ('"TarcWith"', '"QarcWith"'),
        ('"TarcFade"', '"QarcFade"'),
        ('"TarcBoth"', '"QarcBoth"'),
        ("TarcFade", "QarcFade"),
        ("TarcWith", "QarcWith"),
        ("TarcBoth", "QarcBoth"),
        ("tarc win", "qarc win"),
        ("tarc_win", "qarc_win"),
        ("vol_floor", "rev_floor"),
        ("VOL_FLOOR", "REV_FLOOR"),
        ('"TRADE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         '"QUOTE_ARRIVAL_RETURN_CROSSCORR_HTF"'),
        ("expected tarc fade", "expected qarc fade"),
        ("tarc climax", "qarc climax"),
        ("tarc fade", "qarc fade"),
        ("high trade-arrival-return-crosscorr regime",
         "high quote-arrival-return-crosscorr regime"),
        ('reason="TRADE_ARRIVAL_RETURN_CROSSCORR_HTF"',
         'reason="QUOTE_ARRIVAL_RETURN_CROSSCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])TARC_WIN", "QARC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])TARC(?![A-Za-z_])", "QARC", text)

    # Fix REV_FLOOR default value (was VOL_FLOOR=1.0)
    text = text.replace("REV_FLOOR = 1.0", "REV_FLOOR = 1e-5")
    if "REV_FLOOR = 1e-5" not in text:
        # after QARC_WIN line
        text = text.replace(
            "QARC_WIN = 24\n",
            "QARC_WIN = 24\nREV_FLOOR = 1e-5\n",
            1,
        )

    start = text.find("def quote_arrival_return_crosscorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_qarc_climax(")
    if c0 < 0:
        raise SystemExit("is_qarc_climax missing")
    c1 = text.find("\ndef assert_quote_arrival_return_crosscorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Crosscorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_qarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected qarc fade at j=4 sign=+1 got side={side} j={j}")
    if qarc_side(1, "QarcFade") != -1:
        raise RuntimeError("QarcFade must fade high quote-arrival-return-crosscorr regime")
    if qarc_side(1, "QarcWith") != 1:
        raise RuntimeError("QarcWith must follow high quote-arrival-return-crosscorr regime")
    if qarc_side(1, "QarcBoth") != -1:
        raise RuntimeError("QarcBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_qarc_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg qarc fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_qarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+qarc climax must fire")
    if not is_qarc_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-qarc climax must fire on |rho|")

    n = 200
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    base = 100.0
    half = 0.05

    # Revisions on +steps only (flat on -steps) → κ tracks signed r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        step = 0.5 if (i % 2) == 0 else 0.0  # flat bar → no revision
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.9
        bars_hi["tick_volume"][i] = 100.0  # volume irrelevant for κ

    rho_hi, _ = quote_arrival_return_crosscorr_series(
        bars_hi, win=QARC_WIN, rev_floor=REV_FLOOR
    )
    warm = QARC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("QARC before warm must be NaN")
    hi_abs = float(np.nanmean(np.abs(rho_hi[warm:])))
    if not (np.isfinite(hi_abs) and hi_abs >= 0.05):
        raise RuntimeError(f"QARC hi |rho| must be >0.05 got {hi_abs}")

    # Sparse revisions every 3rd +step
    bars_alt = np.zeros(n, dtype=dtype)
    level_alt = float(base)
    for i in range(n):
        step = 0.5 if (i % 2) == 0 and (i % 3) == 0 else 0.0
        level_alt = level_alt + step
        bars_alt["time"][i] = i
        bars_alt["open"][i] = level_alt
        bars_alt["high"][i] = level_alt + half
        bars_alt["low"][i] = level_alt - half
        bars_alt["close"][i] = level_alt + half * 0.9
        bars_alt["tick_volume"][i] = 100.0

    rho_alt, _ = quote_arrival_return_crosscorr_series(
        bars_alt, win=QARC_WIN, rev_floor=REV_FLOOR
    )
    lo = warm
    qarc_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    if float(np.max(np.abs(qarc_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("QARC must stay in [-1,1]")
    alt_m = float(np.nanmean(np.abs(rho_alt[warm:])))
    if not (np.isfinite(alt_m) and alt_m > 0.05):
        raise RuntimeError(f"QARC structured |rho| must be >0.05 got {alt_m}")

    from a6research.trade_arrival_return_crosscorr_htf_strats_v1 import (
        trade_arrival_return_crosscorr_series,
    )
    from a6research.trade_arrival_abs_return_crosscorr_htf_strats_v1 import (
        trade_arrival_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.unsigned_volume_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_return_crosscorr_series,
    )
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    # ≠ TARC: trade-flag path (V on/off) vs revision path (flat vs move)
    # On bars_hi, V always 100 → TARC λ flat → ρ≈0; QARC structured
    tarc_hi, _ = trade_arrival_return_crosscorr_series(
        bars_hi, win=24, vol_floor=1.0
    )
    qh = np.nan_to_num(rho_hi[lo:], nan=0.0)
    th = np.nan_to_num(tarc_hi[lo:], nan=0.0)
    if np.allclose(qh, th, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QARC path must not equal TARC on revision-vs-trade path")
    if float(np.nanmean(np.abs(tarc_hi[lo:]))) > 0.05:
        raise RuntimeError("TARC on always-trade path should be near-zero")
    if float(np.max(np.abs(qh - th))) < 0.05:
        raise RuntimeError("QARC must diverge from TARC")

    # ≠ QAR mean intensity: rate series ≠ |ρ| series
    qar_hi, _ = quote_arrival_rate_series(bars_hi, win=24, rev_floor=REV_FLOOR)
    qi = np.nan_to_num(qar_hi[lo:], nan=0.0)
    if np.allclose(qh, qi, rtol=1e-6, atol=1e-9):
        raise RuntimeError("QARC path must not equal QAR mean-rate path")
    if float(np.max(np.abs(qh - qi))) < 0.05:
        raise RuntimeError("QARC must diverge from QAR when |rho| vs mean-rate differ")

    # ≠ TAARC / UVRC / TAI
    taarc_hi, _ = trade_arrival_abs_return_crosscorr_series(
        bars_hi, win=24, vol_floor=1.0
    )
    uvrc_hi, _ = unsigned_volume_return_crosscorr_series(
        bars_hi, win=24, vol_floor=1.0
    )
    tai_hi, _ = trade_arrival_intensity_series(bars_hi, win=24, vol_floor=1.0)
    for name, ser in (
        ("TAARC", taarc_hi),
        ("UVRC", uvrc_hi),
        ("TAI", tai_hi),
    ):
        other = np.nan_to_num(ser[lo:], nan=0.0)
        if np.allclose(qh, other, rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QARC path must not equal {name} path")

    from a6research.unsigned_volume_autocorr_htf_strats_v1 import (
        unsigned_volume_autocorr_series,
    )
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )
    from a6research.trade_sign_autocorr_htf_strats_v1 import trade_sign_autocorr_series
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    for name, fn in (
        ("UVAC", unsigned_volume_autocorr_series),
        ("SVAC", signed_volume_autocorr_series),
        ("TSA", trade_sign_autocorr_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=1.0)
        if np.allclose(qarc_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"QARC path must not equal {name} path")

    ami = amihud_illiquidity(bars_alt, win=12)
    if np.allclose(qarc_alt_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("QARC path must not equal Amihud path")
'''

    g0 = text.find("def assert_quote_arrival_return_crosscorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quote_arrival_return_crosscorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"TARC_WIN"', '"QARC_WIN"')
    text = text.replace(
        '"trade_arrival_return_crosscorr_series"',
        '"quote_arrival_return_crosscorr_series"',
    )
    # strat params: rev_floor already from vol_floor rename; ensure series call uses rev_floor
    text = text.replace("qarc_win", "qarc_win")  # no-op keep

    if "rolling_mean_mag" not in text:
        raise SystemExit("rolling_mean_mag missing")
    if "REV_FLOOR" not in text:
        raise SystemExit("REV_FLOOR missing")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    OUT_SHIELD = "thick_edge___QARC_OUT___htf_2026_12_10"
    text = text.replace(
        "thick_edge_trade_arrival_return_crosscorr_htf_2026_12_10",
        OUT_SHIELD,
    )

    # UPSTREAM_UVRC -> UPSTREAM_TAARC pointing at TAARC evidence
    text = text.replace("UPSTREAM_UVRC", "UPSTREAM_TAARC")
    UP_TOKEN = "thick_edge___TAARC_UPSTREAM___htf_2026_12_10"
    idx_u = text.find("UPSTREAM_TAARC")
    if idx_u < 0:
        raise SystemExit("UPSTREAM_TAARC missing")
    chunk = text[idx_u : idx_u + 450]
    if "thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10" in chunk:
        chunk2 = chunk.replace(
            "thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10",
            UP_TOKEN,
            1,
        )
    else:
        raise SystemExit(f"UPSTREAM path not found: {chunk[:220]}")
    text = text[:idx_u] + chunk2 + text[idx_u + 450 :]

    text = text.replace(
        "trade_arrival_return_crosscorr_htf",
        "quote_arrival_return_crosscorr_htf",
    )
    text = text.replace(
        "trade-arrival-return-crosscorr-htf",
        "quote-arrival-return-crosscorr-htf",
    )
    text = text.replace(
        "trade-arrival-return-crosscorr",
        "quote-arrival-return-crosscorr",
    )
    text = text.replace(
        "TRADE_ARRIVAL_RETURN_CROSSCORR",
        "QUOTE_ARRIVAL_RETURN_CROSSCORR",
    )

    pairs = [
        ("THICK_EDGE_TARCHTF", "THICK_EDGE_QARCHTF"),
        ("THICK_EDGE_TARC", "THICK_EDGE_QARC"),
        ("H-TARC-", "H-QARC-"),
        ("TARCHTF", "QARCHTF"),
        ("tarc-", "qarc-"),
        ("is_tarc_passer", "is_qarc_passer"),
        ("TarcFade", "QarcFade"),
        ("TarcWith", "QarcWith"),
        ("TarcBoth", "QarcBoth"),
        ("tarc_win", "qarc_win"),
        ("TARC_WIN", "QARC_WIN"),
        ("vol_floor", "rev_floor"),
        ("VOL_FLOOR", "REV_FLOOR"),
        ("ortho_base_plus_tarc_admitted", "ortho_base_plus_qarc_admitted"),
        ("admitted trade-arrival-return-crosscorr",
         "admitted quote-arrival-return-crosscorr"),
        ("trade-arrival-return lag-1 crosscorr",
         "quote-arrival-return lag-1 crosscorr"),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace("REV_FLOOR = 1.0", "REV_FLOOR = 1e-5")
    # import constants from strats
    if "REV_FLOOR" not in text.split("from a6research.quote_arrival_return_crosscorr_htf_strats_v1")[1][:800]:
        text = text.replace(
            "QARC_WIN,",
            "QARC_WIN,\n    REV_FLOOR,",
            1,
        )

    text = text.replace(OUT_SHIELD, "thick_edge_quote_arrival_return_crosscorr_htf_2026_12_10")
    text = text.replace(
        UP_TOKEN,
        "thick_edge_trade_arrival_abs_return_crosscorr_htf_2026_12_10",
    )

    n0 = text.find("NEXT_FAMILY_NOTE = (")
    if n0 < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    n1 = text.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = text.find("\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        raise SystemExit("SYMBOLS after NEXT missing")
    text = text[:n0] + NEXT_NOTE + "\n" + text[n1:]

    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("after mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    text = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "quote-arrival-return-crosscorr-htf"',
        text,
        count=1,
    )
    text = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-revision-intensity-return-crosscorr-htf"',
        text,
        count=1,
    )

    if "not_trade_arrival_abs_return_crosscorr" not in text:
        text = text.replace(
            '"not_unsigned_volume_return_crosscorr": True,',
            '"not_trade_arrival_abs_return_crosscorr": True,\n'
            '            "trade_arrival_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_arrival_return_crosscorr": True,\n'
            '            "trade_arrival_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_arrival_rate": True,\n'
            '            "not_unsigned_volume_return_crosscorr": True,',
        )

    # TF specs: rev_floor instead of vol_floor in build
    text = text.replace('"vol_floor"', '"rev_floor"')

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: quote-arrival-return-crosscorr HTF (κ×r lag-1 crosscorr + ortho/AR)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.quote_arrival_return_crosscorr_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


if __name__ == "__main__":
    gen_strats()
    gen_v1()
    gen_runner()
    print("OK")

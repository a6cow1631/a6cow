"""One-shot: signed_volume_autocorr_htf_* -> unsigned_volume_autocorr_htf_*
(lag-1 autocorr of unsigned volume V; ≠ SVAC lag-1 autocorr of signed s).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_autocorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_autocorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "unsigned_volume_autocorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "unsigned_volume_autocorr_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_unsigned_volume_autocorr_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: unsigned-volume-autocorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-autocorr-htf — lag-1 *autocorr of signed volume s*
    (here = lag-1 *autocorr of unsigned volume V*; sign-blind).
  - ≠ trade-sign-autocorr-htf — lag-1 autocorr of sign(s).
  - ≠ signed-trade-arrival-intensity / signed-volume-arrival-intensity —
    rate / throughput means (here = *autocorr*).
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W
    (here = lag-1 autocorr of V, not mean rate).
  - ≠ trade-arrival-intensity — unsigned count rate.
  - ≠ signed-volume-persistence — same-sign run length.
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI / size-moments / LTS family / trade-duration / quote-timing /
    impact-share / Kyle / VPIN / paused / fake leverage / MEANREV_STAT /
    HIGHER_MOMENT_JUMP.
  - ≠ QUOTE_TIMING … TRADE_SIGN_AUTOCORR / SIGNED_VOLUME_AUTOCORR —
    exhausted; this is *unsigned-volume lag-1 autocorr*.

Mechanism (frozen before any cell result) — lag-1 autocorr of V
(≠ SVAC signed; ≠ TSA sign; ≠ VAI sum(V)/W; ≠ RVOL; ≠ return autocorr):
  - Per-bar unsigned volume V (FX-safe via tick_volume).
  - Rolling *centered* lag-1 sample autocorr over UVAC_WIN (a priori = 24):
      μ = mean(V); ρ = mean((V−μ)(V_lag−μ)) / mean((V−μ)²)
    Warm → NaN. Bounded ≈[−1,1]. Centered required because V≥0 makes
    uncentered C1/C0 always ≥0 (≠ SVAC which uses uncentered on signed s);
    ≠ VAI mean(V); ≠ RVOL single-bar thrust.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - UvacFade → −d; UvacWith → +d; UvacBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — unsigned-volume-autocorr-htf

Upstream: signed-volume-autocorr (SVAC lag-1 autocorr of s) 0/24
FAMILY_EXHAUSTED; quote-timing + trade-wait + size-mean + large-share +
size-moments + trade-count-rate + volume-throughput + signed-volume-
throughput + signed-count-rate + sign-autocorr + signed-vol-autocorr
exhausted; claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure. ENABLE=false; no gate relax.

Mechanism: centered lag-1 autocorr of unsigned volume V on tick_volume
bars; climax on |ρ| then fade -> UvacFade/With/Both.
Not SVAC lag-1 autocorr of signed s; not TSA lag-1 autocorr of sign(s);
not STAI/SVAI/VAI/TAI; not SVP; not TSK/TSS/TSD/TS; not LTS family;
not TD; not QD/QAR/TQR/QRI; not RVOL; not OFI; not return-autocorr;
not ITS/ICX/IAS/PTIS/TID; not Kyle/RHL/DR/QS/PIN/Amihud/VPIN;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after unsigned-volume-"
    "autocorr (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate + volume-throughput + signed-volume-"
    "throughput + signed-count-rate + sign-autocorr + signed-vol-autocorr + "
    "unsigned-vol-autocorr done): "
    "signed-volume-return-crosscorr-htf — "
    "lag-1 cross-correlation of signed volume s and mid returns "
    "(!= UVAC lag-1 autocorr of V; != SVAC lag-1 autocorr of s; "
    "!= TSA lag-1 autocorr of sign(s); != return-autocorr of prices; "
    "!= SVAI/VAI/TAI/STAI; != OFI; != Kyle; != Amihud |r|/V; "
    "!= RVOL; != ITS/ICX/IAS/PTIS/TID)"
)'''

MECH = '''"mechanism": (
            "unsigned-volume-autocorr "
            "(UVAC=lag-1 autocorr of unsigned volume V on tick_volume; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> UvacFade/With/Both); "
            "!= SVAC lag-1 autocorr of signed s; "
            "!= TSA lag-1 autocorr of sign(s); "
            "!= STAI signed count sum(sign(s))/W; "
            "!= SVAI signed volume sum(s)/W; "
            "!= VAI unsigned sum(V)/W throughput; "
            "!= TAI sum(trade_flag)/W count rate; "
            "!= SVP same-sign run length; "
            "!= TSK/TSS/TSD/TS size moments; "
            "!= LTS/SLTS/LTCS/SLTCS large-share; "
            "!= TD wait; != QD/QAR/TQR/QRI quote-timing; "
            "!= RVOL V/prior-mean thrust; "
            "!= OFI sum(s)/sum(V); "
            "!= return-autocorr of price returns; "
            "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
            "!= PIN/ES-RS/Amihud/VPIN; != absorption; != VDE; "
            "!= HIGHER_MOMENT_JUMP; != cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def unsigned_volume_autocorr_series(
    bars: np.ndarray,
    win: int = UVAC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 sample autocorr of unsigned volume V.

    Returns
    -------
    rho : lag-1 autocorr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("uvac win must be >= 4")

    vol = _volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; UVAC uses all bars' V
    # (zeros contribute 0). Sign-blind (≠ SVAC).
    _ = float(vol_floor)

    v = np.asarray(vol, dtype=np.float64)
    v = np.nan_to_num(v, nan=0.0)
    v = np.maximum(v, 0.0)

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        window = v[i - win + 1 : i + 1]
        # Centered lag-1 sample autocorr of unsigned volume
        # (uncentered C1/C0 is always ≥0 for V≥0 — useless for fade sign).
        mu = 0.0
        for k in range(len(window)):
            mu += float(window[k])
        mu /= float(len(window))
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k]) - mu
            b = float(window[k - 1]) - mu
            num += a * b
            den += a * a
            n_pairs += 1
        if n_pairs < 1 or den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
        if abs(r) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if r > 0 else -1
    return rho, shock_signs
'''

CLIMAX_FADE_BLOCK = '''
def is_uvac_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_uvac_fade(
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
        if not is_uvac_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_uvac_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def uvac_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "UvacWith":
        return d
    if mode == "UvacFade":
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

    pairs = [
        ('MODE_NAMES = ("SvacFade", "SvacWith", "SvacBoth")',
         'MODE_NAMES = ("UvacFade", "UvacWith", "UvacBoth")'),
        ("# Signed-volume lag-1 autocorr window / volume event floor.",
         "# Unsigned-volume lag-1 autocorr window / volume event floor."),
        ("signed_volume_autocorr_htf", "unsigned_volume_autocorr_htf"),
        ("signed_volume_autocorr_series", "unsigned_volume_autocorr_series"),
        ("assert_signed_volume_autocorr_htf_geometry",
         "assert_unsigned_volume_autocorr_htf_geometry"),
        ("register_signed_volume_autocorr_htf_runners",
         "register_unsigned_volume_autocorr_htf_runners"),
        ("strat_signed_volume_autocorr_htf",
         "strat_unsigned_volume_autocorr_htf"),
        ("is_svac_climax", "is_uvac_climax"),
        ("find_svac_fade", "find_uvac_fade"),
        ("svac_side", "uvac_side"),
        ('"SvacWith"', '"UvacWith"'),
        ('"SvacFade"', '"UvacFade"'),
        ('"SvacBoth"', '"UvacBoth"'),
        ("SvacFade", "UvacFade"),
        ("SvacWith", "UvacWith"),
        ("SvacBoth", "UvacBoth"),
        ("svac win", "uvac win"),
        ("svac_win", "uvac_win"),
        ('"SIGNED_VOLUME_AUTOCORR_HTF"',
         '"UNSIGNED_VOLUME_AUTOCORR_HTF"'),
        ('"signed_volume_autocorr_htf"',
         '"unsigned_volume_autocorr_htf"'),
        ("expected svac fade", "expected uvac fade"),
        ("svac climax", "uvac climax"),
        ("svac fade", "uvac fade"),
        ("high signed-volume-autocorr regime",
         "high unsigned-volume-autocorr regime"),
        ('reason="SIGNED_VOLUME_AUTOCORR_HTF"',
         'reason="UNSIGNED_VOLUME_AUTOCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])SVAC_WIN", "UVAC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])SVAC(?![A-Za-z_])", "UVAC", text)

    start = text.find("def unsigned_volume_autocorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    c0 = text.find("def is_uvac_climax(")
    if c0 < 0:
        raise SystemExit("is_uvac_climax missing")
    c1 = text.find("\ndef assert_unsigned_volume_autocorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    # Drop signed_volume_series import if unused — keep for geom ≠ SVAC checks
    new_geom = '''    # Autocorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_uvac_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected uvac fade at j=4 sign=+1 got side={side} j={j}")
    if uvac_side(1, "UvacFade") != -1:
        raise RuntimeError("UvacFade must fade high unsigned-volume-autocorr regime")
    if uvac_side(1, "UvacWith") != 1:
        raise RuntimeError("UvacWith must follow high unsigned-volume-autocorr regime")
    if uvac_side(1, "UvacBoth") != -1:
        raise RuntimeError("UvacBoth prefers fade")
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_uvac_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg uvac fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_uvac_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+uvac climax must fire")
    if not is_uvac_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-uvac climax must fire on |rho|")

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

    # Persistent high-volume blocks → strongly +ρ (unsigned volume persistence).
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # sign irrelevant for UVAC
        # long high-V runs of 8, then low-V runs of 8 → within W still high |ρ| of V
        block = (i // 8) % 2
        bars_hi["tick_volume"][i] = 2000.0 if block == 0 else 200.0

    rho_hi, _ = unsigned_volume_autocorr_series(
        bars_hi, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    warm = UVAC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("UVAC before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.3):
        raise RuntimeError(f"persistent unsigned-vol UVAC must be + got {hi_m}")

    # Strict alternating high/low volume → strongly negative ρ.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + half * 0.9
        bars_alt["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 50.0
    rho_alt, _ = unsigned_volume_autocorr_series(
        bars_alt, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(rho_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < -0.3):
        raise RuntimeError(f"alternating unsigned-vol UVAC must be - got {alt_m}")

    # Sparse / mostly zero → low |ρ| relative to persistent.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m
        if (i % 7) == 0:
            bars_lo["tick_volume"][i] = 800.0
        else:
            bars_lo["tick_volume"][i] = 0.0
    rho_lo, _ = unsigned_volume_autocorr_series(
        bars_lo, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rho_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.95 and lo_m >= 0.85:
        raise RuntimeError(
            f"sparse UVAC |rho| must not match persistent got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    uvac_v = np.nan_to_num(rho_hi[lo:], nan=0.0)
    uvac_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    uvac_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)

    # ≠ SVAC: alternating signs with constant V — SVAC≈−1, UVAC≈+1
    from a6research.signed_volume_autocorr_htf_strats_v1 import (
        signed_volume_autocorr_series,
    )

    bars_sign = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_sign["time"][i] = i
        bars_sign["open"][i] = m
        bars_sign["high"][i] = m + half
        bars_sign["low"][i] = m - half
        bars_sign["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_sign["tick_volume"][i] = 1000.0
    uvac_sign, _ = unsigned_volume_autocorr_series(
        bars_sign, win=UVAC_WIN, vol_floor=VOL_FLOOR
    )
    svac_sign, _ = signed_volume_autocorr_series(
        bars_sign, win=24, vol_floor=VOL_FLOOR
    )
    uvac_sign_v = np.nan_to_num(uvac_sign[lo:], nan=0.0)
    svac_sign_v = np.nan_to_num(svac_sign[lo:], nan=0.0)
    if np.allclose(uvac_sign_v, svac_sign_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal SVAC on alternating-sign constant-V")
    # Constant V → centered UVAC ≈ 0 (no volume variance); SVAC ≈ −1 on sign flips
    if float(np.nanmean(np.abs(uvac_sign[lo:]))) > 0.15:
        raise RuntimeError("UVAC on constant-V must be near 0")
    if float(np.nanmean(svac_sign[lo:])) >= -0.2:
        raise RuntimeError("SVAC on alternating signs must be strongly -")
    if float(np.max(np.abs(uvac_sign_v - svac_sign_v))) < 0.5:
        raise RuntimeError("UVAC must diverge strongly from SVAC on sign-flip path")

    # ≠ TSA
    from a6research.trade_sign_autocorr_htf_strats_v1 import (
        trade_sign_autocorr_series,
    )

    tsa_sign, _ = trade_sign_autocorr_series(bars_sign, win=24, vol_floor=VOL_FLOOR)
    tsa_sign_v = np.nan_to_num(tsa_sign[lo:], nan=0.0)
    if np.allclose(uvac_sign_v, tsa_sign_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal TSA path")

    # ≠ VAI unsigned throughput
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_hi, _ = volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    vai_hi_v = np.nan_to_num(vai_hi[lo:], nan=0.0)
    if np.allclose(uvac_v, vai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal VAI path")
    if float(np.max(np.abs(vai_hi_v))) < 50.0:
        raise RuntimeError("VAI on block path must be large volume-scale")
    if float(np.max(np.abs(uvac_v - vai_hi_v))) < 50.0:
        raise RuntimeError("UVAC must diverge from VAI by volume scale")

    # ≠ RVOL≈1 proxy
    rvol_proxy = np.ones(len(uvac_alt_v), dtype=np.float64)
    if np.allclose(uvac_alt_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC must not equal RVOL≈1 proxy")

    # ≠ SVAI / STAI / TAI / OFI on alt path
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    for name, fn in (
        ("SVAI", signed_volume_arrival_intensity_series),
        ("STAI", signed_trade_arrival_intensity_series),
        ("TAI", trade_arrival_intensity_series),
    ):
        other, _ = fn(bars_alt, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(uvac_alt_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"UVAC path must not equal {name} path")

    s_a, v_a = _sv(bars_alt)
    ofi_a = rolling_ofi_ratio(s_a, v_a, win=24)
    if np.allclose(uvac_alt_v, np.nan_to_num(ofi_a[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC path must not equal OFI path")

    if float(np.max(np.abs(uvac_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("UVAC must stay in [-1,1]")

    # ≠ return autocorr
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - UVAC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(uvac_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("UVAC must not equal price-return autocorr path")
'''

    g0 = text.find("def assert_unsigned_volume_autocorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_unsigned_volume_autocorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"SVAC_WIN"', '"UVAC_WIN"')
    text = text.replace(
        '"signed_volume_autocorr_series"',
        '"unsigned_volume_autocorr_series"',
    )
    text = text.replace("svac_win", "uvac_win")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    # Order matters: "unsigned" contains substring "signed".
    # 1) NEXT → crosscorr (source NEXT is unsigned-volume-autocorr).
    # 2) OUT_DIR signed→unsigned first (source OUT is signed-volume-autocorr).
    # 3) UPSTREAM trade_sign→signed-volume (must stay signed; do after OUT).
    text = text.replace(
        "NEXT_FAMILY = \"unsigned-volume-autocorr-htf\"",
        "NEXT_FAMILY = \"signed-volume-return-crosscorr-htf\"",
    )
    text = text.replace(
        "thick_edge_signed_volume_autocorr_htf_2026_12_10",
        "thick_edge_unsigned_volume_autocorr_htf_2026_12_10",
    )
    text = text.replace(
        "thick_edge_trade_sign_autocorr_htf_2026_12_10",
        "thick_edge_signed_volume_autocorr_htf_2026_12_10",
    )
    text = text.replace("UPSTREAM_TSA", "UPSTREAM_SVAC")
    UPSTREAM_TOKEN = "thick_edge___SVAC_UPSTREAM___htf_2026_12_10"
    # Only the UPSTREAM path should remain signed-volume; shield it.
    text = text.replace(
        "UPSTREAM_SVAC = (\n    REPO_ROOT\n    / \"research\"\n    / \"evidence\"\n    / \"thick_edge_signed_volume_autocorr_htf_2026_12_10\"\n)",
        "UPSTREAM_SVAC = (\n    REPO_ROOT\n    / \"research\"\n    / \"evidence\"\n    / \"" + UPSTREAM_TOKEN + "\"\n)",
    )
    if UPSTREAM_TOKEN not in text:
        # Fallback: shield any remaining signed evidence dir under UPSTREAM_SVAC vicinity
        text = text.replace(
            'UPSTREAM_SVAC',
            'UPSTREAM_SVAC',
        )
        # Shield by replacing the first signed path after UPSTREAM_SVAC rename
        idx_u = text.find("UPSTREAM_SVAC")
        if idx_u >= 0:
            chunk = text[idx_u: idx_u + 400]
            if "thick_edge_signed_volume_autocorr_htf_2026_12_10" in chunk:
                text = (
                    text[:idx_u]
                    + chunk.replace(
                        "thick_edge_signed_volume_autocorr_htf_2026_12_10",
                        UPSTREAM_TOKEN,
                        1,
                    )
                    + text[idx_u + 400 :]
                )

    def _safe_signed_to_unsigned(s: str) -> str:
        # Replace family name tokens, but never:
        # - already-unsigned names
        # - not_signed_* exhaustion flags
        # - signed_volume_autocorr_exhausted_honored
        def _sub_hyphen(m: re.Match) -> str:
            return "unsigned-volume-autocorr" + m.group(1)

        def _sub_under(m: re.Match) -> str:
            return "unsigned_volume_autocorr" + m.group(1)

        s = re.sub(
            r"(?<!un)signed-volume-autocorr(-htf)?",
            lambda m: "unsigned-volume-autocorr" + (m.group(1) or ""),
            s,
        )
        s = re.sub(
            r"(?<!un)signed_volume_autocorr(_htf)?",
            lambda m: "unsigned_volume_autocorr" + (m.group(1) or ""),
            s,
        )
        # Restore exhaustion flags if mangled by the above
        s = s.replace(
            "not_unsigned_volume_autocorr",
            "not_signed_volume_autocorr",
        )
        s = s.replace(
            "unsigned_volume_autocorr_exhausted_honored",
            "signed_volume_autocorr_exhausted_honored",
        )
        return s

    text = _safe_signed_to_unsigned(text)

    pairs = [
        ("SIGNED_VOLUME_AUTOCORR", "UNSIGNED_VOLUME_AUTOCORR"),
        ("THICK_EDGE_SVACHTF", "THICK_EDGE_UVACHTF"),
        ("THICK_EDGE_SVAC", "THICK_EDGE_UVAC"),
        ("H-SVAC-", "H-UVAC-"),
        ("SVACHTF", "UVACHTF"),
        ("svac-", "uvac-"),
        ("is_svac_passer", "is_uvac_passer"),
        ("SvacFade", "UvacFade"),
        ("SvacWith", "UvacWith"),
        ("SvacBoth", "UvacBoth"),
        ("svac_win", "uvac_win"),
        ("SVAC_WIN", "UVAC_WIN"),
        ("register_signed_volume_autocorr_htf_runners",
         "register_unsigned_volume_autocorr_htf_runners"),
        ("assert_signed_volume_autocorr_htf_geometry",
         "assert_unsigned_volume_autocorr_htf_geometry"),
        ("from a6research.signed_volume_autocorr_htf_strats_v1",
         "from a6research.unsigned_volume_autocorr_htf_strats_v1"),
        ("ortho_base_plus_svac_admitted", "ortho_base_plus_uvac_admitted"),
        ("admitted signed-volume-autocorr",
         "admitted unsigned-volume-autocorr"),
        ("signed-volume lag-1 autocorr",
         "unsigned-volume lag-1 autocorr"),
        ("≠ TSA sign autocorr; ≠ STAI signed count; ≠ SVAI signed vol; ≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio",
         "≠ SVAC signed autocorr; ≠ TSA sign autocorr; ≠ STAI; ≠ SVAI; ≠ VAI throughput; ≠ TAI; ≠ OFI"),
        ('"not_trade_sign_autocorr": True,',
         '"not_trade_sign_autocorr": True,\n'
         '            "not_signed_volume_autocorr": True,\n'
         '            "signed_volume_autocorr_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)
    text = text.replace(
        UPSTREAM_TOKEN,
        "thick_edge_signed_volume_autocorr_htf_2026_12_10",
    )
    # Cleanup any mangled leftovers from prior bad gens
    text = text.replace("unununsigned", "unsigned")
    text = text.replace("ununsigned", "unsigned")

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

    text = text.replace("族 signed-volume-autocorr-htf",
                        "族 unsigned-volume-autocorr-htf")
    text = text.replace(
        "signed-volume lag-1 autocorr climax→fade",
        "unsigned-volume lag-1 autocorr climax→fade",
    )
    if text.count("not_signed_volume_autocorr") == 0:
        text = text.replace(
            '"not_trade_sign_autocorr": True,',
            '"not_signed_volume_autocorr": True,\n'
            '            "signed_volume_autocorr_exhausted_honored": True,\n'
            '            "not_trade_sign_autocorr": True,',
        )

    text = text.replace(
        "# A priori session for stacking (signed-volume-autocorr fade often clusters in London liquidity).",
        "# A priori session for stacking (unsigned-volume-autocorr fade often clusters in London liquidity).",
    )
    # Final safety: NEXT must be crosscorr, FAMILY must be unsigned
    if 'NEXT_FAMILY = "signed-volume-return-crosscorr-htf"' not in text:
        text = re.sub(
            r'NEXT_FAMILY = "[^"]+"',
            'NEXT_FAMILY = "signed-volume-return-crosscorr-htf"',
            text,
            count=1,
        )
    if 'FAMILY = "unsigned-volume-autocorr-htf"' not in text:
        text = re.sub(
            r'FAMILY = "[^"]+"',
            'FAMILY = "unsigned-volume-autocorr-htf"',
            text,
            count=1,
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: unsigned-volume-autocorr HTF (lag-1 unsigned-vol autocorr + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.unsigned_volume_autocorr_htf_v1 import main  # noqa: E402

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

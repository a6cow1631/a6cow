"""Patch TLC compute to use lower_wick/rng (mid-low/rng is always 0.5)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
p = ROOT / "lib/a6research/tick_low_coherence_htf_strats_v1.py"
s = p.read_text(encoding="utf-8")

old = re.search(
    r"def compute_tlc_z_level\(.*?\n    return tlc_z, tlc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tlc_z_level(
    bars: np.ndarray,
    look: int,
    tlc_eps: float = TLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).

    tlc_z=z(signed_corr); level=mean(abs(corr)).
    ≠ TOC; ≠ TMC; ≠ TSB; ≠ LTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    lower_wick = np.minimum(open_, close) - low
    wick_share = lower_wick / np.where(rng > float(tlc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = wick_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tlc_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(tlc_eps):
            continue
        xx = xx / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tlc_eps) or sy <= float(tlc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tlc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    tlc_z = rolling_zscore(signed_corr, look)
    tlc_level = rolling_mean(abs_corr, look)
    return tlc_z, tlc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_coherence_htf)",
    s,
    re.S,
)
if not m:
    raise SystemExit("assert missing")

new_assert = '''def assert_tick_low_coherence_htf_geometry() -> None:
    """Tick-low-coherence Clear/Fail."""
    rng = np.random.default_rng(955)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # tick intensity tracks lower-wick share
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        body = close[i]
        high[i] = body + 0.01
        low[i] = body - scale
        op[i] = body - 0.005
        tv[i] = 40.0 + 140.0 * (scale / 0.07)
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    tlc_z, tlc_level = compute_tlc_z_level(bars, 24)
    if not np.any(np.isfinite(tlc_level)):
        raise RuntimeError("tlc_level must produce finite values")
    if not np.any(np.isfinite(tlc_z)):
        raise RuntimeError("tlc_z must produce finite values")
    if not is_tlc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |tlc_z|>=Z_HI and level>=TLC_FLOOR")
    if is_tlc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny tlc_level must not arm (floor gate)")
    if is_tlc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |tlc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tlc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tlc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tlc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tlc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("tlc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLC_MIN_H1 != 2 or TLC_MIN_H4 != 1:
        raise RuntimeError("tlc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TlcFail", "TlcClear", "TlcBoth"):
        raise RuntimeError("modes must stay TlcFail/TlcClear/TlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
s = s[: m.start()] + new_assert + s[m.end() :]
s = s.replace(
    "Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), (mid−low)/rng).",
    "Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).",
)
p.write_text(s, encoding="utf-8")

# patch generator compute block too
g = ROOT / "lib/a6research/scripts/_gen_tlc_from_bhr.py"
gs = g.read_text(encoding="utf-8")
gs = gs.replace(
    "Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), (mid−low)/rng).",
    "Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).",
)
gs = gs.replace(
    "mid = 0.5 * (high + low)\n    rng = high - low\n"
    "    low_share = (mid - low) / np.where(rng > float(tlc_eps), rng, np.nan)",
    "open_ = np.asarray(bars[\"open\"], dtype=np.float64)\n"
    "    rng = high - low\n"
    "    lower_wick = np.minimum(open_, close) - low\n"
    "    wick_share = lower_wick / np.where(rng > float(tlc_eps), rng, np.nan)",
)
gs = gs.replace("y = low_share[j0 : i + 1]", "y = wick_share[j0 : i + 1]")
gs = gs.replace(
    "& (x > float(tlc_eps))\n        )",
    "& (x > float(tlc_eps))\n"
    "            & (y >= 0.0)\n"
    "        )",
)
# fix assert fixture in gen
gs = gs.replace(
    """    for i in range(170, 230):
        # tick intensity tracks lower-half share
        scale = 0.01 + 0.05 * ((i - 170) % 6) / 5.0
        mid_i = close[i - 1]
        high[i] = mid_i + 0.3 * scale
        low[i] = mid_i - scale
        close[i] = mid_i - 0.2 * scale
        tv[i] = 40.0 + 140.0 * (scale / 0.06)""",
    """    for i in range(170, 230):
        # tick intensity tracks lower-wick share
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        body = close[i]
        high[i] = body + 0.01
        low[i] = body - scale
        op[i] = body - 0.005
        tv[i] = 40.0 + 140.0 * (scale / 0.07)""",
)
g.write_text(gs, encoding="utf-8")
print("patched tlc + gen")

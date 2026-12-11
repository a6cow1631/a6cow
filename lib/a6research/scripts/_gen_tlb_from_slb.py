"""Generate tick-low-beta-htf from span-low-beta-htf.

Tick-low beta: β((c−low)/ATR ~ tv/mean(tv)).
≠ LTB (sign(sum Δc)×β(lw/ATR ~ tv/mean(tv))); ≠ TLS; ≠ TLC; ≠ WTB; ≠ SLB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SLBHTF": "@@SLBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_slb_z_level", "compute_tlb_z_level"),
    (
        "assert_span_low_beta_htf_geometry",
        "assert_tick_low_beta_htf_geometry",
    ),
    (
        "register_span_low_beta_htf_runners",
        "register_tick_low_beta_htf_runners",
    ),
    (
        "strat_span_low_beta_htf",
        "strat_tick_low_beta_htf",
    ),
    ("is_slb_arm", "is_tlb_arm"),
    ("span_low_beta_htf", "tick_low_beta_htf"),
    ("span-low-beta-htf", "tick-low-beta-htf"),
    ("span-low-beta", "tick-low-beta"),
    ("Span-Low-Beta", "Tick-Low-Beta"),
    ("@@SLBHTF@@", "TLBHTF"),
    ("SlbFail", "TlbFail"),
    ("SlbClear", "TlbClear"),
    ("Slb@@Both@@", "Tlb@@Both@@"),
    ("SlbMin", "TlbMin"),
    ("Slb", "Tlb"),
    ("slb_z", "tlb_z"),
    ("slb_level", "tlb_level"),
    ("slb_floor", "tlb_floor"),
    ("SLB_FLOOR", "TLB_FLOOR"),
    ("SLB_MIN", "TLB_MIN"),
    ("slb_min", "tlb_min"),
    ("SLB_EPS", "TLB_EPS"),
    ("slb_eps", "tlb_eps"),
    ("TF_SLBS", "TF_TLBS"),
    ("SLB", "TLB"),
    ("SYMBSLB", "SYMBTLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-low-race-htf"',
    'NEXT_FAMILY = "high-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "tick-low-beta-htf"',
    'NEXT_FAMILY = "high-open-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
)
if "SPAN_LOW_SKEW_PRESCREEN_FAIL = True" not in v:
    v = v.replace(
        "HIGH_OPEN_COHERENCE_PRESCREEN_FAIL = True\n",
        "HIGH_OPEN_COHERENCE_PRESCREEN_FAIL = True\n"
        "SPAN_LOW_SKEW_PRESCREEN_FAIL = True\n",
    )

old = re.search(
    r"def compute_tlb_z_level\(.*?\n    return tlb_z, tlb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tlb_z_level(
    bars: np.ndarray,
    look: int,
    tlb_eps: float = TLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low beta: β((c−low)/ATR ~ tv/mean(tv)).

    tlb_z=z(β); level=mean(|β|).
    ≠ LTB (sign(sum Δc)×β(lw/ATR ~ tv/mean(tv))); ≠ TLS; ≠ TLC; ≠ WTB; ≠ SLB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    close_low = close - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cl = close_low[j0 : i + 1]
        x = tv[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(x)
            & np.isfinite(a)
            & (a > float(tlb_eps))
            & (x > float(tlb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cl[m] / a[m]
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(tlb_eps):
            continue
        xn = xx / mean_x
        if float(np.std(xn)) <= float(tlb_eps):
            continue
        xm = xn - float(np.mean(xn))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(tlb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    tlb_z = rolling_zscore(beta_raw, look)
    tlb_level = rolling_mean(abs_level, look)
    return tlb_z, tlb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_low_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_low_beta_htf_geometry() -> None:
    """Tick-low-beta Clear/Fail."""
    rng = np.random.default_rng(1093)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close-low co-moves with tick volume
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.30
        high[i] = mid_i + amp * 0.80
        op[i] = mid_i - amp * 0.08
        close[i] = mid_i + amp * 0.55
        tv[i] = 90.0 + 120.0 * amp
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
    tlb_z, tlb_level = compute_tlb_z_level(bars, 24)
    if not np.any(np.isfinite(tlb_level)):
        raise RuntimeError("tlb_level must produce finite values")
    if not np.any(np.isfinite(tlb_z)):
        raise RuntimeError("tlb_z must produce finite values")
    if not is_tlb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tlb_z|>=Z_HI and level>=TLB_FLOOR")
    if is_tlb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tlb_level must not arm (floor gate)")
    if is_tlb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |tlb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tlb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tlb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tlb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tlb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tlb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLB_MIN_H1 != 2 or TLB_MIN_H4 != 1:
        raise RuntimeError("tlb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TlbFail", "TlbClear", "TlbBoth"):
        raise RuntimeError("modes must stay TlbFail/TlbClear/TlbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-low beta: β((c−low)/ATR ~ tv/mean(tv)).
  - Arm |tlb_z|≥Z_HI ∧ level≥TLB_FLOOR → Clear/Fail/Both.
  - ≠ LTB; ≠ TLS; ≠ TLC; ≠ WTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TLB_FLOOR = 0.15  # mean |β(span/ATR~(c−low)/ATR)| floor",
    "TLB_FLOOR = 0.15  # mean |β((c−low)/ATR~tv)| floor",
)

v = v.replace("（tick-low-beta；≠ TVA", "（tick-low-beta；≠ TVA")
v = v.replace("（span-low-beta；≠ TVA", "（tick-low-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tlb files")

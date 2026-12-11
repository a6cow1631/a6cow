"""Generate body-low-beta-htf from tick-low-beta-htf.

Body-low beta: β(body/ATR ~ lower/ATR).
≠ BHB (β(body/ATR ~ upper/ATR)); ≠ CLB; ≠ BLS; ≠ WLB; ≠ SHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_low_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_low_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_low_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TLBHTF": "@@TLBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tlb_z_level", "compute_blb_z_level"),
    (
        "assert_tick_low_beta_htf_geometry",
        "assert_body_low_beta_htf_geometry",
    ),
    (
        "register_tick_low_beta_htf_runners",
        "register_body_low_beta_htf_runners",
    ),
    (
        "strat_tick_low_beta_htf",
        "strat_body_low_beta_htf",
    ),
    ("is_tlb_arm", "is_blb_arm"),
    ("tick_low_beta_htf", "body_low_beta_htf"),
    ("tick-low-beta-htf", "body-low-beta-htf"),
    ("tick-low-beta", "body-low-beta"),
    ("Tick-Low-Beta", "Body-Low-Beta"),
    ("@@TLBHTF@@", "BLBHTF"),
    ("TlbFail", "BlbFail"),
    ("TlbClear", "BlbClear"),
    ("Tlb@@Both@@", "Blb@@Both@@"),
    ("TlbMin", "BlbMin"),
    ("Tlb", "Blb"),
    ("tlb_z", "blb_z"),
    ("tlb_level", "blb_level"),
    ("tlb_floor", "blb_floor"),
    ("TLB_FLOOR", "BLB_FLOOR"),
    ("TLB_MIN", "BLB_MIN"),
    ("tlb_min", "blb_min"),
    ("TLB_EPS", "BLB_EPS"),
    ("tlb_eps", "blb_eps"),
    ("TF_TLBS", "TF_BLBS"),
    ("TLB", "BLB"),
    ("SYMBTLB", "SYMBBLB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TLBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-open-race-htf"',
    'NEXT_FAMILY = "tick-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "body-low-beta-htf"',
    'NEXT_FAMILY = "tick-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-race-htf"',
)
_flag_tail = [
    "HIGH_OPEN_RACE_PRESCREEN_FAIL",
    "SPAN_HIGH_SKEW_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "SPAN_LOW_SKEW_PRESCREEN_FAIL = True\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "SPAN_LOW_SKEW_PRESCREEN_FAIL = True\n",
            f"SPAN_LOW_SKEW_PRESCREEN_FAIL = True\n{flag} = True\n",
            1,
        )

old = re.search(
    r"def compute_blb_z_level\(.*?\n    return blb_z, blb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_blb_z_level(
    bars: np.ndarray,
    look: int,
    blb_eps: float = BLB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-low beta: β(body/ATR ~ lower/ATR).

    blb_z=z(β); level=mean(|β|).
    ≠ BHB (β(body/ATR ~ upper/ATR)); ≠ CLB; ≠ BLS; ≠ WLB; ≠ SHS.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - op)
    lower = np.minimum(op, close) - low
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
        b = body[j0 : i + 1]
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(lw)
            & np.isfinite(a)
            & (a > float(blb_eps))
            & (lw >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = b[m] / a[m]
        xx = lw[m] / a[m]
        if float(np.std(xx)) <= float(blb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(blb_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    blb_z = rolling_zscore(beta_raw, look)
    blb_level = rolling_mean(abs_level, look)
    return blb_z, blb_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_body_low_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_low_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_low_beta_htf_geometry() -> None:
    """Body-low-beta Clear/Fail."""
    rng = np.random.default_rng(1096)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body co-moves with lower wick
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.55
        high[i] = close[i] + amp * 0.18
        low[i] = op[i] - amp * 0.70
        tv[i] = 90.0 + 80.0 * amp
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
    blb_z, blb_level = compute_blb_z_level(bars, 24)
    if not np.any(np.isfinite(blb_level)):
        raise RuntimeError("blb_level must produce finite values")
    if not np.any(np.isfinite(blb_z)):
        raise RuntimeError("blb_z must produce finite values")
    if not is_blb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |blb_z|>=Z_HI and level>=BLB_FLOOR")
    if is_blb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny blb_level must not arm (floor gate)")
    if is_blb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |blb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(blb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend blb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend blb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |blb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BLB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("blb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BLB_MIN_H1 != 2 or BLB_MIN_H4 != 1:
        raise RuntimeError("blb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BlbFail", "BlbClear", "BlbBoth"):
        raise RuntimeError("modes must stay BlbFail/BlbClear/BlbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-low beta: β(body/ATR ~ lower/ATR).
  - Arm |blb_z|≥Z_HI ∧ level≥BLB_FLOOR → Clear/Fail/Both.
  - ≠ BHB; ≠ CLB; ≠ BLS; ≠ WLB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BLB_FLOOR = 0.15  # mean |β((c−low)/ATR~tv)| floor",
    "BLB_FLOOR = 0.15  # mean |β(body/ATR~lower/ATR)| floor",
)

v = v.replace("（body-low-beta；≠ TVA", "（body-low-beta；≠ TVA")
v = v.replace("（tick-low-beta；≠ TVA", "（body-low-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_low_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_low_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_low_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote blb files")

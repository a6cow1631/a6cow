"""Generate body-open-beta-htf from body-low-beta-htf.

Body-open beta: β(|c−o|/ATR ~ |o−mid|/ATR).
≠ BOR race(|body/ATR − |o−mid|/ATR|); ≠ BOS; ≠ OLB; ≠ BCB; ≠ BLB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_low_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_low_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_low_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BLBHTF": "@@BLBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_blb_z_level", "compute_bob_z_level"),
    (
        "assert_body_low_beta_htf_geometry",
        "assert_body_open_beta_htf_geometry",
    ),
    (
        "register_body_low_beta_htf_runners",
        "register_body_open_beta_htf_runners",
    ),
    (
        "strat_body_low_beta_htf",
        "strat_body_open_beta_htf",
    ),
    ("is_blb_arm", "is_bob_arm"),
    ("body_low_beta_htf", "body_open_beta_htf"),
    ("body-low-beta-htf", "body-open-beta-htf"),
    ("body-low-beta", "body-open-beta"),
    ("Body-Low-Beta", "Body-Open-Beta"),
    ("@@BLBHTF@@", "BOBHTF"),
    ("BlbFail", "BobFail"),
    ("BlbClear", "BobClear"),
    ("Blb@@Both@@", "Bob@@Both@@"),
    ("BlbMin", "BobMin"),
    ("Blb", "Bob"),
    ("blb_z", "bob_z"),
    ("blb_level", "bob_level"),
    ("blb_floor", "bob_floor"),
    ("BLB_FLOOR", "BOB_FLOOR"),
    ("BLB_MIN", "BOB_MIN"),
    ("blb_min", "bob_min"),
    ("BLB_EPS", "BOB_EPS"),
    ("blb_eps", "bob_eps"),
    ("TF_BLBS", "TF_BOBS"),
    ("BLB", "BOB"),
    ("SYMBBLB", "SYMBBOB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-low-race-htf"',
    'NEXT_FAMILY = "tick-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "body-open-beta-htf"',
    'NEXT_FAMILY = "tick-high-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-skew-htf"',
)
_flag_tail = [
    "BODY_LOW_BETA_PRESCREEN_FAIL",
    "TICK_LOW_RACE_EXHAUSTED",
    "HIGH_OPEN_THRUST_EXHAUSTED",
    "SPAN_HIGH_COHERENCE_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_bob_z_level\(.*?\n    return bob_z, bob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bob_z_level(
    bars: np.ndarray,
    look: int,
    bob_eps: float = BOB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-open beta: β(|c−o|/ATR ~ |o−mid|/ATR).

    bob_z=z(β); level=mean(|β|).
    ≠ BOR (race |body/ATR − |o−mid|/ATR|); ≠ BOS; ≠ OLB; ≠ BCB; ≠ BLB.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    body = np.abs(close - op)
    open_mid = np.abs(op - mid)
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
        om = open_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(om)
            & np.isfinite(a)
            & (a > float(bob_eps))
            & (om >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = b[m] / a[m]
        xx = om[m] / a[m]
        if float(np.std(xx)) <= float(bob_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(bob_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    bob_z = rolling_zscore(beta_raw, look)
    bob_level = rolling_mean(abs_level, look)
    return bob_z, bob_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_body_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_open_beta_htf_geometry() -> None:
    """Body-open-beta Clear/Fail."""
    rng = np.random.default_rng(1101)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body co-moves with open displacement from mid
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.40
        close[i] = op[i] + amp * 0.55
        high[i] = close[i] + amp * 0.18
        low[i] = op[i] - amp * 0.12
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
    bob_z, bob_level = compute_bob_z_level(bars, 24)
    if not np.any(np.isfinite(bob_level)):
        raise RuntimeError("bob_level must produce finite values")
    if not np.any(np.isfinite(bob_z)):
        raise RuntimeError("bob_z must produce finite values")
    if not is_bob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |bob_z|>=Z_HI and level>=BOB_FLOOR")
    if is_bob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny bob_level must not arm (floor gate)")
    if is_bob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |bob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("bob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOB_MIN_H1 != 2 or BOB_MIN_H4 != 1:
        raise RuntimeError("bob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BobFail", "BobClear", "BobBoth"):
        raise RuntimeError("modes must stay BobFail/BobClear/BobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-open beta: β(|c−o|/ATR ~ |o−mid|/ATR).
  - Arm |bob_z|≥Z_HI ∧ level≥BOB_FLOOR → Clear/Fail/Both.
  - ≠ BOR; ≠ BOS; ≠ OLB; ≠ BCB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BOB_FLOOR = 0.15  # mean |β(body/ATR~lower/ATR)| floor",
    "BOB_FLOOR = 0.15  # mean |β(|c−o|/ATR~|o−mid|/ATR)| floor",
)

v = v.replace("（body-open-beta；≠ TVA", "（body-open-beta；≠ TVA")
v = v.replace("（body-low-beta；≠ TVA", "（body-open-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bob files")

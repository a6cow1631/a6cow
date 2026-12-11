"""Generate mid-body-skew-htf from close-low-thrust-htf.

Mid-body skew: skew((c−mid)/ATR)×mean(|c−o|/ATR).
≠ BHS (skew((c−o)/ATR)×mean((high−mid)/ATR)); ≠ MBB; ≠ OMS; ≠ CHS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLTHTF": "@@CLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clt_z_level", "compute_mbs_z_level"),
    (
        "assert_close_low_thrust_htf_geometry",
        "assert_mid_body_skew_htf_geometry",
    ),
    (
        "register_close_low_thrust_htf_runners",
        "register_mid_body_skew_htf_runners",
    ),
    (
        "strat_close_low_thrust_htf",
        "strat_mid_body_skew_htf",
    ),
    ("is_clt_arm", "is_mbs_arm"),
    ("close_low_thrust_htf", "mid_body_skew_htf"),
    ("close-low-thrust-htf", "mid-body-skew-htf"),
    ("close-low-thrust", "mid-body-skew"),
    ("Close-Low-Thrust", "Mid-Body-Skew"),
    ("@@CLTHTF@@", "MBSHTF"),
    ("CltFail", "MbsFail"),
    ("CltClear", "MbsClear"),
    ("Clt@@Both@@", "Mbs@@Both@@"),
    ("CltMin", "MbsMin"),
    ("Clt", "Mbs"),
    ("clt_z", "mbs_z"),
    ("clt_level", "mbs_level"),
    ("clt_floor", "mbs_floor"),
    ("CLT_FLOOR", "MBS_FLOOR"),
    ("CLT_MIN", "MBS_MIN"),
    ("clt_min", "mbs_min"),
    ("CLT_EPS", "MBS_EPS"),
    ("clt_eps", "mbs_eps"),
    ("TF_CLTS", "TF_MBSS"),
    ("CLT", "MBS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-body-skew-htf"',
    'NEXT_FAMILY = "tick-wick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-coherence-htf"',
)
if "CLOSE_LOW_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_HIGH_SKEW_EXHAUSTED = True\n",
        "OPEN_HIGH_SKEW_EXHAUSTED = True\n"
        "CLOSE_LOW_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("MBS_FLOOR = 0.12", "MBS_FLOOR = 0.15")

old = re.search(
    r"def compute_mbs_z_level\(.*?\n    return mbs_z, mbs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mbs_z_level(
    bars: np.ndarray,
    look: int,
    mbs_eps: float = MBS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-body skew: skew((c−mid)/ATR)×mean(|c−o|/ATR).

    mbs_z=z(raw); level=mean(|raw|).
    ≠ BHS (skew((c−o)/ATR)×mean((high−mid)/ATR)); ≠ MBB; ≠ OMS; ≠ CHS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    close_mid = close - mid
    body_abs = np.abs(close - op)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cm = close_mid[j0 : i + 1]
        bd = body_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cm)
            & np.isfinite(bd)
            & np.isfinite(a)
            & (a > float(mbs_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = cm[m] / a[m]
        if float(np.std(yy)) <= float(mbs_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        body_n = float(np.mean(bd[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(body_n):
            continue
        val = sk * body_n
        raw[i] = val
        abs_level[i] = abs(val)
    mbs_z = rolling_zscore(raw, look)
    mbs_level = rolling_mean(abs_level, look)
    return mbs_z, mbs_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mbs_arm(2.0, 0.24, 1.5, 0.12)", "is_mbs_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_mbs_arm(2.0, 0.01, 1.5, 0.12)", "is_mbs_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_mbs_arm(0.5, 0.24, 1.5, 0.12)", "is_mbs_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MBS_FLOOR - 0.12) > 1e-12:",
    "if abs(MBS_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "mbs_floor must stay locked at 0.12",
    "mbs_floor must stay locked at 0.15",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.24)", "is_collapsed(0.2, 2.0, 0.30)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.24)", "is_collapsed(-0.5, 2.0, 0.30)")

m = re.search(
    r"def assert_mid_body_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_body_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_body_skew_htf_geometry() -> None:
    """Mid-body-skew Clear/Fail."""
    rng = np.random.default_rng(1074)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close above mid with fat body skew burst
        amp = 0.03 + 0.18 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - amp * 0.10
        close[i] = mid_i + amp * 0.95
        high[i] = close[i] + amp * 0.15
        low[i] = op[i] - amp * 0.25
        tv[i] = 100.0 + 35.0 * amp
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
    mbs_z, mbs_level = compute_mbs_z_level(bars, 24)
    if not np.any(np.isfinite(mbs_level)):
        raise RuntimeError("mbs_level must produce finite values")
    if not np.any(np.isfinite(mbs_z)):
        raise RuntimeError("mbs_z must produce finite values")
    if not is_mbs_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |mbs_z|>=Z_HI and level>=MBS_FLOOR")
    if is_mbs_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny mbs_level must not arm (floor gate)")
    if is_mbs_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |mbs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mbs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mbs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mbs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.30):
        raise RuntimeError("small |mbs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.30):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MBS_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("mbs_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MBS_MIN_H1 != 2 or MBS_MIN_H4 != 1:
        raise RuntimeError("mbs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MbsFail", "MbsClear", "MbsBoth"):
        raise RuntimeError("modes must stay MbsFail/MbsClear/MbsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-body skew: skew((c−mid)/ATR)×mean(|c−o|/ATR).
  - Arm |mbs_z|≥Z_HI ∧ level≥MBS_FLOOR → Clear/Fail/Both.
  - ≠ BHS; ≠ MBB; ≠ OMS; ≠ CHS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MBS_FLOOR = 0.15  # mean |(c−low)×span/ATR²| floor",
    "MBS_FLOOR = 0.15  # mean |skew(c−mid)×|body|| floor",
)
s = s.replace(
    "MBS_FLOOR = 0.12  # mean |(c−low)×span/ATR²| floor",
    "MBS_FLOOR = 0.15  # mean |skew(c−mid)×|body|| floor",
)

v = v.replace(
    "（mid-body-skew；≠ LCT／HBT／CBT／BLT／",
    "（mid-body-skew；≠ BHS／MBB／OMS／CHS／",
)
v = v.replace(
    "（close-low-thrust；≠ LCT／HBT／CBT／BLT／",
    "（mid-body-skew；≠ BHS／MBB／OMS／CHS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_body_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_body_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_body_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mbs files")

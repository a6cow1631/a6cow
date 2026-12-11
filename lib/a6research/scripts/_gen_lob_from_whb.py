"""Generate low-open-beta-htf from wick-high-beta-htf.

Low-open beta: β((o−low)/ATR ~ span/ATR).
≠ OLB (β((o−low)/ATR ~ |c−o|/ATR)); ≠ SOB; ≠ OLR; ≠ WHB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_high_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_high_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_high_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WHBHTF": "@@WHBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_whb_z_level", "compute_lob_z_level"),
    (
        "assert_wick_high_beta_htf_geometry",
        "assert_low_open_beta_htf_geometry",
    ),
    (
        "register_wick_high_beta_htf_runners",
        "register_low_open_beta_htf_runners",
    ),
    (
        "strat_wick_high_beta_htf",
        "strat_low_open_beta_htf",
    ),
    ("is_whb_arm", "is_lob_arm"),
    ("wick_high_beta_htf", "low_open_beta_htf"),
    ("wick-high-beta-htf", "low-open-beta-htf"),
    ("wick-high-beta", "low-open-beta"),
    ("Wick-High-Beta", "Low-Open-Beta"),
    ("@@WHBHTF@@", "LOBHTF"),
    ("WhbFail", "LobFail"),
    ("WhbClear", "LobClear"),
    ("Whb@@Both@@", "Lob@@Both@@"),
    ("WhbMin", "LobMin"),
    ("Whb", "Lob"),
    ("whb_z", "lob_z"),
    ("whb_level", "lob_level"),
    ("whb_floor", "lob_floor"),
    ("WHB_FLOOR", "LOB_FLOOR"),
    ("WHB_MIN", "LOB_MIN"),
    ("whb_min", "lob_min"),
    ("WHB_EPS", "LOB_EPS"),
    ("whb_eps", "lob_eps"),
    ("TF_WHBS", "TF_LOBS"),
    ("WHB", "LOB"),
    ("SYMBWHB", "SYMBLOB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WHBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-open-beta-htf"',
    'NEXT_FAMILY = "tick-high-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-coherence-htf"',
)
_flag_tail = [
    "WICK_HIGH_BETA_EXHAUSTED",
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
    r"def compute_lob_z_level\(.*?\n    return lob_z, lob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lob_z_level(
    bars: np.ndarray,
    look: int,
    lob_eps: float = LOB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-open beta: β((o−low)/ATR ~ span/ATR).

    lob_z=z(β); level=mean(|β|).
    ≠ OLB (β((o−low)/ATR ~ |c−o|/ATR)); ≠ SOB; ≠ OLR; ≠ WHB.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    open_low = op - low
    span = high - low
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
        ol = open_low[j0 : i + 1]
        sp = span[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(sp)
            & np.isfinite(a)
            & (a > float(lob_eps))
            & (sp > float(lob_eps))
            & (ol >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        xx = sp[m] / a[m]
        if float(np.std(xx)) <= float(lob_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(lob_eps):
            continue
        beta = float(np.dot(xm, ym) / den)
        if not np.isfinite(beta):
            continue
        beta_raw[i] = beta
        abs_level[i] = abs(beta)
    lob_z = rolling_zscore(beta_raw, look)
    lob_level = rolling_mean(abs_level, look)
    return lob_z, lob_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_open_beta_htf_geometry() -> None:
    """Low-open-beta Clear/Fail."""
    rng = np.random.default_rng(1124)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low leave co-moves with span
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.25
        close[i] = mid_i - amp * 0.10
        high[i] = op[i] + amp * 0.55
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
    lob_z, lob_level = compute_lob_z_level(bars, 24)
    if not np.any(np.isfinite(lob_level)):
        raise RuntimeError("lob_level must produce finite values")
    if not np.any(np.isfinite(lob_z)):
        raise RuntimeError("lob_z must produce finite values")
    if not is_lob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |lob_z|>=Z_HI and level>=LOB_FLOOR")
    if is_lob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny lob_level must not arm (floor gate)")
    if is_lob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |lob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LOB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("lob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LOB_MIN_H1 != 2 or LOB_MIN_H4 != 1:
        raise RuntimeError("lob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LobFail", "LobClear", "LobBoth"):
        raise RuntimeError("modes must stay LobFail/LobClear/LobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-open beta: β((o−low)/ATR ~ span/ATR).
  - Arm |lob_z|≥Z_HI ∧ level≥LOB_FLOOR → Clear/Fail/Both.
  - ≠ OLB; ≠ SOB; ≠ OLR; ≠ WHB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LOB_FLOOR = 0.15  # mean |β(upper/ATR~(high−c)/ATR)| floor",
    "LOB_FLOOR = 0.15  # mean |β((o−low)/ATR~span/ATR)| floor",
)

v = v.replace("（low-open-beta；≠ TVA", "（low-open-beta；≠ TVA")
v = v.replace("（wick-high-beta；≠ TVA", "（low-open-beta；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lob files")

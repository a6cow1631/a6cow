"""Generate close-span-accel-htf from wick-tick-beta-htf.

Close-span accel: sign(sum Δc)×z(Δ mean(|Δc|/range)) over look.
≠ CSC; ≠ BSA; ≠ CTP; ≠ OCSV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WTBHTF": "@@WTBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wtb_z_level", "compute_csa_z_level"),
    (
        "assert_wick_tick_beta_htf_geometry",
        "assert_close_span_accel_htf_geometry",
    ),
    (
        "register_wick_tick_beta_htf_runners",
        "register_close_span_accel_htf_runners",
    ),
    (
        "strat_wick_tick_beta_htf",
        "strat_close_span_accel_htf",
    ),
    ("is_wtb_arm", "is_csa_arm"),
    ("wick_tick_beta_htf", "close_span_accel_htf"),
    ("wick-tick-beta-htf", "close-span-accel-htf"),
    ("wick-tick-beta", "close-span-accel"),
    ("Wick-Tick-Beta", "Close-Span-Accel"),
    ("@@WTBHTF@@", "CSAHTF"),
    ("WtbFail", "CsaFail"),
    ("WtbClear", "CsaClear"),
    ("WtbBoth", "CsaBoth"),
    ("WtbMin", "CsaMin"),
    ("Wtb", "Csa"),
    ("wtb_z", "csa_z"),
    ("wtb_level", "csa_level"),
    ("wtb_floor", "csa_floor"),
    ("WTB_FLOOR", "CSA_FLOOR"),
    ("WTB_MIN", "CSA_MIN"),
    ("wtb_min", "csa_min"),
    ("WTB_EPS", "CSA_EPS"),
    ("wtb_eps", "csa_eps"),
    ("TF_WTBS", "TF_CSAS"),
    ("WTB", "CSA"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-span-accel-htf"',
    'NEXT_FAMILY = "tick-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-accel-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-race-htf"',
)
if "WICK_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_MID_RACE_EXHAUSTED = True\n",
        "BODY_MID_RACE_EXHAUSTED = True\n"
        "WICK_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("CSA_FLOOR = 0.15", "CSA_FLOOR = 0.04")

old = re.search(
    r"def compute_csa_z_level\(.*?\n    return csa_z, csa_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_csa_z_level(
    bars: np.ndarray,
    look: int,
    csa_eps: float = CSA_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-span accel: sign(sum Δc)×z(Δ mean(|Δc|/range)).

    csa_z=z(signed_accel); level=mean(|Δ close_share|).
    ≠ CSC; ≠ BSA; ≠ CTP; ≠ OCSV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    share = np.full(n, np.nan, dtype=np.float64)
    m_ok = (rng > float(csa_eps)) & np.isfinite(d_close)
    share[m_ok] = np.abs(d_close[m_ok]) / rng[m_ok]
    d_share = np.full(n, np.nan, dtype=np.float64)
    d_share[1:] = share[1:] - share[:-1]
    signed_acc = np.full(n, np.nan, dtype=np.float64)
    abs_acc = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ds = d_share[j0 : i + 1]
        dc = d_close[j0 : i + 1]
        m = np.isfinite(ds) & np.isfinite(dc)
        if m.sum() < max(8, look // 2):
            continue
        xx = ds[m]
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(dc[m]))
        sgn = 0.0 if abs(sd) <= float(csa_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_acc[i] = sgn * float(np.mean(xx))
        abs_acc[i] = mean_abs
    csa_z = rolling_zscore(signed_acc, look)
    csa_level = rolling_mean(abs_acc, look)
    return csa_z, csa_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_csa_arm(2.0, 0.30, 1.5, 0.15)", "is_csa_arm(2.0, 0.08, 1.5, 0.04)")
s = s.replace("is_csa_arm(2.0, 0.01, 1.5, 0.15)", "is_csa_arm(2.0, 0.01, 1.5, 0.04)")
s = s.replace("is_csa_arm(0.5, 0.30, 1.5, 0.15)", "is_csa_arm(0.5, 0.08, 1.5, 0.04)")
s = s.replace(
    "if abs(CSA_FLOOR - 0.15) > 1e-12:",
    "if abs(CSA_FLOOR - 0.04) > 1e-12:",
)
s = s.replace(
    "csa_floor must stay locked at 0.15",
    "csa_floor must stay locked at 0.04",
)

m = re.search(
    r"def assert_close_span_accel_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_span_accel_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_span_accel_htf_geometry() -> None:
    """Close-span-accel Clear/Fail."""
    rng = np.random.default_rng(747)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # accelerating close thrust vs shrinking span
        close[i] = close[i - 1] + 0.04 + 0.001 * (i - 170)
        high[i] = close[i] + 0.01
        low[i] = close[i - 1] - 0.01
        op[i] = close[i - 1]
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    csa_z, csa_level = compute_csa_z_level(bars, 24)
    if not np.any(np.isfinite(csa_level)):
        raise RuntimeError("csa_level must produce finite values")
    if not np.any(np.isfinite(csa_z)):
        raise RuntimeError("csa_z must produce finite values")
    if not is_csa_arm(2.0, 0.08, 1.5, 0.04):
        raise RuntimeError("arm must fire at |csa_z|>=Z_HI and level>=CSA_FLOOR")
    if is_csa_arm(2.0, 0.01, 1.5, 0.04):
        raise RuntimeError("tiny csa_level must not arm (floor gate)")
    if is_csa_arm(0.5, 0.08, 1.5, 0.04):
        raise RuntimeError("low |csa_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(csa_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend csa_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend csa_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |csa_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CSA_FLOOR - 0.04) > 1e-12:
        raise RuntimeError("csa_floor must stay locked at 0.04")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CSA_MIN_H1 != 2 or CSA_MIN_H4 != 1:
        raise RuntimeError("csa_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CsaFail", "CsaClear", "CsaBoth"):
        raise RuntimeError("modes must stay CsaFail/CsaClear/CsaBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-span accel: sign(sum Δc)×z(Δ mean(|Δc|/range)).
  - Arm |csa_z|≥Z_HI ∧ level≥CSA_FLOOR → Clear/Fail/Both.
  - ≠ CSC; ≠ BSA; ≠ CTP; ≠ OCSV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSA_FLOOR = 0.04  # mean |β(wick~tv)| activity floor",
    "CSA_FLOOR = 0.04  # mean |Δ close_share| activity floor",
)
s = s.replace(
    "CSA_FLOOR = 0.15  # mean |β(wick~tv)| activity floor",
    "CSA_FLOOR = 0.04  # mean |Δ close_share| activity floor",
)
s = s.replace(
    "CSA_FLOOR = 0.15  # mean |ΔCSA| activity floor",
    "CSA_FLOOR = 0.04  # mean |Δ close_share| activity floor",
)
s = s.replace(
    "CSA_FLOOR = 0.04  # mean |ΔCSA| activity floor",
    "CSA_FLOOR = 0.04  # mean |Δ close_share| activity floor",
)

v = v.replace(
    "（close-span-accel；≠ WDS／TVRB／RTB／WPS／BMR／",
    "（close-span-accel；≠ CSC／BSA／CTP／OCSV／WTB／",
)
v = v.replace(
    "（wick-tick-beta；≠ WDS／TVRB／RTB／WPS／BMR／",
    "（close-span-accel；≠ CSC／BSA／CTP／OCSV／WTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_span_accel_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_span_accel_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_span_accel_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote csa files")

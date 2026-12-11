"""Generate path-entropy-shock-htf from sealed vol-of-vol-shock-htf.

Skips return-skew (HIGHER_MOMENT_JUMP_PAUSE / ≅ realized-skew-fade).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/vol_of_vol_shock_htf_strats_v1.py").read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/vol_of_vol_shock_htf_v1.py").read_text(encoding="utf-8")
r = (ROOT / "lib/a6research/scripts/run_vol_of_vol_shock_htf_v1.py").read_text(
    encoding="utf-8"
)

for a, b in [
    ("compute_vov_z_level", "compute_entropy_z_level"),
    ("assert_vol_of_vol_shock_htf_geometry", "assert_path_entropy_shock_htf_geometry"),
    ("register_vol_of_vol_shock_htf_runners", "register_path_entropy_shock_htf_runners"),
    ("strat_vol_of_vol_shock_htf", "strat_path_entropy_shock_htf"),
    ("is_vov_arm", "is_entropy_arm"),
    ("vol_of_vol_shock_htf", "path_entropy_shock_htf"),
    ("vol-of-vol-shock-htf", "path-entropy-shock-htf"),
    ("vol-of-vol-shock", "path-entropy-shock"),
    ("Vol-of-Vol-Shock", "Path-Entropy-Shock"),
    ("VOVHTF", "PENTHTF"),
    ("VOV", "PENT"),
    ("VovFail", "EntFail"),
    ("VovClear", "EntClear"),
    ("VovBoth", "EntBoth"),
    ("Vov", "Ent"),
    ("vov_z", "entropy_z"),
    ("vov_level", "entropy_level"),
    ("vov_floor", "entropy_floor"),
    ("VOV_FLOOR", "ENTROPY_FLOOR"),
    ("VOV_MIN", "ENTROPY_MIN"),
    ("vov_min", "entropy_min"),
    ("SIG_FLOOR", "ENT_EPS"),
    ("sig_floor", "ent_eps"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

v = v.replace(
    'NEXT_FAMILY = "return-skew-shock-htf"',
    'NEXT_FAMILY = "path-efficiency-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "return-skew-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "path-efficiency-shock-htf"',
)
if "VOL_OF_VOL_PASS_BELOW" not in v:
    v = v.replace(
        "SIGNED_QUOTE_PRESSURE_EXHAUSTED = True\n",
        "SIGNED_QUOTE_PRESSURE_EXHAUSTED = True\nVOL_OF_VOL_PASS_BELOW = True\n"
        "RETURN_SKEW_SKIP_HIGHER_MOMENT_PAUSE = True\n",
    )

# Binary-entropy activity floor on [0,1]; require enough disorder/order contrast.
s = s.replace("ENTROPY_FLOOR = 1e-5", "ENTROPY_FLOOR = 0.05")
s = s.replace("ENT_EPS = 1e-6", "ENT_EPS = 1e-12")

old = re.search(
    r"def compute_entropy_z_level\(.*?\n    return entropy_z, entropy_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing after rename")

new = '''def compute_entropy_z_level(
    bars: np.ndarray,
    look: int,
    ent_eps: float = ENT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Path entropy shock from binary entropy of return signs.

    r=log close return; s=sign(r) in {-1,+1} (0 skipped);
    H = binary Shannon entropy of P(+)/P(-) over LOOK (nats→bits via /ln2);
    order = 1 - H  (1=perfectly ordered path, 0=max disorder);
    entropy_z = z(order); entropy_level = rolling_mean(order).
    != vol-of-vol dsig; != return skew/kurtosis; != SQP; != CS rank; != RV level.
    """
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    r = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1])
        c1 = float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            r[i] = np.log(c1 / c0)
    order = np.full(n, np.nan, dtype=np.float64)
    ln2 = float(np.log(2.0))
    for i in range(look - 1, n):
        w = r[i - look + 1 : i + 1]
        signs = []
        for x in w:
            if not np.isfinite(x) or abs(float(x)) < float(ent_eps):
                continue
            signs.append(1.0 if float(x) > 0 else -1.0)
        if len(signs) < max(4, look // 3):
            continue
        p_pos = float(sum(1 for s_ in signs if s_ > 0)) / float(len(signs))
        p_neg = 1.0 - p_pos
        h = 0.0
        for p in (p_pos, p_neg):
            if p > 1e-12:
                h -= p * float(np.log(p)) / ln2
        # H in [0,1] for binary; order high when path is one-sided.
        order[i] = 1.0 - float(h)
    entropy_z = rolling_zscore(order, look)
    entropy_level = rolling_mean(order, look)
    return entropy_z, entropy_level

'''
s = s[: old.start()] + new + s[old.end() :]

# Fix geometry asserts for new floors / messages.
s = s.replace(
    'raise RuntimeError("vov_level must produce finite values")',
    'raise RuntimeError("entropy_level must produce finite values")',
)
s = s.replace(
    'raise RuntimeError("vov_z must produce finite values")',
    'raise RuntimeError("entropy_z must produce finite values")',
)
s = s.replace(
    "if not is_entropy_arm(2.0, 2e-5, 1.5, 1e-5):",
    "if not is_entropy_arm(2.0, 0.20, 1.5, 0.05):",
)
s = s.replace(
    "if is_entropy_arm(2.0, 1e-8, 1.5, 1e-5):",
    "if is_entropy_arm(2.0, 0.01, 1.5, 0.05):",
)
s = s.replace(
    "if is_entropy_arm(0.5, 2e-5, 1.5, 1e-5):",
    "if is_entropy_arm(0.5, 0.20, 1.5, 0.05):",
)
s = s.replace(
    'raise RuntimeError("arm must fire at |vov_z|>=Z_HI and level>=VOV_FLOOR")',
    'raise RuntimeError("arm must fire at |entropy_z|>=Z_HI and level>=ENTROPY_FLOOR")',
)
s = s.replace(
    'raise RuntimeError("tiny vov_level must not arm (floor gate)")',
    'raise RuntimeError("tiny entropy_level must not arm (floor gate)")',
)
s = s.replace(
    'raise RuntimeError("low |vov_z| must not arm")',
    'raise RuntimeError("low |entropy_z| must not arm")',
)
s = s.replace(
    'raise RuntimeError("trade dir must follow sign(vov_z)")',
    'raise RuntimeError("trade dir must follow sign(entropy_z)")',
)
s = s.replace(
    'raise RuntimeError("bull clear must extend vov_z")',
    'raise RuntimeError("bull clear must extend entropy_z")',
)
s = s.replace(
    'raise RuntimeError("bear clear must extend vov_z down")',
    'raise RuntimeError("bear clear must extend entropy_z down")',
)
s = s.replace(
    'raise RuntimeError("small |vov_z| must count as collapse")',
    'raise RuntimeError("small |entropy_z| must count as collapse")',
)
s = s.replace(
    'if abs(ENTROPY_FLOOR - 1e-5) > 1e-15:\n        raise RuntimeError("vov_floor must stay locked at 5e-5")',
    'if abs(ENTROPY_FLOOR - 0.05) > 1e-12:\n        raise RuntimeError("entropy_floor must stay locked at 0.05")',
)
s = s.replace(
    'if abs(ENT_EPS - 1e-6) > 1e-15:\n        raise RuntimeError("sig_floor must stay locked at 1e-5")',
    'if abs(ENT_EPS - 1e-12) > 1e-18:\n        raise RuntimeError("ent_eps must stay locked at 1e-12")',
)
s = s.replace(
    '"""Signed vol-of-vol Clear/Fail; != QRI / SQRC / idio / rank."""',
    '"""Path-entropy order Clear/Fail; != VoV / skew / QRI / rank."""',
)
s = s.replace(
    '"""Trade vol-of-vol residual Clear / Fail under |entropy_z| ∧ abs-floor gate."""',
    '"""Trade path-entropy order Clear / Fail under |entropy_z| ∧ floor gate."""',
)

# Doc header mechanism rewrite (best-effort).
s = s.replace(
    "Vol-standardize: z_r = r / rolling_std(r, LOOK) per symbol.",
    "Path entropy: binary Shannon entropy of sign(r) over LOOK → order=1-H.",
)

out_s = ROOT / "lib/a6research/path_entropy_shock_htf_strats_v1.py"
out_v = ROOT / "lib/a6research/path_entropy_shock_htf_v1.py"
out_r = ROOT / "lib/a6research/scripts/run_path_entropy_shock_htf_v1.py"
out_s.write_text(s, encoding="utf-8")
out_v.write_text(v, encoding="utf-8")
out_r.write_text(r, encoding="utf-8")
print("wrote", out_s.name, out_v.name, out_r.name)

"""One-shot: derive jump_intensity_decay_htf_v1.py from kurtosis-crush template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "realized_kurtosis_crush_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "jump_intensity_decay_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("realized-kurtosis-crush-htf", "jump-intensity-decay-htf"),
    ("realized_kurtosis_crush_htf", "jump_intensity_decay_htf"),
    ("REALIZED_KURTOSIS_CRUSH", "JUMP_INTENSITY_DECAY"),
    ("thick_edge_realized_kurtosis_crush_htf", "thick_edge_jump_intensity_decay_htf"),
    ("THICK_EDGE_RKCHTF", "THICK_EDGE_JIDHTF"),
    ("THICK_EDGE_RKC", "THICK_EDGE_JID"),
    ("H-RKC-", "H-JID-"),
    ("rkc-", "jid-"),
    ("is_rkc_passer", "is_jid_passer"),
    ("RKCHTF", "JIDHTF"),
    (
        "assert_realized_kurtosis_crush_htf_geometry",
        "assert_jump_intensity_decay_htf_geometry",
    ),
    (
        "register_realized_kurtosis_crush_htf_runners",
        "register_jump_intensity_decay_htf_runners",
    ),
    ("kurt_look", "jump_look"),
    ("kurt_hi", "jump_hi"),
    ("KURT_HI", "JUMP_HI"),
    ("KurtCrush", "JumpDecay"),
    ("KurtWith", "JumpWith"),
    ("KurtBoth", "JumpBoth"),
    (
        "crush_or_with_realized_excess_kurtosis_extreme",
        "decay_or_with_realized_jump_intensity_extreme",
    ),
    (
        "crush fat-tail excess kurtosis of log-returns",
        "decay after extreme realized jump intensity of log-returns",
    ),
    (
        "rolling excess kurtosis of log-returns; kurt≥2.00 → JumpDecay/With/Both; ",
        "rolling jump intensity (|r|≥2.5σ fraction); intens≥0.12 → JumpDecay/With/Both; ",
    ),
    (
        "rolling excess kurtosis of log-returns; kurt≥2.00 → KurtCrush/With/Both; ",
        "rolling jump intensity (|r|≥2.5σ fraction); intens≥0.12 → JumpDecay/With/Both; ",
    ),
    (
        "≠ skew; ≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr; ≠ pair-z; ≠ HCW",
        "≠ kurtosis; ≠ skew; ≠ ADF/Hurst/VR/KPSS/HL; ≠ autocorr; ≠ pair-z; ≠ HCW",
    ),
    (
        "≠ skew fade; ≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit to ortho stack",
        "≠ kurtosis crush; ≠ skew fade; ≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit to ortho stack",
    ),
    (
        '"not_return_autocorr_fade": True,\n            "not_realized_skew_fade": True,\n            "not_pair_spread_zscore": True,',
        '"not_return_autocorr_fade": True,\n            "not_realized_skew_fade": True,\n            "not_realized_kurtosis_crush": True,\n            "not_pair_spread_zscore": True,',
    ),
    (
        "thick-edge candidate: realized-kurtosis-crush HTF + ortho stack lift",
        "thick-edge candidate: jump-intensity-decay HTF + ortho stack lift",
    ),
    (
        "session_order_token_ortho_base_plus_rkc_admitted",
        "session_order_token_ortho_base_plus_jid_admitted",
    ),
    (
        "session_order_token_ortho_base_plus_RKC_admitted",
        "session_order_token_ortho_base_plus_jid_admitted",
    ),
    (
        "Upstream: realized-skew-fade-htf 0/24; ortho stack claimable best OOS ≈0.239%/day "
        "(gap ≈2.56× to 0.61%).\n"
        "CROSS_RESIDUAL_ISO_PAUSE honored; MEANREV_STAT_PAUSE honored (≠ ADF/Hurst/VR/KPSS/HL);\n"
        "≠ realized-skew-fade; no paused-family reopen; no fake leverage; no gate relax; ENABLE=false.\n\n"
        "Mechanism (≠ skew; ≠ cross-residual iso; ≠ paused meanrev-stat / calendar / bar / session-range /\n"
        "opening-gap / MP / BAR_OHLC / CALENDAR_OPEN_LIQ; ≠ ultrashort):\n"
        "  Screen single-book rolling realized excess-kurtosis extreme → crush/with/both under\n"
        "  IS-stable gates (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50).\n"
        "  Then admit passers with |ρ|≤CORR_MAX vs ortho session_order daily R and restack\n"
        "  session_order (base = sleeve-stack 9 + ortho-admitted FVG + pair-spread).\n\n"
        "Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.\n"
        "cost×1.5; oil_mass=0; ENABLE=false.",
        "Upstream: realized-kurtosis-crush-htf 0/24; ortho stack claimable best OOS ≈0.239%/day "
        "(gap ≈2.56× to 0.61%).\n"
        "CROSS_RESIDUAL_ISO_PAUSE honored; MEANREV_STAT_PAUSE honored (≠ ADF/Hurst/VR/KPSS/HL);\n"
        "≠ realized-kurtosis-crush; ≠ realized-skew-fade; no paused-family reopen; no fake leverage; "
        "no gate relax; ENABLE=false.\n\n"
        "Mechanism (≠ kurtosis; ≠ skew; ≠ cross-residual iso; ≠ paused meanrev-stat / calendar / bar / "
        "session-range /\n"
        "opening-gap / MP / BAR_OHLC / CALENDAR_OPEN_LIQ; ≠ ultrashort):\n"
        "  Screen single-book rolling realized jump-intensity extreme → decay/with/both under\n"
        "  IS-stable gates (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50).\n"
        "  Then admit passers with |ρ|≤CORR_MAX vs ortho session_order daily R and restack\n"
        "  session_order (base = sleeve-stack 9 + ortho-admitted FVG + pair-spread).\n\n"
        "Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.\n"
        "cost×1.5; oil_mass=0; ENABLE=false.",
    ),
]

for a, b in reps:
    text = text.replace(a, b)

# leftover RKC tokens after RKCHTF swap
text = text.replace("RKC", "JID")
text = text.replace(
    "session_order_token_ortho_base_plus_JID_admitted",
    "session_order_token_ortho_base_plus_jid_admitted",
)

# Fix NEXT_FAMILY (became self after mass family rename)
text = text.replace(
    'NEXT_FAMILY = "jump-intensity-decay-htf"',
    'NEXT_FAMILY = "signed-jump-asymmetry-htf"',
    1,
)

text = re.sub(
    r"NEXT_FAMILY_NOTE = \(.*?\)\n",
    (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next shortest non-isomorphic after jump-intensity-decay: "\n'
        '    "signed-jump-asymmetry-htf — signed large-move imbalance after jump "\n'
        '    "cluster (≠ jump intensity fraction; ≠ kurtosis; ≠ skew; ≠ ADF/Hurst/VR/KPSS; "\n'
        '    "≠ cross-residual iso; ≠ paused; ≠ fake leverage; ≠ gate relax)"\n'
        ")\n"
    ),
    text,
    count=1,
    flags=re.S,
)

# Import JUMP_Z and wire jump_z into TF specs / books / materialize
text = text.replace(
    "    JUMP_HI,\n    assert_jump_intensity_decay_htf_geometry,",
    "    JUMP_HI,\n    JUMP_Z,\n    assert_jump_intensity_decay_htf_geometry,",
)

# Fix TF_SPECS keys that still say jump_look/jump_hi from kurt rename — add jump_z
text = text.replace(
    '        "jump_look": LOOK_H1,\n        "jump_hi": JUMP_HI,\n        "modes": list(MODE_NAMES),',
    '        "jump_look": LOOK_H1,\n        "jump_hi": JUMP_HI,\n        "jump_z": JUMP_Z,\n        "modes": list(MODE_NAMES),',
)
text = text.replace(
    '        "jump_look": LOOK_H4,\n        "jump_hi": JUMP_HI,\n        "modes": list(MODE_NAMES),',
    '        "jump_look": LOOK_H4,\n        "jump_hi": JUMP_HI,\n        "jump_z": JUMP_Z,\n        "modes": list(MODE_NAMES),',
)

# SPECS_BUILD carry jump_z
if '"jump_z": float(_tf["jump_z"])' not in text:
    text = text.replace(
        '                "jump_look": int(_tf["jump_look"]),\n'
        '                "jump_hi": float(_tf["jump_hi"]),\n'
        '                "mode_name": str(_mode),',
        '                "jump_look": int(_tf["jump_look"]),\n'
        '                "jump_hi": float(_tf["jump_hi"]),\n'
        '                "jump_z": float(_tf["jump_z"]),\n'
        '                "mode_name": str(_mode),',
    )

# cell_id uses jump_hi; also encode jump_z lightly
text = text.replace(
    '    hi = str(spec["jump_hi"]).replace(".", "p")\n'
    '    return (\n'
    '        f"{symbol}-JIDHTF-{spec[\'tf\']}"\n'
    '        f"-{spec[\'mode_name\']}"\n'
    '        f"-L{int(spec[\'jump_look\'])}"\n'
    '        f"-Hi{hi}"\n'
    '        f"-TS{int(spec[\'time_stop_bars\'])}"\n'
    '    )',
    '    hi = str(spec["jump_hi"]).replace(".", "p")\n'
    '    jz = str(spec.get("jump_z", JUMP_Z)).replace(".", "p")\n'
    '    return (\n'
    '        f"{symbol}-JIDHTF-{spec[\'tf\']}"\n'
    '        f"-{spec[\'mode_name\']}"\n'
    '        f"-L{int(spec[\'jump_look\'])}"\n'
    '        f"-Hi{hi}"\n'
    '        f"-Z{jz}"\n'
    '        f"-TS{int(spec[\'time_stop_bars\'])}"\n'
    '    )',
)

# books params include jump_z
text = text.replace(
    '                        "jump_look": int(spec["jump_look"]),\n'
    '                        "jump_hi": float(spec["jump_hi"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
    '                        "jump_look": int(spec["jump_look"]),\n'
    '                        "jump_hi": float(spec["jump_hi"]),\n'
    '                        "jump_z": float(spec["jump_z"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
)

# materialize_passer_trades params
text = text.replace(
    '            "jump_look": int(spec["jump_look"]),\n'
    '            "jump_hi": float(spec["jump_hi"]),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
    '            "jump_look": int(spec["jump_look"]),\n'
    '            "jump_hi": float(spec["jump_hi"]),\n'
    '            "jump_z": float(spec.get("jump_z") or JUMP_Z),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
)

# scope fields
text = text.replace(
    '        "jump_hi": JUMP_HI,\n'
    '        "look_h1": LOOK_H1,\n'
    '        "look_h4": LOOK_H4,',
    '        "jump_hi": JUMP_HI,\n'
    '        "jump_z": JUMP_Z,\n'
    '        "look_h1": LOOK_H1,\n'
    '        "look_h4": LOOK_H4,',
)

# Fix origin string leftover
text = text.replace("thick-edge-rsf:", "thick-edge-jid:")
text = text.replace("thick-edge-rkc:", "thick-edge-jid:")

# Mechanism / success strings that may still say kurtosis crush after partial rename
text = text.replace(
    "Screen single-book rolling realized excess-kurtosis extreme → crush/with/both under",
    "Screen single-book rolling realized jump-intensity extreme → decay/with/both under",
)
text = text.replace(
    "Screen single-book rolling realized excess-kurtosis extreme → decay/with/both under",
    "Screen single-book rolling realized jump-intensity extreme → decay/with/both under",
)
text = text.replace(
    "stacked session_order OOS day-rate (ortho base + admitted JID) ≥ 0.61%/day",
    "stacked session_order OOS day-rate (ortho base + admitted JID) ≥ 0.61%/day",
)
text = text.replace(
    "Upstream: realized-skew-fade-htf 0/24;",
    "Upstream: realized-kurtosis-crush-htf 0/24;",
)
text = text.replace(
    "Mechanism (≠ skew; ≠ cross-residual iso;",
    "Mechanism (≠ kurtosis; ≠ skew; ≠ cross-residual iso;",
)
if "≠ realized-kurtosis-crush; ≠ realized-skew-fade" not in text:
    text = text.replace(
        "≠ realized-skew-fade; no paused-family reopen;",
        "≠ realized-kurtosis-crush; ≠ realized-skew-fade; no paused-family reopen;",
        1,
    )

# distance_zh family name already swapped via family string

dst.write_text(text, encoding="utf-8")
print("wrote", dst)

needles = [
    "kurt_look",
    "kurt_hi",
    "KURT",
    "KurtCrush",
    "realized_kurtosis_crush",
    "realized-kurtosis-crush-htf",
    "rkc-",
    "H-RKC",
    "THICK_EDGE_RKC",
    "RKCHTF",
]
for n in needles:
    hits = [i for i, ln in enumerate(text.splitlines(), 1) if n in ln]
    bad = []
    for i in hits:
        line = text.splitlines()[i - 1]
        if "≠ kurtosis" in line or "not_realized_kurtosis" in line:
            continue
        if "realized-kurtosis-crush-htf 0/24" in line or "≠ realized-kurtosis-crush" in line:
            continue
        if "kurtosis crush" in line.lower():
            continue
        bad.append((i, line.strip()[:140]))
    if bad:
        print("LEFTOVER", n, bad[:8])
print("done")

"""One-shot: derive volume_delta_exhaustion_htf_v1.py from SVP template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "signed_volume_persistence_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "volume_delta_exhaustion_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("signed-volume-persistence-htf", "volume-delta-exhaustion-htf"),
    ("signed_volume_persistence_htf", "volume_delta_exhaustion_htf"),
    ("SIGNED_VOLUME_PERSISTENCE", "VOLUME_DELTA_EXHAUSTION"),
    ("thick_edge_signed_volume_persistence_htf", "thick_edge_volume_delta_exhaustion_htf"),
    ("THICK_EDGE_SVPHTF", "THICK_EDGE_VDEHTF"),
    ("THICK_EDGE_SVP", "THICK_EDGE_VDE"),
    ("H-SVP-", "H-VDE-"),
    ("svp-", "vde-"),
    ("is_svp_passer", "is_vde_passer"),
    ("SVPHTF", "VDEHTF"),
    (
        "assert_signed_volume_persistence_htf_geometry",
        "assert_volume_delta_exhaustion_htf_geometry",
    ),
    (
        "register_signed_volume_persistence_htf_runners",
        "register_volume_delta_exhaustion_htf_runners",
    ),
    (
        "from a6research.signed_volume_persistence_htf_strats_v1 import",
        "from a6research.volume_delta_exhaustion_htf_strats_v1 import",
    ),
    ("PersistWith", "ExhaustWith"),
    ("PersistFade", "ExhaustFade"),
    ("PersistBoth", "ExhaustBoth"),
    (
        "fade_or_with_signed_volume_persistence",
        "fade_or_with_volume_delta_exhaustion",
    ),
    (
        "session_order_token_ortho_base_plus_svp_admitted",
        "session_order_token_ortho_base_plus_vde_admitted",
    ),
    (
        'NEXT_FAMILY = "volume-delta-exhaustion-htf"',
        'NEXT_FAMILY = "absorption-delta-htf"',
    ),
]
for a, b in reps:
    text = text.replace(a, b)

header = '''"""
RESEARCH_ONLY — volume-delta-exhaustion-htf

Upstream: OFI/CDD/SVP all 0/24; ortho ≈0.239%/day (gap ≈2.56×). Still order-flow
family (≠ amihud). ENABLE=false; no gate relax.

Mechanism: |signed-vol| climax (≥CLIMAX_MULT·rolling mean) then fade ≤FADE_FRAC
→ ExhaustFade／With／Both. ≠ SVP run-length; ≠ OFI level; ≠ cum-delta div; ≠ RVOL.

Primary claim = stacked session_order OOS ≥ 0.61%/day. cost×1.5; oil_mass=0.
"""
'''
text = re.sub(r'^""".*?"""\n', header, text, count=1, flags=re.S)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n.*?\n\)",
    "NEXT_FAMILY_NOTE = (\n"
    '    "Next shortest non-isomorphic order-flow family after volume-delta-exhaustion: "\n'
    '    "absorption-delta-htf — high |signed-vol| effort with compressed bar range "\n'
    '    "(effort≠result; ≠ climax-fade; ≠ OFI; ≠ CDD; ≠ SVP; ≠ RVOL; ≠ amihud)"\n'
    ")",
    text,
    count=1,
    flags=re.S,
)
text = re.sub(
    r"from a6research\.volume_delta_exhaustion_htf_strats_v1 import \(.*?\)",
    """from a6research.volume_delta_exhaustion_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    CLIMAX_MULT,
    FADE_FRAC,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_volume_delta_exhaustion_htf_geometry,
    register_volume_delta_exhaustion_htf_runners,
)""",
    text,
    count=1,
    flags=re.S,
)
new_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "look": LOOK_H1,
        "fade_max": FADE_MAX_H1,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "modes": list(MODE_NAMES),
    },
]"""
text = re.sub(
    r"TF_SPECS: List\[Dict\[str, Any\]\] = \[.*?\n\]",
    new_tf,
    text,
    count=1,
    flags=re.S,
)
# Rebuild SPECS_BUILD to carry look/fade fields instead of run_min
old_specs = """_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "run_min": int(_tf["run_min"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD"""
new_specs = """_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD"""
if old_specs not in text:
    raise SystemExit("SPECS_BUILD block not found")
text = text.replace(old_specs, new_specs)

text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?\n\ndef has_m5_cache",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-VDEHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look'])}"
        f"-F{int(spec['fade_max'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )


def has_m5_cache''',
    text,
    count=1,
    flags=re.S,
)

# params / hypothesis / run_book fields
text = text.replace(
    '"run_min": int(spec["run_min"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
    '"look": int(spec["look"]),\n'
    '                        "fade_max": int(spec["fade_max"]),\n'
    '                        "climax_mult": float(spec["climax_mult"]),\n'
    '                        "fade_frac": float(spec["fade_frac"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
)
text = text.replace(
    'f"run_min={spec[\'run_min\']} mode={spec[\'mode_name\']}; "\n'
    '                        f"same-sign CLV-signed-volume run persistence; ≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; "',
    'f"look={spec[\'look\']} fade_max={spec[\'fade_max\']} mode={spec[\'mode_name\']}; "\n'
    '                        f"signed-vol climax then fade; ≠ SVP; ≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; "',
)
text = text.replace(
    'need = int(spec["run_min"]) + int(spec["atr_len"]) + 30',
    'need = int(spec["look"]) + int(spec["fade_max"]) + int(spec["atr_len"]) + 30',
)
text = text.replace(
    '"entry_rule": "fade_or_with_volume_delta_exhaustion",',
    '"entry_rule": "climax_then_fade_volume_delta_exhaustion",',
)
text = text.replace(
    '"not_cum_delta_divergence": True,',
    '"not_cum_delta_divergence": True,\n'
    '            "not_signed_volume_persistence": True,',
)
text = text.replace(
    '"mode_name": str(spec["mode_name"]),\n'
    '            "run_min": int(spec["run_min"]),',
    '"mode_name": str(spec["mode_name"]),\n'
    '            "look": int(spec["look"]),\n'
    '            "fade_max": int(spec["fade_max"]),\n'
    '            "climax_mult": float(spec["climax_mult"]),\n'
    '            "fade_frac": float(spec["fade_frac"]),',
)
text = text.replace(
    '"run_min": int(spec["run_min"]),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
    '"look": int(spec["look"]),\n'
    '            "fade_max": int(spec["fade_max"]),\n'
    '            "climax_mult": float(spec["climax_mult"]),\n'
    '            "fade_frac": float(spec["fade_frac"]),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
)
text = text.replace(
    '"mode_name": str(spec.get("mode_name") or ""),\n'
    '            "run_min": int(spec.get("run_min") or 0),',
    '"mode_name": str(spec.get("mode_name") or ""),\n'
    '            "look": int(spec.get("look") or 0),\n'
    '            "fade_max": int(spec.get("fade_max") or 0),',
)
text = text.replace(
    '"mode_name": row.get("mode_name"),\n'
    '                "run_min": row.get("run_min"),',
    '"mode_name": row.get("mode_name"),\n'
    '                "look": row.get("look"),\n'
    '                "fade_max": row.get("fade_max"),',
)
text = text.replace(
    '"run_min_h1": RUN_MIN_H1,\n'
    '        "run_min_h4": RUN_MIN_H4,',
    '"look_h1": LOOK_H1,\n'
    '        "look_h4": LOOK_H4,\n'
    '        "fade_max_h1": FADE_MAX_H1,\n'
    '        "fade_max_h4": FADE_MAX_H4,\n'
    '        "climax_mult": CLIMAX_MULT,\n'
    '        "fade_frac": FADE_FRAC,',
)
text = text.replace(
    '"signed-volume persistence (same-sign run ≥RUN_MIN → PersistWith/Fade/Both); "\n'
    '            "≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "\n'
    '            "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud; then |ρ|≤0.45 admit"',
    '"volume-delta exhaustion (|s| climax ≥CLIMAX_MULT·mean then fade ≤FADE_FRAC → ExhaustFade/With/Both); "\n'
    '            "≠ SVP run-length; ≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "\n'
    '            "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud; then |ρ|≤0.45 admit"',
)
text = text.replace(
    '"not_cum_delta_divergence": True,\n'
    '        "success_rule": (',
    '"not_cum_delta_divergence": True,\n'
    '        "not_signed_volume_persistence": True,\n'
    '        "success_rule": (',
)
text = text.replace(
    "admitted SVP",
    "admitted VDE",
)
text = text.replace(
    "signed-volume persistence often clusters",
    "volume-delta exhaustion often clusters",
)
text = text.replace(
    '"mode_name": r.get("mode_name"),\n'
    '                "run_min": r.get("run_min"),',
    '"mode_name": r.get("mode_name"),\n'
    '                "look": r.get("look"),\n'
    '                "fade_max": r.get("fade_max"),',
)
# Fix row fields that still use run_min from SVP run_book success path
text = text.replace(
    '"mode_name": str(spec["mode_name"]),\n'
    '            "run_min": int(spec["run_min"]),\n'
    '            "n_is": n_is,',
    '"mode_name": str(spec["mode_name"]),\n'
    '            "look": int(spec["look"]),\n'
    '            "fade_max": int(spec["fade_max"]),\n'
    '            "n_is": n_is,',
)

dst.write_text(text, encoding="utf-8")
compile(text, str(dst), "exec")
print(f"wrote {dst} ok")

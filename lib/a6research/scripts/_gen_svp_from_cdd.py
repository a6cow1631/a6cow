"""One-shot: derive signed_volume_persistence_htf_v1.py from cum-delta template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "cum_delta_divergence_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "signed_volume_persistence_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("cum-delta-divergence-htf", "signed-volume-persistence-htf"),
    ("cum_delta_divergence_htf", "signed_volume_persistence_htf"),
    ("CUM_DELTA_DIVERGENCE", "SIGNED_VOLUME_PERSISTENCE"),
    ("thick_edge_cum_delta_divergence_htf", "thick_edge_signed_volume_persistence_htf"),
    ("THICK_EDGE_CDDHTF", "THICK_EDGE_SVPHTF"),
    ("THICK_EDGE_CDD", "THICK_EDGE_SVP"),
    ("H-CDD-", "H-SVP-"),
    ("cdd-", "svp-"),
    ("is_cdd_passer", "is_svp_passer"),
    ("CDDHTF", "SVPHTF"),
    (
        "assert_cum_delta_divergence_htf_geometry",
        "assert_signed_volume_persistence_htf_geometry",
    ),
    (
        "register_cum_delta_divergence_htf_runners",
        "register_signed_volume_persistence_htf_runners",
    ),
    (
        "from a6research.cum_delta_divergence_htf_strats_v1 import",
        "from a6research.signed_volume_persistence_htf_strats_v1 import",
    ),
    ("swing_look", "run_min"),
    ("SWING_H1", "RUN_MIN_H1"),
    ("SWING_H4", "RUN_MIN_H4"),
    ("DivWith", "PersistWith"),
    ("DivFade", "PersistFade"),
    ("DivBoth", "PersistBoth"),
    (
        "fade_or_with_cum_delta_divergence",
        "fade_or_with_signed_volume_persistence",
    ),
    (
        "session_order_token_ortho_base_plus_cdd_admitted",
        "session_order_token_ortho_base_plus_svp_admitted",
    ),
    (
        'NEXT_FAMILY = "signed-volume-persistence-htf"',
        'NEXT_FAMILY = "volume-delta-exhaustion-htf"',
    ),
]
for a, b in reps:
    text = text.replace(a, b)

header = '''"""
RESEARCH_ONLY — signed-volume-persistence-htf

Upstream: cum-delta-divergence-htf 0/24; order-flow-imbalance-htf 0/24; ortho ≈0.239%/day
(gap ≈2.56×). Still squeezing order-flow family (≠ amihud). ENABLE=false; no gate relax.

Mechanism: consecutive same-sign CLV-signed bars ≥ RUN_MIN → PersistWith/Fade/Both.
≠ OFI level; ≠ cum-delta divergence; ≠ RVOL; ≠ body-gap VI.

Primary claim = stacked session_order OOS ≥ 0.61%/day. cost×1.5; oil_mass=0.
"""
'''
text = re.sub(r'^""".*?"""\n', header, text, count=1, flags=re.S)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n.*?\n\)",
    "NEXT_FAMILY_NOTE = (\n"
    '    "Next shortest non-isomorphic order-flow family after signed-volume-persistence: "\n'
    '    "volume-delta-exhaustion-htf — signed-volume climax then fade after long run "\n'
    '    "(≠ persistence continuation; ≠ OFI level; ≠ cum-delta divergence; ≠ RVOL; ≠ amihud)"\n'
    ")",
    text,
    count=1,
    flags=re.S,
)
text = re.sub(
    r"from a6research\.signed_volume_persistence_htf_strats_v1 import \(.*?\)",
    """from a6research.signed_volume_persistence_htf_strats_v1 import (  # type: ignore  # noqa: E402
    RUN_MIN_H1,
    RUN_MIN_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_signed_volume_persistence_htf_geometry,
    register_signed_volume_persistence_htf_runners,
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
        "run_min": RUN_MIN_H1,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "run_min": RUN_MIN_H4,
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
text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?return \(.*?\)",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-SVPHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-R{int(spec['run_min'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )''',
    text,
    count=1,
    flags=re.S,
)
# Fix leftover cell_id mangling
text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?\n\ndef has_m5_cache",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-SVPHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-R{int(spec['run_min'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )


def has_m5_cache''',
    text,
    count=1,
    flags=re.S,
)

text = text.replace(
    "price vs cum CLV-delta divergence",
    "same-sign CLV-signed-volume run persistence",
)
text = text.replace(
    "thick-edge candidate: cum-delta-divergence HTF",
    "thick-edge candidate: signed-volume-persistence HTF",
)
text = text.replace(
    "cum-delta divergence (price HH/LL without matching cum_delta → PersistFade/With/Both);",
    "signed-volume persistence (same-sign run ≥RUN_MIN → PersistWith/Fade/Both);",
)
text = text.replace(
    "≠ OFI level; ≠ RVOL; ≠ jump; ≠ kurtosis",
    "≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; ≠ kurtosis",
)
text = text.replace("admitted CDD", "admitted SVP")
text = text.replace('"swing_h1": RUN_MIN_H1,', '"run_min_h1": RUN_MIN_H1,')
text = text.replace('"swing_h4": RUN_MIN_H4,', '"run_min_h4": RUN_MIN_H4,')
text = text.replace(
    "cum-delta divergence often clusters",
    "signed-volume persistence often clusters",
)
text = text.replace(
    '"not_order_flow_imbalance_level": True,',
    '"not_order_flow_imbalance_level": True,\n'
    '        "not_cum_delta_divergence": True,',
)
text = text.replace(
    "≠ OFI level; ≠ RVOL; ≠ jump;",
    "≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump;",
)

dst.write_text(text, encoding="utf-8")
compile(text, str(dst), "exec")
print(f"wrote {dst} ok")

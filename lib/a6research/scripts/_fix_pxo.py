from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

p = ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_strats_v1.py"
t = p.read_text(encoding="utf-8")
t = t.replace(
    "assert_feature_interaction_ptis_x_er_geometry",
    "assert_feature_interaction_ptis_x_ovn_geometry",
)
if "READY_MIN_H4" not in t.split("__all__")[-1]:
    t = t.replace('"READY_MIN_H1",', '"READY_MIN_H1",\n    "READY_MIN_H4",', 1)
p.write_text(t, encoding="utf-8")

pv = ROOT / "lib/a6research/feature_interaction_ptis_x_ovn_htf_v1.py"
tv = pv.read_text(encoding="utf-8")
tv = tv.replace(
    "assert_feature_interaction_ptis_x_er_geometry",
    "assert_feature_interaction_ptis_x_ovn_geometry",
)
pv.write_text(tv, encoding="utf-8")

from a6research.feature_interaction_ptis_x_ovn_htf_strats_v1 import (  # noqa: E402
    CODE,
    MODE_NAMES,
    assert_feature_interaction_ptis_x_ovn_geometry,
)

assert_feature_interaction_ptis_x_ovn_geometry()
import a6research.feature_interaction_ptis_x_ovn_htf_v1 as m  # noqa: E402

print("OK", CODE, MODE_NAMES, m.NEXT_FAMILY, m.CLAIMABLE)
print("cell", m.cell_id("XAUUSD", m.SPECS[0]))
print("keys", sorted(m.SPECS[0].keys()))

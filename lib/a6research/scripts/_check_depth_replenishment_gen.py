from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.depth_replenishment_htf_strats_v1 import (  # noqa: E402
    assert_depth_replenishment_htf_geometry,
)

assert_depth_replenishment_htf_geometry()
print("geometry OK")

v1 = ROOT / "lib" / "a6research" / "depth_replenishment_htf_v1.py"
text = v1.read_text(encoding="utf-8")
ast.parse(text)
print("v1 syntax OK")

for s in [
    'FAMILY = "depth-replenishment-htf"',
    "DR_WIN",
    "DR_MAX_H1",
    "temp-impact-decay-htf",
    "not_resilience_half_life",
    "depth_replenishment_htf",
    "H-DR-",
    "DrFade",
]:
    print(s, "OK" if s in text else "MISSING")

leftovers = re.findall(r"resilience[-_]half[-_]life", text)
print("leftover resilience mentions", len(leftovers), leftovers[:12])

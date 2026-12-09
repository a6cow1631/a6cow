"""Shared bootstrap: load a6research modules from .pyc when .py sources absent."""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

LIB_ROOT = Path(__file__).resolve().parents[2]
A6R = LIB_ROOT / "a6research"
CACHE = A6R / "__pycache__"

LOAD_ORDER = [
    "mt5_bars_v1",
    "cost_screen_v1",
    "wave1_registry",
    "wave2_coarse_bt_v1",
    "wave3_iterate_v1",
    "wave4_robust_v1",
    "wave5_revise_v1",
    "wave6_wf_v1",
    "wave7_wf_v1",
    "wave8_wf_v1",
    "wave9_wf_v1",
    "wave10_wf_v1",
    "wave11_wf_v1",
    "wave12_wf_v1",
    "wave13_wf_v1",
    "wave14_combo_v1",
    "wave15_limit_grid_v1",
    "wave16_champ_combo_v1",
    "wave17_wf_v1",
    "wave18_4line_combo_v1",
    "wave19_wf_v1",
    "wave20_5line_combo_v1",
    "wave21_limit_grid_v1",
]


def ensure_package() -> types.ModuleType:
    if "a6research" in sys.modules and hasattr(sys.modules["a6research"], "__path__"):
        return sys.modules["a6research"]
    pkg = types.ModuleType("a6research")
    pkg.__path__ = [str(A6R.resolve())]
    pkg.__file__ = str((A6R / "__init__.py").resolve())
    sys.modules["a6research"] = pkg
    pkg.ENABLE = False
    pkg.ALLOW_SEND = False
    return pkg


def load_pyc(name: str):
    ensure_package()
    key = f"a6research.{name}"
    if key in sys.modules:
        return sys.modules[key]
    # Prefer real .py if present
    py = A6R / f"{name}.py"
    if py.is_file():
        spec = importlib.util.spec_from_file_location(key, py)
    else:
        pyc = CACHE / f"{name}.cpython-{sys.version_info.major}{sys.version_info.minor}.pyc"
        if not pyc.is_file():
            # try any cpython tag
            matches = list(CACHE.glob(f"{name}.cpython-*.pyc"))
            if not matches:
                raise FileNotFoundError(f"missing module source/pyc for {name}")
            pyc = matches[0]
        spec = importlib.util.spec_from_file_location(key, pyc)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    setattr(sys.modules["a6research"], name, mod)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def bootstrap(names: list[str] | None = None):
    ensure_package()
    out = {}
    for n in names or LOAD_ORDER:
        out[n] = load_pyc(n)
    return out

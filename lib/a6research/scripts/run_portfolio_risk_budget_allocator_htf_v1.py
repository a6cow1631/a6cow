"""CLI: sealed PRBA 24-cell screen."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "lib"))

from a6research.portfolio_risk_budget_allocator_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

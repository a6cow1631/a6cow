"""G-DEMO two-week forward playbook helpers.

Hard red lines: Portfolio ENABLE stays false. Never flip AllowSend on the EA.
Plan / start counting ≠ completed ≥2 weeks ∧ ≥30 trades.
"""

from .constants import CLAIM_ID, VERSION

__all__ = ["CLAIM_ID", "VERSION"]

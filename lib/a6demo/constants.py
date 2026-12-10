"""G-DEMO constants and immutable red lines.

Playbook: ≥2 weeks AND ≥30 trades per strategy on Exness Standard Demo.
This package records / books; it never enables Portfolio EA.
"""

from __future__ import annotations

VERSION = "0.1.0-gdemo-plan"
CLAIM_ID = "G-DEMO-TWO-WEEK-PLAN-2026-12-09-V1"

ENABLE = False
ALLOW_SEND = False
ADAPT_ENABLE = False
REAL_MONEY = False

MIN_DAYS = 14
MIN_TRADES_PER_STRATEGY = 30

APPROVED_LOGIN = 277892818
APPROVED_SERVER_NEEDLES = ("trial5", "trial")
APPROVED_ACCOUNT_NAME = "standard"

LINE_MAGICS: dict[str, int] = {
    "EURUSD": 261209001,
    "USTEC": 261209002,
    "XAUUSD": 261209003,
    "US30": 261209004,
    "XAGUSD": 261209005,
}

ONESHOT_MAGIC = 261209090
LEGACY_MICRO_MAGIC = 260120909

COMMENT_PREFIX = "a6_gdemo"

SYMBOL_MAP: dict[str, list[str]] = {
    "EURUSD": ["EURUSDm", "EURUSD"],
    "USTEC": ["USTECm", "USTEC", "NAS100m", "NAS100"],
    "XAUUSD": ["XAUUSDm", "XAUUSD"],
    "US30": ["US30m", "US30", "DJ30m", "DJ30"],
    "XAGUSD": ["XAGUSDm", "XAGUSD"],
}

LOCKED_CELLS: dict[str, str] = {
    "EURUSD": "EURUSD-K0p50-TS72-SS1p25-RR2p000-AF0p50",
    "USTEC": "USTEC-K0p15-TS120-SS1p25-RR1p800-AFNA",
    "XAUUSD": "XAUUSD-K0p00-TS72-SS1p00-RR2p500-AFNA",
    "US30": "US30-FRANK-LONG-N12-N14-SHORT-K0-ATRSTOP",
    "XAGUSD": "XAGUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5",
}

MODES = ("track_only", "oneshot_allowed")

FORBIDDEN_ACTIONS = (
    "ENABLE_TRUE",
    "ALLOW_SEND_TRUE",
    "ADAPT_ENABLE_TRUE",
    "CLAIM_TWO_WEEKS_DONE_WITHOUT_THRESHOLDS",
    "SHORTEN_14D_OR_30_TRADES",
)


def red_line_payload() -> dict:
    return {
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "ADAPT_ENABLE": ADAPT_ENABLE,
        "real_money": REAL_MONEY,
        "portfolio_ea_enable_forbidden": True,
        "min_days": MIN_DAYS,
        "min_trades_per_strategy": MIN_TRADES_PER_STRATEGY,
        "auto_enable": False,
        "forbidden": list(FORBIDDEN_ACTIONS),
        "note": "G-DEMO plan/ledger only; NEVER ENABLE Portfolio; plan ≠ completed two weeks",
    }


def assert_red_lines() -> None:
    if ENABLE or ALLOW_SEND or ADAPT_ENABLE or REAL_MONEY:
        raise RuntimeError(
            "RED_LINE_VIOLATION: ENABLE/AllowSend/ADAPT_ENABLE/real_money must stay false"
        )


def all_track_magics(*, include_legacy_micro: bool = True) -> set[int]:
    out = set(LINE_MAGICS.values())
    out.add(ONESHOT_MAGIC)
    if include_legacy_micro:
        out.add(LEGACY_MICRO_MAGIC)
    return out

"""Hard red lines for the 3-year autonomy runtime skeleton.

ENABLE stays false. AllowSend stays false. Alerts never auto-ENABLE.
"""

from __future__ import annotations

VERSION = "0.1.0-skeleton"
CLAIM_ID = "AUTONOMY-RUNTIME-SKELETON-2026-12-09-V1"

# --- immutable red lines ---
ENABLE = False
ALLOW_SEND = False
ADAPT_ENABLE = False
G_11_14_PASS = True  # locked champs; ≠ ENABLE
G_PORT_PASS = False
MDD_HARD = 0.08
BARS_11_14_IMMUTABLE = True

# --- health / drift skeleton thresholds (monitor only) ---
HEARTBEAT_MAX_AGE_SEC = 6 * 60 * 60  # 6h without EA/EVENTS activity → warn
MDD_WARN_A = 0.05
MDD_WARN_B = 0.065
DRIFT_PROPOSE_SOFT = 3  # proposes in lookback → soft alert
DRIFT_PROPOSE_HARD = 8
DRIFT_LOOKBACK_HOURS = 24
PROXY_ER_SOFT_FLOOR = 0.0  # recent proxy E[R] below floor → alert

ACTOR_EA = "A6PortfolioSkeleton"
ACTOR_AUTONOMY = "A6AutonomyRuntime"

EA_NAME = "A6PortfolioSkeleton"
EA_REL_EX5 = r"Experts\A6PortSkel\A6PortfolioSkeleton.ex5"

FORBIDDEN_ACTIONS = (
    "ENABLE_TRUE",
    "ALLOW_SEND_TRUE",
    "ADAPT_ENABLE_TRUE",
    "ORDER_SEND",
    "AUTO_APPLY_LIVE_KNOBS",
)


def red_line_payload() -> dict:
    return {
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "ADAPT_ENABLE": ADAPT_ENABLE,
        "g_11_14_pass": G_11_14_PASS,
        "g_port_pass": G_PORT_PASS,
        "mdd_8pct_binding": MDD_HARD,
        "bars_11_14_immutable": BARS_11_14_IMMUTABLE,
        "auto_enable": False,
        "forbidden": list(FORBIDDEN_ACTIONS),
        "note": "autonomy skeleton monitor-only; NEVER ENABLE",
    }


def assert_red_lines() -> None:
    if ENABLE or ALLOW_SEND or ADAPT_ENABLE:
        raise RuntimeError("RED_LINE_VIOLATION: ENABLE/AllowSend/ADAPT_ENABLE must stay false")

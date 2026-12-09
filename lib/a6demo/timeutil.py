"""Timezone helpers — report Asia/Hong_Kong."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

HK = timezone(timedelta(hours=8))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def hk_now() -> datetime:
    return datetime.now(HK)


def hk_now_str() -> str:
    return hk_now().strftime("%Y-%m-%d %H:%M:%S")


def hk_iso() -> str:
    return hk_now().isoformat(timespec="seconds")


def utc_stamp(dt: datetime | None = None) -> str:
    return (dt or utc_now()).strftime("%Y%m%dT%H%M%SZ")


def parse_hk(ts: str) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM:SS' or ISO with offset into HK-aware datetime."""
    s = (ts or "").strip()
    if not s:
        raise ValueError("empty timestamp")
    if "T" in s:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=HK)
        return dt.astimezone(HK)
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=HK)

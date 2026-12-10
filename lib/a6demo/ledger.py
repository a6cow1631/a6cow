"""Auto bookkeeping: MT5 deals + slippage for G-DEMO window.

Modes:
  - track_only: pull history for G-DEMO magics / comment prefix (manual + oneshot)
  - oneshot_allowed: same tracking; separate script may place independent demo fills

Never flips Portfolio ENABLE / AllowSend.
"""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .constants import (
    APPROVED_ACCOUNT_NAME,
    APPROVED_LOGIN,
    APPROVED_SERVER_NEEDLES,
    CLAIM_ID,
    COMMENT_PREFIX,
    LINE_MAGICS,
    MIN_DAYS,
    MIN_TRADES_PER_STRATEGY,
    ONESHOT_MAGIC,
    SYMBOL_MAP,
    VERSION,
    all_track_magics,
    assert_red_lines,
    red_line_payload,
)
from .paths import (
    LAST_TICK,
    LEDGER_DIR,
    LEDGER_EVIDENCE,
    LEDGER_STATE,
    QUOTES_DIR,
    STATUS_EVIDENCE,
    STATUS_STATE,
    TERMINAL_PATH,
    TICKS_DIR,
    ensure_dirs,
)
from .session import load_session
from .timeutil import HK, hk_iso, hk_now, hk_now_str, parse_hk, utc_now, utc_stamp

try:
    import MetaTrader5 as mt5
except ImportError:  # pragma: no cover
    mt5 = None


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_float(x: float, digits: int = 12) -> float:
    if abs(x) < 1e-12:
        return 0.0
    return float(f"{x:.{digits}g}")


def quantile(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    ys = sorted(xs)
    idx = int(math.floor(q * (len(ys) - 1)))
    return clean_float(float(ys[idx]))


def mask_login(login: int) -> str:
    s = str(login)
    if len(s) <= 4:
        return "*" * len(s)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]


def line_for_symbol(symbol: str) -> str | None:
    sym = (symbol or "").upper()
    for line, cands in SYMBOL_MAP.items():
        for c in cands:
            if sym == c.upper() or sym.startswith(c.upper().rstrip("M")):
                return line
    base = sym[:-1] if sym.endswith("M") else sym
    for line in SYMBOL_MAP:
        if line.upper() == base:
            return line
    return None


def line_for_magic(magic: int) -> str | None:
    for line, m in LINE_MAGICS.items():
        if int(m) == int(magic):
            return line
    if int(magic) == ONESHOT_MAGIC:
        return None
    return None


def assert_demo_account(ai: Any) -> dict[str, Any]:
    trade_mode = int(ai.trade_mode)
    mode_name = {0: "demo", 1: "contest", 2: "real"}.get(trade_mode, str(trade_mode))
    if trade_mode != 0:
        raise SystemExit(
            f"ABORT: trade_mode={trade_mode} ({mode_name}) — real/contest forbidden"
        )
    login = int(ai.login)
    if login != APPROVED_LOGIN:
        raise SystemExit(
            f"ABORT: login={login} — only Trial5 {APPROVED_LOGIN} approved"
        )
    server = str(ai.server or "")
    if not any(n in server.lower() for n in APPROVED_SERVER_NEEDLES):
        raise SystemExit(f"ABORT: server={server!r} — expected Exness Trial demo")
    name = str(ai.name or "").strip()
    if name.lower() != APPROVED_ACCOUNT_NAME:
        raise SystemExit(
            f"ABORT: account name={name!r} — only Standard Demo approved"
        )
    return {
        "login": login,
        "login_mask": mask_login(login),
        "name": name,
        "server": server,
        "company": ai.company,
        "currency": ai.currency,
        "balance": float(ai.balance),
        "equity": float(ai.equity),
        "trade_mode": trade_mode,
        "trade_mode_name": mode_name,
    }


def mt5_init() -> dict[str, Any]:
    if mt5 is None:
        raise SystemExit("ABORT: MetaTrader5 package missing")
    if not mt5.initialize(path=TERMINAL_PATH):
        raise SystemExit(f"ABORT: mt5.initialize failed: {mt5.last_error()}")
    ai = mt5.account_info()
    if ai is None:
        mt5.shutdown()
        raise SystemExit(f"ABORT: account_info None: {mt5.last_error()}")
    return assert_demo_account(ai)


def mt5_shutdown() -> None:
    if mt5 is not None:
        mt5.shutdown()


def load_quote_cache() -> dict[str, dict[str, Any]]:
    ensure_dirs()
    out: dict[str, dict[str, Any]] = {}
    for p in QUOTES_DIR.glob("*.json"):
        try:
            row = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        deal = str(row.get("deal") or row.get("deal_ticket") or "")
        if not deal:
            continue
        out[deal] = row
    return out


def save_quote_for_deal(deal_ticket: int | str, payload: dict[str, Any]) -> None:
    ensure_dirs()
    path = QUOTES_DIR / f"deal_{deal_ticket}.json"
    _write_json(path, payload)


def deal_to_dict(d: Any) -> dict[str, Any]:
    return {
        "ticket": int(d.ticket),
        "order": int(d.order),
        "position_id": int(getattr(d, "position_id", 0) or 0),
        "symbol": d.symbol,
        "type": int(d.type),
        "entry": int(d.entry),
        "volume": float(d.volume),
        "price": float(d.price),
        "commission": float(d.commission),
        "swap": float(d.swap),
        "profit": float(d.profit),
        "fee": float(d.fee),
        "magic": int(d.magic),
        "comment": str(d.comment or ""),
        "time_utc": datetime.fromtimestamp(
            int(d.time), tz=timezone.utc
        ).isoformat(),
        "time_hk": datetime.fromtimestamp(int(d.time), tz=timezone.utc)
        .astimezone(HK)
        .strftime("%Y-%m-%d %H:%M:%S"),
    }


def _is_tracked_deal(d: Any, magics: set[int] | list[int] | set) -> bool:
    magic = int(d.magic)
    comment = str(d.comment or "")
    if magic in magics:
        return True
    if COMMENT_PREFIX in comment:
        return True
    return False


def reconstruct_adverse(
    deal: dict[str, Any], quote_cache: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    """Prefer quote-at-send cache; else try ticks around deal time; else unknown."""
    ticket = str(deal["ticket"])
    cached = quote_cache.get(ticket)
    point = 0.0
    info = (
        mt5.symbol_info(deal["symbol"])
        if mt5 is not None
        else None
    )
    if info is not None:
        point = float(info.point) or 0.0

    if cached and cached.get("quote_px") is not None:
        quote_px = float(cached["quote_px"])
        fill_px = float(deal["price"])
        dtype = int(deal["type"])
        if dtype == 0:
            adverse = fill_px - quote_px
        else:
            adverse = quote_px - fill_px
        return {
            "method": "deal_vs_quote_at_send",
            "quote_side": cached.get("quote_side"),
            "quote_px": quote_px,
            "fill_px": fill_px,
            "adverse_price": clean_float(adverse),
            "adverse_points": clean_float(adverse / point) if point else None,
            "known": True,
        }

    if mt5 is None:
        return {"method": "unknown", "known": False, "reason": "no_mt5"}

    try:
        t = datetime.fromisoformat(deal["time_utc"])
    except ValueError:
        return {"method": "unknown", "known": False, "reason": "bad_time"}

    start = t - timedelta(seconds=2)
    end = t + timedelta(seconds=2)
    ticks = mt5.copy_ticks_range(
        deal["symbol"], start, end, mt5.COPY_TICKS_ALL
    )
    if ticks is None or len(ticks) == 0:
        return {
            "method": "history_tick_miss",
            "known": False,
            "reason": "no_ticks_near_deal",
            "fill_px": float(deal["price"]),
        }

    deal_epoch = int(t.timestamp())
    best = min(ticks, key=lambda x: abs(int(x["time"]) - deal_epoch))
    bid = float(best["bid"])
    ask = float(best["ask"])
    dtype = int(deal["type"])
    quote_px = ask if dtype == 0 else bid
    fill_px = float(deal["price"])
    adverse = (fill_px - quote_px) if dtype == 0 else (quote_px - fill_px)
    return {
        "method": "deal_vs_nearby_tick",
        "quote_side": "ask" if dtype == 0 else "bid",
        "quote_px": quote_px,
        "fill_px": fill_px,
        "bid": bid,
        "ask": ask,
        "adverse_price": clean_float(adverse),
        "adverse_points": clean_float(adverse / point) if point else None,
        "known": True,
        "note": "reconstructed; prefer quote-at-send cache when available",
    }


def pull_deals_since(start_hk: datetime, magics: set[int] | list[int]) -> list[dict[str, Any]]:
    if mt5 is None:
        raise SystemExit("ABORT: MetaTrader5 package missing")
    start_utc = start_hk.astimezone(timezone.utc)
    end_utc = utc_now() + timedelta(seconds=5)
    raw = mt5.history_deals_get(start_utc, end_utc)
    if raw is None:
        return []
    quote_cache = load_quote_cache()
    out: list[dict[str, Any]] = []
    for d in raw:
        # Skip balance/credit/etc; keep trade deals.
        if int(d.type) in (2, 3, 4, 5, 6, 7):
            if int(d.entry) == 0 and int(d.type) > 1:
                continue
        if int(d.type) > 1:
            continue
        if not _is_tracked_deal(d, magics):
            continue
        row = deal_to_dict(d)
        line = line_for_magic(int(d.magic)) or line_for_symbol(str(d.symbol))
        row["strategy_line"] = line
        row["slippage"] = reconstruct_adverse(row, quote_cache)
        out.append(row)
    out.sort(key=lambda r: r.get("time_utc") or "")
    return out


def count_closed_trades(deals: list[dict[str, Any]]) -> dict[str, int]:
    """Count closed round-trips per strategy (DEAL_ENTRY_OUT / inout)."""
    counts = {k: 0 for k in LINE_MAGICS}
    counts["_unscoped"] = 0
    for d in deals:
        entry = int(d.get("entry") or 0)
        if entry not in (1, 2, 3):
            continue
        line = d.get("strategy_line")
        if line in counts:
            counts[line] += 1
        else:
            counts["_unscoped"] += 1
    return counts


def aggregate_slippage(deals: list[dict[str, Any]]) -> dict[str, Any]:
    by_line: dict[str, list[float]] = {k: [] for k in LINE_MAGICS}
    all_adv: list[float] = []
    known = 0
    unknown = 0
    for d in deals:
        slip = d.get("slippage") or {}
        if not slip.get("known"):
            unknown += 1
            continue
        known += 1
        adv = float(slip.get("adverse_price") or 0.0)
        all_adv.append(adv)
        line = d.get("strategy_line")
        if line not in by_line:
            continue
        by_line[line].append(adv)
    per: dict[str, Any] = {}
    for line, xs in by_line.items():
        per[line] = {
            "n_known": len(xs),
            "adverse_med": quantile(xs, 0.5),
            "adverse_p90": quantile(xs, 0.9),
        }
    return {
        "n_known": known,
        "n_unknown": unknown,
        "adverse_med": quantile(all_adv, 0.5),
        "adverse_p90": quantile(all_adv, 0.9),
        "per_strategy": per,
    }


def build_status(
    session: dict[str, Any],
    deals: list[dict[str, Any]],
    slip: dict[str, Any],
    trade_counts: dict[str, int],
) -> dict[str, Any]:
    start = parse_hk(str(session["clock_start_ts_hk"]))
    now = hk_now()
    days_elapsed = max(0.0, (now - start).total_seconds() / 86400.0)
    min_days = int(session.get("min_days") or MIN_DAYS)
    days_ok = days_elapsed >= float(min_days)
    strategies = list(session.get("strategies") or LINE_MAGICS.keys())
    per: dict[str, Any] = {}
    all_trade_ok = True
    for line in strategies:
        n = int(trade_counts.get(line) or 0)
        trades_ok = n >= MIN_TRADES_PER_STRATEGY
        if not trades_ok:
            all_trade_ok = False
        line_slip = ((slip.get("per_strategy") or {}) or {}).get(line) or {}
        per[line] = {
            "trades_closed": n,
            "deals": sum(1 for d in deals if d.get("strategy_line") == line),
            "min_trades": MIN_TRADES_PER_STRATEGY,
            "trades_ok": trades_ok,
            "days_elapsed": clean_float(days_elapsed, 6),
            "days_ok": days_ok,
            "adverse_med": line_slip.get("adverse_med"),
            "adverse_p90": line_slip.get("adverse_p90"),
            "line_pass_eligible": bool(days_ok and trades_ok),
        }
    eligible = bool(days_ok and all_trade_ok and strategies)
    return {
        "claim_id": CLAIM_ID,
        "version": VERSION,
        "counting_active": bool(session.get("counting_active")),
        "clock_start_ts_hk": session.get("clock_start_ts_hk"),
        "planned_end_ts_hk": session.get("planned_end_ts_hk"),
        "mode": session.get("mode"),
        "days_elapsed": clean_float(days_elapsed, 6),
        "min_days": min_days,
        "days_ok": days_ok,
        "per_strategy": per,
        "unscoped_closed_trades": int(trade_counts.get("_unscoped") or 0),
        "total_deals_tracked": len(deals),
        "slippage": {
            "adverse_med": slip.get("adverse_med"),
            "adverse_p90": slip.get("adverse_p90"),
            "n_known": slip.get("n_known"),
            "n_unknown": slip.get("n_unknown"),
        },
        "all_strategies_trade_ok": all_trade_ok,
        "g_demo_pass_eligible": eligible,
        "g_demo_pass": False,
        "ENABLE": False,
        "AllowSend": False,
        "honest_state": (
            "ELIGIBLE_AWAITING_RULING"
            if eligible
            else (
                "IN_PROGRESS"
                if session.get("counting_active")
                else "STOPPED_INCOMPLETE"
            )
        ),
        "honest_note": (
            "達門檻仍要正式 Ruling 先算 G-DEMO PASS；"
            if eligible
            else "劇本／開始計數 ≠ 已完成兩週；門檻仍係 ≥14 日 ∧ ≥30 單／策略"
        ),
        "written_ts_hk": hk_now_str(),
        "written_ts_hk_iso": hk_iso(),
    }


def run_ledger_tick(*, write_tick_file: bool = True) -> dict[str, Any]:
    """One bookkeeping tick: pull deals, update ledger + status. Never ENABLE."""
    assert_red_lines()
    ensure_dirs()
    session = load_session()
    if not session:
        raise RuntimeError("no G-DEMO session — run start counting first")

    account = mt5_init()
    try:
        include_legacy = bool(session.get("include_legacy_micro", True))
        magics = all_track_magics(include_legacy_micro=include_legacy)

        session_magics = set(
            int(v)
            for v in (session.get("line_magics") or {}).values()
        )
        session_magics.add(
            int(session.get("oneshot_magic") or ONESHOT_MAGIC)
        )
        if include_legacy:
            from .constants import LEGACY_MICRO_MAGIC

            session_magics.add(LEGACY_MICRO_MAGIC)
        magics = magics & session_magics if session_magics else magics

        start = parse_hk(str(session["clock_start_ts_hk"]))
        deals = pull_deals_since(start, magics)
        # Preserve already-booked deals if MT5 history is empty/partial
        # (headless init can return account_info but no deal history).
        history_gap = False
        prior_deals: list[dict[str, Any]] = []
        if LEDGER_STATE.is_file():
            try:
                prior = json.loads(LEDGER_STATE.read_text(encoding="utf-8"))
                prior_deals = list(prior.get("deals") or [])
            except (OSError, json.JSONDecodeError):
                prior_deals = []
        if prior_deals:
            by_ticket: dict[int, dict[str, Any]] = {}
            for row in prior_deals:
                try:
                    by_ticket[int(row["ticket"])] = row
                except (KeyError, TypeError, ValueError):
                    continue
            for row in deals:
                try:
                    by_ticket[int(row["ticket"])] = row
                except (KeyError, TypeError, ValueError):
                    continue
            merged = sorted(
                by_ticket.values(), key=lambda r: r.get("time_utc") or ""
            )
            if len(deals) < len(prior_deals):
                history_gap = True
            deals = merged
        trade_counts = count_closed_trades(deals)
        slip = aggregate_slippage(deals)
        status = build_status(session, deals, slip, trade_counts)

        commission_sum = clean_float(
            sum(float(d.get("commission") or 0) for d in deals)
        )
        fee_sum = clean_float(sum(float(d.get("fee") or 0) for d in deals))
        profit_sum = clean_float(sum(float(d.get("profit") or 0) for d in deals))

        stamp = utc_stamp()
        ledger: dict[str, Any] = {
            "claim_id": CLAIM_ID,
            "version": VERSION,
            "tick_stamp_utc": stamp,
            "tick_ts_hk": hk_now_str(),
            "account": account,
            "session": {
                "clock_start_ts_hk": session.get("clock_start_ts_hk"),
                "mode": session.get("mode"),
                "counting_active": session.get("counting_active"),
            },
            "magics_tracked": sorted(magics),
            "deals": deals,
            "trade_counts_closed": trade_counts,
            "slippage": slip,
            "sums": {
                "commission": commission_sum,
                "fee": fee_sum,
                "profit": profit_sum,
            },
            "status_snapshot": {
                "days_elapsed": status["days_elapsed"],
                "days_ok": status["days_ok"],
                "g_demo_pass_eligible": status["g_demo_pass_eligible"],
                "g_demo_pass": False,
                "honest_state": status["honest_state"],
            },
            "red_lines": red_line_payload(),
            "ENABLE": False,
            "AllowSend": False,
            "history_gap": history_gap,
            "note": "auto ledger tick — plan ≠ completed two weeks; never ENABLE",
        }
        body = json.dumps(
            ledger, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        ledger["sha256_body"] = _sha256_bytes(body)

        _write_json(LEDGER_STATE, ledger)
        _write_json(LEDGER_EVIDENCE, ledger)
        _write_json(STATUS_STATE, status)
        _write_json(STATUS_EVIDENCE, status)

        tick_path = None
        if write_tick_file:
            tick_path = TICKS_DIR / f"tick_{stamp}.json"
            _write_json(
                tick_path,
                {"ledger_sha256": ledger["sha256_body"], **ledger},
            )
            day = hk_now().strftime("%Y%m%d")
            _write_json(
                LEDGER_DIR / f"deals_{day}.json",
                {"deals": deals, "asof_hk": hk_now_str()},
            )

        out = {
            "ok": True,
            "claim_id": CLAIM_ID,
            "tick_stamp_utc": stamp,
            "tick_path": str(tick_path) if tick_path else None,
            "deals": len(deals),
            "trade_counts_closed": trade_counts,
            "slippage": {
                "adverse_med": slip.get("adverse_med"),
                "adverse_p90": slip.get("adverse_p90"),
                "n_known": slip.get("n_known"),
                "n_unknown": slip.get("n_unknown"),
            },
            "status": status,
            "ENABLE": False,
            "AllowSend": False,
            "honest_state": status["honest_state"],
            "g_demo_pass": False,
            "plan_is_not_completed_two_weeks": True,
            "history_gap": history_gap,
        }
        _write_json(LAST_TICK, out)
        return out
    finally:
        mt5_shutdown()

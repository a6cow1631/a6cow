#!/usr/bin/env python3
"""Independent G-DEMO oneshot micro open/close. Never flips Portfolio ENABLE/AllowSend.

Requires:
  - session mode == oneshot_allowed
  - explicit --i-approve-demo-oneshot
  - Exness Standard Demo Trial5 login only
  - end flat for this magic/comment
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[2]
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from a6demo.constants import (  # noqa: E402
    COMMENT_PREFIX,
    LINE_MAGICS,
    ONESHOT_MAGIC,
    SYMBOL_MAP,
    assert_red_lines,
)
from a6demo.ledger import (  # noqa: E402
    mt5_init,
    mt5_shutdown,
    save_quote_for_deal,
)
from a6demo.paths import EVIDENCE_DIR, ensure_dirs  # noqa: E402
from a6demo.session import load_session  # noqa: E402
from a6demo.timeutil import hk_now_str, utc_now, utc_stamp  # noqa: E402

try:
    import MetaTrader5 as mt5
except ImportError:  # pragma: no cover
    mt5 = None

DEVIATION = 50
SLEEP_AFTER_OPEN_S = 0.35
SLEEP_AFTER_CLOSE_S = 0.35
COMMENT_OPEN = f"{COMMENT_PREFIX}_oneshot"
COMMENT_FLAT = f"{COMMENT_PREFIX}_flat"
MAX_ROUNDS_PER_LINE_PER_DAY = 3
MAX_ROUNDS_TOTAL_PER_DAY = 15


def _hk_day() -> str:
    return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")


def _cadence_path() -> Path:
    ensure_dirs()
    return EVIDENCE_DIR / "oneshot_cadence.json"


def _load_cadence() -> dict[str, Any]:
    p = _cadence_path()
    if not p.is_file():
        return {"day_hk": _hk_day(), "per_line": {}, "total": 0}
    try:
        row = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"day_hk": _hk_day(), "per_line": {}, "total": 0}
    if row.get("day_hk") != _hk_day():
        return {"day_hk": _hk_day(), "per_line": {}, "total": 0}
    return row


def _save_cadence(row: dict[str, Any]) -> None:
    _cadence_path().write_text(
        json.dumps(row, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def resolve_symbol(line: str) -> str:
    cands = SYMBOL_MAP.get(line) or []
    for cand in cands:
        if mt5.symbol_info(cand) is not None:
            return cand
    raise SystemExit(f"ABORT: none of {cands} present for line={line}")


def ensure_selected(symbol: str) -> Any:
    info = mt5.symbol_info(symbol)
    if info is None:
        raise RuntimeError(f"symbol missing: {symbol}")
    if not info.visible:
        if not mt5.symbol_select(symbol, True):
            raise RuntimeError(
                f"symbol_select failed: {symbol} err={mt5.last_error()}"
            )
    return mt5.symbol_info(symbol)


def filling_mode(info: Any) -> int:
    filling = int(info.filling_mode)
    if filling & 1:
        return mt5.ORDER_FILLING_IOC
    if filling & 2:
        return mt5.ORDER_FILLING_FOK
    return mt5.ORDER_FILLING_RETURN


def round_volume(info: Any, vol: float) -> float:
    step = float(info.volume_step) or 0.01
    n = math.floor(vol / step + 1e-12)
    out = max(float(info.volume_min), n * step)
    out = min(out, float(info.volume_max))
    decimals = max(
        0,
        len(str(step).rstrip("0").split(".")[-1]) if "." in str(step) else 0,
    )
    return float(f"{out:.{decimals}f}")


def market_order(
    symbol: str,
    order_type: int,
    volume: float,
    info: Any,
    *,
    position_ticket: int | None = None,
) -> dict[str, Any]:
    request: dict[str, Any] = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": order_type,
        "price": 0.0,
        "deviation": DEVIATION,
        "magic": ONESHOT_MAGIC,
        "comment": COMMENT_OPEN if position_ticket is None else COMMENT_FLAT,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": filling_mode(info),
    }
    if position_ticket is not None:
        request["position"] = int(position_ticket)

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return {"ok": False, "error": "no_tick", "request": request, "quoted": {}}
    if order_type == mt5.ORDER_TYPE_BUY:
        request["price"] = float(tick.ask)
        quote_side = "ask"
        quote_px = float(tick.ask)
    else:
        request["price"] = float(tick.bid)
        quote_side = "bid"
        quote_px = float(tick.bid)
    quoted = {
        "bid": float(tick.bid),
        "ask": float(tick.ask),
        "quote_side": quote_side,
        "quote_px": quote_px,
        "time_utc": utc_now().isoformat(),
        "time_hk": hk_now_str(),
    }
    result = mt5.order_send(request)
    if result is None:
        return {
            "ok": False,
            "error": f"order_send None last_error={mt5.last_error()}",
            "request": {k: v for k, v in request.items() if k != "action"},
            "quoted": quoted,
        }
    out: dict[str, Any] = {
        "ok": result.retcode == mt5.TRADE_RETCODE_DONE,
        "retcode": int(result.retcode),
        "deal": int(result.deal),
        "order": int(result.order),
        "volume": float(result.volume),
        "price": float(result.price),
        "comment": result.comment,
        "quoted": quoted,
    }
    if order_type == mt5.ORDER_TYPE_BUY:
        adverse = float(result.price) - quote_px
    else:
        adverse = quote_px - float(result.price)
    point = float(info.point) or 1.0
    out["slippage"] = {
        "method": "deal_vs_quote_at_send",
        "quote_side": quote_side,
        "quote_px": quote_px,
        "fill_px": float(result.price),
        "adverse_price": adverse,
        "adverse_points": adverse / point,
        "known": True,
    }
    if out["ok"] and out["deal"] > 0:
        save_quote_for_deal(
            out["deal"],
            {
                "deal": out["deal"],
                "deal_ticket": out["deal"],
                "symbol": symbol,
                "line": None,
                "quote_side": quote_side,
                "quote_px": quote_px,
                "bid": quoted["bid"],
                "ask": quoted["ask"],
                "time_utc": quoted["time_utc"],
                "time_hk": quoted["time_hk"],
                "magic": ONESHOT_MAGIC,
                "comment": request["comment"],
            },
        )
    return out


def close_position(pos: Any) -> dict[str, Any]:
    info = ensure_selected(pos.symbol)
    if int(pos.type) == mt5.POSITION_TYPE_BUY:
        order_type = mt5.ORDER_TYPE_SELL
    else:
        order_type = mt5.ORDER_TYPE_BUY
    return market_order(
        pos.symbol,
        order_type,
        float(pos.volume),
        info,
        position_ticket=int(pos.ticket),
    )


def flatten_oneshot() -> list[dict[str, Any]]:
    actions = []
    positions = mt5.positions_get() or []
    for pos in positions:
        if int(pos.magic) != ONESHOT_MAGIC and COMMENT_PREFIX not in str(
            pos.comment
        ):
            continue
        actions.append(
            {
                "action": "close",
                "ticket": int(pos.ticket),
                "symbol": pos.symbol,
                "result": close_position(pos),
            }
        )
        time.sleep(SLEEP_AFTER_CLOSE_S)
    return actions


def find_open_position(broker: str) -> Any | None:
    positions = mt5.positions_get(symbol=broker) or []
    for pos in positions:
        if int(pos.magic) != ONESHOT_MAGIC and COMMENT_OPEN not in str(
            pos.comment
        ):
            continue
        return pos
    return None


def main() -> int:
    assert_red_lines()
    ap = argparse.ArgumentParser(description="G-DEMO independent oneshot micro fill")
    ap.add_argument(
        "--i-approve-demo-oneshot",
        action="store_true",
        required=True,
        help="required approval flag (no silent sends)",
    )
    ap.add_argument(
        "--line",
        required=True,
        choices=list(LINE_MAGICS.keys()),
        help="strategy line",
    )
    ap.add_argument(
        "--side",
        choices=["buy", "sell"],
        default="buy",
        help="open side (default buy)",
    )
    args = ap.parse_args()

    if not args.i_approve_demo_oneshot:
        raise SystemExit("ABORT: missing --i-approve-demo-oneshot")

    session = load_session()
    if not session or not session.get("counting_active"):
        raise SystemExit("ABORT: no active G-DEMO session — run start first")
    if session.get("mode") != "oneshot_allowed":
        raise SystemExit(
            f"ABORT: session mode={session.get('mode')!r} "
            "(need oneshot_allowed; do not --force rewrite clock)"
        )

    cadence = _load_cadence()
    per = dict(cadence.get("per_line") or {})
    line_used = int(per.get(args.line) or 0)
    total_used = int(cadence.get("total") or 0)
    if line_used >= MAX_ROUNDS_PER_LINE_PER_DAY:
        raise SystemExit(
            f"ABORT: daily per-line oneshot limit "
            f"{MAX_ROUNDS_PER_LINE_PER_DAY} reached for {args.line}"
        )
    if total_used >= MAX_ROUNDS_TOTAL_PER_DAY:
        raise SystemExit(
            f"ABORT: daily total oneshot limit {MAX_ROUNDS_TOTAL_PER_DAY} reached"
        )

    account = mt5_init()
    out: dict[str, Any] = {
        "ok": False,
        "stamp_utc": utc_stamp(),
        "line": args.line,
        "side": args.side,
        "magic": ONESHOT_MAGIC,
        "ENABLE": False,
        "AllowSend": False,
        "account": account,
    }
    try:
        broker = resolve_symbol(args.line)
        info = ensure_selected(broker)
        vol = round_volume(info, float(info.volume_min))
        order_type = (
            mt5.ORDER_TYPE_BUY if args.side == "buy" else mt5.ORDER_TYPE_SELL
        )
        open_res = market_order(broker, order_type, vol, info)
        time.sleep(SLEEP_AFTER_OPEN_S)
        pos = find_open_position(broker)
        close_res = (
            close_position(pos)
            if pos is not None
            else {"ok": False, "error": "no_open_position"}
        )
        time.sleep(SLEEP_AFTER_CLOSE_S)
        leftover = flatten_oneshot()
        positions = mt5.positions_get() or []
        leftover_n = sum(
            1
            for p in positions
            if int(p.magic) == ONESHOT_MAGIC
            or COMMENT_PREFIX in str(p.comment)
        )
        ok = bool(open_res.get("ok") and close_res.get("ok") and leftover_n == 0)
        if ok:
            per[args.line] = line_used + 1
            cadence["per_line"] = per
            cadence["total"] = total_used + 1
            cadence["day_hk"] = _hk_day()
            _save_cadence(cadence)
        out.update(
            {
                "ok": ok,
                "symbol": broker,
                "volume": vol,
                "open": open_res,
                "close": close_res,
                "flatten": leftover,
                "leftover_positions": leftover_n,
                "cadence": {
                    "day_hk": cadence["day_hk"],
                    "line_used": int(per.get(args.line) or 0),
                    "total_used": int(cadence.get("total") or 0),
                    "max_per_line": MAX_ROUNDS_PER_LINE_PER_DAY,
                    "max_total": MAX_ROUNDS_TOTAL_PER_DAY,
                },
            }
        )
        evidence = EVIDENCE_DIR / "oneshot_round"
        evidence.mkdir(parents=True, exist_ok=True)
        path = evidence / f"oneshot_{args.line}_{utc_stamp()}.json"
        path.write_text(
            json.dumps(out, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        out["evidence_path"] = str(path)
        print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
        return 0 if ok else 1
    finally:
        mt5_shutdown()


if __name__ == "__main__":
    raise SystemExit(main())

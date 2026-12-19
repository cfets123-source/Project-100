"""Long-term pot: the "Long-term investing" share of approved prop payouts, bought and held in Alpaca.

Owner's choice (12/19): QQQ. It starts in paper mode and goes live only when the owner switches it on the dashboard.
* Approving a payout split adds that bucket's dollars to `pending`.
* The allocator worker for the same mode calls `step()` each cycle. When the market is open and the owner's deposit has
  arrived (live: account cash covers what is pending), it buys the fund with fractional shares and records it.
* The allocator subtracts the pot (pending cash + shares held) from the account, so its trading never spends or sells
  the long-term money. Nothing here ever sells.
"""
from __future__ import annotations

import datetime as dt
import json
import uuid

from sqlalchemy import text

# Self-contained on purpose: the allocator image predates the AppState model and prop_feed, so the shared
# app_state table (created by the API) is read and written with plain SQL.


KEY = "longterm_pot"
SYMBOL = "QQQ"
MIN_BUY_USD = 1.0
MODES = ("paper", "live")


def _get(db, key, default=None):
    row = db.execute(text("SELECT value FROM app_state WHERE key = :k"), {"k": key}).first()
    return json.loads(row[0]) if row else default


def _put(db, key, value):
    db.execute(text("INSERT INTO app_state (key, value) VALUES (:k, :v) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value"),
               {"k": key, "v": json.dumps(value, default=str)})


def pot(db) -> dict:
    p = _get(db, KEY)
    if not p:
        p = {"symbol": SYMBOL, "mode": "paper", "pending": 0.0, "qty": 0.0, "cost": 0.0, "history": []}
    return p


def _save(db, p):
    p["history"] = (p.get("history") or [])[-100:]
    _put(db, KEY, p)
    db.commit()


def add_pending(db, amount: float, note: str = "") -> dict:
    p = pot(db)
    if amount > 0:
        p["pending"] = round(p.get("pending", 0.0) + amount, 2)
        p["history"].append({"at": dt.datetime.now(dt.timezone.utc).isoformat(), "kind": "approved",
                             "usd": round(amount, 2), "note": note[:80]})
        _save(db, p)
    return p


def set_mode(db, mode: str) -> dict:
    if mode not in MODES:
        raise ValueError("mode must be paper or live")
    p = pot(db)
    if p.get("mode") != mode:
        p["history"].append({"at": dt.datetime.now(dt.timezone.utc).isoformat(), "kind": "mode", "mode": mode,
                             "carried_pending": p.get("pending", 0.0)})
        if mode == "live":   # paper shares are not real money: the live pot starts from zero shares
            p["paper_qty"], p["paper_cost"] = p.get("qty", 0.0), p.get("cost", 0.0)
            p["qty"], p["cost"] = 0.0, 0.0
        p["mode"] = mode
        _save(db, p)
    return p


def reserved(db, mode: str) -> dict | None:
    """What the allocator must leave alone in this account: pending cash and the pot's shares."""
    p = pot(db)
    if p.get("mode") != mode:
        return None
    return {"symbol": p.get("symbol", SYMBOL), "pending": float(p.get("pending") or 0), "qty": float(p.get("qty") or 0)}


def _confirm(p, adapter):
    for h in p.get("history") or []:
        if h.get("kind") == "buy" and not h.get("final") and h.get("order_id"):
            try:
                o = adapter.get_order_status(h["order_id"])
            except Exception:
                continue
            status = str(o.get("status"))
            if status == "filled" and o.get("filled_avg_price"):
                fq, fp = float(o.get("filled_qty") or h["qty"]), float(o["filled_avg_price"])
                p["qty"] = round(p["qty"] - h["qty"] + fq, 6)
                p["cost"] = round(p["cost"] - h["usd"] + fq * fp, 2)
                h.update(final=True, qty=fq, price=fp, usd=round(fq * fp, 2))
            elif status in {"canceled", "expired", "rejected"}:
                p["qty"] = round(p["qty"] - h["qty"], 6)
                p["cost"] = round(p["cost"] - h["usd"], 2)
                p["pending"] = round(p["pending"] + h["usd"], 2)   # try again next session
                h.update(final=True, failed=status)


def step(db, adapter, mode: str, *, market_open: bool, cash: float, ask: float | None, floor_qty) -> dict | None:
    """Called by the allocator each cycle before it plans its own trades. Buys only; never sells."""
    p = pot(db)
    if p.get("mode") != mode:
        return None
    _confirm(p, adapter)
    pending = float(p.get("pending") or 0)
    out = {"symbol": p["symbol"], "pending": pending, "qty": p.get("qty", 0.0)}
    if pending < MIN_BUY_USD or not market_open or not ask:
        _save(db, p)
        return out
    if mode == "live" and cash + 0.01 < pending:
        out["waiting"] = "deposit not arrived yet"
        _save(db, p)
        return out
    qty = floor_qty(pending, ask)
    if qty <= 0 or qty * ask < MIN_BUY_USD:
        _save(db, p)
        return out
    from app.brokers.base import OrderRequest
    try:
        res = adapter.place_order(OrderRequest(symbol=p["symbol"], side="buy", quantity=qty, order_type="market",
                                               time_in_force="day", client_order_id=f"ltpot-{uuid.uuid4().hex[:16]}"))
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"[:200]
        _save(db, p)
        return out
    usd = round(qty * ask, 2)
    p["pending"] = round(max(0.0, pending - usd), 2)
    p["qty"] = round(p.get("qty", 0.0) + qty, 6)
    p["cost"] = round(p.get("cost", 0.0) + usd, 2)
    p["history"].append({"at": dt.datetime.now(dt.timezone.utc).isoformat(), "kind": "buy", "mode": mode,
                         "qty": qty, "usd": usd, "order_id": res.order_id})
    _save(db, p)
    out.update(bought_qty=qty, bought_usd=usd, pending=p["pending"])
    return out

"""Prop scorecard: what the prop route has cost (fees) versus what it has paid (payouts).

Entered by the owner from the dashboard. The server only stores the numbers; it never moves money.
"""
from __future__ import annotations

import datetime as dt
import secrets

from app.services.prop_feed import _get, _put

KEY = "prop_ledger"
KINDS = ("fee", "payout")
MAX_ENTRIES = 1000
# Known purchases at the time this was built (12/19); the owner checks and edits them on the dashboard.
SEED = [
    ("2026-10-21", "fee", 49.0, "Topstep 50K Combine #1 - first month (check)"),
    ("2026-11-21", "fee", 49.0, "Topstep 50K Combine #1 - renewal (check)"),
    ("2026-12-17", "fee", 149.0, "Express Funded activation, Standard (check)"),
    ("2026-12-18", "fee", 49.0, "Topstep 50K Combine #2 (check)"),
]


def _entry(date, kind, amount, note):
    return {"id": secrets.token_hex(6), "date": date, "kind": kind, "amount": round(float(amount), 2), "note": note}


def entries(db) -> list[dict]:
    rows = _get(db, KEY)
    if rows is None:
        rows = [_entry(*s) for s in SEED]
        _put(db, KEY, rows)
        db.commit()
    return sorted(rows, key=lambda e: (e["date"], e["id"]), reverse=True)


def add(db, data: dict) -> dict:
    kind = str(data.get("kind") or "")
    if kind not in KINDS:
        raise ValueError("kind must be fee or payout")
    try:
        amount = float(data.get("amount"))
    except (TypeError, ValueError):
        raise ValueError("amount must be a number")
    if not 0 < amount <= 1_000_000:
        raise ValueError("amount must be between 0 and 1,000,000")
    date = str(data.get("date") or dt.date.today().isoformat())
    try:
        dt.date.fromisoformat(date)
    except ValueError:
        raise ValueError("date must be YYYY-MM-DD")
    note = str(data.get("note") or "")[:120]
    rows = entries(db)
    e = _entry(date, kind, amount, note)
    rows.append(e)
    _put(db, KEY, rows[-MAX_ENTRIES:])
    db.commit()
    return e


def remove(db, entry_id: str) -> bool:
    rows = entries(db)
    keep = [e for e in rows if e["id"] != entry_id]
    if len(keep) == len(rows):
        return False
    _put(db, KEY, keep)
    db.commit()
    return True

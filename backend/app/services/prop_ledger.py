"""Prop scorecard: what the prop route has cost (fees) versus what it has paid (payouts), filled in automatically.

Automatic entries are worked out from the bot's own reports (no typing needed):
  * a new Combine or Express Funded account appearing  -> its purchase / activation fee
  * a Combine still running 30, 60, ... days later      -> a monthly renewal fee
  * a Combine balance jumping back up overnight         -> a reset fee
  * a funded balance dropping overnight with no trading -> a payout (the trader's 90% share)
The owner can still add a manual entry or hide a wrong automatic one. Payout recommendations follow the 30/70 rule and
are only recorded when the owner clicks Approve. The server only stores numbers; it never moves money.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import secrets

from app.services.prop_feed import _get, _put

KEY, HIDDEN_KEY, ALLOC_KEY = "prop_ledger", "prop_ledger_hidden", "prop_allocations"
KINDS = ("fee", "payout")
MAX_ENTRIES = 1000
COMBINE_PRICE = {50: 49.0, 100: 99.0, 150: 199.0}   # Topstep Trading Combine, Standard path, per month
ACTIVATION_FEE = 149.0                               # Express Funded activation, Standard path
SPLIT = 0.90                                         # trader's share of a payout
PAYOUT_MIN = 50.0                                    # overnight funded-balance drops smaller than this are ignored
RESET_MIN = 500.0                                    # overnight Combine jumps bigger than this count as a reset
MAX_FUNDED = 5
RESERVE_TARGET = 500.0                               # cash kept for fees and losing months
# Combine #1 (passed 12/17) is no longer reported by the bot, so its two months are entered once by hand.
SEED = [
    ("2026-10-21", "fee", 49.0, "Topstep 50K Combine #1 - first month"),
    ("2026-11-21", "fee", 49.0, "Topstep 50K Combine #1 - renewal"),
]


def _entry(date, kind, amount, note, source="manual", eid=None):
    return {"id": eid or secrets.token_hex(6), "date": date, "kind": kind, "amount": round(float(amount), 2),
            "note": note, "source": source}


def _manual(db) -> list[dict]:
    rows = _get(db, KEY)
    if rows is None:
        rows = [_entry(*s) for s in SEED]
        _put(db, KEY, rows)
        db.commit()
    return rows


def _aid(*parts) -> str:
    return "auto-" + hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:10]


def _kind(row, acct) -> str:
    k = (row or {}).get("kind") or ""
    if not k:
        name = acct.upper()
        k = "combine" if ("KTC" in name or "COMBINE" in name) else "funded" if "EXPRESS" in name else ""
    return k


def _size(acct, latest_by) -> int:
    st = (latest_by.get(acct) or {}).get("status") or {}
    try:
        return int(st.get("size_k") or 50)
    except (TypeError, ValueError):
        return 50


def auto_entries(db, today: dt.date | None = None) -> list[dict]:
    today = today or dt.datetime.now(dt.timezone.utc).date()
    daily = _get(db, "prop_daily", {}) or {}
    latest = _get(db, "prop_latest") or {}
    latest_by = {a.get("account"): a for a in latest.get("accounts") or []}
    out = []
    for acct, rows in daily.items():
        days = sorted(rows)
        if not days:
            continue
        firm = (rows[days[0]] or {}).get("firm") or (latest_by.get(acct) or {}).get("firm") or "Topstep"
        if "topstep" not in firm.lower():
            continue   # Eightcap and others: fees entered by hand
        kind, size, tail = _kind(rows[days[-1]], acct), _size(acct, latest_by), acct[-4:]
        first = dt.date.fromisoformat(days[0])
        if kind == "combine":
            price = COMBINE_PRICE.get(size, COMBINE_PRICE[50])
            out.append(_entry(days[0], "fee", price, f"Topstep {size}K Combine ·{tail} (auto)", "auto", _aid(acct, "buy")))
            st = ((latest_by.get(acct) or {}).get("status") or {}).get("state") or {}
            alive = acct in latest_by and not st.get("passed") and not st.get("finished")
            last = today if alive else dt.date.fromisoformat(days[-1])
            n = 1
            while first + dt.timedelta(days=30 * n) <= last:
                d = first + dt.timedelta(days=30 * n)
                out.append(_entry(d.isoformat(), "fee", price, f"Topstep {size}K Combine ·{tail} renewal (auto)", "auto",
                                  _aid(acct, "renew", n)))
                n += 1
        elif kind == "funded":
            out.append(_entry(days[0], "fee", ACTIVATION_FEE, f"Express Funded ·{tail} activation (auto)", "auto",
                              _aid(acct, "activate")))
        for prev, day in zip(days, days[1:]):
            p_end, start = (rows[prev] or {}).get("end"), (rows[day] or {}).get("start")
            if not isinstance(p_end, (int, float)) or not isinstance(start, (int, float)):
                continue
            gap = p_end - start
            if kind == "funded" and gap >= PAYOUT_MIN:
                out.append(_entry(day, "payout", gap * SPLIT, f"Payout from ·{tail}: {gap:,.2f} withdrawn, 90% to you (auto)",
                                  "auto", _aid(acct, "payout", day)))
            elif kind == "combine" and -gap >= RESET_MIN:
                out.append(_entry(day, "fee", COMBINE_PRICE.get(size, COMBINE_PRICE[50]),
                                  f"Combine ·{tail} reset (auto, check price)", "auto", _aid(acct, "reset", day)))
    return out


def entries(db) -> list[dict]:
    hidden = set(_get(db, HIDDEN_KEY, []) or [])
    rows = [dict(e, source=e.get("source", "manual")) for e in _manual(db)]
    rows += [e for e in auto_entries(db) if e["id"] not in hidden]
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
    rows = _manual(db)
    e = _entry(date, kind, amount, str(data.get("note") or "")[:120])
    rows.append(e)
    _put(db, KEY, rows[-MAX_ENTRIES:])
    db.commit()
    return e


def remove(db, entry_id: str) -> bool:
    """Deletes a manual entry, or hides an automatic one (so a wrong guess can be dismissed)."""
    if entry_id.startswith("auto-"):
        if entry_id not in {e["id"] for e in auto_entries(db)}:
            return False
        hidden = _get(db, HIDDEN_KEY, []) or []
        if entry_id not in hidden:
            hidden.append(entry_id)
            _put(db, HIDDEN_KEY, hidden)
            db.commit()
        return True
    rows = _manual(db)
    keep = [e for e in rows if e["id"] != entry_id]
    if len(keep) == len(rows):
        return False
    _put(db, KEY, keep)
    db.commit()
    return True


# ---------------- payout plan: recommendation + one-click approval ----------------

def _bucket_totals(allocs) -> dict:
    tot = {}
    for a in allocs:
        for b in a.get("buckets") or []:
            tot[b["name"]] = round(tot.get(b["name"], 0) + b["amount"], 2)
    return tot


def recommendation(db, ledger: list[dict] | None = None) -> dict | None:
    """Claude's split for payouts not yet approved. 30% is always the owner's income; the 70% is diversified."""
    ledger = ledger if ledger is not None else entries(db)
    allocs = _get(db, ALLOC_KEY, []) or []
    done = {pid for a in allocs for pid in a.get("payout_ids") or []}
    new = [e for e in ledger if e["kind"] == "payout" and e["id"] not in done]
    if not new:
        return None
    total = round(sum(e["amount"] for e in new), 2)
    latest = _get(db, "prop_latest") or {}
    accts = latest.get("accounts") or []
    kinds = [((a.get("status") or {}).get("kind") or ((a.get("status") or {}).get("state") or {}).get("kind") or "") for a in accts]
    funded, combines = kinds.count("funded"), kinds.count("combine")
    fees = sum(e["amount"] for e in ledger if e["kind"] == "fee")
    pays = sum(e["amount"] for e in ledger if e["kind"] == "payout")
    reserve = _bucket_totals(allocs).get("Safety reserve", 0)
    plan = [["Bills (your income)", 0.30, "Your 30% - pay yourself."]]
    if funded >= MAX_FUNDED:
        plan.append(["Own trading account", 0.30, "All 5 funded slots are full: grow your own account (no firm caps)."])
        growth_room = False
    else:
        growth_room = True
        plan.append(["Prop growth", 0.30, f"{funded}/5 funded, {combines} Combine(s) running: fund the next Combines."])
    need_reserve = reserve < RESERVE_TARGET
    lt = 0.25 if need_reserve else 0.40
    if not growth_room:
        lt = 0.30 if need_reserve else 0.40
    plan.append(["Long-term investing", lt, "Broad long-term holdings so the $1M goal never rides on one strategy."])
    if need_reserve:
        res = round(1 - sum(p[1] for p in plan), 2)
        plan.append(["Safety reserve", res, f"Reserve is {reserve:,.0f} of {RESERVE_TARGET:,.0f}: covers fees and losing months."])
    else:
        plan[-1][1] = round(1 - sum(p[1] for p in plan[:-1]), 2)
    why = (f"Prop route net {pays - fees:+,.0f} so far (fees {fees:,.0f}, payouts {pays:,.0f}). "
           + ("Still in the investment phase, so growth is kept modest and part goes to safety." if pays < fees
              else "The prop route is paying for itself."))
    buckets = [{"name": n, "pct": p, "amount": round(total * p, 2), "why": w} for n, p, w in plan]
    sig = hashlib.sha1(("|".join(sorted(e["id"] for e in new)) + str([(b["name"], b["pct"]) for b in buckets])).encode()).hexdigest()[:12]
    return {"sig": sig, "payout_ids": [e["id"] for e in new], "total": total, "buckets": buckets, "why": why}


def approve(db, sig: str) -> dict:
    rec = recommendation(db)
    if not rec or rec["sig"] != sig:
        raise ValueError("the recommendation changed - refresh and review it again")
    allocs = _get(db, ALLOC_KEY, []) or []
    a = {"id": secrets.token_hex(6), "approved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
         "payout_ids": rec["payout_ids"], "total": rec["total"], "buckets": rec["buckets"]}
    allocs.append(a)
    _put(db, ALLOC_KEY, allocs)
    db.commit()
    from app.services import longterm_pot   # the owner's click authorizes the long-term buy (QQQ) in Alpaca
    lt = sum(b["amount"] for b in rec["buckets"] if b["name"] == "Long-term investing")
    pot = longterm_pot.add_pending(db, lt, note=f"approved split {a['id']}")
    a["longterm"] = {"usd": round(lt, 2), "symbol": pot["symbol"], "mode": pot["mode"]}
    return a


def summary(db) -> dict:
    led = entries(db)
    allocs = _get(db, ALLOC_KEY, []) or []
    from app.services import longterm_pot
    pot = dict(longterm_pot.pot(db))
    pot["history"] = (pot.get("history") or [])[-10:]
    return {"ledger": led, "recommendation": recommendation(db, led), "allocations": allocs[-20:],
            "bucket_totals": _bucket_totals(allocs), "pot": pot}

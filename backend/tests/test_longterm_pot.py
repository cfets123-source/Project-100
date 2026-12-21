from types import SimpleNamespace

from app.db.session import SessionLocal
from app.models import models
from app.services import longterm_pot
from app.strategies.allocator import floor_qty


class FakeAdapter:
    def __init__(self, status="filled"):
        self.orders, self.status = [], status

    def place_order(self, req):
        self.orders.append(req)
        return SimpleNamespace(order_id=f"o{len(self.orders)}")

    def get_order_status(self, oid):
        return {"status": self.status, "filled_qty": self.orders[-1].quantity, "filled_avg_price": 500.0}


def _clean():
    db = SessionLocal()
    row = db.get(models.AppState, "longterm_pot")
    if row:
        db.delete(row)
    db.commit()
    return db


def test_pot_buys_only_in_its_mode_and_waits_for_the_live_deposit():
    db = _clean()
    longterm_pot.add_pending(db, 382.5, "test")
    ad = FakeAdapter()
    assert longterm_pot.step(db, ad, "live", market_open=True, cash=1000, ask=500.0, floor_qty=floor_qty) is None
    out = longterm_pot.step(db, ad, "paper", market_open=False, cash=1e5, ask=500.0, floor_qty=floor_qty)
    assert out["pending"] == 382.5 and not ad.orders            # market closed: nothing bought
    out = longterm_pot.step(db, ad, "paper", market_open=True, cash=1e5, ask=500.0, floor_qty=floor_qty)
    assert ad.orders[0].symbol == "QQQ" and ad.orders[0].side == "buy" and out["bought_usd"] <= 382.5
    assert longterm_pot.reserved(db, "paper")["pending"] < 1
    longterm_pot.set_mode(db, "live")
    assert longterm_pot.pot(db)["qty"] == 0                     # paper shares never count as real money
    longterm_pot.add_pending(db, 200, "test")
    out = longterm_pot.step(db, ad, "live", market_open=True, cash=50, ask=500.0, floor_qty=floor_qty)
    assert out["waiting"] and len(ad.orders) == 1               # deposit not in Alpaca yet: no live buy
    out = longterm_pot.step(db, ad, "live", market_open=True, cash=250, ask=500.0, floor_qty=floor_qty)
    assert len(ad.orders) == 2 and ad.orders[1].side == "buy"
    assert all(o.side == "buy" for o in ad.orders)              # the pot never sells
    db.close()


def test_rejected_pot_order_returns_money_to_pending():
    db = _clean()
    longterm_pot.add_pending(db, 100, "test")
    ad = FakeAdapter(status="rejected")
    longterm_pot.step(db, ad, "paper", market_open=True, cash=1e5, ask=500.0, floor_qty=floor_qty)
    out = longterm_pot.step(db, ad, "paper", market_open=False, cash=1e5, ask=500.0, floor_qty=floor_qty)
    assert out["pending"] == 100 and out["qty"] == 0
    db.close()

"""Dashboard read-only allocator lots: live/paper isolation and worker-managed levels."""
from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import app
from app.models import models


def test_allocator_lots_lists_live_positions_only():
    with TestClient(app) as client:
        db = SessionLocal()
        db.query(models.AllocatorLot).delete()
        for i, (mode, sym, status, exit_px) in enumerate([("live", "EWT", "open", None), ("live", "XLE", "closed", 86.0),
                                                           ("paper", "ROKU", "open", None)]):
            db.add(models.AllocatorLot(id=f"t{i}", mode=mode, sleeve="satellite", symbol=sym, rule="breakout",
                                       quantity=0.5, entry_price=80.0, stop_price=74.4, target_price=92.0,
                                       max_hold_days=30, broker_bracket=False, opened_on="2026-10-07",
                                       status=status, exit_price=exit_px, exit_reason="target" if exit_px else None))
        db.commit()
        db.close()
        body = client.get("/allocator/lots").json()
    lots = {l["symbol"]: l for l in body["lots"]}
    assert set(lots) == {"EWT", "XLE"} and lots["EWT"]["stop_price"] == 74.4
    assert lots["XLE"]["pnl"] == 3.0 and lots["EWT"]["pnl"] is None and not lots["EWT"]["broker_bracket"]


def test_activity_feed_shows_the_live_allocators_trades_but_not_paper():
    from app.audit.logger import log_and_commit
    with TestClient(app) as client:
        db = SessionLocal()
        log_and_commit(db, "allocator_buy", {"mode": "live", "symbol": "INDA", "sleeve": "satellite", "rule": "breakout",
                                             "qty": 0.1462, "notional": 7.58})
        log_and_commit(db, "allocator_buy", {"mode": "paper", "symbol": "ROKU", "sleeve": "satellite"})
        log_and_commit(db, "allocator_crypto_review", {"mode": "live", "day": "2026-12-08", "exits": []})
        log_and_commit(db, "allocator_broker_exit", {"mode": "live", "symbol": "TQQQ"})
        db.close()
        ev = client.get("/live/activity?limit=40").json()["events"]
    alloc = [(e["type"], e["payload"].get("symbol")) for e in ev if e["type"].startswith("allocator_")]
    assert ("allocator_buy", "INDA") in alloc and ("allocator_broker_exit", "TQQQ") in alloc
    assert ("allocator_buy", "ROKU") not in alloc and not any(t == "allocator_crypto_review" for t, _ in alloc)


def test_allocator_status_explains_an_off_core(monkeypatch):
    import app.main as m

    class Fake:
        def get_daily_bars(self, symbol, start, end):
            closes = [700.0] * 199 + [650.0, 640.0]          # last close below the 200-day average
            return [{"timestamp": "2026-0%d-%02dT00:00:00Z" % (1 + i // 28, 1 + i % 28), "close": c} for i, c in enumerate(closes)]
    monkeypatch.setattr(m.alpaca_connection, "load_read_only_adapter", lambda *a, **k: (Fake(), True))
    m._ALLOC_STATUS.update(at=0.0, data=None)
    with TestClient(app) as client:
        body = client.get("/allocator/status").json()
    assert body["core_on"] is False and body["qqq_close"] == 640.0 and "below its 200-day average" in body["reason"]
    m._ALLOC_STATUS.update(at=0.0, data=None)


def test_nightly_review_says_when_the_live_crypto_account_is_not_funded():
    from app.services import nightly_review as nr
    db = SessionLocal()
    rep = nr.build(db, {"live": 77.3, "binance": 0.0}, persist=False)
    db.close()
    labels = [a["label"] for a in rep["accounts"]]
    assert not any(l == "Binance.US crypto (live)" for l in labels)

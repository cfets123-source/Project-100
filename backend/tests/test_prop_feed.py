"""Prop-challenge feed: pairing, authenticated ingest, dedupe, missed-start alert, app page."""
import datetime as dt

from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import app
from app.models import models
from app.services import prop_feed

ET = prop_feed.ET


def _reset():
    db = SessionLocal()
    for k in ("prop_token_hash", "prop_latest", "prop_events", "prop_missed_alert", "prop_command"):
        row = db.get(models.AppState, k)
        if row:
            db.delete(row)
    db.commit()
    db.close()


def test_feed_requires_pairing_and_dedupes_events():
    _reset()
    with TestClient(app) as client:
        assert client.post("/prop/feed", json={}).status_code == 401
        token = client.post("/prop/pair").json()["token"]
        assert client.post("/prop/feed", json={}, headers={"X-Prop-Token": "wrong"}).status_code == 401
        ev = {"id": "e1", "time": "2026-10-22T14:05:00Z", "kind": "buy", "text": "Bought 2 MNQ", "price": 21000.5}
        body = {"status": {"balance": 50000, "open_pnl": 12.5, "position": 2}, "orders": False, "account": "50KTC",
                "contract": "CON.F.US.MNQ.Z26", "bars": [["2026-10-22T14:00:00Z", 1, 2, 0.5, 1.5]], "events": [ev]}
        r = client.post("/prop/feed", json=body, headers={"X-Prop-Token": token})
        assert r.status_code == 200
        client.post("/prop/feed", json=body, headers={"X-Prop-Token": token})  # same event again
        st = client.get("/prop/state").json()
        assert st["paired"] and st["online"] and len(st["events"]) == 1
        assert st["latest"]["status"]["position"] == 2 and st["latest"]["bars"][0][4] == 1.5
        new = client.post("/prop/pair").json()["token"]  # re-pairing invalidates the old token
        assert client.post("/prop/feed", json={}, headers={"X-Prop-Token": token}).status_code == 401
        assert client.post("/prop/feed", json={}, headers={"X-Prop-Token": new}).status_code == 200
        page = client.get("/prop")
        assert page.status_code == 200 and "PROP TERMINAL" in page.text
        classic = client.get("/prop/classic")
        assert classic.status_code == 200 and "Prop Challenge" in classic.text


def test_missed_start_alert_once_per_weekday():
    _reset()
    db = SessionLocal()
    prop_feed.pair(db)
    mon = dt.datetime(2026, 10, 26, 10, 0, tzinfo=ET)
    assert prop_feed.missed_start(db, mon)["tag"] == "prop-missed"
    assert prop_feed.missed_start(db, mon + dt.timedelta(minutes=5)) is None      # once per day
    sat = dt.datetime(2026, 10, 24, 10, 0, tzinfo=ET)
    assert prop_feed.missed_start(db, sat) is None
    tue = dt.datetime(2026, 10, 27, 10, 0, tzinfo=ET)
    prop_feed.ingest(db, {"status": {}}, now=dt.datetime(2026, 10, 27, 9, 25, tzinfo=ET))
    assert prop_feed.missed_start(db, tue) is None                                 # reported after 9:20
    db.close()


def test_server_never_places_prop_orders():
    import inspect
    src = inspect.getsource(prop_feed)
    assert "Order/place" not in src and "topstepx" not in src.lower().replace("topstep forbids", "")


def test_feed_keeps_every_account_and_tags_events():
    _reset()
    db = SessionLocal()
    prop_feed.pair(db)
    accts = [{"account": "50KTC-A", "orders": True, "contract": "CON.F.US.MNQ.Z26", "status": {"balance": 50100, "target": 3000}},
             {"account": "EXPRESS-50K-B", "orders": False, "contract": "CON.F.US.MNQ.Z26", "status": {"balance": 51000, "target": None}},
             "junk"]
    ev = {"id": "2-x-1", "time": "2026-10-22T14:05:00Z", "kind": "buy", "text": "Bought 2 MNQ", "account": "EXPRESS-50K-B"}
    pushed = prop_feed.ingest(db, {"status": accts[0]["status"], "accounts": accts, "events": [ev]})
    st = prop_feed.state(db)
    assert [a["account"] for a in st["latest"]["accounts"]] == ["50KTC-A", "EXPRESS-50K-B"]
    assert st["events"][0]["account"] == "EXPRESS-50K-B"
    assert prop_feed.push_message(pushed[0])["body"] == "EXPRESS: Bought 2 MNQ"
    db.close()


def test_close_button_command_is_sent_once_acknowledged_and_expires():
    _reset()
    with TestClient(app) as client:
        token = client.post("/prop/pair").json()["token"]
        hdr = {"X-Prop-Token": token}
        assert client.post("/prop/feed", json={}, headers=hdr).json()["command"] is None
        cmd = client.post("/prop/command/close").json()
        sent = client.post("/prop/feed", json={}, headers=hdr).json()["command"]
        assert sent["id"] == cmd["id"] and sent["kind"] == "close_now" and sent["status"] == "pending"
        r = client.post("/prop/feed", json={"ack": {"id": cmd["id"], "result": "closed 50KTC"}}, headers=hdr).json()
        assert r["command"] is None
        st = client.get("/prop/state").json()["command"]
        assert st["status"] == "done" and st["result"] == "closed 50KTC"
    db = SessionLocal()
    old = prop_feed.request_close(db, dt.datetime(2026, 11, 4, 15, 0, tzinfo=dt.timezone.utc))
    late = dt.datetime(2026, 11, 4, 15, 4, tzinfo=dt.timezone.utc)
    assert prop_feed.pending_command(db, late) is None              # never acts minutes later
    assert prop_feed.state(db, late)["command"]["status"] == "expired" and old["id"]
    db.close()


def test_terminal_is_the_prop_page_and_classic_stays_available():
    from app.prop_terminal_html import PROP_TERMINAL_HTML
    from app.prop_html import PROP_HTML
    assert "PROP TERMINAL" in PROP_TERMINAL_HTML and "/prop/command/close" in PROP_TERMINAL_HTML
    assert "/prop/state" in PROP_TERMINAL_HTML and 'href="/prop/classic"' in PROP_TERMINAL_HTML
    assert "closeNow" in PROP_HTML


def test_prop_and_alpaca_pages_link_to_each_other():
    from app.prop_terminal_html import PROP_TERMINAL_HTML
    from app.dashboard_html import DASHBOARD_HTML
    assert 'href="/dashboard">ALPACA' in PROP_TERMINAL_HTML and 'href="/prop">PROP' in DASHBOARD_HTML


def test_closed_market_report_keeps_last_balances_and_bars():
    _reset()
    db = SessionLocal()
    live = {"status": {"balance": 50172.32, "position": 0}, "bars": [["2026-11-06T20:55:00Z", 1, 2, 0.5, 1.5]],
            "accounts": [{"account": "50KTC-A", "status": {"balance": 50172.32, "size_k": 50, "state": {"day": "2026-11-06"}}}]}
    prop_feed.ingest(db, live)
    idle = {"status": {"state": {"day": "2026-11-07"}}, "bars": [],
            "accounts": [{"account": "50KTC-A", "status": {"state": {"day": "2026-11-07"}}}]}
    prop_feed.ingest(db, idle)
    st = prop_feed.state(db)["latest"]
    assert st["bars"] and st["status"]["balance"] == 50172.32
    a = st["accounts"][0]["status"]
    assert a["balance"] == 50172.32 and a["size_k"] == 50 and a["state"]["day"] == "2026-11-07"
    db.close()


def test_terminal_shows_hourly_decisions():
    from app.prop_terminal_html import PROP_TERMINAL_HTML
    assert "Hourly decisions" in PROP_TERMINAL_HTML and "renderDecisions" in PROP_TERMINAL_HTML


def test_lock_button_queues_a_lock_command_for_the_mac():
    _reset()
    with TestClient(app) as client:
        token = client.post("/prop/pair").json()["token"]
        cmd = client.post("/prop/command/lock").json()
        assert cmd["kind"] == "lock_now" and cmd["status"] == "pending"
        sent = client.post("/prop/feed", json={}, headers={"X-Prop-Token": token}).json()["command"]
        assert sent["id"] == cmd["id"] and sent["kind"] == "lock_now"
    from app.prop_terminal_html import PROP_TERMINAL_HTML
    assert "/prop/command/lock" in PROP_TERMINAL_HTML and "lockNow" in PROP_TERMINAL_HTML


def test_prop_terminal_shows_every_account_side_by_side():
    from app.prop_terminal_html import PROP_TERMINAL_HTML as H
    assert 'id="ov"' in H and "function renderOverview" in H and "renderOverview(A,a)" in H
    assert "v!=null?v:" in H   # a funded account's $0 start is not replaced by $50,000


def test_prop_terminal_has_interactive_chart_and_live_trade_panel():
    from app.prop_terminal_html import PROP_TERMINAL_HTML as H
    from pathlib import Path
    assert '/static/klinecharts-9.8.12.min.js' in H and 'klinecharts.init' in H
    assert (Path(__file__).resolve().parents[1] / "app" / "static" / "klinecharts-9.8.12.min.js").exists()
    assert 'id="ltPanel"' in H and "function renderLive" in H and "What ends this trade" in H
    assert 'data-draw="segment"' in H and 'data-draw="fibonacciLine"' in H and "termDraw" in H
    assert "Neural shell" not in H and 'src="/static/icon-192.png"' in H


def test_previous_terminal_still_reachable():
    with TestClient(app) as client:
        r = client.get("/prop/old", follow_redirects=False)
        assert r.status_code in (200, 303)


def test_feed_keeps_day_by_day_results_for_the_income_goal():
    _reset()
    db = SessionLocal()
    acct = {"account": "EXPRESS-1", "status": {"balance": 177.56, "position": 1, "open_pnl": 20.0, "kind": "funded",
            "state": {"day": "2026-12-18", "day_start_balance": 14.78}}}
    prop_feed.ingest(db, {"status": {}, "accounts": [acct]})
    acct["status"].update(balance=200.0, position=0)
    prop_feed.ingest(db, {"status": {}, "accounts": [acct]})
    row = prop_feed.state(db)["daily"]["EXPRESS-1"]["2026-12-18"]
    assert row == {"start": 14.78, "end": 200.0, "kind": "funded", "firm": "Topstep"}
    db.close()
    from app.prop_terminal_html import PROP_TERMINAL_HTML as H
    assert 'id="goalP"' in H and "GOAL_DAY=696" in H and "renderGoal(A)" in H


def test_prop_scorecard_fills_itself_and_recommends_a_split():
    _reset()
    db = SessionLocal()
    for k in ("prop_ledger", "prop_ledger_hidden", "prop_allocations", "prop_daily", "longterm_pot"):
        row = db.get(models.AppState, k)
        if row:
            db.delete(row)
    db.commit()
    xfa, cmb = "EXPRESS-V2-DLL-702120-79146789", "50KTC-SKU-V2-DLL-702120-49378521"
    prop_feed._put(db, "prop_daily", {
        xfa: {"2026-12-17": {"start": 0, "end": 14.78, "kind": "funded", "firm": "Topstep"},
              "2026-12-18": {"start": 14.78, "end": 3400.0, "kind": "funded", "firm": "Topstep"},
              "2026-12-21": {"start": 1700.0, "end": 1750.0, "kind": "funded", "firm": "Topstep"}},
        cmb: {"2026-12-18": {"start": 50000, "end": 50120, "kind": "combine", "firm": "Topstep"}}})
    prop_feed._put(db, "prop_latest", {"received_at": "2026-12-21T15:00:00+00:00", "accounts": [
        {"account": xfa, "firm": "Topstep", "status": {"kind": "funded", "size_k": 50, "state": {}}},
        {"account": cmb, "firm": "Topstep", "status": {"kind": "combine", "size_k": 50, "state": {}}}]})
    db.commit()
    from app.services import prop_ledger
    led = prop_ledger.entries(db)
    fees = sorted(e["amount"] for e in led if e["kind"] == "fee")
    assert fees == [49.0, 49.0, 49.0, 149.0]          # Combine #1 x2 (seed) + Combine #2 + XFA activation (auto)
    pay = [e for e in led if e["kind"] == "payout"]
    assert len(pay) == 1 and pay[0]["amount"] == 1530.0 and pay[0]["source"] == "auto"   # 1,700 withdrawn x 90%
    rec = prop_ledger.recommendation(db)
    assert rec["total"] == 1530.0 and abs(sum(b["pct"] for b in rec["buckets"]) - 1) < 1e-9
    assert rec["buckets"][0]["name"].startswith("Bills") and rec["buckets"][0]["pct"] == 0.30
    db.close()
    with TestClient(app) as client:
        st = client.get("/prop/state").json()
        assert st["recommendation"]["sig"] == rec["sig"]
        assert client.post("/prop/ledger/approve", json={"sig": "stale"}).status_code == 409
        a = client.post("/prop/ledger/approve", json={"sig": rec["sig"]}).json()
        assert a["total"] == 1530.0 and a["longterm"]["symbol"] == "QQQ" and a["longterm"]["usd"] == 382.5
        assert client.get("/prop/state").json()["pot"]["pending"] >= 382.5
        st = client.get("/prop/state").json()
        assert st["recommendation"] is None and st["bucket_totals"]["Bills (your income)"] == 459.0
        assert client.delete("/prop/ledger/" + pay[0]["id"]).json() == {"ok": True}       # a wrong auto entry can be hidden
        assert all(e["id"] != pay[0]["id"] for e in client.get("/prop/state").json()["ledger"])
        e = client.post("/prop/ledger", json={"kind": "fee", "amount": 99, "note": "Eightcap"}).json()
        assert client.delete("/prop/ledger/" + e["id"]).json() == {"ok": True}
        assert client.post("/prop/ledger", json={"kind": "gift", "amount": 5}).status_code == 400
    from app.prop_terminal_html import PROP_TERMINAL_HTML as H
    assert 'id="scoreP"' in H and "/prop/ledger/approve" in H and "APPROVE THIS SPLIT" in H

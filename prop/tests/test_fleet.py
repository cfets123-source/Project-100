"""Multi-account trading and the consistency rule."""
import datetime as dt
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import guard  # noqa: E402
import worker  # noqa: E402
from test_prop import FakeOpener, run_day, trading_days  # noqa: E402
from topstepx import TopstepXError  # noqa: E402

ET = worker.ET


class Acct:
    def __init__(self, aid, name, balance, simulated=True, can_trade=True):
        self.aid, self.name, self.bal, self.sim, self.can = aid, name, balance, simulated, can_trade
        self.pos, self.avg = 0, None


class FakeMultiAPI:
    """Several accounts on one login sharing one price feed."""

    def __init__(self, days, accts):
        self.days, self.now, self.accts = days, None, {a.aid: a for a in accts}
        self.orders, self.tags, self.bar_calls, self.fail_on = [], set(), 0, None

    def accounts(self):
        return [{"id": a.aid, "name": a.name, "balance": a.bal, "canTrade": a.can, "simulated": a.sim}
                for a in self.accts.values()]

    def contract(self, symbol="MNQ", live=False):
        return {"id": "CON.F.US.MNQ.Z26", "tickSize": 0.25, "tickValue": 0.5, "activeContract": True, "name": "MNQZ6"}

    def bars(self, cid, start, end, **k):
        self.bar_calls += 1
        s, e, out = worker.to_et(start), worker.to_et(end), []
        for date, day in self.days.items():
            for t, (o, h, l, c, v) in day.items():
                ts = dt.datetime.combine(date, t, ET)
                if s <= ts and ts + dt.timedelta(minutes=5) <= e:
                    out.append({"t": worker.iso(ts), "o": o, "h": h, "l": l, "c": c, "v": v})
        return out

    def last_price(self):
        day = self.days[self.now.date()]
        done = [t for t in day if dt.datetime.combine(self.now.date(), t, ET) + dt.timedelta(minutes=5) <= self.now]
        return day[max(done)][3]

    def positions(self, aid):
        a = self.accts[aid]
        if not a.pos:
            return []
        return [{"contractId": "CON.F.US.MNQ.Z26", "type": 1 if a.pos > 0 else 2, "size": abs(a.pos), "averagePrice": a.avg}]

    def _fill(self, a, delta):
        px = self.last_price()
        if a.pos + delta == 0:
            a.bal += (px - a.avg) * a.pos * 2
            a.pos, a.avg = 0, None
        else:
            a.avg = px if not a.pos else a.avg
            a.pos += delta

    def market(self, aid, cid, side, size, tag=None):
        if self.fail_on == aid:
            raise TopstepXError("network: timeout")
        assert tag not in self.tags, "duplicate tag across accounts"
        self.tags.add(tag)
        self._fill(self.accts[aid], size if side == 0 else -size)
        self.orders.append((aid, side, size, tag))

    def close(self, aid, cid):
        a = self.accts[aid]
        if a.pos:
            self._fill(a, -a.pos)


def fleet(tmp_path, api, selector="ALL", orders=True, feed=None):
    api.now = dt.datetime.combine(dt.date(2026, 9, 1), dt.time(9, 25), ET)
    return worker.Fleet(api, selector, orders, home=str(tmp_path), clock=lambda: api.now,
                        feed=feed or worker.Feed(token=""))


def test_rules_scale_with_account_size_and_type():
    assert guard.size_k("50KTC-SKU-V2-DLL-702120-18548271") == 50 and guard.size_k("150KTC-1") == 150
    assert guard.kind_for("50KTC-SKU-V2-DLL-702120-18548271") == "combine"
    assert guard.kind_for("EXPRESS-50K-1") == "funded" and guard.kind_for("50K-PRACTICE") == "practice"
    st = guard.apply_rules(guard.ChallengeState(150000, 150000), "150KTC-9")
    assert (st.target, st.mll, st.daily_stop) == (9000, 4500, 2400) and st.floor == 145500
    funded = guard.apply_rules(guard.ChallengeState(50000, 50000), "EXPRESS-50K-1")
    guard.new_day(funded, "2026-10-22", 54000)
    assert funded.required_target() is None and not funded.passed      # funded accounts keep trading


def test_consistency_rule_raises_target_instead_of_stopping_early():
    st = guard.apply_rules(guard.ChallengeState(50000, 50000), "50KTC-1")
    guard.new_day(st, "2026-10-22", 50000)
    allowed, flat, _ = guard.check(st, 50000, 2000)          # one big day: +$2,000 would need a $4,000 target
    assert allowed and not flat and st.required_target(2000) == 4000
    guard.new_day(st, "2026-10-23", 52000)                    # yesterday's +$2,000 is remembered
    assert st.best_day == 2000
    assert guard.check(st, 52000, 1000)[0] is True            # +$3,000 total is not enough any more
    allowed, flat, why = guard.check(st, 52000, 2000)         # +$4,000 total passes
    assert not allowed and "target" in why and st.passed


def test_old_saved_state_loads_with_new_fields():
    old = {"start_balance": 50000.0, "eod_high": 50000.0, "day": "2026-10-22", "day_start_balance": 50000.0,
           "halted_day": "", "halted_reason": "", "passed": False, "finished": False, "notes": [], "unknown": 1}
    st = guard.apply_rules(guard.ChallengeState.from_dict(old), "50KTC-1")
    assert st.best_day == 0 and st.target == 3000


def test_select_accounts_never_trades_live_or_disabled_accounts():
    accts = [{"id": 1, "name": "50KTC-A", "canTrade": True, "simulated": True},
             {"id": 2, "name": "EXPRESS-50K-B", "canTrade": True, "simulated": True},
             {"id": 3, "name": "LIVE-50K-C", "canTrade": True, "simulated": False},
             {"id": 4, "name": "50KTC-D", "canTrade": False, "simulated": True},
             {"id": 5, "name": "50K-PRACTICE", "canTrade": True, "simulated": True}]
    assert [a["id"] for a in worker.select_accounts(accts, "ALL")] == [1, 2]
    assert [a["id"] for a in worker.select_accounts(accts, "50k")] == [1, 2, 5]
    assert [a["id"] for a in worker.select_accounts(accts, "live,practice")] == [5]


def test_fleet_trades_every_account_with_its_own_size_and_is_flat_at_close(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0), Acct(2, "150KTC-B", 150000.0),
                                          Acct(3, "LIVE-50K", 50000.0, simulated=False)])
    f = fleet(tmp_path, api)
    assert [b.aid for b in f.bots] == [1, 2]
    for d in sorted(api.days)[25:40]:
        run_day(f, api, d)
        assert all(a.pos == 0 for a in api.accts.values()), d
    by = {aid: [s for a, _, s, _ in api.orders if a == aid] for aid in (1, 2, 3)}
    assert by[1] and by[2] and not by[3]
    assert max(by[1]) <= 4 and max(by[2]) > max(by[1]) and max(by[2]) <= 12
    assert len(api.tags) == len(api.orders)


def test_one_account_failing_does_not_stop_the_others(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0), Acct(2, "50KTC-B", 50000.0)])
    f = fleet(tmp_path, api)
    api.fail_on = 1
    for d in sorted(api.days)[25:35]:
        run_day(f, api, d)
    assert any(a == 2 for a, *_ in api.orders) and not any(a == 1 for a, *_ in api.orders)


def test_fleet_shares_market_data(tmp_path):
    accts = [Acct(i, "50KTC-%d" % i, 50000.0) for i in range(1, 5)]
    api = FakeMultiAPI(trading_days(45), accts)
    f = fleet(tmp_path, api)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    api.bar_calls = 0
    f.step()
    assert api.bar_calls <= 3   # history + today's bars + the live price, once for all four accounts


def test_fleet_report_lists_every_account(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0), Acct(2, "EXPRESS-50K-B", 50000.0)])
    opener = FakeOpener()
    f = fleet(tmp_path, api, feed=worker.Feed(url="https://example.test/prop/feed", token="tok", opener=opener))
    for d in sorted(api.days)[25:28]:
        run_day(f, api, d)
    last = opener.bodies[-1]
    assert [a["account"] for a in last["accounts"]] == ["50KTC-A", "EXPRESS-50K-B"]
    assert last["accounts"][1]["status"]["kind"] == "funded" and last["accounts"][1]["status"]["target"] is None
    assert last["accounts"][0]["status"]["target"] >= 3000
    ids = [e["id"] for b in opener.bodies for e in b["events"]]
    assert len(ids) == len(set(ids)) and {e["account"] for b in opener.bodies for e in b["events"]} == {"50KTC-A", "EXPRESS-50K-B"}


def test_dry_run_fleet_places_no_orders(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0), Acct(2, "50KTC-B", 50000.0)])
    f = fleet(tmp_path, api, orders=False)
    for d in sorted(api.days)[25:32]:
        run_day(f, api, d)
    assert api.orders == []
    assert os.path.exists(os.path.join(str(tmp_path), "status-1.json"))


class CmdOpener(FakeOpener):
    """App feed that hands out the dashboard's "Close trade now" command until it is acknowledged."""

    def __init__(self, cmd):
        super().__init__()
        self.cmd = cmd

    def __call__(self, req, timeout=10):
        import io
        import json as _json
        r = super().__call__(req, timeout)
        ack = self.bodies[-1].get("ack")
        if ack and ack["id"] == self.cmd["id"]:
            self.cmd = dict(self.cmd, status="done")
        reply = {"ok": True, "command": self.cmd if self.cmd["status"] == "pending" else None}
        r.close()

        class R(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        return R(_json.dumps(reply).encode())


def test_dashboard_close_button_closes_live_trades_once_and_trading_continues(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    opener = CmdOpener({"id": "abc123", "kind": "close_now", "status": "done"})
    f = fleet(tmp_path, api, feed=worker.Feed(url="https://example.test/prop/feed", token="tok", opener=opener))
    d = sorted(api.days)[30]
    api.now = dt.datetime.combine(d, dt.time(11, 1), ET)
    f.step()
    a = api.accts[1]
    a.pos, a.avg = 2, api.last_price() - 20         # an open trade
    opener.cmd = {"id": "abc123", "kind": "close_now", "status": "pending"}
    api.now += dt.timedelta(minutes=1)
    f.step()                                        # picks up the command and closes in the same step
    assert a.pos == 0
    assert opener.bodies[-1]["ack"] == {"id": "abc123", "result": "closed 50KTC-A"}
    assert opener.cmd["status"] == "done" and f.feed.pending_ack is None
    import json as _json
    assert _json.load(open(tmp_path / "manual_closes.json"))[-1]["results"][0]["closed"]
    a.pos, a.avg = 1, api.last_price()              # a newer trade is never closed by the same command
    f.feed.command = {"id": "abc123", "kind": "close_now", "status": "pending"}
    api.now += dt.timedelta(minutes=1)
    f.step()
    assert a.pos == 1
    a.pos, a.avg = 0, None
    st = f.bots[0].state
    assert st.halted_day != d.isoformat() and not st.finished
    n = len(api.orders)
    for day in sorted(api.days)[31:36]:
        run_day(f, api, day)
    assert len(api.orders) > n and a.pos == 0       # the bot keeps trading afterwards


def test_close_button_skips_dry_run_accounts(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api, orders=False)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(11, 2), ET)
    f.feed.command = {"id": "x1", "kind": "close_now", "status": "pending"}
    assert f.handle_command() == []
    assert f.feed.pending_ack == {"id": "x1", "result": "nothing open to close"}


def _bar_minutes(api, day):
    import re
    out = set()
    for _, _, _, tag in api.orders:
        m = re.search(r"-(\d{4})-[+-]\d$", tag or "")
        if m and tag.startswith("noise-") and day.isoformat() in tag:
            out.add(m.group(1)[2:])
    return out


def test_after_close_button_fast_checks_until_close_then_hourly_next_day(tmp_path):
    import noise
    api = FakeMultiAPI(trading_days(60), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    b, a = f.bots[0], api.accts[1]
    found = None
    for d in sorted(api.days)[25:58]:              # find a day where a fast check would act between hourly checks
        api.now = dt.datetime.combine(d, dt.time(9, 40), ET)
        f.step()
        a.pos, a.avg = 1, api.last_price()
        f.feed.command = {"id": "c-%s" % d, "kind": "close_now", "status": "pending"}
        f.step()
        assert a.pos == 0 and b.state.fast_day == d.isoformat() and b.last_status["fast"] is True
        run_day(f, api, d)
        if _bar_minutes(api, d) - {"55"}:
            found = d
            break
    assert found, "fast mode never placed an order off the hourly schedule"
    nxt = sorted(api.days)[sorted(api.days).index(found) + 1]
    run_day(f, api, nxt)
    assert _bar_minutes(api, nxt) <= {"55"} and b.last_status["fast"] is False   # hourly again the next day
    assert noise.decide([], {}, dt.time(10, 20), 0, fast=True) is None


def test_dry_run_position_survives_a_restart_the_same_day_only(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api, orders=False)
    b = f.bots[0]
    d = sorted(api.days)[30]
    api.now = dt.datetime.combine(d, dt.time(11, 2), ET)
    b.go_to(1, 21000.0, "test", None)
    b.save()
    f2 = worker.Fleet(api, "ALL", False, home=str(tmp_path), clock=lambda: api.now, feed=worker.Feed(token=""))
    assert f2.bots[0].position() == (b.position()[0], 21000.0) and b.position()[0] > 0
    api.now = dt.datetime.combine(sorted(api.days)[31], dt.time(9, 40), ET)
    f3 = worker.Fleet(api, "ALL", False, home=str(tmp_path), clock=lambda: api.now, feed=worker.Feed(token=""))
    assert f3.bots[0].position() == (0, None)
    assert api.orders == []


def test_explicit_rejection_retries_with_a_new_tag_but_lost_reply_keeps_it(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    real, burned = api.market, []

    def flaky(aid, cid, side, size, tag=None):
        if not burned:                      # TopstepX 2026-11-05: rejects, but the tag counts as used
            burned.append(tag)
            api.tags.add(tag)
            raise TopstepXError("/api/Order/place failed: code 2 Trading is currently unavailable. "
                                "The instrument is not in an active trading status.")
        return real(aid, cid, side, size, tag=tag)
    api.market = flaky
    for d in sorted(api.days)[25:45]:
        run_day(f, api, d)
        if api.orders:
            break
    assert burned and api.orders, "the bot never traded"
    first = api.orders[0][3]
    assert first == burned[0] + "-r1", (first, burned)        # same decision, retried with a fresh tag
    assert sum(1 for o in api.orders if o[3].startswith(burned[0])) == 1   # exactly one order for that decision


def test_rejected_orders_are_not_logged_as_trades(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    real, fails = api.market, []

    def flaky(aid, cid, side, size, tag=None):
        if len(fails) < 3:                              # three rejections in a row, like 11/05
            fails.append(tag)
            raise TopstepXError("/api/Order/place failed: code 2 Trading is currently unavailable. "
                                "The instrument is not in an active trading status.")
        return real(aid, cid, side, size, tag=tag)
    api.market = flaky
    b, logged = f.bots[0], []
    orig = b.event
    b.event = lambda kind, text, *a, **k: (logged.append((kind, text)), orig(kind, text, *a, **k))[1]
    for d in sorted(api.days)[25:45]:
        run_day(f, api, d)
        if api.orders:
            break
    entries = [t for k, t in logged if k in ("buy", "sell")]
    assert len(fails) == 3 and api.orders
    assert len(entries) == sum(1 for o in api.orders if o[3] and o[3].startswith("noise-")), entries
    assert all(" MNQ at " in t for t in entries)


def test_closed_market_reports_balances_once_without_orders(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50123.0)])
    f = fleet(tmp_path, api)
    api.now = dt.datetime(2026, 11, 7, 10, 0, tzinfo=ET)          # Saturday
    f.step()
    st = f.bots[0].last_status
    assert st["balance"] == 50123.0 and st["position"] == 0 and st["size_k"] == 50 and api.orders == []


def test_dashboard_gets_every_hourly_decision_with_its_reason(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    b = f.bots[0]
    seen = set()
    for d in sorted(api.days)[25:35]:
        run_day(f, api, d)
        log = b.state.check_log
        assert sorted(log) == ["10:00", "11:00", "12:00", "13:00", "14:00", "15:00"], (d, sorted(log))
        for row in log.values():
            assert row["action"] in ("buy", "sell", "exit", "reverse", "hold", "none", "wait", "skip", "rejected")
            assert row["reason"]
            if row["action"] in ("none", "buy", "sell", "hold"):
                assert row["up"] > row["dn"] and "close" in row
            seen.add(row["action"])
        assert b.last_status["checks"][0]["at"] == "10:00"
    assert "none" in seen and ({"buy", "sell"} & seen)


def test_restart_keeps_the_logged_decisions(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    d = sorted(api.days)[30]
    for minute in range(0, 200):                       # run to ~12:45
        api.now = dt.datetime.combine(d, dt.time(9, 25), ET) + dt.timedelta(minutes=minute)
        f.step()
    before = dict(f.bots[0].state.check_log)
    f.bots[0].save()
    f2 = worker.Fleet(api, "ALL", True, home=str(tmp_path), clock=lambda: api.now, feed=worker.Feed(token=""))
    f2.step()
    after = f2.bots[0].state.check_log
    assert before and all(after[k]["action"] == before[k]["action"] for k in before)


def test_profit_lock_keeps_half_of_the_days_banked_profit_then_stops_for_the_day(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    d = sorted(api.days)[30]
    api.now = dt.datetime.combine(d, dt.time(9, 40), ET)
    f.step()
    st, a = f.bots[0].state, api.accts[1]
    a.bal = st.day_start_balance + 600              # a take-profit banked $600 today
    api.now = dt.datetime.combine(d, dt.time(10, 30), ET)
    f.step()
    assert st.day_banked == 600
    px = api.last_price()
    a.pos, a.avg = 1, px + 140                      # later trade is down $280: equity +$320, still above the $300 floor
    api.now += dt.timedelta(minutes=1)
    f.step()
    assert a.pos == 1 and st.halted_day != d.isoformat()
    a.avg = px + 160                                # now down $320: equity +$280 is below the floor -> close
    api.now += dt.timedelta(minutes=1)
    f.step()
    assert a.pos == 0 and st.halted_day == d.isoformat() and "profit lock" in st.halted_reason
    assert a.bal - st.day_start_balance > 0         # the day still ends green
    n = len(api.orders)
    t = dt.datetime.combine(d, dt.time(10, 32), ET)
    while t.time() < dt.time(15, 59):               # no new trades the rest of the day
        api.now = t
        f.step()
        t += dt.timedelta(minutes=5)
    assert len(api.orders) == n and a.pos == 0
    run_day(f, api, sorted(api.days)[31])           # back to normal tomorrow
    assert "profit lock" not in (st.halted_reason or "") or st.halted_day != sorted(api.days)[31].isoformat()


def test_profit_lock_does_nothing_before_any_profit_is_banked(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    d = sorted(api.days)[30]
    api.now = dt.datetime.combine(d, dt.time(10, 30), ET)
    f.step()
    st, a = f.bots[0].state, api.accts[1]
    a.pos, a.avg = 1, api.last_price() + 100        # losing trade, nothing banked yet: normal daily stop rules
    api.now += dt.timedelta(minutes=1)
    f.step()
    assert st.day_banked == 0 and "profit lock" not in (st.halted_reason or "")


def test_close_button_is_picked_up_between_trading_checks_within_seconds(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    opener = CmdOpener({"id": "none", "kind": "close_now", "status": "done"})
    f = fleet(tmp_path, api, feed=worker.Feed(url="https://example.test/prop/feed", token="tok", opener=opener))
    d = sorted(api.days)[30]
    api.now = dt.datetime.combine(d, dt.time(11, 2), ET)
    f.step()
    a = api.accts[1]
    a.pos, a.avg = 1, api.last_price() + 10         # an open trade
    n = len(api.orders)
    assert f.poll() is False and a.pos == 1 and len(api.orders) == n
    opener.cmd = {"id": "fast1", "kind": "close_now", "status": "pending"}   # owner presses the button
    assert f.poll() is True                         # the report brings the command back ...
    assert a.pos == 0                               # ... and it is acted on in the same poll
    assert opener.bodies[-1]["ack"] == {"id": "fast1", "result": "closed 50KTC-A"}
    assert opener.cmd["status"] == "done"


def test_wait_for_next_step_polls_every_few_seconds_then_returns():
    clock = {"t": 0.0}
    polls = []

    class F:
        def poll(self):
            polls.append(clock["t"])

    def sleep(s):
        clock["t"] += s
    worker.wait_for_next_step(F(), 15, 3, sleep=sleep, now=lambda: clock["t"])
    assert clock["t"] == 15 and polls == [3, 6, 9, 12]

    class Broken:
        def poll(self):
            raise RuntimeError("network down")
    clock["t"] = 0.0
    worker.wait_for_next_step(Broken(), 15, 3, sleep=sleep, now=lambda: clock["t"])   # never stops the bot
    assert clock["t"] == 15


def _first_trade(api, f, d):
    """run day d and return (time, order count) of the first order the bot places, or None."""
    n = len(api.orders)
    t = dt.datetime.combine(d, dt.time(9, 26), ET)
    while t.time() < dt.time(16, 0):
        api.now = t
        f.step()
        if len(api.orders) > n:
            return t
        t += dt.timedelta(minutes=1)
    return None


def test_skeptic_never_changes_a_normal_day(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    b = f.bots[0]
    seen = 0
    for d in sorted(api.days)[25:40]:
        bars = {t: v for t, v in api.days[d].items()}
        for t in sorted(bars):
            if is_check := (t.minute == 55 and 9 <= t.hour <= 14):
                assert b.skeptic({k: v for k, v in bars.items() if k <= t}, t, bars[t][3]) is None
                seen += 1
    assert seen > 50


def test_skeptic_blocks_entries_on_gappy_data_or_a_bad_price():
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    import tempfile
    f = fleet(__import__("pathlib").Path(tempfile.mkdtemp()), api)
    b = f.bots[0]
    d = sorted(api.days)[30]
    bars = dict(api.days[d])
    t = dt.time(10, 55)
    gappy = {k: v for k, v in bars.items() if k <= t and not (dt.time(10, 0) <= k <= dt.time(10, 20))}
    assert "gaps" in b.skeptic(gappy, t, bars[t][3])
    assert "disagrees" in b.skeptic(bars, t, bars[t][3] * 1.05)

    class Wide:
        def spread_frac(self):
            return 0.002
    b.api = Wide()
    assert "spread" in b.skeptic(bars, t, bars[t][3])

    class NoQuote:
        def spread_frac(self):
            raise ConnectionError("down")
    b.api = NoQuote()
    assert "no live quote" in b.skeptic(bars, t, bars[t][3])


def test_skeptic_veto_skips_the_entry_and_logs_why(tmp_path, monkeypatch):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    days = sorted(api.days)
    def trades_on(x):
        a2 = FakeMultiAPI(api.days, [Acct(1, "50KTC-A", 50000.0)])
        (tmp_path / x.isoformat()).mkdir()
        return _first_trade(a2, fleet(tmp_path / x.isoformat(), a2), x)
    d = next(x for x in days[25:44] if trades_on(x))
    b = f.bots[0]
    monkeypatch.setattr(type(b), "skeptic", lambda self, bars, t, price: "test veto")
    assert _first_trade(api, f, d) is None
    log = b.state.check_log
    assert any(v["action"] == "skip" and "skeptic" in v["reason"] for v in log.values()), log
    assert any("Skeptic blocked" in e["text"] for e in b.events)


def test_open_pnl_uses_the_live_price_not_the_last_5min_close(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    f.step()
    b = f.bots[0]
    bar_close = b.market.last_price()
    b.market.api.bars = lambda cid, s, e, **k: ([{"t": "z", "c": bar_close + 20.0}] if k.get("partial") else api.__class__.bars(api, cid, s, e, **k))
    b.market._live = (None, None)
    assert b.market.live_price(api.now) == bar_close + 20.0
    b.market.api.bars = lambda cid, s, e, **k: ([{"t": "z", "c": bar_close * 1.2}] if k.get("partial") else api.__class__.bars(api, cid, s, e, **k))
    b.market._live = (None, None)
    assert b.market.live_price(api.now) == bar_close * 1.2   # returned, but step() ignores a print >3% away


class LockAPI(FakeMultiAPI):
    """Adds resting STOP orders (TopstepX) that fill at the broker when the price crosses them."""

    def __init__(self, *a):
        super().__init__(*a)
        self.stops, self.n, self.mods = {}, 500, 0

    def open_orders(self, aid):
        return [{"id": i, "contractId": "CON.F.US.MNQ.Z26", "type": worker.STOP, "side": s, "size": z, "stopPrice": p}
                for i, (a, s, z, p) in self.stops.items() if a == aid]

    def stop(self, aid, cid, side, size, price, tag=None):
        self.n += 1
        self.stops[self.n] = (aid, side, size, price)
        return self.n

    def modify_stop(self, aid, oid, price):
        a, s, z, _ = self.stops[oid]
        self.stops[oid] = (a, s, z, price)
        self.mods += 1

    def cancel(self, aid, oid):
        self.stops.pop(oid, None)

    def tick(self, px):   # the broker fills a crossed stop on its own (no bot involved)
        for oid, (aid, side, size, stop) in list(self.stops.items()):
            if (side == 0 and px >= stop) or (side == 1 and px <= stop):
                a = self.accts[aid]
                a.bal += (stop - a.avg) * a.pos * 2
                a.pos, a.avg = 0, None
                del self.stops[oid]


def test_lock_button_puts_a_trailing_stop_at_the_broker(tmp_path):
    api = LockAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    f.step()
    b = f.bots[0]
    a = api.accts[1]
    a.pos, a.avg = -1, 26346.0            # short 1 MNQ (like 12/10)
    px = [26137.75]
    b.live_px = lambda now: px[0]
    f.feed.command = {"id": "L1", "kind": "lock_now", "status": "pending"}
    res = f.handle_command()
    gap = round(26137.75 * b.LOCK_GAP_FRAC, 2)
    (oid, (aid, side, size, stop)), = api.stops.items()
    assert side == 0 and size == 1 and stop == math.ceil((26137.75 + gap) / 0.25) * 0.25   # buy-stop just above price
    assert res[0]["locked"] == stop and b.state.fast_day == b.state.day
    assert "locked" in f.feed.pending_ack["result"]
    # price keeps falling: the stop follows it down (never loosens)
    px[0] = 26050.0
    b.manage_lock(api.now)
    assert api.stops[oid][3] < stop and api.mods == 1
    px[0] = 26060.0
    b.manage_lock(api.now)
    assert api.mods == 1, "a bounce never moves the stop back up"
    # sharp bounce through the stop: the BROKER fills it (no Mac needed)
    api.tick(api.stops[oid][3] + 1)
    assert a.pos == 0 and not api.stops
    b.manage_lock(api.now)
    assert not b.trail_active() and any("LOCK stop closed" in e["text"] for e in b.events)


def test_lock_with_nothing_open_does_nothing(tmp_path):
    api = LockAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    f.step()
    f.bots[0].live_px = lambda now: 26000.0
    if api.accts[1].pos:
        api.accts[1].pos, api.accts[1].avg = 0, None
    f.feed.command = {"id": "L2", "kind": "lock_now", "status": "pending"}
    f.handle_command()
    assert not api.stops and f.feed.pending_ack["result"] == "nothing open to lock"


def test_bot_exit_cancels_the_lock_stop(tmp_path):
    api = LockAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    f.step()
    b = f.bots[0]
    a = api.accts[1]
    a.pos, a.avg = 1, 25000.0
    b.live_px = lambda now: 25100.0
    b.start_lock(api.now)
    assert len(api.stops) == 1
    b.flatten(25100.0, "test exit")
    assert not api.stops, "no stop may outlive the position (it could open a new trade)"


def test_topstep_express_funded_account_starts_at_zero(tmp_path):
    api = FakeMultiAPI(trading_days(45), [Acct(9, "EXPRESS-V2-DLL-702120-79146789", 0.0)])
    f = fleet(tmp_path, api)
    b = f.bots[0]
    assert b.state.kind == "funded" and b.state.start_balance == 0.0 and b.state.floor == -2000.0
    api.now = dt.datetime.combine(sorted(api.days)[30], dt.time(10, 31), ET)
    f.step()
    assert not b.state.finished and b.last_status.get("allowed") is True


def test_wrongly_stopped_express_state_is_repaired_on_restart(tmp_path):
    import json
    with open(os.path.join(str(tmp_path), "state-9.json"), "w") as fh:
        json.dump({"start_balance": 50000.0, "eod_high": 50000.0, "kind": "funded", "finished": True,
                   "halted_reason": "too close to the trailing loss limit"}, fh)
    api = FakeMultiAPI(trading_days(45), [Acct(9, "EXPRESS-V2-DLL-702120-79146789", 0.0)])
    b = fleet(tmp_path, api).bots[0]
    assert b.state.start_balance == 0.0 and not b.state.finished and b.state.floor == -2000.0


def test_daily_results_file_for_health_checks(tmp_path):
    import json
    api = FakeMultiAPI(trading_days(45), [Acct(1, "50KTC-A", 50000.0)])
    f = fleet(tmp_path, api)
    for d in sorted(api.days)[30:33]:
        run_day(f, api, d)
    path = os.path.join(str(tmp_path), "daily.json")
    worker.record_daily(path, f.bots)
    data = json.load(open(path))
    (acct, days), = data.items()
    assert acct == "50KTC-A" and len(days) >= 1 and all("start" in v and "end" in v for v in days.values())

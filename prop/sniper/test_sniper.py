import datetime as dt, json, os, csv
import sniper_paper as S

class World:
    def __init__(self):
        self.t = dt.datetime(2026, 12, 7, 0, 0, tzinfo=dt.timezone.utc)
        self.price, self.liq, self.m5, self.h1 = 1.0, 50_000, 1_000, 12_000
        self.rug = {"risks": [], "score_normalised": 10, "lpLockedPct": 100}
    def clock(self): return self.t
    def fetch(self, url):
        if "new_tokens" in url: return [{"mint": "MINT1"}]
        if "token-profiles" in url or "token-boosts" in url: return []
        if "/tokens/v1/solana/" in url:
            if self.liq is None: return []
            return [{"baseToken": {"address": "MINT1", "symbol": "TST"}, "quoteToken": {"symbol": "SOL"}, "priceUsd": str(self.price),
                     "liquidity": {"usd": self.liq}, "volume": {"m5": self.m5, "h1": self.h1},
                     "pairCreatedAt": (self.t - dt.timedelta(hours=2)).timestamp() * 1000}]
        if "report/summary" in url: return self.rug

def run(w, s, minutes):
    for _ in range(minutes):
        s.step(); w.t += dt.timedelta(minutes=1)

def test_no_entry_before_60_minutes_then_breakout_with_surge_buys_and_target_exits(tmp_path):
    w = World(); s = S.Sniper(str(tmp_path), w.fetch, w.clock)
    run(w, s, 59); assert not s.open
    w.t += dt.timedelta(minutes=2); w.price, w.m5 = 1.05, 9_000           # surge + new 1-h high
    s.step(); assert "MINT1" in s.open and abs(s.open["MINT1"]["usd"] - 12.69) < 0.01
    w.t += dt.timedelta(minutes=5); w.price = 1.40; s.step()
    assert not s.open and s.counts["wins"] == 1
    row = list(csv.DictReader(open(tmp_path / "trades.csv")))[0]
    assert row["reason"] == "target +30%" and float(row["net_%"]) < float(row["gross_%"])   # costs applied
    w.t += dt.timedelta(minutes=5); w.price = 2.0; w.m5 = 50_000; s.step()
    assert not s.open, "one shot per token"

def test_rug_check_skips_and_rug_pull_counts_minus_90(tmp_path):
    w = World(); w.rug = {"risks": [{"name": "Mint authority", "level": "danger"}], "score_normalised": 80, "lpLockedPct": 0}
    s = S.Sniper(str(tmp_path), w.fetch, w.clock); run(w, s, 61)
    w.price, w.m5 = 1.05, 9_000; s.step()
    assert not s.open and s.counts["skipped"] == 1
    assert "rug check" in list(csv.DictReader(open(tmp_path / "decisions.csv")))[0]["reason"]
    w2 = World(); s2 = S.Sniper(str(tmp_path / "b"), w2.fetch, w2.clock); run(w2, s2, 61)
    w2.price, w2.m5 = 1.05, 9_000; s2.step(); assert s2.open
    w2.t += dt.timedelta(minutes=1); w2.liq = 1_000; s2.step()
    assert not s2.open and abs(s2.equity - (126.90 - 12.69 * 0.9)) < 0.01

def test_state_survives_restart(tmp_path):
    w = World(); s = S.Sniper(str(tmp_path), w.fetch, w.clock); run(w, s, 61)
    w.price, w.m5 = 1.05, 9_000; s.step(); assert s.open
    s2 = S.Sniper(str(tmp_path), w.fetch, w.clock); assert "MINT1" in s2.open

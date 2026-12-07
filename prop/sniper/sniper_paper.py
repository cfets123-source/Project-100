#!/usr/bin/env python3
"""PAPER-ONLY meme-coin sniper (Solana) - measures whether the "Grok Bot" overnight strategy would make money.
It never holds keys, never signs or sends a transaction, and has no wallet. Public read-only APIs only:
DexScreener (prices/volume/liquidity) and RugCheck (token safety report).

Rules copied from the viral post (12/06/2026), made concrete:
  scanner   new Solana tokens (RugCheck new list, DexScreener latest profiles/boosts) with a pair younger than 24 h
  surge     5-min volume >= 3x the 1-hour average 5-min volume and >= $5,000; liquidity >= $10,000
  entry     price breaks above the highest price we saw for it over the previous 60 min (needs 60 min of watching)
  rug check RugCheck: no "danger" risk, normalised score <= 50, LP locked >= 80 %
  size      10 % of paper equity per trade, at most 5 open, start equity $126.90
  costs     1.9 % slippage cap each way (post) + 0.25 % DEX fee each way; gross results logged too
  exits     +30 % target, -15 % stop, 5-min volume down 60 % from entry, liquidity down 50 % (rug: -90 %), 6 h max
Output (DATA dir): trades.csv, decisions.csv (every setup taken or skipped and why), status.json, sniper.log."""
import csv, json, os, sys, time, datetime as dt, urllib.request, urllib.error

DATA = os.environ.get("SNIPER_DATA", os.path.expanduser("~/sniper-paper"))
START_EQ, RISK_FRAC, MAX_OPEN = 126.90, 0.10, 5
SLIP, FEE = 0.019, 0.0025
TP, SL, VOL_DROP, LIQ_DROP, MAX_HOLD_H = 0.30, -0.15, 0.60, 0.50, 6
MIN_LIQ, MIN_M5_VOL, SURGE_X, MAX_AGE_H, WATCH_MIN = 10_000, 5_000, 3.0, 24, 60
POLL_S, MAX_TRACK = 60, 600
UA = {"User-Agent": "p100-sniper-paper/1.0 (read-only research)"}


def now():
    return dt.datetime.now(dt.timezone.utc)


def get(url, opener=urllib.request.urlopen):
    for wait in (0, 2, 5):
        time.sleep(wait)
        try:
            with opener(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                return None
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            pass
    return None


class Sniper:
    def __init__(self, data=DATA, fetch=get, clock=now):
        self.data, self.fetch, self.clock = data, fetch, clock
        os.makedirs(data, exist_ok=True)
        self.state_path = os.path.join(data, "state.json")
        st = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {}
        self.equity = st.get("equity", START_EQ)          # realised paper equity (net of costs)
        self.gross = st.get("gross", START_EQ)            # same trades, no slippage/fees
        self.open = st.get("open", {})                    # mint -> position
        self.track = st.get("track", {})                  # mint -> {"first": iso, "hist": [[iso, price], ...]}
        self.rug = st.get("rug", {})                      # mint -> [ok, reason]
        self.done = set(st.get("done", []))               # mints already traded (one shot per token)
        self.counts = st.get("counts", {"setups": 0, "taken": 0, "skipped": 0, "wins": 0, "losses": 0})

    # ---------- io ----------
    def save(self):
        st = {"equity": self.equity, "gross": self.gross, "open": self.open, "track": self.track, "rug": self.rug,
              "done": sorted(self.done)[-5000:], "counts": self.counts}
        tmp = self.state_path + ".tmp"
        json.dump(st, open(tmp, "w"))
        os.replace(tmp, self.state_path)
        json.dump({"time": self.clock().isoformat(), "equity_net": round(self.equity, 2), "equity_gross": round(self.gross, 2),
                   "start": START_EQ, "open": len(self.open), "tracking": len(self.track), **self.counts},
                  open(os.path.join(self.data, "status.json"), "w"), indent=1)

    def row(self, name, fields, values):
        p = os.path.join(self.data, name)
        new = not os.path.exists(p)
        with open(p, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(fields)
            w.writerow(values)

    def decision(self, mint, sym, action, why, price=None):
        self.row("decisions.csv", ["time", "mint", "symbol", "action", "reason", "price"],
                 [self.clock().isoformat(timespec="seconds"), mint, sym, action, why, price or ""])

    # ---------- scanner ----------
    def discover(self):
        mints = []
        for row in self.fetch("https://api.rugcheck.xyz/v1/stats/new_tokens") or []:
            if isinstance(row, dict) and row.get("mint"):
                mints.append(row["mint"])
        for url in ("https://api.dexscreener.com/token-profiles/latest/v1", "https://api.dexscreener.com/token-boosts/latest/v1"):
            for row in self.fetch(url) or []:
                if isinstance(row, dict) and row.get("chainId") == "solana" and row.get("tokenAddress"):
                    mints.append(row["tokenAddress"])
        t = self.clock().isoformat()
        for m in mints:
            if m not in self.track and m not in self.done and len(self.track) < MAX_TRACK:
                self.track[m] = {"first": t, "hist": []}

    def pairs(self, mints):
        """best (most liquid) Solana pair per mint, 30 per request."""
        out = {}
        for i in range(0, len(mints), 30):
            for p in self.fetch("https://api.dexscreener.com/tokens/v1/solana/" + ",".join(mints[i:i + 30])) or []:
                m = (p.get("baseToken") or {}).get("address")
                if not m or (p.get("quoteToken") or {}).get("symbol") not in ("SOL", "USDC", "USDT"):
                    continue
                liq = float((p.get("liquidity") or {}).get("usd") or 0)
                if m not in out or liq > out[m]["liq"]:
                    out[m] = {"price": float(p.get("priceUsd") or 0), "liq": liq, "sym": (p.get("baseToken") or {}).get("symbol", "?"),
                              "m5": float((p.get("volume") or {}).get("m5") or 0), "h1": float((p.get("volume") or {}).get("h1") or 0),
                              "created": p.get("pairCreatedAt")}
        return out

    def rug_ok(self, mint):
        if mint in self.rug:
            return self.rug[mint]
        r = self.fetch("https://api.rugcheck.xyz/v1/tokens/%s/report/summary" % mint)
        if not isinstance(r, dict):
            return [False, "no rug-check report"]          # not cached: retry next time
        danger = [x.get("name") for x in r.get("risks") or [] if x.get("level") == "danger"]
        if danger:
            res = [False, "rug check: " + ", ".join(danger)[:120]]
        elif (r.get("score_normalised") or 0) > 50:
            res = [False, "rug check score %s > 50" % r.get("score_normalised")]
        elif (r.get("lpLockedPct") or 0) < 80:
            res = [False, "liquidity only %.0f%% locked" % (r.get("lpLockedPct") or 0)]
        else:
            res = [True, "ok"]
        self.rug[mint] = res
        return res

    # ---------- trading (paper) ----------
    def close(self, mint, pos, px, why):
        gross_ret = px / pos["entry"] - 1
        net_ret = (px * (1 - SLIP - FEE)) / (pos["entry"] * (1 + SLIP + FEE)) - 1
        if why.startswith("rug"):
            gross_ret = net_ret = -0.90
        self.equity += pos["usd"] * net_ret
        self.gross += pos["usd"] * gross_ret
        self.counts["wins" if net_ret > 0 else "losses"] += 1
        self.row("trades.csv", ["opened", "closed", "mint", "symbol", "usd", "entry", "exit", "gross_%", "net_%", "pnl_net", "reason", "equity_net"],
                 [pos["opened"], self.clock().isoformat(timespec="seconds"), mint, pos["sym"], round(pos["usd"], 2), pos["entry"], px,
                  round(gross_ret * 100, 2), round(net_ret * 100, 2), round(pos["usd"] * net_ret, 2), why, round(self.equity, 2)])
        del self.open[mint]

    def step(self):
        t = self.clock()
        self.discover()
        mints = list(set(self.track) | set(self.open))
        data = self.pairs(mints)
        # exits first
        for m, pos in list(self.open.items()):
            d = data.get(m)
            if not d or d["price"] <= 0 or d["liq"] < pos["liq"] * (1 - LIQ_DROP):
                self.close(m, pos, d["price"] if d else 0, "rug: liquidity collapsed or pair gone")
                continue
            r = d["price"] / pos["entry"] - 1
            held_h = (t - dt.datetime.fromisoformat(pos["opened"])).total_seconds() / 3600
            why = ("target +30%" if r >= TP else "stop -15%" if r <= SL else
                   "volume fell 60%" if d["m5"] < pos["m5"] * (1 - VOL_DROP) else "6 h time limit" if held_h >= MAX_HOLD_H else None)
            if why:
                self.close(m, pos, d["price"], why)
        # update histories, find setups
        for m in list(self.track):
            d = data.get(m)
            first = dt.datetime.fromisoformat(self.track[m]["first"])
            if not d:
                if (t - first).total_seconds() > 3 * 3600:
                    del self.track[m]                     # never got a pair: stop watching
                continue
            hist = self.track[m]["hist"]
            prior = [p for ts, p in hist if (t - dt.datetime.fromisoformat(ts)).total_seconds() <= 3600]
            hist.append([t.isoformat(), d["price"]])
            self.track[m]["hist"] = hist[-90:]
            age_h = (t.timestamp() * 1000 - (d["created"] or 0)) / 3.6e6 if d["created"] else 99
            if age_h > MAX_AGE_H + 6 and m not in self.open:
                del self.track[m]
                continue
            watched = (t - first).total_seconds() / 60
            if m in self.open or m in self.done or watched < WATCH_MIN or not prior:
                continue
            surge = d["m5"] >= SURGE_X * (d["h1"] / 12) and d["m5"] >= MIN_M5_VOL
            if not (surge and d["price"] > max(prior)):
                continue
            # a setup: the post's filters decide take or skip
            self.counts["setups"] += 1
            why = None
            if d["liq"] < MIN_LIQ:
                why = "liquidity $%.0f < $10k" % d["liq"]
            elif age_h > MAX_AGE_H:
                why = "pair older than 24 h"
            elif len(self.open) >= MAX_OPEN:
                why = "5 positions already open"
            else:
                ok, rwhy = self.rug_ok(m)
                why = None if ok else rwhy
            if why:
                self.counts["skipped"] += 1
                self.decision(m, d["sym"], "skip", why, d["price"])
                continue
            usd = self.equity * RISK_FRAC
            self.open[m] = {"entry": d["price"], "usd": usd, "liq": d["liq"], "m5": d["m5"], "sym": d["sym"], "opened": t.isoformat()}
            self.done.add(m)
            self.counts["taken"] += 1
            self.decision(m, d["sym"], "buy", "volume surge %.1fx, broke 1-h high, liq $%.0f" % (d["m5"] / max(1, d["h1"] / 12), d["liq"]), d["price"])
        self.save()
        return len(data)


def summary(data=DATA):
    st = json.load(open(os.path.join(data, "status.json")))
    rows = list(csv.DictReader(open(os.path.join(data, "trades.csv")))) if os.path.exists(os.path.join(data, "trades.csv")) else []
    print(json.dumps(st, indent=1))
    if rows:
        net = [float(r["net_%"]) for r in rows]
        print("closed trades %d, avg net %.2f%%, best %.1f%%, worst %.1f%%" % (len(net), sum(net) / len(net), max(net), min(net)))
        reasons = {}
        for r in rows:
            reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
        print("exits:", reasons)


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summary()
        sys.exit(0)
    s = Sniper()
    once = "--once" in sys.argv
    while True:
        try:
            n = s.step()
            print("%s pairs %d tracking %d open %d equity net $%.2f gross $%.2f" % (
                now().isoformat(timespec="seconds"), n, len(s.track), len(s.open), s.equity, s.gross), flush=True)
        except Exception as e:  # noqa: BLE001 - a bad API reply must not stop the measurement
            print("step error: %s: %s" % (type(e).__name__, e), flush=True)
        if once:
            break
        time.sleep(POLL_S)

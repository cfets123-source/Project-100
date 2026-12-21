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
Book B (added 12/07, rules from the @0xAIlabs post): same scanner and rug check, but
  entry     coin pair younger than 60 min, watched >= 10 min, volume surge + break above its high since we saw it
  market    no buys when Bitcoin is down >= 2.5 % or Solana down >= 4 % over the last hour
  size      40 % of free paper cash on "top tier" setups (5-min volume >= 6x average and liquidity >= $30k), else 10 %
  exits     -20 % stop or 25 minutes, whichever first; no profit target (lets winners run inside the 25 min)
Output: book A in the DATA dir, book B in DATA/b: trades.csv, decisions.csv (every setup taken or skipped and why),
status.json; sniper.log."""
import csv, json, os, sys, time, datetime as dt, urllib.request, urllib.error

DATA = os.environ.get("SNIPER_DATA", os.path.expanduser("~/sniper-paper"))
START_EQ, MAX_OPEN, SLIP, FEE = 126.90, 5, 0.019, 0.0025
MIN_LIQ, MIN_M5_VOL, SURGE_X, MAX_AGE_H = 10_000, 5_000, 3.0, 24
POLL_S, MAX_TRACK = 60, 900
UA = {"User-Agent": "p100-sniper-paper/1.1 (read-only research)"}
BOOKS = {
    # book A: the @Bober_smart post
    "A": dict(sub="", watch_min=60, max_age_h=24, tp=0.30, sl=-0.15, vol_drop=0.60, max_hold_min=360,
              size=lambda d: 0.10, market=False),
    # book B: the @0xAIlabs post
    "B": dict(sub="b", watch_min=10, max_age_h=1, tp=None, sl=-0.20, vol_drop=None, max_hold_min=25,
              size=lambda d: 0.40 if d["m5"] >= 6 * max(1.0, d["h1"] / 12) and d["liq"] >= 30_000 else 0.10, market=True),
}
LIQ_DROP, BTC_LIMIT, SOL_LIMIT = 0.50, -2.5, -4.0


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


class Book:
    """One paper strategy: its own equity, positions and logs."""

    def __init__(self, name, cfg, root, st, clock):
        self.name, self.cfg, self.clock = name, cfg, clock
        self.dir = os.path.join(root, cfg["sub"]) if cfg["sub"] else root
        os.makedirs(self.dir, exist_ok=True)
        self.equity = st.get("equity", START_EQ)
        self.gross = st.get("gross", START_EQ)
        self.open = st.get("open", {})
        self.done = set(st.get("done", []))
        self.counts = st.get("counts", {"setups": 0, "taken": 0, "skipped": 0, "wins": 0, "losses": 0})

    def state(self):
        return {"equity": self.equity, "gross": self.gross, "open": self.open, "done": sorted(self.done)[-5000:],
                "counts": self.counts}

    def row(self, name, fields, values):
        p = os.path.join(self.dir, name)
        new = not os.path.exists(p)
        with open(p, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(fields)
            w.writerow(values)

    def decision(self, mint, sym, action, why, price=None):
        self.row("decisions.csv", ["time", "mint", "symbol", "action", "reason", "price"],
                 [self.clock().isoformat(timespec="seconds"), mint, sym, action, why, price or ""])

    def status(self, tracking):
        json.dump({"book": self.name, "time": self.clock().isoformat(), "equity_net": round(self.equity, 2),
                   "equity_gross": round(self.gross, 2), "start": START_EQ, "open": len(self.open), "tracking": tracking,
                   **self.counts}, open(os.path.join(self.dir, "status.json"), "w"), indent=1)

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

    def exits(self, data, t):
        c = self.cfg
        for m, pos in list(self.open.items()):
            d = data.get(m)
            if not d or d["price"] <= 0 or d["liq"] < pos["liq"] * (1 - LIQ_DROP):
                self.close(m, pos, d["price"] if d else 0, "rug: liquidity collapsed or pair gone")
                continue
            r = d["price"] / pos["entry"] - 1
            held = (t - dt.datetime.fromisoformat(pos["opened"])).total_seconds() / 60
            why = ("target +%d%%" % (c["tp"] * 100) if c["tp"] is not None and r >= c["tp"] else
                   "stop %d%%" % (c["sl"] * 100) if r <= c["sl"] else
                   "volume fell 60%" if c["vol_drop"] is not None and d["m5"] < pos["m5"] * (1 - c["vol_drop"]) else
                   "time limit %d min" % c["max_hold_min"] if held >= c["max_hold_min"] else None)
            if why:
                self.close(m, pos, d["price"], why)

    def consider(self, m, d, high, watched_min, age_h, market_ok, rug_ok):
        """a token with fresh data: buy it if this book's rules all say yes."""
        c = self.cfg
        if m in self.open or m in self.done or watched_min < c["watch_min"] or high is None:
            return
        surge = d["m5"] >= SURGE_X * (d["h1"] / 12) and d["m5"] >= MIN_M5_VOL
        if not (surge and d["price"] > high):
            return
        self.counts["setups"] += 1
        why = None
        if d["liq"] < MIN_LIQ:
            why = "liquidity $%.0f < $10k" % d["liq"]
        elif age_h > c["max_age_h"]:
            why = "pair older than %s h" % c["max_age_h"]
        elif len(self.open) >= MAX_OPEN:
            why = "5 positions already open"
        elif c["market"] and market_ok is not True:
            why = market_ok or "market check unavailable"
        else:
            ok, rwhy = rug_ok(m)
            why = None if ok else rwhy
        if why:
            self.counts["skipped"] += 1
            self.decision(m, d["sym"], "skip", why, d["price"])
            return
        free = self.equity - sum(p["usd"] for p in self.open.values())
        frac = c["size"](d)
        usd = max(0.0, min(free, self.equity * frac if not c["market"] else free * frac))
        if usd < 1:
            self.counts["skipped"] += 1
            self.decision(m, d["sym"], "skip", "no free paper cash", d["price"])
            return
        self.open[m] = {"entry": d["price"], "usd": usd, "liq": d["liq"], "m5": d["m5"], "sym": d["sym"], "opened": self.clock().isoformat()}
        self.done.add(m)
        self.counts["taken"] += 1
        self.decision(m, d["sym"], "buy", "%d%% size, volume %.1fx, broke high, liq $%.0f" % (
            frac * 100, d["m5"] / max(1, d["h1"] / 12), d["liq"]), d["price"])


class Sniper:
    def __init__(self, data=DATA, fetch=get, clock=now, books=BOOKS):
        self.data, self.fetch, self.clock = data, fetch, clock
        os.makedirs(data, exist_ok=True)
        self.state_path = os.path.join(data, "state.json")
        st = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {}
        self.track = st.get("track", {})                  # mint -> {"first": iso, "hist": [[iso, price], ...]}
        self.rug = st.get("rug", {})                      # mint -> [ok, reason]
        bst = st.get("books", {})
        if "A" not in bst and "equity" in st:              # state written by v1.0 (book A only)
            bst["A"] = {k: st[k] for k in ("equity", "gross", "open", "done", "counts") if k in st}
        self.books = {n: Book(n, cfg, data, bst.get(n, {}), clock) for n, cfg in books.items()}
        a = self.books.get("A")                            # v1.0 compatibility for tests/summary
        if a:
            self.equity, self.open, self.counts = a.equity, a.open, a.counts

    def save(self):
        st = {"track": self.track, "rug": self.rug, "books": {n: b.state() for n, b in self.books.items()}}
        tmp = self.state_path + ".tmp"
        json.dump(st, open(tmp, "w"))
        os.replace(tmp, self.state_path)
        for b in self.books.values():
            b.status(len(self.track))
        a = self.books.get("A")
        if a:
            self.equity, self.open, self.counts = a.equity, a.open, a.counts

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
            if m not in self.track:
                self.track[m] = {"first": t, "hist": []}
        if len(self.track) > MAX_TRACK:                   # full: forget the longest-watched tokens, never an open one
            held = set().union(*[set(b.open) for b in self.books.values()])
            for m in sorted((k for k in self.track if k not in held), key=lambda k: self.track[k]["first"]):
                if len(self.track) <= MAX_TRACK:
                    break
                del self.track[m]

    def pairs(self, mints):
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

    def market(self):
        """True when Bitcoin and Solana are not falling hard this hour, else the reason (book B's filter)."""
        moves = {}
        for name, q, syms in (("Bitcoin", "WBTC USDC", ("WBTC", "cbBTC")), ("Solana", "SOL USDC", ("SOL", "WSOL"))):
            r = self.fetch("https://api.dexscreener.com/latest/dex/search?q=" + q.replace(" ", "%20")) or {}
            best = max([p for p in r.get("pairs") or [] if p.get("chainId") == "solana"
                        and (p.get("baseToken") or {}).get("symbol") in syms],
                       key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0), default=None)
            if not best:
                return "market check unavailable"
            moves[name] = float((best.get("priceChange") or {}).get("h1") or 0.0)   # DexScreener omits a flat hour
        if moves["Bitcoin"] <= BTC_LIMIT:
            return "Bitcoin %.2f%% this hour" % moves["Bitcoin"]
        if moves["Solana"] <= SOL_LIMIT:
            return "Solana %.2f%% this hour" % moves["Solana"]
        return True

    def rug_ok(self, mint):
        if mint in self.rug:
            return self.rug[mint]
        r = self.fetch("https://api.rugcheck.xyz/v1/tokens/%s/report/summary" % mint)
        if not isinstance(r, dict):
            return [False, "no rug-check report"]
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

    def step(self):
        t = self.clock()
        self.discover()
        open_any = set().union(*[set(b.open) for b in self.books.values()])
        data = self.pairs(list(set(self.track) | open_any))
        for b in self.books.values():
            b.exits(data, t)
        market_ok = None
        for m in list(self.track):
            d = data.get(m)
            first = dt.datetime.fromisoformat(self.track[m]["first"])
            if not d:
                if (t - first).total_seconds() > 3 * 3600:
                    del self.track[m]
                continue
            hist = self.track[m]["hist"]
            prior = [p for ts, p in hist if (t - dt.datetime.fromisoformat(ts)).total_seconds() <= 3600]
            hist.append([t.isoformat(), d["price"]])
            self.track[m]["hist"] = hist[-90:]
            age_h = (t.timestamp() * 1000 - (d["created"] or 0)) / 3.6e6 if d["created"] else 99
            if age_h > MAX_AGE_H + 6 and not any(m in b.open for b in self.books.values()):
                del self.track[m]
                continue
            watched = (t - first).total_seconds() / 60
            high = max(prior) if prior else None
            surge = d["m5"] >= SURGE_X * (d["h1"] / 12) and d["m5"] >= MIN_M5_VOL
            if surge and high is not None and d["price"] > high and market_ok is None and any(c["market"] for c in BOOKS.values()):
                market_ok = self.market()                  # checked once per step, only when a setup appears
            for b in self.books.values():
                b.consider(m, d, high, watched, age_h, market_ok, self.rug_ok)
        self.save()
        return len(data)


def summary(data=DATA):
    for name, sub in (("A (Bober_smart rules)", ""), ("B (0xAIlabs rules)", "b")):
        d = os.path.join(data, sub) if sub else data
        p = os.path.join(d, "status.json")
        if not os.path.exists(p):
            continue
        print("== book", name)
        print(json.dumps(json.load(open(p)), indent=1))
        tp = os.path.join(d, "trades.csv")
        rows = list(csv.DictReader(open(tp))) if os.path.exists(tp) else []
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
            print("%s pairs %d tracking %d | " % (now().isoformat(timespec="seconds"), n, len(s.track)) + " | ".join(
                "%s open %d net $%.2f gross $%.2f" % (k, len(b.open), b.equity, b.gross) for k, b in s.books.items()), flush=True)
        except Exception as e:  # noqa: BLE001 - a bad API reply must not stop the measurement
            print("step error: %s: %s" % (type(e).__name__, e), flush=True)
        if once:
            break
        time.sleep(POLL_S)

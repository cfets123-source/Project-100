"""Monthly self-test of the prop bot's strategy (2026-12-18, Project $100).

Pre-registered: a FIXED list of candidate tweaks is re-tested every month on the newest data. A change is only PROPOSED
(never applied) when it beats the live version on the older period, on the last 24 months, and on the newest 3 months.
The owner approves; Claude then changes, tests and installs the bot. Nothing here places orders.

Usage: python3 selftest.py <nq100_5m.csv.gz> <path to noise.py dir> [report.md]
Data: Dukascopy USATECHIDXUSD RTH 5-min bars (fetch_nq.py), columns date,time,o,h,l,c,v.
"""
import csv, gzip, sys, os, datetime as dt, statistics as st, importlib

DATA, NOISE_DIR = sys.argv[1], sys.argv[2]
REPORT = sys.argv[3] if len(sys.argv) > 3 else None
sys.path.insert(0, NOISE_DIR)
import noise as N

COST = 1.2                      # $ per contract per side
LAST_CHECK, FLAT = dt.time(15, 25), dt.time(15, 50)

def load(path):
    days = {}
    with gzip.open(path, "rt") as fh:
        r = csv.reader(fh); next(r)
        for d, t, o, h, l, c, v in r:
            hh, mm = map(int, t.split(":"))
            days.setdefault(d, {})[dt.time(hh, mm)] = (float(o), float(h), float(l), float(c), float(v) + 1e-6)
    out = []
    for d in sorted(days):
        b = days[d]
        if len(b) >= 70 and N.OPEN in b and N.LAST in b and max(x[1] for x in b.values()) > min(x[2] for x in b.values()):
            out.append((d, b))
    return out

def prep(days, lookback, minutes):
    N.LOOKBACK = lookback
    N.is_check = lambda t: t.minute in minutes and dt.time(9, 55) <= t <= LAST_CHECK
    out = []
    for i in range(25, len(days)):
        d, today = days[i]
        hist = [b for _, b in days[max(0, i - 25):i]]
        chk, seen = {}, {}
        for t in sorted(today):
            seen[t] = today[t]
            if N.is_check(t):
                bd = N.bands(hist, seen, t)
                if bd: chk[t] = bd
        out.append((d, sorted(today.items()), chk, N.vol_scale(hist)))
    return out

def run_day(day, eq, floor, tp=600, volsize=True, daily_stop=800, buffer=400):
    d, bars, chk, scale = day
    pos, avg, real, banked, halted, fin = 0, None, 0.0, 0.0, False, False
    def pnl(px): return (px - avg) * pos * 2
    for t, (o, h, l, c, v) in bars:
        if pos:
            sgn = 1 if pos > 0 else -1
            adv = l if pos > 0 else h
            pv = 2 * abs(pos)
            lim = max(-daily_stop, floor + buffer - eq)
            if real + pnl(adv) <= lim:
                ex = avg + sgn * (lim - real) / pv
                ex = min(ex, o) if pos > 0 else max(ex, o)
                real += pnl(ex) - COST * abs(pos); pos = 0; halted = True; fin = lim > -daily_stop
            elif tp:
                tpx = avg + sgn * tp / pv
                if (pos > 0 and h >= tpx) or (pos < 0 and l <= tpx):
                    real += pnl(tpx) - COST * abs(pos); pos = 0
        if not pos:
            banked = max(banked, real)
        elif banked > 0 and real + pnl(c) <= 0.5 * banked:
            real += pnl(c) - COST * abs(pos); pos = 0; halted = True
        if t >= FLAT:
            if pos: real += pnl(c) - COST * abs(pos); pos = 0
            break
        if halted or t not in chk or t > LAST_CHECK:
            continue
        b = chk[t]; up, dn, vw = b["up"], b["dn"], b["vwap"]
        cur = (pos > 0) - (pos < 0); tgt = cur
        if cur > 0 and c < max(up, vw): tgt = 0
        elif cur < 0 and c > min(dn, vw): tgt = 0
        if tgt == 0: tgt = 1 if c > up else -1 if c < dn else 0
        if tgt != cur:
            if pos: real += pnl(c) - COST * abs(pos); pos = 0
            if tgt:
                base = max(1, round(1e5 / (2 * c)))
                n = max(1, min(4, int(round(base * (scale if volsize else 1.0)))))
                pos, avg = tgt * n, c; real -= COST * n
    return real, fin

def account(D, i0, maxd=150, **kw):
    eq = hi = best = 0.0
    for k in range(i0, min(i0 + maxd, len(D))):
        floor = min(0.0, hi - 2000)
        r, fin = run_day(D[k], eq, floor, **kw)
        eq += r; best = max(best, r); hi = max(hi, eq)
        if eq >= max(3000, best / 0.5): return "pass"
        if fin or eq <= floor + 400: return "fail"
    return "open"

VARIANTS = [  # fixed list - do not tune it to the data
    ("LIVE: lookback 14, hourly, TP $600, vol sizing", dict(lookback=14, minutes=(55,), tp=600, volsize=True)),
    ("lookback 10", dict(lookback=10, minutes=(55,), tp=600, volsize=True)),
    ("lookback 20", dict(lookback=20, minutes=(55,), tp=600, volsize=True)),
    ("checks every 30 min", dict(lookback=14, minutes=(25, 55), tp=600, volsize=True)),
    ("take-profit $400", dict(lookback=14, minutes=(55,), tp=400, volsize=True)),
    ("take-profit $800", dict(lookback=14, minutes=(55,), tp=800, volsize=True)),
    ("no take-profit", dict(lookback=14, minutes=(55,), tp=0, volsize=True)),
    ("no volatility sizing", dict(lookback=14, minutes=(55,), tp=600, volsize=False)),
]

def main():
    days = load(DATA)
    last = days[-1][0]
    cut_b = (dt.date.fromisoformat(last) - dt.timedelta(days=730)).isoformat()
    cut_n = (dt.date.fromisoformat(last) - dt.timedelta(days=92)).isoformat()
    cache, res = {}, []
    for name, kw in VARIANTS:
        key = (kw["lookback"], kw["minutes"])
        if key not in cache: cache[key] = prep(days, *key)
        D = cache[key]
        run = dict(tp=kw["tp"], volsize=kw["volsize"])
        def pr(lo, hi):
            idx = [i for i in range(0, len(D) - 120, 3) if lo <= D[i][0] < hi]   # every start gets >= 120 trading days to finish
            o = [account(D, i, **run) for i in idx]
            return 100 * o.count("pass") / max(1, len(o))
        def pnl(lo, hi):
            v = [run_day(x, 1e9, -1e9, **run)[0] for x in D if lo <= x[0] < hi]
            return sum(v), len(v)
        pa, pb = pr("0000", cut_b), pr(cut_b, "9999")
        sb, nb = pnl(cut_b, "9999"); sn, nn = pnl(cut_n, "9999")
        res.append((name, pa, pb, sb / max(1, nb) * 252, sn))
        print("%-48s pass old %5.1f%%  last24m %5.1f%%  $/yr last24m %7.0f  last 3m $%6.0f" % res[-1], flush=True)
    live = res[0]
    winners = [r for r in res[1:] if r[1] >= live[1] + 3 and r[2] >= live[2] + 3 and r[3] >= live[3] and r[4] >= live[4]]
    lines = ["# Monthly self-test %s (data to %s)" % (dt.date.today().isoformat(), last), "",
             "Rule (fixed in advance): propose a change only if it beats LIVE by >= 3 pts pass rate on the older period AND",
             "the last 24 months, and is not worse on $/yr (last 24 months) and on the newest 3 months. Owner approves.", "",
             "| Variant | Pass old | Pass last 24m | $/yr last 24m | Newest 3 months |", "|---|---|---|---|---|"]
    lines += ["| %s | %.1f%% | %.1f%% | $%.0f | $%.0f |" % r for r in res]
    lines += ["", "**Verdict:** " + ("PROPOSE: " + "; ".join(w[0] for w in winners) + " (owner approval needed)" if winners
                                     else "keep the live version (no candidate beat it on every check).")]
    txt = "\n".join(lines)
    print("\n" + txt)
    if REPORT:
        open(REPORT, "w").write(txt + "\n")

main()

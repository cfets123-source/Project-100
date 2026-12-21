"""Challenge rule guards (Topstep 50K Trading Combine style). All amounts in dollars.

Firm rules: profit target +$3,000; Maximum Loss Limit trails the end-of-day balance high by $2,000 and stops
at the starting balance; Daily Loss Limit $1,000. The bot uses tighter internal limits so it never reaches
the firm's: stop the day at -$800, and go flat for good when equity is within $400 of the trailing limit.
Limits scale with account size (50K/100K/150K). Consistency rule: the best single day must stay within
CONSISTENCY of the profit target, otherwise the firm raises the target to best_day / CONSISTENCY - so the bot
keeps trading instead of stopping at the original target. Funded/practice accounts have no profit target.
"""
import re
from dataclasses import dataclass, field, fields

TARGET = 3000.0
MLL = 2000.0
DAILY_STOP = 800.0
MLL_BUFFER = 400.0
CONSISTENCY = 0.50  # stricter than Topstep's published 55% so the bot never stops short of the real target
RULES = {50: (3000.0, 2000.0, 800.0, 400.0), 100: (6000.0, 3000.0, 1600.0, 600.0), 150: (9000.0, 4500.0, 2400.0, 900.0)}


def size_k(name):
    """Account size in $K from the account name (e.g. 50KTC-... -> 50); unknown sizes use the 50K rules."""
    m = re.search(r"(\d+)K", (name or "").upper())
    return int(m.group(1)) if m and int(m.group(1)) in RULES else 50


def kind_for(name):
    n = (name or "").upper()
    if "PRACTICE" in n:
        return "practice"
    if re.search(r"\d+KTC", n) or "COMBINE" in n:
        return "combine"
    return "funded"


def apply_rules(state, name, kind=None, overrides=None):
    """Set the limits for this account (from its name, or an explicit kind and per-firm overrides). Idempotent."""
    target, mll, daily, buffer = RULES[size_k(name)]
    state.kind = kind or kind_for(name)
    state.target = target if state.kind == "combine" else None
    if state.kind == "funded":
        buffer = 150.0 * size_k(name) / 50  # after a payout the cushion is small; a $400 buffer would end the account
    state.mll, state.daily_stop, state.mll_buffer = mll, daily, buffer
    for k, v in (overrides or {}).items():
        if k == "static_mll":
            state.static_mll = bool(v)
        elif k == "min_days":
            state.min_days = int(v)
        elif k in ("cycle_cap", "payout_day_share", "payout_split"):     # payout stage (Eightcap funded)
            setattr(state, k, float(v))
        elif k in ("cycle_days", "payout_min_days"):
            setattr(state, k, int(v))
        elif k in ("target", "mll", "daily_stop", "mll_buffer", "consistency"):
            setattr(state, k, None if (k == "target" and state.kind != "combine") else float(v))
    return state


@dataclass
class ChallengeState:
    start_balance: float
    eod_high: float
    day: str = ""
    day_start_balance: float = 0.0
    halted_day: str = ""
    halted_reason: str = ""
    passed: bool = False
    finished: bool = False
    notes: list = field(default_factory=list)
    kind: str = "combine"
    target: float = TARGET
    mll: float = MLL
    daily_stop: float = DAILY_STOP
    mll_buffer: float = MLL_BUFFER
    best_day: float = 0.0
    consistency: float = CONSISTENCY
    static_mll: bool = False  # True: max loss fixed at start - mll (Eightcap); False: trails the EOD high (Topstep)
    min_days: int = 0          # firm's minimum trading days before a pass counts (Eightcap 5, GFT 3 per phase)
    trade_days: list = field(default_factory=list)  # days on which an order was placed
    target_hit: bool = False   # target reached but minimum days not yet met: one tiny trade per day until then
    dry_pos: float = 0.0       # dry-run position, kept across restarts on the same day
    dry_avg: object = None
    dry_day: str = ""
    fast_day: str = ""         # day on which the owner closed manually: 5-min checks until the close (research 2026-11-04)
    # payout stage (Eightcap One Phase funded, rules read 2026-11-06): profit above cycle_cap per payout cycle is forfeited and
    # the account resets to the starting balance after each payout; best day <= payout_day_share of the requested profit;
    # payout_min_days trading days per cycle; payout every cycle_days calendar days. cycle_cap 0 = no payout stage rules.
    cycle_cap: float = 0.0
    cycle_days: int = 14
    payout_min_days: int = 0
    payout_day_share: float = 0.0
    payout_split: float = 0.8
    cycle_start: str = ""
    cycle_start_balance: float = 0.0
    cycle_best_day: float = 0.0
    cap_hit: bool = False
    payout_notified: str = ""   # cycle_start of the last "payout ready" message
    check_log: dict = field(default_factory=dict)
    # owner rule 2026-11-20 (tested: pass 47.2% / 46.0% vs 48.5% / 38.8% without): once the day has banked profit,
    # a later trade may give back at most half of it - the bot closes and stops for the day at that level.
    lock_frac: float = 0.5
    # owner's LOCK button (2026-12-10): a stop at the broker that trails the live price by trail_gap; filled by the
    # broker the instant price turns (no Mac / click lag). Cleared when the position closes.
    trail_day: str = ""
    trail_side: int = 0
    trail_stop: float = 0.0
    trail_gap: float = 0.0
    day_banked: float = 0.0   # best realized profit of the day so far (measured while flat)  # today's hourly decisions for the dashboard ("10:00" -> outcome)

    def cycle_trade_days(self):
        return [d for d in self.trade_days if self.cycle_start and d >= self.cycle_start]

    def payable(self, equity):
        """(gross requestable profit, owner's share) for the current cycle under the cap and the best-day rule."""
        if not self.cycle_cap:
            return 0.0, 0.0
        r = max(0.0, min(equity - self.cycle_start_balance, self.cycle_cap))
        if self.payout_day_share and r > 0:
            r -= max(0.0, self.cycle_best_day - self.payout_day_share * r)
        r = max(0.0, r)
        return round(r, 2), round(r * self.payout_split, 2)

    def payout_ready(self, day, equity):
        """True when a payout can be requested: cycle length reached (or cap hit), enough trading days, profit > 0."""
        if not self.cycle_cap or not self.cycle_start or self.payable(equity)[0] <= 0:
            return False
        import datetime as _dt
        age = (_dt.date.fromisoformat(day) - _dt.date.fromisoformat(self.cycle_start)).days
        return len(self.cycle_trade_days()) >= self.payout_min_days and (age >= self.cycle_days or self.cap_hit)

    @property
    def floor(self):
        if self.static_mll:
            return self.start_balance - self.mll
        return min(self.start_balance, self.eod_high - self.mll)

    def required_target(self, today_pnl=0.0):
        """Profit needed to pass, raised by the consistency rule; None when the account has no target."""
        if self.target is None:
            return None
        return max(self.target, max(self.best_day, today_pnl) / (self.consistency or CONSISTENCY))

    def to_dict(self):
        return dict(self.__dict__)

    @classmethod
    def from_dict(cls, d):
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in known})


def new_day(state, day, balance):
    """Call once per trading day before the open with the realized balance."""
    if state.day == day:  # bot restarted during the same day: keep the day's starting balance (daily stop, best day)
        return state
    state.check_log = {}
    state.day_banked = 0.0
    if state.day and state.day != day:  # yesterday's realized result counts toward the consistency rule
        state.best_day = max(state.best_day, balance - state.day_start_balance)
        if state.cycle_cap and state.cycle_start:
            state.cycle_best_day = max(state.cycle_best_day, balance - state.day_start_balance)
    if state.cycle_cap:
        # after a payout the firm resets the account to the starting balance
        reset = bool(state.cycle_start) and state.payout_notified == state.cycle_start \
            and abs(balance - state.start_balance) < 0.5 and state.day != day
        if not state.cycle_start or reset:   # first funded day, or the firm reset the account after a payout
            state.cycle_start, state.cycle_start_balance = day, balance
            state.cycle_best_day, state.cap_hit, state.target_hit = 0.0, False, False
    state.eod_high = max(state.eod_high, balance)  # balance at the start of a day = prior day's closing balance
    state.day, state.day_start_balance = day, balance
    need = state.required_target()
    if need is not None and balance >= state.start_balance + need:
        if len(state.trade_days) >= state.min_days:
            state.passed = state.finished = True
        else:
            state.target_hit = True
    if balance <= state.floor + state.mll_buffer:
        state.finished = True
        state.halted_reason = "too close to the trailing loss limit"
    return state


def check(state, balance, open_pnl):
    """Return (allowed_to_trade, must_flatten, reason) for the current moment."""
    equity = balance + open_pnl
    if state.finished:
        return False, True, state.halted_reason or ("target reached" if state.passed else "finished")
    if state.cycle_cap and equity - state.cycle_start_balance >= state.cycle_cap:
        state.cap_hit = True    # anything above the cap is forfeited: stop and request the payout
        if len(state.cycle_trade_days()) < state.payout_min_days:
            state.target_hit = True
            return False, True, "payout cap reached - %d of %d trading days this cycle; one tiny trade per day until then" % (
                len(state.cycle_trade_days()), state.payout_min_days)
        return False, True, "payout cap reached - request the payout"
    need = state.required_target(equity - state.day_start_balance)
    if need is not None and equity >= state.start_balance + need:
        if len(state.trade_days) < state.min_days:
            state.target_hit = True
            return False, True, "target reached - %d of %d trading days done; one tiny trade per day until then" % (
                len(state.trade_days), state.min_days)
        state.passed = True
        return False, True, "profit target reached - stop and request the funded account"
    if equity <= state.floor + state.mll_buffer:
        state.finished = True
        state.halted_reason = "within $%d of the trailing loss limit" % state.mll_buffer
        return False, True, state.halted_reason
    if equity - state.day_start_balance <= -state.daily_stop:
        state.halted_day = state.day
        return False, True, "daily stop (-$%d)" % state.daily_stop
    if state.halted_day == state.day:
        return False, False, "stopped for today"
    return True, False, ""

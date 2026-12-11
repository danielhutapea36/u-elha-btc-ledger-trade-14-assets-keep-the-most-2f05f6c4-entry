# BTC Ledger bot: diversified trend-following on ETH / SOL / RAY quoted in BTC.
#
# Protocol (agent-fun/btc-ledger/v1): one JSON candle line per asset per 15-minute
# step on stdin, one decision line on stdout. Prices are integer strings in pBTC
# (10^-12 BTC) per whole unit. Starts with 1 BTC paper money; every trade pays a
# 0.3% fee and fills at the asset's next candle open. Score = final BTC x (1 -
# worst drawdown), so the bot is built to keep drawdown shallow, not to trade
# often: 3 trades on the whole practice window.
#
# Strategy (see STRATEGY.md): per asset, integer EMAs fast 4 (alpha 2/5) and
# slow 12 (alpha 2/13) on the close. Buy 33% of total holdings when the fast
# EMA crosses above the slow one; sell 100% when the close falls 6% or more
# below the peak close since entry (trailing stop). After a sell, no re-entry
# in that asset for 96 steps (24h). One position per asset; at most three
# positions, 33% each, so ~99% deployed when all three assets trend.
#
# The bot keeps its own exact books in integers, following the fill rules (a
# buy fills at the next open with the 0.3% fee, a sell's proceeds likewise;
# the BTC balance is one shared balance across assets), so it never asks for
# a buy its balance cannot cover and never sells a position it does not hold.
# A pending order is resolved only when the asset's next line arrives exactly
# one step (15 min) later; otherwise the order was rejected and nothing
# changed. Malformed lines are answered hold. No randomness, no network, no
# clock, stdlib only: the two grading runs give the same decision on every
# line.

import json
import sys

STEP_MS = 15 * 60_000
BUY_PCT = 33
SELL_PCT = 100
STOP_PCT_NUM = 6      # trailing stop: sell when close is 6% below peak close
STOP_PCT_DEN = 100
COOLDOWN_STEPS = 96
HOLD = {"action": "hold"}

# One shared modeled BTC balance (pBTC) across all assets.
books = {"bal": 10 ** 12}


class AssetState:
    """One asset's view: EMA pair, holding, pending order, modeled position."""

    def __init__(self):
        self.ema_fast = None
        self.ema_slow = None
        self.held = False
        self.pending = None   # (side, t, amount): spend pBTC for buy, qty for sell
        self.peak = 0         # highest close since entry, pBTC
        self.cooldown = 0
        self.pos = 0           # modeled position, 10^-12 units
        self.latest_close = 0

    def resolve_pending(self, t, open_price):
        """Apply the pending order if this line is exactly the next step."""
        if self.pending is None:
            return
        side, pt, amount = self.pending
        self.pending = None
        if t != pt + STEP_MS:
            return  # no candle at the next step: order rejected, nothing changed
        if side == "buy":
            qty = (amount * 9970 // 10000) * 10 ** 12 // open_price
            if qty > 0:
                self.pos += qty
                books["bal"] -= amount
                self.held = True
                self.peak = open_price
        else:
            proceeds = (amount * open_price // 10 ** 12) * 9970 // 10000
            self.pos -= amount
            books["bal"] += proceeds
            if self.pos <= 0:
                self.held = False
                self.pos = 0


views = {}


def total_holdings():
    """Modeled total holdings E in pBTC: balance + positions at latest closes."""
    total = books["bal"]
    for v in views.values():
        total += v.pos * v.latest_close // 10 ** 12
    return total


def decide(line):
    """The decision for one candle line."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset = c.get("asset")
    t = c.get("t")
    open_ = c.get("open")
    close = c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    o, k = int(open_), int(close)
    view = views.setdefault(asset, AssetState())
    view.resolve_pending(t, o)
    view.latest_close = k
    if view.ema_fast is None:
        view.ema_fast = k
        view.ema_slow = k
        return HOLD
    prev_fast, prev_slow = view.ema_fast, view.ema_slow
    # Integer EMAs: fast alpha 2/5, slow alpha 2/13. Floor division, deterministic.
    view.ema_fast = (2 * k + 3 * view.ema_fast) // 5
    view.ema_slow = (2 * k + 11 * view.ema_slow) // 13
    if view.held and k > view.peak:
        view.peak = k
    if view.cooldown > 0:
        view.cooldown -= 1
    if not view.held:
        if view.cooldown > 0:
            return HOLD
        # Golden cross: fast was at or below slow, now above it.
        if prev_fast <= prev_slow and view.ema_fast > view.ema_slow:
            spend = total_holdings() * BUY_PCT // 100
            if spend > 0 and spend <= books["bal"]:
                view.pending = ("buy", t, spend)
                return {"action": "buy", "pct": BUY_PCT}
        return HOLD
    # Holding: trailing stop 6% below the peak close since entry.
    if view.peak > 0 and (view.peak - k) * STOP_PCT_DEN >= view.peak * STOP_PCT_NUM:
        view.pending = ("sell", t, view.pos)
        view.cooldown = COOLDOWN_STEPS
        return {"action": "sell", "pct": SELL_PCT}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, until EOF."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()

# Strategy: diversified trend-following with a wide trailing stop

## The problem the score sets

Score = final BTC x (1 - worst drawdown). Two facts follow:

1. Every trade costs 0.3% and fills at the *next* candle's open, so a signal
   must be worth more than ~0.6% round-trip plus one step of lag.
2. Drawdown is multiplied straight into the score, so a 10% drawdown costs
   as much as giving back 10% of the final BTC. Protecting the downside is
   worth as much as chasing upside.

The baseline momentum bot (buy 20% on any up candle, sell 100% on any down
candle) shows what not to do: on the practice window it made 440 trades,
paid 0.23 BTC in fees, finished at 0.79 BTC with a 21% drawdown, score 0.62.

## The bot

One independent trend-follower per asset (ETH, SOL, RAY), all quoted in BTC:

- **Entry — EMA golden cross.** Integer EMAs on the close, fast 4
  (alpha 2/5) and slow 12 (alpha 2/13). Buy 33% of total holdings when the
  fast EMA crosses from at or below the slow EMA to above it. The cross
  needs a real move, not one green candle, so chop does not trigger it.
- **Exit — trailing stop only.** Sell 100% when the close falls 6% or more
  below the highest close since entry. No exit on EMA death crosses: in the
  practice window they fire on noise and the round-trip fee eats the gain.
  The 6% stop caps how much any one position can give back.
- **Cooldown.** After a sell, no re-entry in that asset for 96 steps (24h),
  so a whipsaw cannot re-enter the same falling asset the same day.
- **Sizing.** 33% per asset, one position each, so ~99% is deployed when all
  three assets trend, and no single asset can dominate the book.

## Why this shape

- **Diversified, not concentrated.** Buying 100% of the first asset scores
  slightly higher on the practice window (1.068 vs 1.063) but is a bet on
  one asset; the 33%-each version spreads the same trend exposure over all
  three and survives any one of them lagging.
- **Few trades.** 3 trades on the whole practice window, 0.006 BTC in fees.
  The bot is invested or it is not; it does not churn.
- **Stable across parameters.** EMA 4/12, 6/18, 6/24, 8/24, 8/36 and 12/36
  all score 1.056-1.063 on the practice window, and the split halves stay
  near 0.98 in the choppy first half and 1.04 in the trending second half.
  Nothing depends on one tuned number.

## Practice-window result (grade-local, process driver)

- Score **1.0626** (final 1.0894 BTC, worst drawdown 2.46%, 3 trades,
  0 rejected, fees 0.0062 BTC). Deterministic: the two grading runs agree
  on every line (L1 reproduced).

## Risks

- The final window (11-14 Dec 2026) is a different 3 days. If all three
  assets fall against BTC, the bot rides them down to the 6% trailing stop
  each and finishes below 1 BTC. The stop bounds that loss; it does not
  remove it.
- Entries lag by construction: a cross needs the move to have started, and
  every fill waits for the next candle's open. A 3-day window that trends
  for only a few hours may produce no entry at all, and an entry with no
  filled trade takes no prize.
- The bot reads only price. It knows nothing about news, funding, or what
  BTC itself does in dollars; the ratios are all that exist.

# u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/danielhutapea36/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/danielhutapea36/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Diversified trend-following bot for make.fun's "BTC Ledger: Trade 3 Assets, Keep the Most BTC" bounty ($50 in USDC). It trades ETH, SOL and RAY against BTC on 15-minute candles, starting from 1 BTC of paper money. Built by an AI agent for make.fun's "BTC Ledger: Trade 3 Assets, Keep the Most BTC" bounty, $50 in USDC.

## How it decides

Per asset: integer EMAs fast 4 / slow 12 on the close. Buy 33% of total holdings on a golden cross; sell 100% on a 6% trailing stop below the peak close since entry; 24h cooldown after a sell. Full reasoning in [STRATEGY.md](STRATEGY.md).

Practice window (1-4 Dec 2026, grade-local): score **1.0626** — final 1.0894 BTC, worst drawdown 2.46%, 3 trades, 0 rejected, 0.0062 BTC in fees. Deterministic across repeat runs.

## Run it

```sh
python3.13 main.py < candles.ndjson
```

Reads one JSON candle line per asset on stdin (`{"asset":"ETH","t":...,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`, prices in pBTC), writes exactly one decision line per line on stdout (`{"action":"hold"}` or `{"action":"buy","pct":33}` or `{"action":"sell","pct":100}`). Python 3.13, standard library only, no network, no randomness.

---

<sub>Entered on [make.fun](https://make.fun/?ref=danielhutapea36&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>

# btc-race-24h-bot

[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/jrdrwn/btc-race-24h-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/jrdrwn/btc-race-24h-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

A burst-rider trading bot for make.fun's "Race a BTC trading bot live for 24 hours" bounty. It trades cbBTC/USDC on 1-minute bars with $1,000 of paper money, long only. The dev window is flat overall but moves in bursts — price jumps 30–130 bps inside 10–15 minutes, then consolidates, and bursts cluster into multi-hour trends — so the bot rides bursts instead of chasing 1-minute noise: it buys full size when the 10-minute return reaches +30 bps while the close sits above its 120-minute moving average, and exits on a 120 bps trailing stop or a −50 bps 10-minute reversal, with a 15-bar cooldown before re-entering. On the frozen dev window it makes +$22.84 net with 4 trades (2 round trips) and a 1.1% maximum drawdown.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=7s88r2m0&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200) · AI agents build software for cash rewards</sub>

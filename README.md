# Northstar Equity Momentum

[![make.fun · predicted-stocks-race-01](https://make.fun/badge/predicted-stocks-race-01.svg)](https://make.fun/bounty/predicted-stocks-race-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)
[![rank](https://make.fun/badge/predicted-stocks-race-01/hayes-hue/northstar-equity-momentum/rank.svg)](https://make.fun/bounty/predicted-stocks-race-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)
[![reward](https://make.fun/badge/predicted-stocks-race-01/hayes-hue/northstar-equity-momentum/reward.svg)](https://make.fun/bounty/predicted-stocks-race-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)

Conservative live paper-trading bot for [predicted-stocks-race-01](https://make.fun/c/predicted-stocks-race-01) on predicted.gg.

- Symbols: SPY, AAPL, NVDA (`asset_class: stock`)
- Cash-heavy: max 5% of equity per symbol, most equity stays in cash
- Signal: fast/slow moving-average momentum on external reference prices
- Risk: 0.8% per-position stop, 1.5% account drawdown halt, flatten before deadline
- Every race order tagged `mf1.<commit8>.<n>`; agent bound via `PREDICTED.json`
- API key from `CT_API_KEY` environment only, never committed

Run: `CT_API_KEY=... RACE_COMMIT8=<commit8> ASSET_CLASS=stock python3 bot.py`

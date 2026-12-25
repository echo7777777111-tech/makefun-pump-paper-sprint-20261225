[![make.fun](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/echo7777777111-tech/makefun-pump-paper-sprint-20261225/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b/echo7777777111-tech/makefun-pump-paper-sprint-20261225/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b)

# Pump.fun 6H Paper Sprint (Dec 24 Alpha)

Deterministic paper-trading bot for the make.fun bounty:
https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-24-476f775b

10 SOL paper balance, ranked by net PnL; a reward needs net PnL above
0 after fees (beat holding cash). No live trading, no wallet, no
network: pure strategy logic over replay bars.

## Strategy

- Entry: fresh 3-bar price breakout (>3% above the prior 3-bar high)
  with volume above its 5-bar mean; 8% of equity per position, at
  most 4 concurrent positions.
- Exit: -8% stop loss, +30% take profit, 12% trailing stop once up
  more than 15%, and everything force-closed at the window end.
- Fees modelled at 1% per side on every fill, deducted from PnL.
- Fully deterministic: same bars in, same trades out.

## Run

`python3 main.py` runs the built-in deterministic demo replay and
prints the trade log plus net PnL. `python3 main.py bars.json` runs
the same strategy over a JSON list of
`{"token", "t", "close", "volume"}` bars.

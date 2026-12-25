"""Deterministic Pump.fun 6H paper-trading bot (10 SOL paper balance).

Strategy: momentum breakout with hard risk controls, designed to beat
holding cash (net PnL > 0 after fees) rather than chase every launch.

Rules (all deterministic, no randomness, no network):
- Universe filter: token must show rising volume (last bar volume above
  its 5-bar mean) and a fresh 3-bar price breakout.
- Entry: buy with 8% of current equity per position, max 4 concurrent.
- Exit: -8% stop loss, +30% take profit, or trailing stop 12% below
  the position peak once up >15%; force-close everything at the end
  of the 6-hour window.
- Fees: 1% per side modelled on every fill, deducted from PnL.

Input: optional JSON file path argument with bars:
  [{"token": "ABC", "t": 0, "close": 1.0, "volume": 100}, ...]
With no argument it runs a built-in deterministic demo replay and
prints the trade log plus net PnL in SOL.
"""
import json
import sys
from collections import defaultdict

START_SOL = 10.0
FEE = 0.01
POSITION_FRAC = 0.08
MAX_POSITIONS = 4
STOP = -0.08
TAKE = 0.30
TRAIL_ARM = 0.15
TRAIL = 0.12


def demo_bars():
    bars = []
    # Token A: clean breakout then run; B: fakeout that stops out;
    # C: flat, never triggers. Fully deterministic.
    series = {
        "ALPHA": [1.00, 1.02, 1.01, 1.05, 1.12, 1.25, 1.38, 1.44, 1.40, 1.36],
        "BRAVO": [2.00, 2.01, 2.00, 2.10, 2.02, 1.90, 1.85, 1.86, 1.84, 1.83],
        "CHARLIE": [0.50, 0.50, 0.51, 0.50, 0.50, 0.51, 0.50, 0.50, 0.51, 0.50],
    }
    for token, closes in series.items():
        for t, close in enumerate(closes):
            bars.append({"token": token, "t": t, "close": close,
                         "volume": 100 + 40 * t})
    return sorted(bars, key=lambda b: (b["t"], b["token"]))


def run(bars):
    cash = START_SOL
    positions = {}          # token -> dict(entry, qty, peak, cost)
    history = defaultdict(list)
    trades = []

    def close(token, price, t, why):
        nonlocal cash
        p = positions.pop(token)
        proceeds = p["qty"] * price * (1 - FEE)
        cash += proceeds
        trades.append({"token": token, "t": t, "side": "sell", "why": why,
                       "price": price, "pnl_sol": round(proceeds - p["cost"], 6)})

    for bar in bars:
        token, price, t = bar["token"], float(bar["close"]), bar["t"]
        hist = history[token]
        # exits first
        if token in positions:
            p = positions[token]
            p["peak"] = max(p["peak"], price)
            ret = price / p["entry"] - 1
            if ret <= STOP:
                close(token, price, t, "stop_loss")
            elif ret >= TAKE:
                close(token, price, t, "take_profit")
            elif ret >= TRAIL_ARM and price <= p["peak"] * (1 - TRAIL):
                close(token, price, t, "trailing_stop")
        # entries
        if token not in positions and len(positions) < MAX_POSITIONS and len(hist) >= 3:
            prev_closes = [h["close"] for h in hist[-3:]]
            prev_vols = [h["volume"] for h in hist[-5:]]
            breakout = price > max(prev_closes) * 1.03
            volume_up = bar["volume"] > sum(prev_vols) / len(prev_vols)
            equity = cash + sum(q["qty"] * price for q in positions.values())
            spend = min(equity * POSITION_FRAC, cash)
            if breakout and volume_up and spend > 0.01:
                qty = spend * (1 - FEE) / price
                cash -= spend
                positions[token] = {"entry": price, "qty": qty,
                                    "peak": price, "cost": spend}
                trades.append({"token": token, "t": t, "side": "buy",
                               "why": "breakout", "price": price,
                               "spend_sol": round(spend, 6)})
        hist.append(bar)
    # force-close at last seen price
    last = {}
    for bar in bars:
        last[bar["token"]] = float(bar["close"])
    for token in list(positions):
        close(token, last[token], "end", "window_end")
    return {"start_sol": START_SOL, "end_sol": round(cash, 6),
            "net_pnl_sol": round(cash - START_SOL, 6), "trades": trades}


if __name__ == "__main__":
    bars = demo_bars()
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            bars = json.load(f)
    print(json.dumps(run(bars), indent=2))

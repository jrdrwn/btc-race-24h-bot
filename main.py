"""Burst-rider bot for make.fun btc-race-24h-20261130-0200.

Trades cbBTC/USDC on 1-minute bars, long only, $1,000 paper USDC.

Idea, designed from the dev window's shape (not from any other entry):
the window is flat overall but moves in bursts -- price jumps 30-130 bps
inside 10-15 minutes, then consolidates, and bursts cluster into multi-hour
trends. One-minute bars are mostly noise (about 7 bps std), so every signal
here is built on 10-minute and 2-hour horizons, and the bot trades only a
few times a day.

Rules (all integer arithmetic, fully deterministic):
- Enter, when flat: the 10-minute return is at least +30 bps AND the
  latest close sits above its 120-minute simple moving average. Full size.
- Exit, when long: a trailing stop 120 bps below the highest close since
  entry, OR a 10-minute reversal of -50 bps or worse. Then a 15-bar
  cooldown before the next entry, so one burst cannot be re-entered
  mid-fade.
- No new entries in the last 30 bars: a position opened that late would
  be flattened at the window's end after paying the round trip.
- max_slippage_bps 500 on every order: wide enough that a burst's
  next-bar open never rejects the fill, tight enough to refuse a freak gap.

Costs: a full-size round trip pays about 26 bps (4 bps fee + 2 bps
modelled slippage + pool impact each way), so entries only fire on moves
already bigger than that, and exits only after the move has given most
of itself back or reversed hard.

No network, no wall clock, no files outside the repo, no randomness:
the only inputs are the bars the harness sends (hello, batch, orders,
bar -- the task terms the transcripts carry).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Strategy constants (basis points and bars).
ENTRY_WINDOW = 10       # entry momentum measured over this many bars
ENTRY_MIN_BPS = 30      # 10-minute return must reach +30 bps to enter
SMA_BARS = 120          # trend filter: close must beat its 120-bar SMA
TRAIL_BPS = 120         # trailing stop below the peak close since entry
REVERSAL_BPS = -50      # 10-minute return at or below this exits
COOLDOWN_BARS = 15      # bars to wait after an exit before re-entering
LAST_ENTRY_SEQ = 1410   # no new entries in the last 30 bars of the window
MAX_SLIPPAGE_BPS = 500  # generous: a burst's next-bar open must not reject


class BurstRider:
    """Keeps the closes and the position state."""

    def __init__(self):
        self.closes = []        # latest closes, ints at the symbol's price scale
        self.peak = None        # highest close seen since the current entry
        self.cool = 0           # bars left of the post-exit cooldown

    def ret_at_least(self, n, bps):
        """True when the return over the last n bars is at least bps basis
        points. Exact integer comparison: (c - old) * 10000 >= bps * old,
        so no truncation ever fires a threshold a hair early."""
        closes = self.closes
        old = closes[-1 - n]
        return (closes[-1] - old) * 10000 >= bps * old

    def ret_at_most(self, n, bps):
        """True when the return over the last n bars is at most bps basis
        points (exact integer comparison, as above)."""
        closes = self.closes
        old = closes[-1 - n]
        return (closes[-1] - old) * 10000 <= bps * old

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0
        if self.cool > 0:
            self.cool -= 1

        if qty == 0:
            self.peak = None
            if len(self.closes) <= SMA_BARS or state.seq >= LAST_ENTRY_SEQ:
                return []
            if self.cool > 0:
                return []
            # Burst: 10-minute return at least +30 bps ...
            if not self.ret_at_least(ENTRY_WINDOW, ENTRY_MIN_BPS):
                return []
            # ... and the close above its 120-bar moving average
            # (the average of the 120 closes before this one).
            if close * SMA_BARS <= sum(self.closes[-1 - SMA_BARS:-1]):
                return []
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]

        # Long: track the peak close since entry.
        if self.peak is None or close > self.peak:
            self.peak = close
        # Trailing stop: 120 bps below the peak close.
        if (self.peak - close) * 10000 >= TRAIL_BPS * self.peak:
            self.cool = COOLDOWN_BARS
            return self._sell_all(state, qty)
        # Reversal: the 10-minute return has turned to -50 bps or worse.
        if self.ret_at_most(ENTRY_WINDOW, REVERSAL_BPS):
            self.cool = COOLDOWN_BARS
            return self._sell_all(state, qty)
        return []

    @staticmethod
    def _sell_all(state, qty):
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]


def main():
    rider = BurstRider()
    makefun_bars.run(rider.on_batch)


if __name__ == "__main__":
    main()

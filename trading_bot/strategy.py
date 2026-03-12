class Strategy:
    def generate_signals(self, prices):
        raise NotImplementedError("Subclasses must implement generate_signals method")

class MovingAverageCrossoverStrategy(Strategy):
    def __init__(self, short_window, long_window):
        self.short_window = short_window
        self.long_window = long_window

    def _calculate_sma(self, prices, window):
        if len(prices) < window:
            return [None] * len(prices)

        smas = [None] * (window - 1)
        window_sum = sum(prices[:window])
        smas.append(window_sum / window)

        for i in range(window, len(prices)):
            window_sum += prices[i] - prices[i - window]
            smas.append(window_sum / window)

        return smas

    def generate_signals(self, prices):
        signals = [0] * len(prices)
        short_ma = self._calculate_sma(prices, self.short_window)
        long_ma = self._calculate_sma(prices, self.long_window)

        for i in range(1, len(prices)):
            if short_ma[i] is None or long_ma[i] is None:
                continue

            # Check for crossover
            # Previous values might be None, so check them too
            if short_ma[i-1] is None or long_ma[i-1] is None:
                continue

            if short_ma[i] > long_ma[i] and short_ma[i-1] <= long_ma[i-1]:
                signals[i] = 1 # Buy
            elif short_ma[i] < long_ma[i] and short_ma[i-1] >= long_ma[i-1]:
                signals[i] = -1 # Sell

        return signals

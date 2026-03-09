import unittest
from trading_bot.data_loader import DataLoader
from trading_bot.strategy import MovingAverageCrossoverStrategy
from trading_bot.backtester import Backtester

class TestDataLoader(unittest.TestCase):
    def test_generate_data_length(self):
        loader = DataLoader(seed=1)
        prices = loader.generate_synthetic_data(days=10)
        # Should return initial price + 10 days of changes = 11 prices
        self.assertEqual(len(prices), 11)

    def test_generate_data_positive(self):
        loader = DataLoader(seed=1)
        prices = loader.generate_synthetic_data(days=10)
        for price in prices:
            self.assertGreater(price, 0)

class TestStrategy(unittest.TestCase):
    def test_simple_crossover(self):
        # Create a predictable price pattern
        # Short window 2, Long window 3
        # Prices: [10, 10, 10, 20, 20, 10, 10]
        #
        # SMA2: [-, 10, 10, 15, 20, 15, 10]
        # SMA3: [-, -, 10, 13.3, 16.6, 16.6, 13.3]
        #
        # i=0: None
        # i=1: SMA2=10, SMA3=None
        # i=2: SMA2=10, SMA3=10. No crossover.
        # i=3: SMA2=15, SMA3=13.3. SMA2 > SMA3. Prev (i=2): SMA2=10, SMA3=10. 10 <= 10. Buy!
        # i=4: SMA2=20, SMA3=16.6. SMA2 > SMA3. Prev (i=3): SMA2 > SMA3. Hold.
        # i=5: SMA2=15, SMA3=16.6. SMA2 < SMA3. Prev (i=4): SMA2 > SMA3. Sell!
        # i=6: SMA2=10, SMA3=13.3. SMA2 < SMA3. Hold.

        prices = [10, 10, 10, 20, 20, 10, 10]
        strategy = MovingAverageCrossoverStrategy(short_window=2, long_window=3)
        signals = strategy.generate_signals(prices)

        # indices: 0  1  2  3  4   5  6
        # signals:[0, 0, 0, 1, 0, -1, 0]

        self.assertEqual(signals[3], 1)
        self.assertEqual(signals[5], -1)
        self.assertEqual(signals[4], 0)

class TestBacktester(unittest.TestCase):
    def test_profit_calculation(self):
        # Mock strategy that always buys at i=1 and sells at i=2
        class MockStrategy:
            def generate_signals(self, prices):
                # Buy at 100, Sell at 110
                signals = [0] * len(prices)
                if len(prices) > 1:
                    signals[1] = 1
                if len(prices) > 2:
                    signals[2] = -1
                return signals

        prices = [100, 100, 110, 120]
        strategy = MockStrategy()
        backtester = Backtester(initial_cash=100)

        results = backtester.run(prices, strategy)

        # i=0: Price 100. Signal 0. Cash 100. Holdings 0. Value 100.
        # i=1: Price 100. Signal 1 (Buy). Cash 0. Holdings 1. Value 100.
        # i=2: Price 110. Signal -1 (Sell). Cash 110. Holdings 0. Value 110.
        # i=3: Price 120. Signal 0. Cash 110. Holdings 0. Value 110.

        self.assertAlmostEqual(results['final_value'], 110)
        self.assertAlmostEqual(results['return'], 0.1)


class TestBaseStrategy(unittest.TestCase):
    def test_strategy_base_class(self):
        from trading_bot.strategy import Strategy
        strategy = Strategy()
        with self.assertRaises(NotImplementedError):
            strategy.generate_signals([1, 2, 3])

if __name__ == '__main__':
    unittest.main()

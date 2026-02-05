from trading_bot.data_loader import DataLoader
from trading_bot.strategy import MovingAverageCrossoverStrategy
from trading_bot.backtester import Backtester

def main():
    # 1. Load Data
    loader = DataLoader(seed=42)
    prices = loader.generate_synthetic_data(days=365, initial_price=100, volatility=0.02)
    print(f"Generated {len(prices)} days of price data.")

    # 2. Initialize Strategy
    # Short window: 10 days, Long window: 50 days
    strategy = MovingAverageCrossoverStrategy(short_window=10, long_window=50)

    # 3. Initialize Backtester
    backtester = Backtester(initial_cash=10000)

    # 4. Run Simulation
    results = backtester.run(prices, strategy)

    # 5. Output Results
    print(f"Initial Cash: ${backtester.initial_cash:.2f}")
    print(f"Final Value: ${results['final_value']:.2f}")
    print(f"Return: {results['return'] * 100:.2f}%")

if __name__ == "__main__":
    main()

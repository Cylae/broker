# Trading Bot Simulation

This project implements a simple trading bot simulation in pure Python. It generates synthetic price data, applies a moving average crossover strategy, and backtests the strategy to calculate returns.

## Structure

- `trading_bot/`: Contains the source code.
  - `data_loader.py`: Generates synthetic price data using a random walk.
  - `strategy.py`: Implements the Moving Average Crossover strategy.
  - `backtester.py`: Simulates trading and calculates performance.
- `tests/`: Contains unit tests.
- `main.py`: Entry point to run a simulation.

## Usage

### Prerequisites

- Python 3.x

### Running the Simulation

Run the `main.py` script to generate data and run a backtest:

```bash
python3 main.py
```

### Running Tests

Run the unit tests using `unittest`:

```bash
python3 -m unittest discover tests
```

## Strategy

The bot uses a **Moving Average Crossover** strategy:
- **Buy** when the short-term moving average crosses *above* the long-term moving average.
- **Sell** when the short-term moving average crosses *below* the long-term moving average.

## Disclaimer

This software is for educational purposes only. Do not use it for real trading.

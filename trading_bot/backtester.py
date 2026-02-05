class Backtester:
    def __init__(self, initial_cash=10000):
        self.initial_cash = initial_cash

    def run(self, prices, strategy):
        cash = self.initial_cash
        holdings = 0
        signals = strategy.generate_signals(prices)

        portfolio_history = []

        for i in range(len(prices)):
            price = prices[i]
            signal = signals[i]

            if signal == 1: # Buy
                if cash > 0:
                    shares_to_buy = cash / price
                    holdings += shares_to_buy
                    cash = 0
            elif signal == -1: # Sell
                if holdings > 0:
                    cash += holdings * price
                    holdings = 0

            current_value = cash + (holdings * price)
            portfolio_history.append(current_value)

        return {
            'final_value': portfolio_history[-1],
            'return': (portfolio_history[-1] - self.initial_cash) / self.initial_cash,
            'history': portfolio_history
        }

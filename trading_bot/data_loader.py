import random

class DataLoader:
    def __init__(self, seed=None):
        if seed:
            random.seed(seed)

    def generate_synthetic_data(self, days=100, initial_price=100, volatility=0.02):
        """
        Generates synthetic price data using a random walk.
        """
        prices = [initial_price]
        current_price = initial_price
        for _ in range(days):
            change_percent = random.normalvariate(0, volatility)
            current_price *= (1 + change_percent)
            prices.append(current_price)
        return prices

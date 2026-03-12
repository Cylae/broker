import unittest
from unittest.mock import MagicMock, patch
from trading_bot.engine import TradingEngine

class TestTradingEngine(unittest.TestCase):

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle(self, MockIBConnector, MockAIAgent):
        mock_ib = MockIBConnector.return_value
        mock_ai = MockAIAgent.return_value

        # Setup mocks
        mock_ib.get_market_data_batch.return_value = {"AAPL": {"symbol": "AAPL", "last": 100}}
        mock_ai.analyze_market.return_value = {"action": "BUY", "quantity": 10, "symbol": "AAPL", "reasoning": "Good"}
        mock_ib.place_order.return_value = MagicMock()

        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.run_cycle()

        mock_ib.get_market_data_batch.assert_called_with(["AAPL"])
        mock_ai.analyze_market.assert_called()
        mock_ib.place_order.assert_called_with("AAPL", "BUY", 10)

        # Check logs
        self.assertTrue(len(engine.logs) >= 2) # Analysis + Trade
        self.assertEqual(engine.logs[0]['type'], "TRADE") # Latest log is trade

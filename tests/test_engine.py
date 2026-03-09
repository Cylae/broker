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
        mock_ib.get_market_data.return_value = {"symbol": "AAPL", "last": 100}
        mock_ai.analyze_market.return_value = {"action": "BUY", "quantity": 10, "symbol": "AAPL", "reasoning": "Good"}
        mock_ib.place_order.return_value = MagicMock()

        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.run_cycle()

        mock_ib.get_market_data.assert_called_with("AAPL")
        mock_ai.analyze_market.assert_called()
        mock_ib.place_order.assert_called_with("AAPL", "BUY", 10)

        # Check logs
        self.assertTrue(len(engine.logs) >= 2) # Analysis + Trade
        self.assertEqual(engine.logs[0]['type'], "TRADE") # Latest log is trade

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_start_and_stop(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])

        self.assertFalse(engine.running)

        engine.start()
        self.assertTrue(engine.running)
        engine.ib.connect.assert_called_once()

        # Calling start again shouldn't do anything
        engine.start()
        self.assertEqual(engine.ib.connect.call_count, 1)

        engine.stop()
        self.assertFalse(engine.running)
        engine.ib.disconnect.assert_called_once()

        # Calling stop again shouldn't do anything
        engine.stop()
        self.assertEqual(engine.ib.disconnect.call_count, 1)

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle_not_running(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])
        engine.running = False
        engine.run_cycle()
        engine.ib.get_market_data.assert_not_called()

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle_no_market_data(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.ib.get_market_data.return_value = None
        engine.run_cycle()

        engine.ai.analyze_market.assert_not_called()
        self.assertEqual(engine.logs[0]['type'], "ERROR")
        self.assertEqual(engine.logs[0]['message'], "Failed to fetch market data")

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle_ai_analysis_failed(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.ib.get_market_data.return_value = {"symbol": "AAPL", "last": 100}
        engine.ai.analyze_market.return_value = None
        engine.run_cycle()

        engine.ib.place_order.assert_not_called()
        self.assertEqual(engine.logs[0]['type'], "ERROR")
        self.assertEqual(engine.logs[0]['message'], "AI Analysis failed")

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle_hold_action(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.ib.get_market_data.return_value = {"symbol": "AAPL", "last": 100}
        engine.ai.analyze_market.return_value = {"action": "HOLD", "quantity": 0, "symbol": "AAPL", "reasoning": "Waiting"}
        engine.run_cycle()

        engine.ib.place_order.assert_not_called()
        self.assertEqual(engine.logs[0]['type'], "HOLD")
        self.assertEqual(engine.logs[0]['message'], "Holding position")

    @patch('trading_bot.engine.AIAgent')
    @patch('trading_bot.engine.IBConnector')
    def test_run_cycle_failed_to_place_order(self, MockIBConnector, MockAIAgent):
        engine = TradingEngine(symbols=["AAPL"])
        engine.running = True
        engine.ib.get_market_data.return_value = {"symbol": "AAPL", "last": 100}
        engine.ai.analyze_market.return_value = {"action": "BUY", "quantity": 10, "symbol": "AAPL", "reasoning": "Good"}
        engine.ib.place_order.return_value = None
        engine.run_cycle()

        engine.ib.place_order.assert_called_with("AAPL", "BUY", 10)
        self.assertEqual(engine.logs[0]['type'], "ERROR")
        self.assertEqual(engine.logs[0]['message'], "Failed to place BUY order")

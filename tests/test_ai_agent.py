import unittest
from unittest.mock import MagicMock, patch
from trading_bot.ai_agent import AIAgent

class TestAIAgent(unittest.TestCase):

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    def test_analyze_market_buy(self, mock_getenv, MockOpenAI):
        mock_getenv.return_value = "fake-key"
        mock_client = MockOpenAI.return_value

        # Mock Response
        mock_message = MagicMock()
        mock_tool_call = MagicMock()
        mock_tool_call.function.name = "execute_trade"
        mock_tool_call.function.arguments = '{"symbol": "AAPL", "action": "BUY", "quantity": 10, "reasoning": "Bullish"}'
        mock_message.tool_calls = [mock_tool_call]

        mock_client.chat.completions.create.return_value.choices = [
            MagicMock(message=mock_message)
        ]

        agent = AIAgent()
        market_data = {"symbol": "AAPL", "last": 150, "bid": 149, "ask": 151}

        decision = agent.analyze_market(market_data)

        self.assertEqual(decision['action'], 'BUY')
        self.assertEqual(decision['quantity'], 10)
        self.assertEqual(decision['symbol'], 'AAPL')

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    def test_hallucination_check(self, mock_getenv, MockOpenAI):
        mock_getenv.return_value = "fake-key"
        mock_client = MockOpenAI.return_value

        # Mock Response with WRONG symbol
        mock_message = MagicMock()
        mock_tool_call = MagicMock()
        mock_tool_call.function.name = "execute_trade"
        mock_tool_call.function.arguments = '{"symbol": "TSLA", "action": "BUY", "quantity": 10, "reasoning": "Oops"}'
        mock_message.tool_calls = [mock_tool_call]

        mock_client.chat.completions.create.return_value.choices = [
            MagicMock(message=mock_message)
        ]

        agent = AIAgent()
        market_data = {"symbol": "AAPL", "last": 150, "bid": 149, "ask": 151}

        decision = agent.analyze_market(market_data)

        self.assertEqual(decision['action'], 'HOLD')
        self.assertEqual(decision['reasoning'], "Hallucination detected.")

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    @patch('trading_bot.ai_agent.logger')
    def test_missing_api_key(self, mock_logger, mock_getenv, MockOpenAI):
        mock_getenv.return_value = None
        agent = AIAgent()
        mock_logger.warning.assert_called_with("OPENROUTER_API_KEY not found in environment.")

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    def test_analyze_market_empty_data(self, mock_getenv, MockOpenAI):
        agent = AIAgent()
        decision = agent.analyze_market(None)
        self.assertIsNone(decision)

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    def test_analyze_market_no_tool_call(self, mock_getenv, MockOpenAI):
        mock_getenv.return_value = "fake-key"
        mock_client = MockOpenAI.return_value

        # Mock Response with no tool call
        mock_message = MagicMock()
        mock_message.tool_calls = None

        mock_client.chat.completions.create.return_value.choices = [
            MagicMock(message=mock_message)
        ]

        agent = AIAgent()
        market_data = {"symbol": "AAPL", "last": 150, "bid": 149, "ask": 151}

        decision = agent.analyze_market(market_data)

        self.assertEqual(decision['action'], 'HOLD')
        self.assertEqual(decision['reasoning'], "No decisive action returned by AI.")
        self.assertEqual(decision['symbol'], 'AAPL')

    @patch('trading_bot.ai_agent.OpenAI')
    @patch('os.getenv')
    @patch('trading_bot.ai_agent.logger')
    def test_analyze_market_exception(self, mock_logger, mock_getenv, MockOpenAI):
        mock_getenv.return_value = "fake-key"
        mock_client = MockOpenAI.return_value

        mock_client.chat.completions.create.side_effect = Exception("API Error")

        agent = AIAgent()
        market_data = {"symbol": "AAPL", "last": 150, "bid": 149, "ask": 151}

        decision = agent.analyze_market(market_data)

        self.assertIsNone(decision)
        mock_logger.error.assert_called_with("AI Analysis failed: API Error")

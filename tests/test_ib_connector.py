import unittest
from unittest.mock import MagicMock, patch
from trading_bot.ib_connector import IBConnector

class TestIBConnector(unittest.TestCase):

    @patch('trading_bot.ib_connector.IB')
    def test_connect(self, MockIB):
        mock_ib_instance = MockIB.return_value
        connector = IBConnector()
        connector.connect()

        mock_ib_instance.connect.assert_called_with('127.0.0.1', 4002, clientId=1)
        self.assertTrue(connector.connected)

    @patch('trading_bot.ib_connector.IB')
    @patch('trading_bot.ib_connector.Stock')
    def test_get_market_data(self, MockStock, MockIB):
        mock_ib_instance = MockIB.return_value
        connector = IBConnector()
        connector.connected = True

        # Mock ticker
        mock_ticker = MagicMock()
        mock_ticker.bid = 100.0
        mock_ticker.ask = 101.0
        mock_ticker.last = 100.5
        mock_ticker.close = 99.0

        mock_ib_instance.reqMktData.return_value = mock_ticker

        data = connector.get_market_data('AAPL')

        self.assertEqual(data['symbol'], 'AAPL')
        self.assertEqual(data['bid'], 100.0)

        MockStock.assert_called_with('AAPL', 'SMART', 'USD')
        mock_ib_instance.qualifyContracts.assert_called()
        mock_ib_instance.reqMktData.assert_called()

    @patch('trading_bot.ib_connector.IB')
    def test_place_order(self, MockIB):
        mock_ib_instance = MockIB.return_value
        connector = IBConnector()
        connector.connected = True

        mock_trade = MagicMock()
        mock_ib_instance.placeOrder.return_value = mock_trade

        trade = connector.place_order('AAPL', 'BUY', 10)

        self.assertIsNotNone(trade)
        mock_ib_instance.placeOrder.assert_called()

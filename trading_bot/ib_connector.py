import logging
from ib_insync import IB, Stock, MarketOrder
import nest_asyncio

# Apply nest_asyncio to allow nested event loops if necessary
nest_asyncio.apply()

logger = logging.getLogger(__name__)

class IBConnector:
    def __init__(self):
        self.ib = IB()
        self.connected = False

    def connect(self, host='127.0.0.1', port=4002, client_id=1):
        """Connects to the IB Gateway or TWS."""
        try:
            self.ib.connect(host, port, clientId=client_id)
            self.connected = True
            logger.info("Connected to IBKR Gateway")
        except Exception as e:
            logger.error(f"Failed to connect to IBKR: {e}")
            self.connected = False

    def get_market_data(self, symbol):
        """Fetches current market data for a symbol."""
        if not self.connected:
            logger.warning("Not connected to IBKR. returning mock data for safely.")
            # For the purpose of this exercise without a real gateway,
            # we might want to return None or let the test suite mock this.
            return None

        try:
            contract = Stock(symbol, 'SMART', 'USD')
            self.ib.qualifyContracts(contract)
            ticker = self.ib.reqMktData(contract, '', False, False)
            self.ib.sleep(2) # Wait for data to populate

            data = {
                "symbol": symbol,
                "bid": ticker.bid,
                "ask": ticker.ask,
                "last": ticker.last,
                "close": ticker.close
            }
            # Cleanup subscription
            self.ib.cancelMktData(contract)
            return data
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None

    def get_market_data_batch(self, symbols):
        """Fetches current market data for multiple symbols concurrently."""
        if not self.connected:
            logger.warning("Not connected to IBKR. returning mock data for safely.")
            return {}

        results = {}
        contracts = []
        tickers = {}

        try:
            # Prepare contracts and request data
            for symbol in symbols:
                contract = Stock(symbol, 'SMART', 'USD')
                contracts.append(contract)

            # Qualify all contracts at once
            self.ib.qualifyContracts(*contracts)

            # Request market data for all qualified contracts
            for contract in contracts:
                ticker = self.ib.reqMktData(contract, '', False, False)
                tickers[contract.symbol] = (contract, ticker)

            # Sleep once for all tickers to populate
            self.ib.sleep(2)

            # Collect data and cleanup
            for symbol, (contract, ticker) in tickers.items():
                results[symbol] = {
                    "symbol": symbol,
                    "bid": ticker.bid,
                    "ask": ticker.ask,
                    "last": ticker.last,
                    "close": ticker.close
                }
                self.ib.cancelMktData(contract)

            return results
        except Exception as e:
            logger.error(f"Error fetching batch data: {e}")
            return {}

    def place_order(self, symbol, action, quantity):
        """Places a market order."""
        if not self.connected:
            logger.warning("Not connected. Cannot place order.")
            return None

        try:
            contract = Stock(symbol, 'SMART', 'USD')
            self.ib.qualifyContracts(contract)

            order = MarketOrder(action, quantity)
            trade = self.ib.placeOrder(contract, order)
            self.ib.sleep(1) # Give it a moment
            return trade
        except Exception as e:
            logger.error(f"Error placing order for {symbol}: {e}")
            return None

    def get_positions(self):
        """Returns current positions."""
        if not self.connected:
            return []
        return self.ib.positions()

    def disconnect(self):
        """Disconnects from IBKR."""
        if self.connected:
            self.ib.disconnect()
            self.connected = False
            logger.info("Disconnected from IBKR")

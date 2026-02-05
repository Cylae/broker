import time
import logging
from datetime import datetime
from .ib_connector import IBConnector
from .ai_agent import AIAgent

logger = logging.getLogger(__name__)

class TradingEngine:
    def __init__(self, symbols, model="mistralai/mistral-7b-instruct"):
        self.symbols = symbols
        self.ib = IBConnector()
        self.ai = AIAgent(model=model)
        self.running = False
        self.logs = [] # In-memory logs for the session

    def start(self):
        """Starts the engine and connects to IB."""
        if not self.running:
            self.running = True
            self.ib.connect()
            logger.info("Trading Engine Started")

    def stop(self):
        """Stops the engine and disconnects."""
        if self.running:
            self.running = False
            self.ib.disconnect()
            logger.info("Trading Engine Stopped")

    def run_cycle(self):
        """Runs one cycle of analysis and trading for all symbols."""
        if not self.running:
            return

        for symbol in self.symbols:
            logger.info(f"Processing {symbol}...")

            # 1. Fetch Data
            market_data = self.ib.get_market_data(symbol)
            if not market_data:
                self._log_action(symbol, "ERROR", "Failed to fetch market data")
                continue

            # 2. AI Analysis
            decision = self.ai.analyze_market(market_data)
            if not decision:
                self._log_action(symbol, "ERROR", "AI Analysis failed")
                continue

            # 3. Execute Trade
            action = decision.get("action")
            quantity = decision.get("quantity", 0)
            reasoning = decision.get("reasoning", "")

            self._log_action(symbol, "ANALYSIS", f"AI Decision: {action} {quantity} | Reason: {reasoning}")

            if action in ["BUY", "SELL"] and quantity > 0:
                trade = self.ib.place_order(symbol, action, quantity)
                if trade:
                     self._log_action(symbol, "TRADE", f"Placed {action} order for {quantity} shares")
                else:
                     self._log_action(symbol, "ERROR", f"Failed to place {action} order")
            else:
                 self._log_action(symbol, "HOLD", "Holding position")

    def _log_action(self, symbol, type, message):
        """Adds an entry to the internal logs."""
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "symbol": symbol,
            "type": type,
            "message": message
        }
        self.logs.insert(0, entry) # Prepend for latest first
        logger.info(f"[{symbol}] {type}: {message}")

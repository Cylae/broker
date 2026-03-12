import time
import logging
import threading
import collections
from datetime import datetime
import concurrent.futures
from .ib_connector import IBConnector
from .ai_agent import AIAgent

logger = logging.getLogger(__name__)

class TradingEngine:
    def __init__(self, symbols, model="mistralai/mistral-7b-instruct"):
        self.symbols = symbols
        self.ib = IBConnector()
        self.ai = AIAgent(model=model)
        self.running = False
        self.logs = collections.deque(maxlen=1000) # In-memory logs for the session
        self.logs_lock = threading.Lock()

        # Determine number of workers safely
        num_workers = len(symbols) if symbols else 1
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=num_workers)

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
            self.executor.shutdown(wait=False)

    def run_cycle(self):
        """Runs one cycle of analysis and trading for all symbols."""
        if not self.running or not self.symbols:
            return

        # 1. Fetch Data for all symbols in a single batch
        logger.info(f"Fetching market data for {self.symbols}...")
        market_data_batch = self.ib.get_market_data_batch(self.symbols)

        def analyze_symbol(symbol):
            logger.info(f"Analyzing {symbol}...")

            market_data = market_data_batch.get(symbol)
            if not market_data:
                return symbol, None, "Failed to fetch market data"

            # 2. AI Analysis (Blocking I/O offloaded to thread)
            decision = self.ai.analyze_market(market_data)
            if not decision:
                return symbol, None, "AI Analysis failed"

            return symbol, decision, None

        # Use existing ThreadPoolExecutor to analyze concurrently
        futures = [self.executor.submit(analyze_symbol, symbol) for symbol in self.symbols]
        concurrent.futures.wait(futures)

        # 3. Execute Trades sequentially on the main thread (ib_insync is not thread-safe)
        for future in futures:
            symbol, decision, error_msg = future.result()

            if error_msg:
                self._log_action(symbol, "ERROR", error_msg)
                continue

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

    def _log_action(self, symbol, log_type, message):
        """Adds an entry to the internal logs."""
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "symbol": symbol,
            "type": log_type,
            "message": message
        }

        with self.logs_lock:
            self.logs.appendleft(entry) # Prepend for latest first ($O(1)$ with deque)

        logger.info(f"[{symbol}] {log_type}: {message}")

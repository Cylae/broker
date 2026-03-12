import os
import json
import logging
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class AIAgent:
    def __init__(self, model="mistralai/mistral-7b-instruct"):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            logger.warning("OPENROUTER_API_KEY not found in environment.")

        # OpenRouter API setup
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        self.model = model

    def analyze_market(self, market_data):
        """
        Sends market data to the LLM and returns a structured trade decision.
        Returns a dict: {'symbol': str, 'action': str, 'quantity': int, 'reasoning': str}
        """
        if not market_data:
            logger.warning("No market data provided for analysis.")
            return None

        prompt = f"""
        You are an expert AI Quant Trader.
        Current Market Data:
        Symbol: {market_data.get('symbol')}
        Last Price: {market_data.get('last')}
        Bid: {market_data.get('bid')}
        Ask: {market_data.get('ask')}

        Analyze the data (spread, price action) and decide whether to BUY, SELL, or HOLD.
        Be conservative. If the spread is too wide or data is missing, HOLD.
        """

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "execute_trade",
                    "description": "Executes a trade order based on analysis.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "symbol": {
                                "type": "string",
                                "description": "The ticker symbol (e.g., AAPL)."
                            },
                            "action": {
                                "type": "string",
                                "enum": ["BUY", "SELL", "HOLD"],
                                "description": "The action to take."
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Number of shares to trade."
                            },
                            "reasoning": {
                                "type": "string",
                                "description": "Brief explanation of the decision."
                            }
                        },
                        "required": ["symbol", "action", "quantity", "reasoning"]
                    }
                }
            }
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                tools=tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            # Check if a tool was called
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                if tool_call.function.name == "execute_trade":
                    try:
                        arguments = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse tool call arguments as JSON: {e}")
                        return {
                            "action": "HOLD",
                            "symbol": market_data.get('symbol'),
                            "quantity": 0,
                            "reasoning": "AI generated malformed JSON arguments."
                        }

                    # Basic Hallucination Check
                    if arguments.get('symbol') != market_data.get('symbol'):
                        logger.warning(f"AI Hallucination detected: AI wanted to trade {arguments.get('symbol')} but data was for {market_data.get('symbol')}.")
                        return {"action": "HOLD", "symbol": market_data.get('symbol'), "quantity": 0, "reasoning": "Hallucination detected."}

                    return arguments

            # Fallback if no tool called
            logger.info("AI did not call execute_trade tool. Defaulting to HOLD.")
            return {
                "action": "HOLD",
                "symbol": market_data.get('symbol'),
                "quantity": 0,
                "reasoning": "No decisive action returned by AI."
            }

        except Exception as e:
            logger.error(f"AI Analysis failed: {e}")
            return None

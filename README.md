# Autonomous Multi-Model AI Trading System

This project is a Python-based trading architecture that connects to the **Interactive Brokers (IBKR) API** via a Gateway, uses **OpenRouter** to access various LLMs (Grok, GPT-4, Claude, Mistral), and executes trades based on AI analysis.

It is designed to be a replica of the system demonstrated in the "Autonomous Multi-Model AI Trading System" video.

## Features

- **IBKR Integration**: Connects to IB Gateway using `ib_insync`.
- **AI Decision Making**: Uses OpenRouter (OpenAI compatible API) to prompt LLMs for trade decisions.
- **Tool Use/Function Calling**: Ensures LLMs output structured trade commands (Buy/Sell/Hold, Quantity, Symbol).
- **Hallucination Protection**: Validates that the AI is trading the correct symbol.
- **Streamlit Dashboard**: Real-time interface to control the bot, view logs, and monitor positions.
- **Robust Testing**: Comprehensive test suite achieving 100% test coverage using `pytest` and `pytest-cov`.

## Prerequisites

1.  **Python 3.10+**
2.  **Interactive Brokers Gateway (or TWS)**:
    *   Must be running and accepting connections on port `4002` (or configured port).
    *   Enable "ActiveX and Socket Clients".
    *   Disable "Read-Only API" if you intend to trade.
3.  **OpenRouter API Key**: Obtain a key from [OpenRouter](https://openrouter.ai/).

## Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install ib_insync streamlit pandas openai python-dotenv nest_asyncio pytest pytest-cov coverage
    ```

## Configuration

1.  Copy `.env.example` to `.env`:
    ```bash
    cp .env.example .env
    ```
2.  Edit `.env` and fill in your details:
    ```
    IB_ACCOUNT=DU12345
    OPENROUTER_API_KEY=sk-or-v1-...
    IB_GATEWAY_HOST=127.0.0.1
    IB_GATEWAY_PORT=4002
    ```

## Usage

### Running the Dashboard

Start the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

From the dashboard, you can:
- Enter your API Key (if not set in env).
- Select symbols to trade.
- Start and Stop the trading engine.
- View real-time AI reasoning and logs.

### Running Tests

We have implemented an exhaustive test suite to ensure system reliability and edge case handling.

To run the standard test suite:
```bash
python3 -m unittest discover tests
```

To run the exhaustive test suite with coverage report:
```bash
PYTHONPATH=. pytest --cov=trading_bot --cov-report=term-missing tests/
```

## Security & Disclaimer

**WARNING: THIS SOFTWARE IS FOR EDUCATIONAL PURPOSES ONLY.**

- **Real Money Risk**: Trading involves significant financial risk. This bot uses AI which can hallucinate or make poor decisions.
- **Paper Trading**: Always test on a **Paper Trading** account first.
- **API Security**: Keep your API keys secure. Do not commit `.env` to version control.

## Legacy Simulation

The original Moving Average simulation is still available via `python3 main.py`.

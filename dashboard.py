import streamlit as st
import threading
import time
import pandas as pd
import os
from trading_bot.engine import TradingEngine

# Page config
st.set_page_config(page_title="AI Trading Bot", layout="wide")

st.title("🤖 Autonomous Multi-Model AI Trading System")

# Sidebar settings
st.sidebar.header("Configuration")
# Allow overriding env vars
if "OPENROUTER_API_KEY" not in os.environ:
    api_key = st.sidebar.text_input("OpenRouter API Key", type="password")
    if api_key:
        os.environ["OPENROUTER_API_KEY"] = api_key

symbols_input = st.sidebar.text_input("Symbols (comma separated)", "AAPL,TSLA,NVDA")
symbols = [s.strip() for s in symbols_input.split(",")]

model_choice = st.sidebar.selectbox("AI Model", ["mistralai/mistral-7b-instruct", "google/gemma-7b-it", "openai/gpt-3.5-turbo"])

# Initialize Session State
if 'engine' not in st.session_state:
    st.session_state.engine = None
if 'thread' not in st.session_state:
    st.session_state.thread = None
if 'running' not in st.session_state:
    st.session_state.running = False

def run_loop():
    """Background thread loop"""
    while st.session_state.running:
        if st.session_state.engine:
            st.session_state.engine.run_cycle()
        time.sleep(5) # Cycle every 5 seconds

# Start/Stop Buttons
col1, col2 = st.columns(2)

with col1:
    if st.button("Start Trading Bot"):
        if not st.session_state.running:
            # Initialize engine
            st.session_state.engine = TradingEngine(symbols, model=model_choice)
            st.session_state.engine.start()
            st.session_state.running = True

            # Start background thread
            thread = threading.Thread(target=run_loop, daemon=True)
            st.session_state.thread = thread
            thread.start()
            st.success("Bot Started!")

with col2:
    if st.button("Stop Trading Bot"):
        if st.session_state.running:
            st.session_state.running = False
            if st.session_state.engine:
                st.session_state.engine.stop()
            st.warning("Bot Stopped!")

# Dashboard Layout
st.divider()

if st.session_state.engine:
    # Live Logs
    st.subheader("📜 Live AI Decision Logs")
    logs = st.session_state.engine.logs
    if logs:
        df_logs = pd.DataFrame(logs)
        st.dataframe(df_logs, use_container_width=True)
    else:
        st.info("No logs yet. Waiting for cycle...")

    # Positions (Mocked or Real)
    st.subheader("💼 Current Positions")
    try:
        positions = st.session_state.engine.ib.get_positions()
        if positions:
            st.write(positions)
        else:
            st.info("No active positions.")
    except Exception as e:
        st.error(f"Error fetching positions: {e}")
else:
    st.info("Bot is not initialized. Click Start to begin.")

# Auto-refresh
if st.session_state.running:
    time.sleep(1)
    st.rerun()

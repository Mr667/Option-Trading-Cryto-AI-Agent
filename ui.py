import streamlit as st
import json
import os
import yaml
from sqlalchemy import create_engine, text
from src.execution_risk import ExecutionAgent
from src.data_layer import DataLayer

st.set_page_config(page_title="Volt-Trade Dashboard", layout="wide")

st.title("⚡ Volt-Trade Options Dashboard")

# --- Helper Functions ---
def load_plan(filepath='trade_plan.json'):
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return None

def load_config(filepath='agent.yaml'):
    with open(filepath, 'r') as file:
        return yaml.safe_load(file)

def get_recent_trades(db_url='sqlite:///data/trades.db'):
    if not os.path.exists('data/trades.db'):
        return []
    engine = create_engine(db_url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM trades ORDER BY timestamp DESC LIMIT 10"))
        return [dict(row._mapping) for row in result]

# --- Main Logic ---
plan = load_plan()

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Current Trade Plan Proposed by Strategist")
    
    if plan:
        if plan.get("proposed_action"):
            st.success(f"**Action:** {plan['proposed_action']}")
            st.info(f"**Reasoning:** {plan['reasoning']}")
            
            st.write("### Trade Details")
            st.write(f"- **Underlying:** {plan.get('underlying')}")
            st.write(f"- **Current Price:** ${plan.get('current_price', 0):,.2f}")
            
            if 'max_profit' in plan:
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Max Profit (Premium)", f"${plan['max_profit']:,.2f}")
                col_m2.metric("Max Loss", f"${plan['max_loss']:,.2f}")
                col_m3.metric("Risk/Reward Ratio", f"{plan['risk_reward_ratio']:.2f}")

            if 'legs' in plan:
                st.write("### Option Legs")
                st.table(plan['legs'])

            # Approval Buttons
            st.write("---")
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                if st.button("✅ Approve & Execute", use_container_width=True, type="primary"):
                    config = load_config()
                    data_layer = DataLayer(exchange_id='deribit')
                    execution_agent = ExecutionAgent(config['agents'], data_layer)
                    execution_agent.execute_plan(plan)
                    st.success("Trade Executed and Logged!")
            with col_b2:
                if st.button("❌ Reject", use_container_width=True):
                    st.warning("Trade Plan Rejected.")
                    os.remove('trade_plan.json')
                    st.rerun()
        else:
            st.warning("No actionable trade plan currently proposed.")
            st.info(f"**Reasoning:** {plan.get('reasoning')}")
    else:
        st.info("No trade plan found. Run `python main.py --dry-run` to generate one.")

with col2:
    st.subheader("Recent Execution Logs")
    trades = get_recent_trades()
    if trades:
        for t in trades:
            with st.expander(f"{t['action']} on {t['symbol']} ({t['status']})"):
                st.write(f"**Entry Price:** ${t['entry_price']}")
                st.write(f"**Date:** {t['timestamp']}")
                if t['pnl'] is not None:
                    st.write(f"**PnL:** {t['pnl'] * 100:.2f}%")
    else:
        st.write("No trades logged yet.")

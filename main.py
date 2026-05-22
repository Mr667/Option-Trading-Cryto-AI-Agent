import yaml
import time
import logging
import os
import argparse

from src.data_layer import DataLayer
from src.strategy_engine import StrategyEngine
from src.autonomous_planning import StrategistAgent
from src.execution_risk import ExecutionAgent

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_config(filepath='agent.yaml'):
    with open(filepath, 'r') as file:
        return yaml.safe_load(file)

def main():
    parser = argparse.ArgumentParser(description="Volt-Trade Autonomous Bot")
    parser.add_argument('--dry-run', action='store_true', help="Run without executing trades")
    args = parser.parse_args()

    logger.info("Initializing Volt-Trade Bot...")
    
    # Ensure data directory exists for SQLite db
    os.makedirs('data', exist_ok=True)
    
    config = load_config()
    
    # Initialize Core Components
    data_layer = DataLayer(exchange_id='deribit')
    strategy_engine = StrategyEngine()
    
    # Initialize Agents
    strategist = StrategistAgent(config['agents'], data_layer, strategy_engine)
    execution_agent = ExecutionAgent(config['agents'], data_layer)
    
    logger.info("Starting scanning cycle...")
    
    try:
        # 1. Use BTC-PERPETUAL as the underlying for technical analysis
        underlying_symbol = 'BTC-PERPETUAL'
        
        # 2. Strategist generates a plan based on the underlying
        plan = strategist.generate_trade_plan(underlying_symbol)
        strategist.save_plan_artifact(plan)
        
        # 3. Handle Execution
        if plan.get('proposed_action'):
            logger.info(f"Plan proposed: {plan['proposed_action']} for {plan['underlying']}")
            
            # In V2, we usually wait for UI approval, but if running CLI directly:
            if not args.dry_run:
                logger.info("CLI execution triggered. (Consider using the Streamlit UI for approval).")
                execution_agent.execute_plan(plan)
            else:
                logger.info("Dry-run mode. Skipping execution. Run 'streamlit run ui.py' to view and approve.")
        else:
            logger.info("No actionable plan generated.")
            
        # 4. Monitor Risk for existing open trades
        execution_agent.monitor_risk()
        
    except Exception as e:
        logger.error(f"Error in main loop: {e}")

if __name__ == "__main__":
    main()

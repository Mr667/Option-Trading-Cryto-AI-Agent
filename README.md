# Volt-Trade Autonomous Options Bot

Volt-Trade is an autonomous options trading bot designed for crypto options (specifically Deribit, via `ccxt`). It uses a sub-agent architecture to separate strategy planning from execution and risk management.

## Architecture

The bot is composed of two primary sub-agents defined in `agent.yaml`:
1. **Strategist Agent**: Scans market data, computes technical indicators (Bollinger Bands, RSI), and calculates Greeks. It evaluates a 'Mean Reversion' strategy to propose Iron Condors or Credit Spreads.
2. **Execution Agent**: Executes the approved 'Trade Plan', logs trades to a local SQLite database (`data/trades.db`), and actively monitors open positions for a strict stop-loss (20%) and take-profit (50%).

## Project Structure
- `main.py`: The entry point that orchestrates the data layer and the agents.
- `agent.yaml`: Configuration for agent goals, parameters, and risk limits.
- `src/data_layer.py`: Handles connection to the exchange (`ccxt`) to fetch the Order Book and Options Greeks.
- `src/strategy_engine.py`: Computes indicators and identifies potential trades based on mean reversion.
- `src/autonomous_planning.py`: Logic for the Strategist Agent to create a trade plan.
- `src/execution_risk.py`: Logic for the Execution Agent to act on plans and manage risk using SQLAlchemy.

## Installation

1. Clone or download the repository.
2. Set up a Python virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Dry-Run Mode
To test the bot's logic and view the proposed trade plans without executing any live trades, use the `--dry-run` flag. This will run the strategist, save the `trade_plan.json` artifact, and skip execution.

```bash
python main.py --dry-run
```

### Live Mode
When you are ready to trade live (ensure your API keys are added in `src/data_layer.py`), run without the flag:

```bash
python main.py
```
.
## Database
All executed trades are logged to a local SQLite database located at `data/trades.db`. You can query this database to review performance and execution logs.

## Disclaimer
This software is for educational purposes only. Do not risk money which you are afraid to lose. USE THE SOFTWARE AT YOUR OWN RISK. THE AUTHORS ASSUME NO RESPONSIBILITY FOR YOUR TRADING RESULTS.

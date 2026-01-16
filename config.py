"""
Configuration file for the market making trading bot.

This file contains all configurable parameters for the strategy.
Modify these values to customize the bot's behavior.
"""

# ============================================================================
# STRATEGY PARAMETERS
# ============================================================================

# Alpha coefficient - weight for forecast signal
# Higher values make the bot more responsive to alpha signals
ALPHA_COEF = 1.0

# Risk aversion coefficient - how much to skew prices for position risk
# Higher values cause more aggressive position reduction
RISK_AVERSION = 1.0

# Base cost coefficient
BASE_COST = 1.0

# Half spread multiplier
# Higher values increase the spread (distance between bid and ask)
HALF_SPREAD_MULTIPLIER = 1.0

# ============================================================================
# POSITION LIMITS
# ============================================================================

# Maximum notional position size (in quote currency)
# Example: 1000 means max $1000 long or short
MAX_NOTIONAL_POSITION = 1000

# Notional quantity per order (in quote currency)
# Example: 100 means each order is worth ~$100
NOTIONAL_QTY = 100

# ============================================================================
# TIMING PARAMETERS (in nanoseconds)
# ============================================================================

# Main loop interval - how often to update quotes
# 10_000_000 ns = 10 milliseconds
MAIN_LOOP_INTERVAL = 10_000_000

# Processing time simulation
# 1_000_000 ns = 1 millisecond
PROCESSING_TIME = 1_000_000

# Order response timeout
# 5_000_000_000 ns = 5 seconds
ORDER_TIMEOUT = 5_000_000_000

# ============================================================================
# ASSET PARAMETERS
# ============================================================================

# Minimum price increment (tick size)
# Example for BTC/USDT: 0.1
TICK_SIZE = 0.1

# Minimum quantity increment (lot size)
# Example for BTC/USDT: 0.001
LOT_SIZE = 0.001

# ============================================================================
# FEE STRUCTURE
# ============================================================================

# Maker fee (negative = rebate)
# Binance Futures VIP 0: -0.00005 (-0.005%)
MAKER_FEE = -0.00005

# Taker fee
# Binance Futures VIP 0: 0.0007 (0.07%)
TAKER_FEE = 0.0007

# ============================================================================
# DATA PATHS
# ============================================================================

# Market data files (order book and trades)
DATA_FILES = [
    'data/btcusdt_20220831.npz',
    'data/btcusdt_20220901.npz',
]

# Initial order book snapshot (optional)
INITIAL_SNAPSHOT = 'data/btcusdt_20220830_eod.npz'

# Order latency data files (optional)
LATENCY_FILES = [
    'latency/live_order_latency_20220831.npz',
    'latency/live_order_latency_20220901.npz',
]

# ============================================================================
# QUEUE MODEL
# ============================================================================

# Power probability queue model exponent
# Higher values = more pessimistic about queue position
# Typical range: 1.5 - 3.0
QUEUE_MODEL_POWER = 2.0

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

# Enable partial fills (if supported by exchange)
ALLOW_PARTIAL_FILLS = False

# Linear asset multiplier (for futures contracts)
# 1.0 = 1x leverage, 10.0 = 10x leverage
LINEAR_ASSET_MULTIPLIER = 1.0

# ============================================================================
# ALPHA SIGNAL CONFIGURATION (for custom implementations)
# ============================================================================

# Enable order flow imbalance signal
USE_ORDER_FLOW_IMBALANCE = False

# Order flow imbalance lookback (number of ticks)
OFI_LOOKBACK = 10

# Order flow imbalance weight
OFI_WEIGHT = 0.5

# Enable volatility adjustment
USE_VOLATILITY_ADJUSTMENT = False

# Volatility lookback period
VOLATILITY_LOOKBACK = 100

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_backtest_config():
    """
    Returns a dictionary with all configuration parameters.
    Useful for logging and debugging.
    """
    return {
        'strategy': {
            'alpha_coef': ALPHA_COEF,
            'risk_aversion': RISK_AVERSION,
            'base_cost': BASE_COST,
            'half_spread_multiplier': HALF_SPREAD_MULTIPLIER,
        },
        'position_limits': {
            'max_notional': MAX_NOTIONAL_POSITION,
            'notional_qty': NOTIONAL_QTY,
        },
        'timing': {
            'main_loop_interval': MAIN_LOOP_INTERVAL,
            'processing_time': PROCESSING_TIME,
            'order_timeout': ORDER_TIMEOUT,
        },
        'asset': {
            'tick_size': TICK_SIZE,
            'lot_size': LOT_SIZE,
        },
        'fees': {
            'maker_fee': MAKER_FEE,
            'taker_fee': TAKER_FEE,
        },
        'data': {
            'data_files': DATA_FILES,
            'initial_snapshot': INITIAL_SNAPSHOT,
            'latency_files': LATENCY_FILES,
        },
        'queue_model': {
            'power': QUEUE_MODEL_POWER,
        },
        'advanced': {
            'allow_partial_fills': ALLOW_PARTIAL_FILLS,
            'linear_asset_multiplier': LINEAR_ASSET_MULTIPLIER,
        },
    }


def print_config():
    """Print the current configuration in a readable format."""
    import json
    config = get_backtest_config()
    print(json.dumps(config, indent=2))


if __name__ == '__main__':
    # Print configuration when run directly
    print("Current Trading Bot Configuration:")
    print("=" * 50)
    print_config()

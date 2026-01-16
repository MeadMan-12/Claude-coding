# High-Frequency Market Making Trading Bot

A sophisticated market-making trading bot built with the [hftbacktest](https://github.com/nkaz001/hftbacktest) framework. This bot implements a quantitative market-making strategy with position risk management and adaptive pricing.

## Overview

This trading bot implements a market-making strategy that:

- **Places bid/ask orders** around a calculated reservation price
- **Manages position risk** by skewing prices away from large positions
- **Adapts to market conditions** using customizable alpha signals
- **Simulates realistic trading** including latency, queue position, and fees
- **Supports high-frequency trading** with tick-by-tick simulation

## Strategy Details

The bot uses a reservation price model based on academic research:

```
reservation_price = mid_price + (a × forecast) - (b × risk)
bid = reservation_price - half_spread
ask = reservation_price + half_spread
```

Where:
- **forecast**: Alpha signal (order flow, basis, statistical arbitrage, etc.)
- **risk**: Position × volatility - skews prices to reduce position
- **a, b**: Tunable coefficients for alpha and risk aversion

### Key Features

- **Position limits**: Prevents excessive exposure
- **Order management**: Automatically cancels and replaces orders
- **Queue position modeling**: Realistic fill simulation
- **Latency modeling**: Accounts for feed and order latency
- **Fee structure**: Supports maker rebates and taker fees

## Installation

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Setup

1. Clone this repository:
```bash
git clone <repository-url>
cd Claude-coding
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Verify installation:
```bash
python -c "import hftbacktest; print('hftbacktest version:', hftbacktest.__version__)"
```

## Data Preparation

The bot requires historical market data in NPZ format. You have two options:

### Option 1: Use Pre-processed Data

Download sample data from [Stratosphere Capital](https://reach.stratosphere.capital/data/usdm/).

### Option 2: Prepare Your Own Data

Follow the [Data Preparation tutorial](https://hftbacktest.readthedocs.io/en/latest/tutorials/Data%20Preparation.html) to convert raw market data to the required format.

Required data files:
- **Market data**: Order book and trade tick data (`.npz`)
- **Initial snapshot**: Starting order book state (`.npz`, optional)
- **Latency data**: Feed and order latencies (`.npz`, optional)

Example directory structure:
```
Claude-coding/
├── data/
│   ├── btcusdt_20220831.npz
│   ├── btcusdt_20220901.npz
│   └── btcusdt_20220830_eod.npz
├── latency/
│   ├── live_order_latency_20220831.npz
│   └── live_order_latency_20220901.npz
├── market_making_bot.py
├── config.py
└── requirements.txt
```

## Configuration

Edit the parameters in `market_making_bot.py` or create a separate config file:

```python
# Strategy parameters
a = 1              # Alpha coefficient
b = 1              # Risk aversion
c = 1              # Base cost
hs = 1             # Half spread multiplier

# Position limits
max_notional_position = 1000
notional_qty = 100

# Asset parameters
tick_size = 0.1    # Minimum price increment
lot_size = 0.001   # Minimum quantity increment

# Fee structure (Binance Futures example)
maker_fee = -0.00005  # Maker rebate
taker_fee = 0.0007    # Taker fee
```

## Usage

### Basic Usage

```python
from market_making_bot import run_backtest

# Specify your data files
data_files = [
    'data/btcusdt_20220831.npz',
    'data/btcusdt_20220901.npz',
]

initial_snapshot = 'data/btcusdt_20220830_eod.npz'

latency_files = [
    'latency/live_order_latency_20220831.npz',
    'latency/live_order_latency_20220901.npz',
]

# Run backtest
hbt = run_backtest(data_files, initial_snapshot, latency_files)

# Analyze results
print(f"Final position: {hbt.position(0)}")
```

### Advanced Usage

Customize the algorithm by modifying the `market_making_algo()` function:

```python
@njit
def market_making_algo(hbt):
    # ... your custom strategy logic ...

    # Example: Add order flow imbalance alpha
    bid_volume = depth.bid_qty_at_tick(depth.best_bid_tick)
    ask_volume = depth.ask_qty_at_tick(depth.best_ask_tick)
    imbalance = (bid_volume - ask_volume) / (bid_volume + ask_volume)
    forecast = imbalance * 0.5  # Scale factor

    # ... rest of the strategy ...
```

## Strategy Extensions

The bot can be extended with:

1. **Grid Trading**: Submit multiple orders at different price levels
2. **Alpha Signals**:
   - Order book imbalance
   - Basis trading (spot-futures)
   - Statistical arbitrage
   - Microstructure signals
3. **Multi-Asset**: Trade multiple correlated instruments
4. **Risk Management**:
   - Dynamic position limits
   - Stop losses
   - Volatility-adjusted sizing

## Performance Optimization

The bot uses Numba JIT compilation for high performance:

- First run compiles the function (slower)
- Subsequent runs are optimized (fast)
- Use `@njit` decorator for all hot-path functions
- Avoid Python objects in JIT functions

## Backtesting Best Practices

1. **Validate against live trading**: Ensure backtest results match real execution
2. **Account for slippage**: Use realistic latency and queue models
3. **Consider fees**: Maker rebates significantly impact profitability
4. **Test multiple periods**: Avoid overfitting to specific market conditions
5. **Monitor metrics**: Track PnL, Sharpe ratio, max drawdown, fill rates

## Resources

- [hftbacktest Documentation](https://hftbacktest.readthedocs.io/)
- [Market Making Theory](https://ieor.columbia.edu/files/seasdepts/industrial-engineering-operations-research/pdf-files/Borden_D_FESeminar_Sp10.pdf)
- [Guéant-Lehalle-Fernandez-Tapia Model](https://arxiv.org/abs/1105.3115)
- [BitMEX Market Making Guide](https://blog.bitmex.com/wp-content/uploads/2019/11/Algo-Trading-and-Market-Making.pdf)

## Tutorials

- [Getting Started](https://hftbacktest.readthedocs.io/en/latest/tutorials/Getting%20Started.html)
- [High-Frequency Grid Trading](https://hftbacktest.readthedocs.io/en/latest/tutorials/High-Frequency%20Grid%20Trading.html)
- [Market Making with Alpha](https://hftbacktest.readthedocs.io/en/latest/tutorials/Market%20Making%20with%20Alpha%20-%20Order%20Book%20Imbalance.html)

## Disclaimer

**This bot is for educational and research purposes only.**

- Not financial advice
- Past performance doesn't guarantee future results
- Trading involves substantial risk of loss
- Test thoroughly before live trading
- Use proper risk management

## License

MIT License - see LICENSE file for details

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions:

- Open an issue on GitHub
- Check [hftbacktest documentation](https://hftbacktest.readthedocs.io/)
- Review example notebooks in the original repository

## Acknowledgments

Based on the excellent [hftbacktest](https://github.com/nkaz001/hftbacktest) framework by @nkaz001.

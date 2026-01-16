"""
High-Frequency Market Making Trading Bot

This bot implements a market-making strategy using the hftbacktest framework.
It places buy and sell orders around a reservation price, adjusted for market
conditions and current position risk.

Based on:
- https://ieor.columbia.edu/files/seasdepts/industrial-engineering-operations-research/pdf-files/Borden_D_FESeminar_Sp10.pdf
- https://arxiv.org/abs/1105.3115
- https://blog.bitmex.com/wp-content/uploads/2019/11/Algo-Trading-and-Market-Making.pdf

Author: Adapted from hftbacktest examples
License: MIT
"""

import numpy as np
from numba import njit
from hftbacktest import BacktestAsset, HashMapMarketDepthBacktest, BUY, SELL, GTX, LIMIT


@njit
def market_making_algo(hbt):
    """
    Market making algorithm that places bid and ask orders around a reservation price.

    The algorithm:
    1. Calculates a reservation price based on mid price, forecast (alpha), and position risk
    2. Places bid/ask orders at reservation_price +/- half_spread
    3. Manages position limits to avoid excessive risk
    4. Continuously updates orders as market conditions change

    Args:
        hbt: HashMapMarketDepthBacktest instance with market data

    Returns:
        bool: True if completed successfully, False otherwise
    """
    asset_no = 0
    tick_size = hbt.depth(asset_no).tick_size
    lot_size = hbt.depth(asset_no).lot_size

    # Main loop - runs every 10ms (10,000,000 nanoseconds)
    while hbt.elapse(10_000_000) == 0:
        hbt.clear_inactive_orders(asset_no)

        # Strategy parameters
        a = 1  # Alpha coefficient - weight for forecast signal
        b = 1  # Risk aversion coefficient - how much to skew for position risk
        c = 1  # Base cost coefficient
        hs = 1  # Half spread multiplier

        # Alpha/Forecast: In practice, this could be a combination of indicators
        # Examples: order flow imbalance, basis spreads, statistical arbitrage signals
        forecast = 0

        # Volatility: Short-term market movement measurements
        # Examples: high-low range, realized volatility, tick movements
        volatility = 0

        # Position risk management
        position = hbt.position(asset_no)
        risk = (c + volatility) * position
        half_spread = (c + volatility) * hs

        # Position limits
        max_notional_position = 1000
        notional_qty = 100

        depth = hbt.depth(asset_no)
        mid_price = (depth.best_bid + depth.best_ask) / 2.0

        # Calculate reservation price with alpha and risk skewing
        # fair_value = mid_price + a * forecast (or could use correlated asset pricing)
        # risk_adjustment = -b * risk (negative to skew away from our position)
        reservation_price = mid_price + a * forecast - b * risk
        new_bid = reservation_price - half_spread
        new_ask = reservation_price + half_spread

        # Convert to tick sizes and ensure we're improving best bid/ask
        new_bid_tick = min(np.round(new_bid / tick_size), depth.best_bid_tick)
        new_ask_tick = max(np.round(new_ask / tick_size), depth.best_ask_tick)

        order_qty = np.round(notional_qty / mid_price / lot_size) * lot_size

        # Simulate processing time (1ms)
        if not hbt.elapse(1_000_000) != 0:
            return False

        # Order management
        last_order_id = -1
        update_bid = True
        update_ask = True
        buy_limit_exceeded = position * mid_price > max_notional_position
        sell_limit_exceeded = position * mid_price < -max_notional_position

        # Check existing orders
        orders = hbt.orders(asset_no)
        order_values = orders.values()
        while order_values.has_next():
            order = order_values.get()
            if order.side == BUY:
                if order.price_tick == new_bid_tick or buy_limit_exceeded:
                    update_bid = False
                if order.cancellable and (update_bid or buy_limit_exceeded):
                    hbt.cancel(asset_no, order.order_id, False)
                    last_order_id = order.order_id
            elif order.side == SELL:
                if order.price_tick == new_ask_tick or sell_limit_exceeded:
                    update_ask = False
                if order.cancellable and (update_ask or sell_limit_exceeded):
                    hbt.cancel(asset_no, order.order_id, False)
                    last_order_id = order.order_id

        # Submit new orders if needed
        # Can be extended to grid trading by submitting multiple orders at different prices
        if update_bid:
            # Use price tick as order ID for simplicity (one order per price level)
            order_id = new_bid_tick
            hbt.submit_buy_order(asset_no, order_id, new_bid_tick * tick_size, order_qty, GTX, LIMIT, False)
            last_order_id = order_id

        if update_ask:
            order_id = new_ask_tick
            hbt.submit_sell_order(asset_no, order_id, new_ask_tick * tick_size, order_qty, GTX, LIMIT, False)
            last_order_id = order_id

        # Wait for order response (with 5 second timeout)
        if last_order_id >= 0:
            timeout = 5_000_000_000
            if not hbt.wait_order_response(asset_no, last_order_id, timeout):
                return False

    return True


def run_backtest(data_files, initial_snapshot=None, latency_files=None):
    """
    Run the market making backtest with specified data files.

    Args:
        data_files: List of data file paths (npz format)
        initial_snapshot: Initial order book snapshot file (optional)
        latency_files: List of latency data files (optional)

    Returns:
        HashMapMarketDepthBacktest: The completed backtest instance
    """
    # Configure backtest asset
    # This assumes market maker rebates (negative taker fee = rebate)
    # See: https://www.binance.com/en/support/announcement/binance-upgrades-usd%E2%93%A2-margined-futures-liquidity-provider-program
    asset_config = (
        BacktestAsset()
            .data(data_files)
            .linear_asset(1.0)
            .power_prob_queue_model(2.0)  # Queue position model
            .no_partial_fill_exchange()
            .trading_value_fee_model(-0.00005, 0.0007)  # maker rebate, taker fee
            .tick_size(0.1)
            .lot_size(0.001)
    )

    # Add initial snapshot if provided
    if initial_snapshot:
        asset_config = asset_config.initial_snapshot(initial_snapshot)

    # Add latency data if provided
    if latency_files:
        asset_config = asset_config.intp_order_latency(latency_files)

    # Create and run backtest
    hbt = HashMapMarketDepthBacktest([asset_config])
    market_making_algo(hbt)

    return hbt


if __name__ == '__main__':
    """
    Example usage:
    Requires market data files in npz format.
    See https://hftbacktest.readthedocs.io/en/latest/tutorials/Data%20Preparation.html
    for data preparation instructions.
    """
    # Example configuration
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

    print("Backtest completed successfully!")
    print(f"Final position: {hbt.position(0)}")

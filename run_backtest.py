"""
Simple script to run the market making bot with configuration.

Usage:
    python run_backtest.py
"""

import config
from market_making_bot import run_backtest


def main():
    """Run the backtest with configured parameters."""
    print("=" * 60)
    print("High-Frequency Market Making Bot")
    print("=" * 60)
    print()

    print("Loading configuration...")
    cfg = config.get_backtest_config()

    print(f"Data files: {len(cfg['data']['data_files'])} files")
    print(f"Strategy: Alpha={cfg['strategy']['alpha_coef']}, "
          f"Risk Aversion={cfg['strategy']['risk_aversion']}")
    print(f"Position Limits: Max Notional={cfg['position_limits']['max_notional']}")
    print()

    print("Starting backtest...")
    print("-" * 60)

    try:
        # Run the backtest
        hbt = run_backtest(
            data_files=config.DATA_FILES,
            initial_snapshot=config.INITIAL_SNAPSHOT,
            latency_files=config.LATENCY_FILES
        )

        print("-" * 60)
        print("Backtest completed successfully!")
        print()
        print("Results:")
        print(f"  Final position: {hbt.position(0)}")
        print()
        print("Note: For detailed performance metrics, you can access:")
        print("  - hbt.position(asset_no) - current position")
        print("  - hbt.depth(asset_no) - order book depth")
        print("  - hbt.orders(asset_no) - active orders")
        print()

    except FileNotFoundError as e:
        print()
        print("ERROR: Data files not found!")
        print(f"  {e}")
        print()
        print("Please prepare your data files according to the README.")
        print("See: https://hftbacktest.readthedocs.io/en/latest/tutorials/Data%20Preparation.html")
        return 1

    except Exception as e:
        print()
        print(f"ERROR: Backtest failed with error: {e}")
        print()
        return 1

    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())

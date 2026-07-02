#!/usr/bin/env python3
"""
cli.py
------
Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples
--------------
Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

Bonus stop-limit order:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT \\
        --quantity 0.01 --price 64000 --stop-price 64500

API credentials can be passed via --api-key/--api-secret, or (recommended)
via the BINANCE_API_KEY / BINANCE_API_SECRET environment variables.
"""

import argparse
import os
import sys

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logger
from bot.orders import build_order_request, place_order, print_order_response, print_order_summary

logger = setup_logger(__name__)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Place MARKET / LIMIT / STOP_LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument("--price", required=False, help="Required for LIMIT / STOP_LIMIT")
    parser.add_argument(
        "--stop-price", dest="stop_price", required=False, help="Required for STOP_LIMIT (bonus)"
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        default=os.environ.get("BINANCE_API_KEY"),
        help="Defaults to BINANCE_API_KEY env var",
    )
    parser.add_argument(
        "--api-secret",
        dest="api_secret",
        default=os.environ.get("BINANCE_API_SECRET"),
        help="Defaults to BINANCE_API_SECRET env var",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    if not args.api_key or not args.api_secret:
        print(
            "ERROR: API key/secret not provided. Pass --api-key/--api-secret or set "
            "BINANCE_API_KEY / BINANCE_API_SECRET environment variables.",
            file=sys.stderr,
        )
        return 1

    # ---- Validate + build the order request -------------------------------
    try:
        order_request = build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print_order_summary(order_request)

    # ---- Place the order ----------------------------------------------------
    client = BinanceFuturesTestnetClient(api_key=args.api_key, api_secret=args.api_secret)
    result = place_order(client, order_request)

    if result.success:
        print_order_response(result.raw_response)
        print("SUCCESS: order placed on Binance Futures Testnet.")
        return 0
    else:
        print(f"FAILURE: order could not be placed.\nReason: {result.error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

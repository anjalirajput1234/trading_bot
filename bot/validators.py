"""
validators.py
-------------
Input validation for the trading bot CLI.

Every function raises `ValueError` with a clear message on invalid input,
so the CLI layer can catch and print a friendly error instead of crashing
with a raw traceback.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

# Very loose symbol check: 3-15 upper-case letters/digits (e.g. BTCUSDT)
_SYMBOL_RE = re.compile(r"^[A-Z0-9]{5,15}$")


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not _SYMBOL_RE.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTCUSDT' "
            "(upper-case letters/digits, 5-15 chars)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be > 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str):
    """
    Price is required (and must be > 0) for LIMIT and STOP_LIMIT orders.
    For MARKET orders price is ignored (returns None).
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")

    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got '{price}'.")

    if price <= 0:
        raise ValueError(f"Price must be > 0, got {price}.")

    return price


def validate_stop_price(stop_price, order_type: str):
    """
    Only required for the bonus STOP_LIMIT order type.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValueError("stop_price is required for STOP_LIMIT orders.")

    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"stop_price must be a number, got '{stop_price}'.")

    if stop_price <= 0:
        raise ValueError(f"stop_price must be > 0, got {stop_price}.")

    return stop_price

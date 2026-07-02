"""
orders.py
---------
Order placement / business logic layer. Sits between the CLI and the
low-level `BinanceFuturesTestnetClient`, so the CLI stays thin and the
client stays a dumb REST wrapper.
"""

from bot.client import BinanceAPIError, BinanceFuturesTestnetClient
from bot.logging_config import setup_logger
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger(__name__)


class OrderResult:
    def __init__(self, success: bool, raw_response: dict = None, error: str = None):
        self.success = success
        self.raw_response = raw_response or {}
        self.error = error


def build_order_request(symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Validates raw CLI input and returns a clean, normalized order request
    dict. Raises ValueError on any invalid input.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    stop_price = validate_stop_price(stop_price, order_type)

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }


def print_order_summary(order_request: dict):
    print("\n--- Order Request Summary ---")
    print(f"  Symbol      : {order_request['symbol']}")
    print(f"  Side        : {order_request['side']}")
    print(f"  Type        : {order_request['order_type']}")
    print(f"  Quantity    : {order_request['quantity']}")
    if order_request["price"] is not None:
        print(f"  Price       : {order_request['price']}")
    if order_request["stop_price"] is not None:
        print(f"  Stop Price  : {order_request['stop_price']}")
    print("------------------------------\n")


def print_order_response(response: dict):
    print("--- Order Response ---")
    print(f"  Order ID     : {response.get('orderId')}")
    print(f"  Status       : {response.get('status')}")
    print(f"  Executed Qty : {response.get('executedQty')}")
    if response.get("avgPrice") is not None:
        print(f"  Avg Price    : {response.get('avgPrice')}")
    print("-----------------------\n")


def place_order(client: BinanceFuturesTestnetClient, order_request: dict) -> OrderResult:
    """
    Sends the order to Binance Futures Testnet and returns an OrderResult.
    Never raises -- all errors are caught, logged, and returned so the CLI
    layer can decide how to present them / set an exit code.
    """
    try:
        response = client.create_order(
            symbol=order_request["symbol"],
            side=order_request["side"],
            order_type=order_request["order_type"],
            quantity=order_request["quantity"],
            price=order_request["price"],
            stop_price=order_request["stop_price"],
        )
        logger.info("Order placed successfully: %s", response)
        return OrderResult(success=True, raw_response=response)

    except BinanceAPIError as exc:
        logger.error("Order failed (API error): %s", exc)
        return OrderResult(success=False, error=str(exc))

    except Exception as exc:  # noqa: BLE001 - last-resort safety net
        logger.exception("Order failed (unexpected error)")
        return OrderResult(success=False, error=f"Unexpected error: {exc}")

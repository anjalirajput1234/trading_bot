"""
client.py
---------
Thin, dependency-light wrapper around the Binance Futures Testnet (USDT-M)
REST API. Uses plain `requests` calls with HMAC-SHA256 request signing, so
it has no dependency on the (sometimes version-fragile) `python-binance`
package.

Docs: https://binance-docs.github.io/apidocs/testnet/en/
Base URL for USDT-M Futures Testnet: https://testnet.binancefuture.com
"""

import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-2xx response or a network error occurs."""


class BinanceFuturesTestnetClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must both be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _sign(self, params: dict) -> dict:
        """Attach timestamp + HMAC-SHA256 signature to a params dict."""
        params["timestamp"] = int(time.time() * 1000)
        params.setdefault("recvWindow", 5000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str, signed: bool = False, params: dict = None):
        url = f"{self.BASE_URL}{path}"
        params = params or {}

        if signed:
            params = self._sign(params)

        logger.debug("REQUEST %s %s params=%s", method, url, _redact(params))

        try:
            response = self.session.request(method, url, params=params, timeout=self.timeout)
        except requests.exceptions.RequestException as exc:
            logger.error("NETWORK ERROR %s %s -> %s", method, url, exc)
            raise BinanceAPIError(f"Network error calling {path}: {exc}") from exc

        logger.debug("RESPONSE status=%s body=%s", response.status_code, response.text)

        if not response.ok:
            logger.error(
                "API ERROR status=%s body=%s", response.status_code, response.text
            )
            raise BinanceAPIError(
                f"Binance API error (status {response.status_code}): {response.text}"
            )

        return response.json()

    # ------------------------------------------------------------------ #
    # Public endpoints
    # ------------------------------------------------------------------ #
    def get_server_time(self):
        return self._request("GET", "/fapi/v1/time")

    def get_symbol_price(self, symbol: str):
        return self._request("GET", "/fapi/v1/ticker/price", params={"symbol": symbol})

    # ------------------------------------------------------------------ #
    # Trading endpoints (signed)
    # ------------------------------------------------------------------ #
    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None,
        time_in_force: str = "GTC",
    ):
        """
        Places an order on Futures Testnet.

        order_type: MARKET | LIMIT | STOP (mapped to Binance's STOP order
                    type for the bonus stop-limit feature)
        """
        params = {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
        }

        if order_type == "MARKET":
            params["type"] = "MARKET"
        elif order_type == "LIMIT":
            params.update(
                {
                    "type": "LIMIT",
                    "price": price,
                    "timeInForce": time_in_force,
                }
            )
        elif order_type == "STOP_LIMIT":
            # Binance Futures calls this order type "STOP"
            params.update(
                {
                    "type": "STOP",
                    "price": price,
                    "stopPrice": stop_price,
                    "timeInForce": time_in_force,
                }
            )
        else:
            raise ValueError(f"Unsupported order_type: {order_type}")

        logger.info("Placing order: %s", params)
        return self._request("POST", "/fapi/v1/order", signed=True, params=params)


def _redact(params: dict) -> dict:
    """Never log the signature in full (keep logs clean/safe to share)."""
    redacted = dict(params)
    if "signature" in redacted:
        redacted["signature"] = redacted["signature"][:6] + "...redacted"
    return redacted

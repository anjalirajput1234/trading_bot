# Binance Futures Testnet Trading Bot

A small, clean Python CLI application to place **MARKET**, **LIMIT**, and
(bonus) **STOP_LIMIT** orders on **Binance Futures Testnet (USDT-M)**,
built for the Primetrade.ai / Anything.ai application task.

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py         # Low-level signed REST client (requests + HMAC-SHA256)
    orders.py          # Order building, placement, and printing (business logic)
    validators.py       # CLI input validation
    logging_config.py    # Centralized logging setup (file + console)
  cli.py               # CLI entry point (argparse)
  README.md
  requirements.txt
  .env.example
```

This keeps the **API layer** (`client.py`) completely separate from the
**command layer** (`cli.py`), with `orders.py` as the glue in between, as
required by the task.

## Setup

### 1. Create a Binance Futures Testnet account

1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet auth works).
3. Once logged in, go to **API Key** management on the testnet dashboard
   and generate an API Key + Secret.
4. The testnet gives you fake USDT funds automatically so you can place
   real test orders without any real money.

### 2. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate          # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API credentials

Either export them as environment variables (recommended, keeps keys out
of shell history / screenshots):

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

or pass them directly as CLI flags (`--api-key` / `--api-secret`) each
time you run the bot.

## How to run

### Market order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Bonus: Stop-Limit order

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT \
  --quantity 0.01 --price 64000 --stop-price 64500
```

Each run prints:
1. An **order request summary** (what's about to be sent)
2. The **order response** (`orderId`, `status`, `executedQty`, `avgPrice`
   if available)
3. A clear **SUCCESS / FAILURE** message

All requests, responses, and errors are also logged to `trading_bot.log`
in the project root (created automatically on first run). This is the
log file you should attach as your deliverable after running at least
one MARKET and one LIMIT order against your own testnet account.

## Error handling

The bot validates all CLI input before ever calling the API
(symbol format, side, order type, quantity > 0, price required for
LIMIT/STOP_LIMIT). Network failures and non-2xx API responses are caught
as `BinanceAPIError` and reported cleanly instead of crashing with a raw
traceback — the process exits with code `1` on any failure and `0` on
success, so it's easy to script/CI around.

## Assumptions

- Only **USDT-M Futures** are supported (as specified in the task), using
  the `/fapi/v1/order` endpoint on `https://testnet.binancefuture.com`.
- `python-binance` was intentionally **not** used — a lightweight direct
  `requests`-based client was written instead, to avoid version-mismatch
  issues between `python-binance` releases and the current Futures
  Testnet API, and to make the signing logic fully transparent/auditable.
- `timeInForce` defaults to `GTC` (Good-Til-Cancelled) for LIMIT and
  STOP_LIMIT orders, since the task didn't specify one.
- The bonus order type implemented is **STOP_LIMIT** (mapped internally
  to Binance's `STOP` order type, which requires both `price` and
  `stopPrice`).
- Quantities/prices are **not** rounded to each symbol's exchange
  `LOT_SIZE` / `PRICE_FILTER` step size — for a real production bot you'd
  fetch `/fapi/v1/exchangeInfo` first and round accordingly; this was
  left out to keep the task scope to "under 60 minutes" as instructed.

## Running tests / a quick sanity check

Without valid API keys, validation logic can still be exercised:

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01
# -> ERROR: Price is required for LIMIT orders.
```

This confirms the validation layer works before any network call is made.

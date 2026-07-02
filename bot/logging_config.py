"""
logging_config.py
------------------
Centralized logging configuration for the trading bot.

- All API requests, responses, and errors are logged to `trading_bot.log`
  (in the project root) as well as printed to the console.
- Log format includes timestamp, log level, module name and message so
  logs are easy to grep/audit later.
"""

import logging
import os

LOG_FILE_NAME = "trading_bot.log"
LOG_FILE_PATH = os.path.join(os.getcwd(), LOG_FILE_NAME)

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Returns a configured logger instance. Safe to call multiple times
    (handlers are only attached once).
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        # Logger already configured (e.g. imported in multiple modules)
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # File handler - captures everything (DEBUG and above)
    file_handler = logging.FileHandler(LOG_FILE_PATH, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler - INFO and above only, keeps CLI output clean
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

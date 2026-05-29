"""Configuration loader. Reads settings from environment / .env file."""
import os
from dotenv import load_dotenv

load_dotenv()


def _split(value: str):
    return [item.strip() for item in (value or "").split(",") if item.strip()]


DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
SIGNAL_CHANNEL_ID = int(os.getenv("SIGNAL_CHANNEL_ID", "0") or "0")

TWELVE_DATA_API_KEY = os.getenv("TWELVE_DATA_API_KEY", "")

DAILY_SEND_TIME = os.getenv("DAILY_SEND_TIME", "09:00")
TIMEZONE = os.getenv("TIMEZONE", "Africa/Algiers")

MIN_SIGNALS_PER_DAY = int(os.getenv("MIN_SIGNALS_PER_DAY", "10"))
MAX_SIGNALS_PER_DAY = int(os.getenv("MAX_SIGNALS_PER_DAY", "20"))

CRYPTO_SYMBOLS = _split(os.getenv("CRYPTO_SYMBOLS", "BTCUSDT,ETHUSDT"))
FOREX_PAIRS = _split(os.getenv("FOREX_PAIRS", "EUR/USD,GBP/USD"))


def validate():
    """Basic sanity checks; raises a helpful error if something is missing."""
    problems = []
    if not DISCORD_TOKEN or DISCORD_TOKEN.startswith("your_"):
        problems.append("DISCORD_TOKEN is not set (see .env).")
    if not SIGNAL_CHANNEL_ID:
        problems.append("SIGNAL_CHANNEL_ID is not set (see .env).")
    if FOREX_PAIRS and (not TWELVE_DATA_API_KEY or TWELVE_DATA_API_KEY.startswith("your_")):
        problems.append(
            "FOREX_PAIRS is set but TWELVE_DATA_API_KEY is missing. "
            "Get a free key at https://twelvedata.com or clear FOREX_PAIRS."
        )
    return problems

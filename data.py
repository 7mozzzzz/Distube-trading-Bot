"""Market data fetching.

Crypto  -> Binance public REST API (no key required).
Forex   -> Twelve Data REST API (free tier, needs an API key).

Returns pandas DataFrames with columns: open, high, low, close, volume
indexed by timestamp (oldest first).
"""
import aiohttp
import pandas as pd

BINANCE_KLINES = "https://api.binance.com/api/v3/klines"
TWELVE_DATA_TS = "https://api.twelvedata.com/time_series"


async def fetch_crypto_ohlc(session: aiohttp.ClientSession, symbol: str,
                            interval: str = "1h", limit: int = 200) -> pd.DataFrame:
    """Fetch OHLCV candles for a crypto symbol from Binance."""
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    async with session.get(BINANCE_KLINES, params=params, timeout=30) as resp:
        resp.raise_for_status()
        raw = await resp.json()
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"No data returned for {symbol}")
    df = pd.DataFrame(raw, columns=[
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "qav", "trades", "tbbav", "tbqav", "ignore",
    ])
    df = df.astype({"open": float, "high": float, "low": float,
                    "close": float, "volume": float})
    df.index = pd.to_datetime(df["open_time"], unit="ms")
    return df[["open", "high", "low", "close", "volume"]]


async def fetch_forex_ohlc(session: aiohttp.ClientSession, pair: str, api_key: str,
                           interval: str = "1h", limit: int = 200) -> pd.DataFrame:
    """Fetch OHLC candles for a forex pair from Twelve Data."""
    params = {
        "symbol": pair,
        "interval": interval,
        "outputsize": limit,
        "apikey": api_key,
        "format": "JSON",
    }
    async with session.get(TWELVE_DATA_TS, params=params, timeout=30) as resp:
        resp.raise_for_status()
        payload = await resp.json()
    if payload.get("status") == "error":
        raise ValueError(f"Twelve Data error for {pair}: {payload.get('message')}")
    values = payload.get("values")
    if not values:
        raise ValueError(f"No data returned for {pair}")
    df = pd.DataFrame(values)
    for col in ("open", "high", "low", "close"):
        df[col] = df[col].astype(float)
    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce").fillna(0.0)
    else:
        df["volume"] = 0.0
    df.index = pd.to_datetime(df["datetime"])
    df = df.sort_index()  # Twelve Data returns newest first
    return df[["open", "high", "low", "close", "volume"]]

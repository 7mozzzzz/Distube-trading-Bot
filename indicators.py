"""Technical indicators and a confluence-based signal generator.

IMPORTANT: These are well-known, publicly documented technical indicators used
for EDUCATIONAL purposes only. They are NOT a guaranteed strategy and do NOT
constitute financial advice. Markets are risky; you can lose money.
"""
import numpy as np
import pandas as pd


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    macd_line = ema(series, fast) - ema(series, slow)
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return macd_line, signal_line, hist


def bollinger(series: pd.Series, period: int = 20, mult: float = 2.0):
    mid = series.rolling(period).mean()
    std = series.rolling(period).std()
    upper = mid + mult * std
    lower = mid - mult * std
    return upper, mid, lower


def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["close"].shift()).abs()
    low_close = (df["low"] - df["close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.rolling(period).mean()


def generate_signal(symbol: str, df: pd.DataFrame, market: str) -> dict | None:
    """Combine several indicators into one confluence signal.

    Returns a dict describing the signal, or None if there isn't enough data.
    'score' ranges roughly from -4 (strong sell) to +4 (strong buy).
    """
    if df is None or len(df) < 60:
        return None

    close = df["close"]
    ema_fast = ema(close, 9)
    ema_slow = ema(close, 21)
    rsi_val = rsi(close, 14)
    macd_line, signal_line, hist = macd(close)
    upper, mid, lower = bollinger(close, 20, 2.0)
    atr_val = atr(df, 14)

    last = -1
    price = float(close.iloc[last])
    score = 0
    reasons = []

    # 1) EMA trend
    if ema_fast.iloc[last] > ema_slow.iloc[last]:
        score += 1
        reasons.append("EMA9 > EMA21 (uptrend)")
    else:
        score -= 1
        reasons.append("EMA9 < EMA21 (downtrend)")

    # 2) MACD momentum
    if hist.iloc[last] > 0 and hist.iloc[last] > hist.iloc[last - 1]:
        score += 1
        reasons.append("MACD histogram rising")
    elif hist.iloc[last] < 0 and hist.iloc[last] < hist.iloc[last - 1]:
        score -= 1
        reasons.append("MACD histogram falling")

    # 3) RSI
    r = float(rsi_val.iloc[last])
    if r < 30:
        score += 1
        reasons.append(f"RSI oversold ({r:.0f})")
    elif r > 70:
        score -= 1
        reasons.append(f"RSI overbought ({r:.0f})")

    # 4) Bollinger position
    if price <= lower.iloc[last]:
        score += 1
        reasons.append("Price at/below lower Bollinger band")
    elif price >= upper.iloc[last]:
        score -= 1
        reasons.append("Price at/above upper Bollinger band")

    if score >= 2:
        direction = "BUY"
    elif score <= -2:
        direction = "SELL"
    else:
        direction = "NEUTRAL"

    a = float(atr_val.iloc[last]) if not np.isnan(atr_val.iloc[last]) else 0.0
    if direction == "BUY":
        stop = price - 1.5 * a
        target = price + 2.0 * a
    elif direction == "SELL":
        stop = price + 1.5 * a
        target = price - 2.0 * a
    else:
        stop = target = price

    return {
        "symbol": symbol,
        "market": market,
        "direction": direction,
        "score": score,
        "strength": abs(score),
        "price": price,
        "stop": round(stop, 6),
        "target": round(target, 6),
        "rsi": round(r, 1),
        "reasons": reasons,
    }

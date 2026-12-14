import numpy as np
import pandas as pd
import yfinance as yf


def analyze_price_action(ticker: str, period: str = "6mo", interval: str = "1d", window: int = 3) -> dict:
    df = yf.download(ticker, period=period, interval=interval, auto_adjust=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna().copy()
    if len(df) < 55:
        raise ValueError("Not enough bar history for 50-period trend evaluation.")

    df["sma20"] = df["Close"].rolling(20).mean()
    df["sma50"] = df["Close"].rolling(50).mean()

    # Identify local swing highs and swing lows using a centered lookback/lookahead window
    highs = df["High"].to_numpy()
    lows = df["Low"].to_numpy()
    swing_highs = []
    swing_lows = []

    for i in range(window, len(df) - window):
        if highs[i] == np.max(highs[i - window : i + window + 1]):
            swing_highs.append((df.index[i], float(highs[i])))
        if lows[i] == np.min(lows[i - window : i + window + 1]):
            swing_lows.append((df.index[i], float(lows[i])))

    last_close = float(df["Close"].iloc[-1])
    prev_close = float(df["Close"].iloc[-2])
    sma20 = float(df["sma20"].iloc[-1])
    sma50 = float(df["sma50"].iloc[-1])

    last_two_highs = [h[1] for h in swing_highs[-2:]]
    last_two_lows = [l[1] for l in swing_lows[-2:]]

    hh_hl = len(last_two_highs) == 2 and len(last_two_lows) == 2 and (
        last_two_highs[1] > last_two_highs[0] and last_two_lows[1] > last_two_lows[0]
    )
    lh_ll = len(last_two_highs) == 2 and len(last_two_lows) == 2 and (
        last_two_highs[1] < last_two_highs[0] and last_two_lows[1] < last_two_lows[0]
    )

    recent_support = last_two_lows[-1] if last_two_lows else float(df["Low"].tail(10).min())
    recent_resistance = last_two_highs[-1] if last_two_highs else float(df["High"].tail(10).max())

    # Decision logic
    if hh_hl and last_close > sma20 and sma20 > sma50 and last_close >= prev_close * 0.99:
        signal = "BUY"
        invalidation = round(recent_support, 2)
        reason = "Higher highs/lows intact with price above rising 20-day and 50-day SMAs."
    elif lh_ll and last_close < sma20 and sma20 < sma50 and last_close <= prev_close * 1.01:
        signal = "SELL"
        invalidation = round(recent_resistance, 2)
        reason = "Lower highs/lows intact with price below falling 20-day and 50-day SMAs."
    else:
        signal = "HOLD"
        invalidation = None
        reason = "Mixed market structure or mid-range action; wait for clear swing/level confirmation."

    return {
        "ticker": ticker.upper(),
        "signal": signal,
        "close": round(last_close, 2),
        "support": round(recent_support, 2),
        "resistance": round(recent_resistance, 2),
        "invalidation": invalidation,
        "reason": reason,
    }


if __name__ == "__main__":
    result = analyze_price_action("SPY")
    for k, v in result.items():
        print(f"{k}: {v}")

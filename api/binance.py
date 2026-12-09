import httpx
import pandas as pd

# Pehla address try hoga, na chale to doosra (Vercel ke liye backup)
BASE_URLS = [
    "https://api.binance.com",
    "https://data-api.binance.vision",
]

COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume",
    "close_time", "quote_volume", "trades",
    "taker_base", "taker_quote", "ignore",
]


def get_candles(symbol="BTCUSDT", interval="1h", limit=100):
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    last_error = None
    data = None

    for base in BASE_URLS:
        try:
            r = httpx.get(f"{base}/api/v3/klines", params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            break
        except Exception as e:
            last_error = e

    if data is None:
        raise RuntimeError(f"Binance se data nahi aaya: {last_error}")

    df = pd.DataFrame(data, columns=COLUMNS)
    df = df[["open_time", "open", "high", "low", "close", "volume"]].copy()
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    df["time"] = pd.to_datetime(df["open_time"], unit="ms")
    return df
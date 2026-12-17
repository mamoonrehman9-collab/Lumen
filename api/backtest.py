import httpx
import pandas as pd

from api.binance import BASE_URLS, COLUMNS
from api.indicators import add_indicators
from api.patterns import find_patterns
from api.risk import calc_risk

SYMBOL = "BTCUSDT"
INTERVAL = "1h"
TOTAL = 3000
HORIZONS = [1, 3, 6]


def fetch_history(symbol, interval, total):
    rows, end = [], None
    while len(rows) < total:
        params = {"symbol": symbol, "interval": interval, "limit": 1000}
        if end:
            params["endTime"] = end
        data = None
        for base in BASE_URLS:
            try:
                r = httpx.get(f"{base}/api/v3/klines", params=params, timeout=15)
                r.raise_for_status()
                data = r.json()
                break
            except Exception:
                continue
        if not data:
            break
        rows = data + rows
        end = data[0][0] - 1
    df = pd.DataFrame(rows, columns=COLUMNS)
    df = df[["open_time", "open", "high", "low", "close", "volume"]].copy()
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = df[c].astype(float)
    df["time"] = pd.to_datetime(df["open_time"], unit="ms")
    return df.iloc[:-1].reset_index(drop=True)  # aakhri candle adhoori hoti hai


def main():
    df = fetch_history(SYMBOL, INTERVAL, TOTAL)
    close = df["close"].values
    n = len(df)
    print(f"Data: {SYMBOL} {INTERVAL}, {n} candles, {df['time'].iloc[0]} to {df['time'].iloc[-1]}")

    # Baseline: kisi bhi candle ke baad price upar jane ka aam rate
    up = {h: float((close[h:] > close[:-h]).mean()) for h in HORIZONS}
    print("\nBASELINE (any candle): price higher after h candles")
    print("  " + " | ".join(f"{h}c: {up[h]*100:.1f}%" for h in HORIZONS))

    # ---- Part 1: patterns ----
    idx = {int(t): i for i, t in enumerate(df["open_time"])}
    groups = {}
    for p in find_patterns(df):
        groups.setdefault((p["pattern"], p["signal"]), []).append(idx[p["open_time"]])

    print("\nPATTERNS (hit = price moved in the pattern's direction; Doji compared with 'up')")
    for (name, signal), ids in sorted(groups.items()):
        parts = []
        for h in HORIZONS:
            rets = [close[i + h] / close[i] - 1 for i in ids if i + h < n]
            if not rets:
                continue
            s = pd.Series(rets)
            hit = (s < 0).mean() if signal == "bearish" else (s > 0).mean()
            parts.append(f"{h}c: hit {hit*100:.1f}%, avg {s.mean()*100:+.3f}%")
        print(f"  {name} ({signal}), n={len(ids)}")
        print("     " + " | ".join(parts))

    # ---- Part 2: Risk Meter ----
    w = add_indicators(df)
    out = []
    for i in range(60, n - 6):
        r = calc_risk(w.iloc[: i + 1])
        move = abs(close[i + 6] / close[i] - 1) * 100
        out.append((r["level"], r["score"], move))
        if i % 500 == 0:
            print(f"  ...risk progress {i}/{n}")
    rk = pd.DataFrame(out, columns=["level", "score", "move"])
    print("\nRISK METER vs size of the move in the next 6 candles (absolute %)")
    print(f"  Overall average move: {rk['move'].mean():.3f}%")
    for level in ["Low", "Medium", "High"]:
        g = rk[rk["level"] == level]
        if len(g):
            print(f"  {level}: n={len(g)}, average move {g['move'].mean():.3f}%")
    print(f"  Correlation (risk score vs move): {rk['score'].corr(rk['move']):.3f}")


if __name__ == "__main__":
    main()
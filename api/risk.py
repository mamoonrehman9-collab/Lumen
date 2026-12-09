import pandas as pd


def _clip(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def _ok(*vals):
    return all(v is not None and not pd.isna(v) for v in vals)


def _part(name, points, maximum, note):
    return {"name": name, "points": round(float(points), 1), "max": maximum, "note": note}


def calc_risk(df):
    """df add_indicators() ki table hai. Risk score 0 se 100 wapas deta hai."""
    last = df.iloc[-1]
    parts = []

    # 1) Volatility (max 30): haal ki 14 candles ki range, poori average ke muqable
    rng = (df["high"] - df["low"]) / df["close"] * 100
    recent, base = rng.tail(14).mean(), rng.mean()
    if _ok(recent, base) and base > 0:
        ratio = recent / base
        parts.append(_part("Volatility", _clip((ratio - 0.8) / 1.0) * 30, 30,
                           f"Recent range is {ratio:.2f}x the average"))
    else:
        parts.append(_part("Volatility", 0, 30, "Not enough data"))

    # 2) RSI (max 20): 50 se jitna door, utna risk
    if _ok(last["rsi"]):
        parts.append(_part("RSI", _clip(abs(last["rsi"] - 50) / 30) * 20, 20,
                           f"RSI is {last['rsi']:.1f}"))
    else:
        parts.append(_part("RSI", 0, 20, "Not enough data"))

    # 3) Price vs average (max 20): Bollinger mid se kitne standard deviation door
    if _ok(last["bb_mid"], last["bb_upper"]) and last["bb_upper"] > last["bb_mid"]:
        z = abs(last["close"] - last["bb_mid"]) / ((last["bb_upper"] - last["bb_mid"]) / 2)
        parts.append(_part("Price vs average", _clip(z / 2.5) * 20, 20,
                           f"Price is {z:.2f} standard deviations from the average"))
    else:
        parts.append(_part("Price vs average", 0, 20, "Not enough data"))

    # 4) Volume (max 15): pichli band candle (aakhri candle abhi adhoori hoti hai)
    if len(df) >= 22:
        v = df["volume"].iloc[-2]
        avg = df["volume"].iloc[-22:-2].mean()
        if avg > 0:
            vr = v / avg
            if vr >= 1:
                pts = _clip((vr - 1.5) / 1.5) * 15
            else:
                pts = _clip((0.6 - vr) / 0.6) * 15
            parts.append(_part("Volume", pts, 15, f"Last closed candle volume is {vr:.2f}x normal"))
        else:
            parts.append(_part("Volume", 0, 15, "Not enough data"))
    else:
        parts.append(_part("Volume", 0, 15, "Not enough data"))

    # 5) Trend conflict (max 15): EMA trend aur MACD momentum ulte hon
    if _ok(last["ema20"], last["ema50"], last["macd"]):
        trend_up = last["ema20"] > last["ema50"]
        macd_up = last["macd"] > 0
        if trend_up != macd_up:
            parts.append(_part("Trend conflict", 15, 15, "EMA trend and MACD momentum disagree"))
        else:
            parts.append(_part("Trend conflict", 0, 15, "EMA trend and MACD momentum agree"))
    else:
        parts.append(_part("Trend conflict", 0, 15, "Not enough data"))

    score = int(round(sum(p["points"] for p in parts)))
    level = "Low" if score <= 33 else "Medium" if score <= 66 else "High"
    return {"score": score, "level": level, "parts": parts}
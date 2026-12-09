def find_patterns(df):
    """Har candle ko check karta hai aur pattern milne par list mein daalta hai."""
    rows = df.to_dict(orient="records")
    found = []

    for i, c in enumerate(rows):
        o, h, l, cl = c["open"], c["high"], c["low"], c["close"]
        rng = h - l
        if rng <= 0:
            continue

        body = abs(cl - o)
        upper = h - max(o, cl)   # upar ki wick
        lower = min(o, cl) - l   # neeche ki wick

        name = None
        signal = None

        # Engulfing (pichli candle chahiye)
        if i > 0:
            p = rows[i - 1]
            prev_red = p["close"] < p["open"]
            prev_green = p["close"] > p["open"]
            if prev_red and cl > o and o <= p["close"] and cl >= p["open"]:
                name, signal = "Bullish Engulfing", "bullish"
            elif prev_green and cl < o and o >= p["close"] and cl <= p["open"]:
                name, signal = "Bearish Engulfing", "bearish"

        # Baaki patterns (sirf tab jab engulfing nahi mili)
        if name is None:
            if body <= 0.1 * rng:
                name, signal = "Doji", "neutral"
            elif body <= 0.35 * rng and lower >= 2 * body and upper <= 0.5 * body:
                name, signal = "Hammer", "bullish"
            elif body <= 0.35 * rng and upper >= 2 * body and lower <= 0.5 * body:
                name, signal = "Shooting Star", "bearish"

        if name:
            found.append({
                "open_time": int(c["open_time"]),
                "pattern": name,
                "signal": signal,
            })

    return found
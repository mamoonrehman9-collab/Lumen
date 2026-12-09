import pandas as pd

PATTERN_TEXT = {
    "Doji": {"en": "Doji (the market is undecided)", "ur": "Doji (market confuse hai)"},
    "Hammer": {"en": "Hammer (buyers came back from below)", "ur": "Hammer (neeche se buyers wapas aaye)"},
    "Shooting Star": {"en": "Shooting Star (sellers pushed back from above)", "ur": "Shooting Star (upar se sellers aaye)"},
    "Bullish Engulfing": {"en": "Bullish Engulfing (a green candle covered the previous red one)", "ur": "Bullish Engulfing (hari candle ne pichli laal ko dhaank liya)"},
    "Bearish Engulfing": {"en": "Bearish Engulfing (a red candle covered the previous green one)", "ur": "Bearish Engulfing (laal candle ne pichli hari ko dhaank liya)"},
}


def _ok(v):
    return v is not None and not pd.isna(v)


def _line(key, en, ur):
    return {"key": key, "en": en, "ur": ur}


def explain(df, patterns, risk, symbol="BTCUSDT", interval="1h"):
    """df add_indicators() ki table hai. English aur Roman Urdu dono mein chart ka haal deta hai."""
    last = df.iloc[-1]
    close = last["close"]
    lines = []
    trend_en, trend_ur = "no clear trend", "trend saaf nahi"

    # 1) Trend
    if _ok(last["ema20"]) and _ok(last["ema50"]):
        e20, e50 = last["ema20"], last["ema50"]
        gap = abs(e20 - e50) / e50 * 100
        if gap < 0.05:
            trend_en, trend_ur = "the market is sideways", "market side-ways hai"
            lines.append(_line("Trend",
                "Trend: EMA20 and EMA50 are almost equal, so the market is sideways with no clear trend.",
                "Trend: EMA20 aur EMA50 lagbhag barabar hain, yani market side-ways hai aur koi saaf trend nahi."))
        elif close > e20 > e50:
            trend_en, trend_ur = "the trend is up", "trend upar ka hai"
            lines.append(_line("Trend",
                "Trend: Price is above both averages (EMA20 and EMA50), so this is an uptrend.",
                "Trend: Price dono averages (EMA20 aur EMA50) se upar hai, yani trend upar ka (uptrend) hai."))
        elif close < e20 < e50:
            trend_en, trend_ur = "the trend is down", "trend neeche ka hai"
            lines.append(_line("Trend",
                "Trend: Price is below both averages (EMA20 and EMA50), so this is a downtrend.",
                "Trend: Price dono averages (EMA20 aur EMA50) se neeche hai, yani trend neeche ka (downtrend) hai."))
        else:
            trend_en, trend_ur = "the trend is mixed", "trend mila jula hai"
            lines.append(_line("Trend",
                "Trend: Price and the averages do not point the same way, so the trend is mixed.",
                "Trend: Price aur averages ek hi disha mein nahi hain, yani trend mila jula hai."))

    # 2) RSI
    if _ok(last["rsi"]):
        r = last["rsi"]
        if r >= 70:
            lines.append(_line("RSI",
                f"RSI is {r:.1f}: above 70, so price has risen very fast (overbought). The chance of a pullback increases.",
                f"RSI {r:.1f} hai: 70 se upar, yani price bohat tezi se barh chuka (overbought). Wapas neeche aane ka imkan barh jata hai."))
        elif r <= 30:
            lines.append(_line("RSI",
                f"RSI is {r:.1f}: below 30, so price has fallen very fast (oversold). But in a downtrend RSI can stay oversold for a long time.",
                f"RSI {r:.1f} hai: 30 se neeche, yani price bohat gir chuka (oversold). Lekin downtrend mein RSI kaafi der oversold reh sakta hai."))
        else:
            lines.append(_line("RSI",
                f"RSI is {r:.1f}: in the normal zone, neither very high nor very low.",
                f"RSI {r:.1f} hai: normal hisse mein, na bohat high na bohat low."))

    # 3) MACD
    if _ok(last["macd"]) and _ok(last["macd_signal"]):
        m, s = last["macd"], last["macd_signal"]
        if m > s and m > 0:
            lines.append(_line("Momentum",
                "Momentum: MACD is above its signal line and positive, so the speed is upward.",
                "Momentum: MACD signal line se upar aur positive hai, yani raftaar upar ki taraf hai."))
        elif m < s and m < 0:
            lines.append(_line("Momentum",
                "Momentum: MACD is below its signal line and negative, so the speed is downward.",
                "Momentum: MACD signal line se neeche aur negative hai, yani raftaar neeche ki taraf hai."))
        else:
            lines.append(_line("Momentum",
                "Momentum: MACD signals are mixed, so the speed may be changing.",
                "Momentum: MACD ke ishare mile jule hain, raftaar badal rahi ho sakti hai."))

    # 4) Bollinger
    if _ok(last["bb_upper"]) and _ok(last["bb_lower"]):
        if close >= last["bb_upper"]:
            lines.append(_line("Bollinger",
                "Bollinger: Price is touching the upper band, so it is far above its average.",
                "Bollinger: Price upar wali patti ko chhoo raha hai, yani average se kaafi upar hai."))
        elif close <= last["bb_lower"]:
            lines.append(_line("Bollinger",
                "Bollinger: Price is touching the lower band, so it is far below its average.",
                "Bollinger: Price neeche wali patti ko chhoo raha hai, yani average se kaafi neeche hai."))
        else:
            lines.append(_line("Bollinger",
                "Bollinger: Price is inside both bands, so it is in its normal range.",
                "Bollinger: Price dono pattiyon ke andar hai, yani normal range mein hai."))

    # 5) Haal ke patterns
    cutoff = int(df.iloc[-3]["open_time"]) if len(df) >= 3 else 0
    recent = [p for p in patterns if p["open_time"] >= cutoff]
    if recent:
        en = ", ".join(PATTERN_TEXT.get(p["pattern"], {"en": p["pattern"]})["en"] for p in recent)
        ur = ", ".join(PATTERN_TEXT.get(p["pattern"], {"ur": p["pattern"]})["ur"] for p in recent)
        lines.append(_line("Candle pattern",
            f"Candle pattern (last 3 candles): {en}. This is only a hint, not a guarantee.",
            f"Candle pattern (aakhri 3 candles): {ur}. Ye sirf ishara hai, guarantee nahi."))
    else:
        lines.append(_line("Candle pattern",
            "Candle pattern: no notable pattern formed in the last 3 candles.",
            "Candle pattern: aakhri 3 candles mein koi khaas pattern nahi bana."))

    # 6) Risk
    level_ur = {"Low": "kam", "Medium": "darmiyana", "High": "zyada"}[risk["level"]]
    lines.append(_line("Risk",
        f"Risk: {risk['score']}/100, so the risk is {risk['level'].lower()}.",
        f"Risk: {risk['score']}/100, yani risk {level_ur} ({risk['level']}) hai."))
    top = max(risk["parts"], key=lambda p: p["points"])
    if top["points"] > 0:
        lines.append(_line("Risk",
            f"Biggest part of the risk: {top['name']} ({top['points']}/{top['max']} points).",
            f"Risk ka sab se bara hissa: {top['name']} ({top['points']}/{top['max']} points)."))

    # 7) Levels
    tail = df.tail(20)
    lo, hi = tail["low"].min(), tail["high"].max()
    lines.append(_line("Levels",
        f"Levels: the lowest level of the last 20 candles is {lo:.2f} and the highest is {hi:.2f}. "
        "If you are thinking of a trade, a stop loss is usually placed beyond a level like this, "
        "and only a small part of your balance (for example 1 to 2 percent) should be at risk.",
        f"Levels: haal ki 20 candles ka sab se neecha level {lo:.2f} aur sab se ucha {hi:.2f} hai. "
        "Agar tum trade sochte ho, to stop loss aise kisi level ke bahar socha jata hai, "
        "aur apne balance ka chhota hissa (jaise 1 se 2 percent) hi risk par lagana chahiye."))

    summary = {
        "en": f"{symbol} ({interval}): {trend_en}, and the risk is {risk['level'].lower()} ({risk['score']}/100).",
        "ur": f"{symbol} ({interval}): {trend_ur}, aur risk {level_ur} hai ({risk['score']}/100).",
    }
    return {
        "summary": summary,
        "lines": lines,
        "disclaimer": {
            "en": "This is not financial advice. It is only an estimate from simple rules, and the decision always belongs to the trader.",
            "ur": "Ye financial advice nahi hai. Ye sirf simple rules par bana andaza hai, aur faisla hamesha trader ka apna hota hai.",
        },
    }
import re

from api.binance import get_candles
from api.explain import explain
from api.indicators import add_indicators
from api.intents import clean, predict_intent
from api.patterns import find_patterns
from api.risk import calc_risk

COINS = {
    "btc": "BTCUSDT", "bitcoin": "BTCUSDT",
    "eth": "ETHUSDT", "ethereum": "ETHUSDT",
    "sol": "SOLUSDT", "solana": "SOLUSDT",
    "bnb": "BNBUSDT",
}
VALID_INTERVALS = {"1m", "15m", "1h", "4h", "1d"}
UNITS = {
    "minutes": "m", "minute": "m", "mins": "m", "min": "m", "m": "m",
    "ghante": "h", "ghanta": "h", "hours": "h", "hour": "h", "h": "h",
    "din": "d", "days": "d", "day": "d", "d": "d",
}

DISCLAIMER = {
    "en": "This is not financial advice. It is only an estimate from simple rules and a small model, and the decision always belongs to the trader.",
    "ur": "Ye financial advice nahi hai. Ye sirf simple rules aur ek chhote model par bana andaza hai, aur faisla hamesha trader ka apna hota hai.",
}


def t(en, ur):
    return {"en": en, "ur": ur}


GLOSSARY = {
    "stop loss": t("A stop loss is a level you decide in advance where you exit the trade and accept the loss, so the loss does not grow too big.",
                   "Stop loss ek pehle se tay kiya hua level hota hai jahan tum nuksan band kar ke trade se nikal jaate ho, taake nuksan had se na barhe."),
    "risk meter": t("The Risk Meter looks at 5 things and makes a number from 0 to 100: volatility, RSI, how far price is from its average, volume, and conflict between trend and momentum. It is an estimate, not a prediction.",
                    "Risk Meter 5 cheezein dekh kar 0 se 100 ka number banata hai: volatility, RSI, price average se kitna door hai, volume, aur trend aur momentum ka takraav. Ye andaza hai, prediction nahi."),
    "bollinger": t("Bollinger Bands are two bands above and below the average. If price touches a band, it is far from its average. They show how much the market is moving.",
                   "Bollinger Bands average ke upar neeche do patti hain. Price patti ko chhoo le to wo average se kaafi door hai. Ye batati hain market kitna hil raha hai."),
    "engulfing": t("In an engulfing pattern one candle fully covers the previous candle. A green candle covering a red one is seen as bullish, a red covering a green one as bearish.",
                   "Engulfing pattern mein ek candle pichli candle ko poora dhaank leti hai. Hari ne laal ko dhaanka to bullish, laal ne hari ko dhaanka to bearish maana jata hai."),
    "oversold": t("Oversold means price has fallen very fast (RSI below 30). In a downtrend price can stay like this for a long time, so it is not a buy signal.",
                  "Oversold matlab price bohat tezi se gir chuka (RSI 30 se neeche). Downtrend mein price is halat mein bhi der tak reh sakta hai, isliye ye buy ka ishara nahi."),
    "overbought": t("Overbought means price has risen very fast (RSI above 70). The chance of a pullback increases, but it is not certain.",
                    "Overbought matlab price bohat tezi se barh chuka (RSI 70 se upar). Wapas neeche aane ka imkan barhta hai, lekin pakka nahi."),
    "volatility": t("Volatility means how fast price moves up and down. With high volatility, both profit and loss come quickly.",
                    "Volatility matlab price kitni tezi se upar neeche hota hai. Zyada volatility mein faida aur nuksan dono jaldi hote hain."),
    "doji": t("A Doji is a candle whose open and close are almost equal. Buyers and sellers were balanced, so the market is undecided.",
              "Doji aisi candle hai jis ka open aur close lagbhag barabar hota hai. Matlab buyers aur sellers dono barabar the, market confuse hai."),
    "hammer": t("A Hammer has a small body and a long lower wick. Buyers came back from below, which is seen as a bullish hint, but it needs confirmation.",
                "Hammer mein chhoti body hoti hai aur neeche lambi wick. Neeche se buyers wapas aaye, isay bullish ishara maana jata hai, lekin confirmation chahiye."),
    "macd": t("MACD is the difference between two EMAs (12 and 26) and shows momentum. Above its signal line the speed is seen as upward, below it as downward.",
              "MACD do EMA (12 aur 26) ka farq hai jo momentum dikhata hai. Jab ye apni signal line ke upar ho to raftaar upar ki, neeche ho to neeche ki maani jati hai."),
    "rsi": t("RSI is a number from 0 to 100 showing how fast price rose or fell. Above 70 is seen as overbought, below 30 as oversold.",
             "RSI 0 se 100 ka number hai jo batata hai price kitni tezi se barha ya gira. 70 se upar overbought, 30 se neeche oversold maana jata hai."),
    "ema": t("EMA is an average of past prices that gives more weight to recent prices. EMA20 shows the short-term trend and EMA50 the longer one.",
             "EMA pichli qeematon ka average hai jo naye daam ko zyada ahmiyat deta hai. EMA20 chhoti muddat ka aur EMA50 bari muddat ka trend dikhata hai."),
    "candle": t("A candle shows the open, high, low and close for one time period (for example 1 hour). A green candle closed higher, a red one closed lower.",
                "Ek candle ek waqt ke hisse (jaise 1 ghante) ka open, high, low aur close dikhati hai. Hari candle mein price upar band hota hai, laal mein neeche."),
}
GLOSSARY_ORDER = list(GLOSSARY.keys())

EXAMPLES = [
    "btc ka risk kya hai",
    "eth ka trend kaisa hai 4 ghante par",
    "rsi kitna hai",
    "stop loss kahan lagana chahiye",
    "macd kya hota hai",
    "sol ka poora haal batao",
]


def find_coin(text, default):
    for word in text.split():
        if word in COINS:
            return COINS[word]
    return default


def find_interval(text, default):
    pattern = r"(\d+)\s*(minutes|minute|mins|min|ghante|ghanta|hours|hour|din|days|day|m|h|d)\b"
    m = re.search(pattern, text)
    if m:
        cand = m.group(1) + UNITS[m.group(2)]
        if cand in VALID_INTERVALS:
            return cand
    return default


def find_term(text):
    for key in GLOSSARY_ORDER:
        if re.search(r"\b" + key + r"s?\b", text):
            return key
    return None


def _pick(lines, key):
    return [l for l in lines if l["key"] == key]


def answer(question, default_symbol="BTCUSDT", default_interval="1h"):
    text = clean(question)
    intent, conf = predict_intent(text)
    symbol = find_coin(text, default_symbol)
    interval = find_interval(text, default_interval)

    if intent == "unknown":
        lines = [t("I did not fully understand the question. Try asking like this:",
                   "Mujhe sawal poori tarah samajh nahi aaya. Is tarah poochh kar dekho:")] + [t(e, e) for e in EXAMPLES]
    elif intent == "help":
        lines = [
            t("I am Lumen. Ask in English or Roman Urdu and I will look at the chart and tell you:",
              "Main Lumen hoon. English ya Roman Urdu mein poochho, main chart dekh kar bataunga:"),
            t("Risk, trend, RSI, MACD, candle patterns, stop loss levels, or the full picture.",
              "Risk, trend, RSI, MACD, candle pattern, stop loss ke levels, ya poora haal."),
            t("You can write the coin (btc, eth, sol, bnb) and timeframe (like 4 hours, 15m) in the question.",
              "Coin (btc, eth, sol, bnb) aur timeframe (jaise 4 ghante, 15m) sawal mein likh sakte ho."),
            t("I do not decide whether you should trade or not.",
              "Main trade karne ya na karne ka faisla nahi karta."),
        ] + [t("Example: " + e, "Misal: " + e) for e in EXAMPLES[:3]]
    elif intent == "advice":
        lines = [
            t("I cannot tell you whether to trade or not. Nobody can predict the market reliably.",
              "Main nahi bata sakta ke trade karna chahiye ya nahi. Koi bhi market ka sahi andaza nahi laga sakta."),
            t("Before deciding, look at: how high the risk is now, what the trend is, and where the stop loss would be.",
              "Faisle se pehle ye dekho: abhi risk kitna hai, trend kya hai, aur stop loss kahan hoga."),
            t("Example: 'btc ka risk kya hai', 'btc ka trend batao', 'stop loss kahan lagana chahiye'.",
              "Misal: 'btc ka risk kya hai', 'btc ka trend batao', 'stop loss kahan lagana chahiye'."),
            t("Risk only a small part of your balance (for example 1 to 2 percent) in one trade.",
              "Apne balance ka sirf chhota hissa (jaise 1 se 2 percent) ek trade mein risk par lagao."),
        ]
    elif intent == "learn":
        term = find_term(text)
        if term:
            lines = [GLOSSARY[term]]
        else:
            names = ", ".join(GLOSSARY_ORDER)
            lines = [t("I cannot explain that yet. I can explain: " + names + ".",
                       "Ye mujhe abhi samjhana nahi aata. Ye cheezein samjha sakta hoon: " + names + ".")]
    else:
        df = get_candles(symbol, interval, 200)
        patterns = find_patterns(df)
        w = add_indicators(df)
        risk = calc_risk(w)
        x = explain(w, patterns, risk, symbol, interval)
        ex = x["lines"]
        if intent == "risk":
            parts = ", ".join(f"{p['name']} {p['points']}/{p['max']}" for p in risk["parts"])
            lines = _pick(ex, "Risk") + [t("Parts: " + parts, "Hisse: " + parts)]
        elif intent == "trend":
            lines = _pick(ex, "Trend")
        elif intent == "rsi":
            lines = _pick(ex, "RSI")
        elif intent == "macd":
            lines = _pick(ex, "Momentum")
        elif intent == "pattern":
            lines = _pick(ex, "Candle pattern")
        elif intent == "levels":
            lines = _pick(ex, "Levels")
        else:  # summary
            lines = [x["summary"]] + ex
        lines = [t(f"[{symbol} {interval}]", f"[{symbol} {interval}]")] + lines

    return {
        "intent": intent,
        "confidence": round(conf, 2),
        "symbol": symbol,
        "interval": interval,
        "lines": lines,
        "disclaimer": DISCLAIMER,
    }
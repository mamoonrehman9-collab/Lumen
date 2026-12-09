import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

# Is se kam confidence par Lumen kehta hai "sawal samajh nahi aaya"
THRESHOLD = 0.45

DATA = {
    "risk": [
        "risk kya hai", "abhi risk kitna hai", "btc ka risk batao",
        "is waqt risk zyada hai ya kam", "risk meter kitna hai", "eth ka risk kya hai",
        "kitna risky hai", "market mein risk kaisa hai", "trade mein kitna khatra hai",
        "khatra kitna hai", "risk score batao", "1 ghante ka risk kya hai",
    ],
    "trend": [
        "trend kya hai", "market upar ja rahi hai ya neeche", "btc ka trend batao",
        "price upar ja raha hai", "price gir raha hai ya barh raha hai",
        "uptrend hai ya downtrend", "market ki direction kya hai", "abhi trend kaisa hai",
        "eth ka trend kaisa hai", "kya market down hai", "kya market up hai",
        "side ways hai kya",
    ],
    "rsi": [
        "rsi kitna hai", "abhi rsi kya hai", "btc ka rsi batao", "rsi ki value kya hai",
        "rsi oversold hai kya", "rsi overbought hai kya", "eth ka rsi kitna hai",
        "is waqt rsi kitna hai", "kya rsi 30 se neeche hai", "rsi 70 se upar hai kya",
    ],
    "macd": [
        "macd kitna hai", "abhi macd kya hai", "momentum kaisa hai", "raftaar kaisi hai",
        "btc ka macd batao", "macd signal se upar hai", "momentum upar hai ya neeche",
        "macd ki value batao", "kya momentum neeche hai", "eth ka momentum kaisa hai",
    ],
    "pattern": [
        "koi candle pattern bana hai", "abhi kaun sa pattern hai", "doji bana hai kya",
        "hammer bana hai kya", "engulfing pattern hai kya", "btc mein koi pattern dikha",
        "haal ka candle pattern batao", "kya shooting star bana",
        "aakhri candles mein pattern", "pattern kya ban raha hai",
    ],
    "levels": [
        "stop loss kahan lagana chahiye", "stop loss ka level batao",
        "support aur resistance kahan hai", "sab se neecha level kya hai",
        "sab se ucha level kya hai", "btc ka support kahan hai", "resistance kahan hai",
        "stop loss kahan rakhun", "kis level par stop loss ho", "important levels batao",
    ],
    "summary": [
        "chart ka haal batao", "btc ka haal batao", "poora analysis do",
        "market ka haal kya hai", "abhi kya chal raha hai", "eth ka analysis",
        "mujhe chart samjhao", "sab kuch batao", "overall kya situation hai",
        "btc kaisa hai", "chart explain karo", "summary do",
    ],
    "advice": [
        "buy karun ya nahi", "kya mujhe trade karna chahiye", "sell karun ya hold",
        "kya abhi khareedna theek hai", "kya abhi buy karna chahiye", "long lun ya short",
        "kya yeh sahi waqt hai trade ka", "btc khareedun", "eth bechun kya",
        "entry kab lun", "trade lun ya nahi", "paisa lagaun ya nahi",
    ],
    "learn": [
        "rsi kya hota hai", "macd ka matlab kya hai", "stop loss kya hota hai",
        "candle kya hoti hai", "doji kya hota hai", "hammer ka matlab batao",
        "bollinger bands kya hain", "ema kya hota hai", "risk meter kaise kaam karta hai",
        "oversold ka matlab kya hai", "overbought kya hota hai",
        "samjhao ke rsi kya cheez hai", "engulfing kya hota hai", "volatility kya hoti hai",
    ],
    "help": [
        "hello", "salam", "assalam o alaikum", "hi", "kya kya kar sakte ho",
        "madad chahiye", "tum kya kar sakte ho", "help", "kaise use karun",
        "aap kaun ho", "hey", "shukriya",
    ],
}

# Report ke liye: ye sentences training mein NAHI hain
TEST = [
    ("market neeche ja rahi hai kya", "trend"),
    ("rsi ki reading batao", "rsi"),
    ("macd ka haal kya hai", "macd"),
    ("koi hammer ya doji dikha", "pattern"),
    ("stop loss kis jagah lagaun", "levels"),
    ("mujhe sol ka poora haal sunao", "summary"),
    ("kya main abhi buy kar lun", "advice"),
    ("bollinger bands kaise kaam karte hain", "learn"),
    ("salam kya hal hai", "help"),
    ("is waqt khatra zyada hai kya", "risk"),
    ("direction kis taraf hai", "trend"),
    ("momentum ki value batao", "macd"),
    ("resistance level batao", "levels"),
    ("trade lagana theek rahega", "advice"),
    ("ema ka kya matlab hai", "learn"),
    ("eth ka risk kitna hai abhi", "risk"),
]
# ---- English jumle (Roman Urdu wale DATA ke saath mil jayenge) ----
EN_DATA = {
    "risk": [
        "what is the risk right now", "how risky is bitcoin today", "tell me the risk of btc",
        "is the risk high or low", "show me the risk meter", "what is the risk of eth",
        "how dangerous is the market", "give me the risk score", "is it risky to trade now",
        "what is the 4 hour risk of sol",
    ],
    "trend": [
        "what is the trend", "is the market going up or down", "tell me the trend of btc",
        "is price rising or falling", "is it an uptrend or a downtrend",
        "what is the market direction", "how is the trend of eth", "is the market sideways",
        "which way is the price moving", "is bitcoin going up",
    ],
    "rsi": [
        "what is the rsi right now", "tell me the rsi of btc", "is rsi oversold now",
        "is rsi overbought now", "what is the rsi value", "how high is the rsi of eth",
        "show me the current rsi", "is the rsi below 30", "is the rsi above 70",
        "rsi reading please",
    ],
    "macd": [
        "what is the macd right now", "how is the momentum", "tell me the macd of btc",
        "is macd above the signal line", "is the momentum up or down", "show me the macd value",
        "what is the momentum of eth", "is momentum falling", "macd reading please",
        "how fast is the price moving",
    ],
    "pattern": [
        "is there any candle pattern", "which pattern formed recently", "did a doji form",
        "did a hammer form", "is there an engulfing pattern", "any pattern on btc",
        "show me the latest candle pattern", "did a shooting star form",
        "what pattern is in the last candles", "is any pattern forming",
    ],
    "levels": [
        "where should i put my stop loss", "show me the stop loss level",
        "where is support and resistance", "what is the lowest level",
        "what is the highest level", "where is the support of btc", "where is the resistance",
        "at what level should i place a stop loss", "tell me the important levels",
        "give me the key levels",
    ],
    "summary": [
        "tell me about the chart", "give me the full analysis", "how is the market doing",
        "what is going on right now", "analysis of eth please", "explain the chart to me",
        "tell me everything", "what is the overall situation", "how is btc doing",
        "give me a summary",
    ],
    "advice": [
        "should i buy now", "should i trade or not", "should i sell or hold",
        "is it a good time to buy", "should i go long or short", "is this the right time to trade",
        "should i buy bitcoin", "should i sell eth", "when should i enter",
        "should i invest my money now",
    ],
    "learn": [
        "what is rsi", "what does macd mean", "what is a stop loss", "what is a candle",
        "what is a doji", "what does hammer mean", "what are bollinger bands", "what is ema",
        "how does the risk meter work", "what does oversold mean", "what is overbought",
        "explain what rsi is", "what is an engulfing pattern", "what is volatility",
    ],
    "help": [
        "hello", "hi there", "what can you do", "help me", "how do i use this",
        "who are you", "hey", "thank you",
    ],
}

for _k, _v in EN_DATA.items():
    DATA[_k] = DATA[_k] + _v

# Report ke liye: ye English jumle training mein NAHI hain
EN_TEST = [
    ("is the market falling", "trend"),
    ("what is the rsi of sol", "rsi"),
    ("how is macd looking", "macd"),
    ("did any hammer or doji appear", "pattern"),
    ("where do i place my stop loss", "levels"),
    ("give me the whole picture of bitcoin", "summary"),
    ("should i buy bitcoin right now", "advice"),
    ("how do bollinger bands work", "learn"),
    ("hello how are you", "help"),
    ("is it dangerous to trade now", "risk"),
    ("which direction is the price going", "trend"),
    ("show me the momentum", "macd"),
    ("tell me the resistance level", "levels"),
    ("is it okay to enter a trade", "advice"),
    ("what does ema mean", "learn"),
    ("how risky is eth at the moment", "risk"),
]
TEST = TEST + EN_TEST
# ---- English hissa khatam ----

def clean(text):
    """Chhote haroof, aur sirf harf/number/space rakhna."""
    return re.sub(r"[^a-z0-9 ]", " ", text.lower())


def _build():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
        LogisticRegression(max_iter=2000, C=10),
    )


X = [clean(p) for phrases in DATA.values() for p in phrases]
y = [intent for intent, phrases in DATA.items() for _ in phrases]
MODEL = _build().fit(X, y)


def predict_intent(text):
    """text pehle se clean hona chahiye. (intent, confidence) wapas deta hai."""
    probs = MODEL.predict_proba([text])[0]
    i = int(probs.argmax())
    conf = float(probs[i])
    intent = str(MODEL.classes_[i])
    return (intent if conf >= THRESHOLD else "unknown"), conf


def evaluate():
    """Report ke liye accuracy nikalta hai."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(_build(), X, y, cv=cv)
    print(f"Training sentences: {len(X)}, intents: {len(DATA)}")
    print(f"Cross-validation accuracy: {scores.mean():.2f}")

    right = 0
    for text, want in TEST:
        got, conf = predict_intent(clean(text))
        ok = got == want
        right += ok
        if not ok:
            print(f"  GALAT: '{text}' -> {got} ({conf:.2f}), sahi tha: {want}")
    print(f"Held-out test: {right}/{len(TEST)} sahi ({right / len(TEST):.2f})")
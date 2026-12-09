import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

# Is se kam confidence par Lumen kehta hai "saaf nahi"
THRESHOLD = 0.40

# Har label ke jumle: pehle Roman Urdu, phir English
DATA = {
    "fomo": [
        "sab kama rahe hain main bhi jaldi buy kar loon",
        "price bohat tezi se upar ja rahi hai mujhe abhi lena hai",
        "agar abhi nahi liya to moka nikal jayega",
        "sab log buy kar rahe hain main peeche reh gaya",
        "ye coin rocket ban gaya main miss kar raha hun",
        "dost ne kal 3x kamaya mujhe bhi entry leni hai",
        "jaldi karo warna price aur upar chali jayegi",
        "twitter par sab bol rahe hain moon hoga abhi buy karun",
        "chart dekha bina bas abhi buy karna hai",
        "main peeche reh gaya jaldi se kuch lena hai",
        "sab ki profit ki screenshots dekh kar mujhe bhi trade karna hai",
        "ye pump miss nahi karna chahta",
        "everyone is making money i should buy quickly too",
        "price is pumping fast i need to get in now",
        "if i do not buy now i will miss the move",
        "everyone is buying and i am being left behind",
        "this coin is going to the moon i cannot miss it",
        "my friend made 3x so i want to enter too",
        "hurry up or the price will go even higher",
        "people on twitter say it will moon so i should buy",
        "i will buy right now without checking the chart",
        "i am missing out i need to buy something fast",
        "everyone is posting profit screenshots i want in",
        "i cannot miss this pump",
    ],
    "revenge": [
        "kal loss hua aaj wapas nikalna hai",
        "pichla loss ek trade mein recover karunga",
        "market ne mera paisa liya ab main usay nahi chhodunga",
        "loss ke baad double size ka trade lagata hun",
        "mujhe apna nuksan abhi wapas chahiye",
        "stop loss hit hua ab dobara usi coin mein ghus raha hun",
        "gusse mein dobara trade laga raha hun",
        "isne mujhe loot liya badla lena hai",
        "haar nahi manunga abhi bara trade karunga",
        "jo gaya wo aaj hi wapas lunga",
        "loss recover karne ke liye leverage barha deta hun",
        "ek aur trade lagake nuksan pura karunga",
        "i lost yesterday and want it back today",
        "i will recover my last loss in one trade",
        "the market took my money and i will not let it go",
        "after a loss i double my position size",
        "i need my money back right now",
        "my stop loss got hit so i am jumping back into the same coin",
        "i am angry and placing another trade",
        "this market robbed me and i want revenge",
        "i will not give up i will take a huge trade now",
        "what i lost i will win back today",
        "i will increase leverage to recover my loss",
        "one more trade and i will make up the loss",
    ],
    "panic": [
        "price gir rahi hai sab becho abhi",
        "mujhe dar lag raha hai sab sell kar deta hun",
        "market crash ho rahi hai kya karun main ghabra gaya",
        "ghabrahat mein sab kuch bech diya",
        "bohat nuksan ho jayega jaldi nikalo",
        "meri neend ud gayi hai price neeche ja rahi hai",
        "stop loss se pehle hi bech deta hun dar lag raha hai",
        "sab khatam ho jayega abhi exit karo",
        "price red mein hai mera dil baith raha hai",
        "kuch samajh nahi aa raha bas nikalna hai",
        "dar ke mare sab sell kar diya",
        "panic ho raha hai market gir rahi hai",
        "the price is falling sell everything now",
        "i am scared i will sell it all",
        "the market is crashing i am freaking out",
        "i panicked and sold everything",
        "i will lose a lot get out quickly",
        "i cannot sleep the price keeps dropping",
        "i am selling before my stop loss because i am afraid",
        "everything will collapse exit now",
        "the price is red and my heart is sinking",
        "i do not know what to do i just want out",
        "out of fear i sold it all",
        "i am panicking the market is dropping",
    ],
    "overconfidence": [
        "mujhe pakka pata hai price upar jayegi",
        "ye trade to 100 percent jeetega",
        "stop loss ki zaroorat nahi main sahi hun",
        "poora balance laga deta hun yeh sure shot hai",
        "main market ko samajh gaya hun kabhi galat nahi hota",
        "leverage 50x laga ke sab daal dunga",
        "guaranteed profit hai koi risk nahi",
        "mujhe risk ki parwah nahi bas jeetna hai",
        "meri tarah koi nahi samajhta market",
        "ye to easy paisa hai",
        "bina soche poora paisa lagata hun mujhe yaqeen hai",
        "teen trades jeet gaya ab sab kuch lagata hun",
        "i am sure the price will go up",
        "this trade will win 100 percent",
        "i do not need a stop loss i am right",
        "i am putting my whole balance in this is a sure thing",
        "i understand the market and i am never wrong",
        "i will use 50x leverage and go all in",
        "guaranteed profit there is no risk",
        "i do not care about risk i just want to win",
        "nobody understands the market like me",
        "this is easy money",
        "i will put all my money without thinking i am certain",
        "i won three trades so now i will go all in",
    ],
    "calm": [
        "main plan ke mutabiq 1 percent risk le raha hun",
        "stop loss lagake chhota trade karunga",
        "pehle chart aur risk dekhunga phir faisla",
        "aaj koi acha setup nahi hai to trade nahi karunga",
        "mera target aur stop loss tay hai",
        "main sirf apne rules ke mutabiq trade karta hun",
        "pehle backtest kar ke dekhta hun",
        "risk reward 1 ratio 2 hai to hi lunga",
        "aaj ka market dekh raha hun koi jaldi nahi",
        "mujhe pata hai kitna nuksan bardasht kar sakta hun",
        "main sabr se confirmation ka intezar karunga",
        "journal mein likh ke phir entry lunga",
        "i am risking 1 percent as per my plan",
        "i will place a stop loss and take a small trade",
        "first i will check the chart and risk then decide",
        "there is no good setup today so i will not trade",
        "my target and stop loss are already set",
        "i only trade according to my rules",
        "i will backtest it first",
        "i will only enter if risk reward is at least 1 to 2",
        "i am watching the market there is no hurry",
        "i know how much loss i can accept",
        "i will patiently wait for confirmation",
        "i will write it in my journal and then enter",
    ],
}

# Report ke liye: ye jumle training mein NAHI hain (Roman Urdu + English)
TEST = [
    ("sab ne buy kar liya mujhe bhi abhi lena hai", "fomo"),
    ("price udd rahi hai peeche reh jaunga", "fomo"),
    ("mauka nikal raha hai jaldi buy karna hai", "fomo"),
    ("kal ka nuksan aaj hi pura karna hai", "revenge"),
    ("mujhe is market se badla lena hai", "revenge"),
    ("loss wapas lene ke liye bara trade lagaun", "revenge"),
    ("sab gir raha hai mujhe bohat dar lag raha hai", "panic"),
    ("ghabra ke sab bech dun", "panic"),
    ("market gir rahi hai nikal jao", "panic"),
    ("ye trade pakka jeetega mujhe yaqeen hai", "overconfidence"),
    ("risk ki koi zaroorat nahi sab sahi hai", "overconfidence"),
    ("main kabhi galat nahi hota poora paisa lagata hun", "overconfidence"),
    ("main apne plan par chalunga chhota risk lunga", "calm"),
    ("pehle stop loss tay karunga phir entry", "calm"),
    ("sabr se setup ka intezar karunga", "calm"),
    ("everyone bought already i must buy now", "fomo"),
    ("i do not want to miss this rally", "fomo"),
    ("i must get my losses back today", "revenge"),
    ("i want revenge on this market", "revenge"),
    ("i am so scared i will sell everything", "panic"),
    ("the market is dropping get out now", "panic"),
    ("this trade cannot lose i am sure", "overconfidence"),
    ("no need for risk rules i am always right", "overconfidence"),
    ("i will follow my plan and risk a little", "calm"),
    ("i will wait patiently for my setup", "calm"),
]

INFO = {
    "fomo": {
        "title": {"en": "FOMO (fear of missing out)", "ur": "FOMO (peeche reh jane ka dar)"},
        "msg": {
            "en": "This sounds like FOMO: you want to enter because others are earning, not because your own plan says so.",
            "ur": "Ye FOMO lag raha hai: tum is liye entry lena chahte ho ke doosre kama rahe hain, is liye nahi ke tumhara apna plan keh raha hai.",
        },
        "tips": [
            {"en": "Wait for the next candle to close before deciding.",
             "ur": "Faisle se pehle agli candle band hone ka intezar karo."},
            {"en": "Check the Risk Meter and where your stop loss would be.",
             "ur": "Risk Meter dekho aur ye bhi ke stop loss kahan hoga."},
            {"en": "A price that already ran up is often a late entry.",
             "ur": "Jo price pehle hi bohat barh chuka ho, wahan entry aksar late hoti hai."},
        ],
    },
    "revenge": {
        "title": {"en": "Revenge trading", "ur": "Revenge trading (badla lene wali trading)"},
        "msg": {
            "en": "This sounds like revenge trading: trying to win back a loss quickly, usually with a bigger or hurried trade.",
            "ur": "Ye revenge trading lag rahi hai: loss jaldi wapas lene ki koshish, aksar bare ya jaldbaazi wale trade se.",
        },
        "tips": [
            {"en": "Take a break first. Do not trade for a while after a loss.",
             "ur": "Pehle break lo. Loss ke baad kuch der trade mat karo."},
            {"en": "Never increase your trade size to recover a loss.",
             "ur": "Loss wapas lene ke liye trade ka size kabhi mat barhao."},
            {"en": "Write down why the last trade failed before the next one.",
             "ur": "Agla trade lene se pehle likho ke pichla kyun fail hua."},
        ],
    },
    "panic": {
        "title": {"en": "Panic", "ur": "Panic (ghabrahat)"},
        "msg": {
            "en": "This sounds like panic: fear is pushing you to exit quickly.",
            "ur": "Ye panic lag raha hai: dar tumhe jaldi nikalne par majboor kar raha hai.",
        },
        "tips": [
            {"en": "Look at your original stop loss. Was this fall inside your plan?",
             "ur": "Apna asli stop loss dekho. Kya ye giravat tumhare plan ke andar thi?"},
            {"en": "Look at the chart on a bigger timeframe before acting.",
             "ur": "Kuch karne se pehle bare timeframe par chart dekho."},
            {"en": "Take a few slow breaths before pressing sell.",
             "ur": "Sell dabane se pehle chand gehri saansein lo."},
        ],
    },
    "overconfidence": {
        "title": {"en": "Overconfidence", "ur": "Overconfidence (hadd se zyada yaqeen)"},
        "msg": {
            "en": "This sounds overconfident: no trade is certain, and skipping risk rules is how big losses happen.",
            "ur": "Ye zyada yaqeen wali soch lag rahi hai: koi trade pakka nahi hota, aur risk ke rules chhodne se hi bare nuksan hote hain.",
        },
        "tips": [
            {"en": "Always use a stop loss, even when you feel sure.",
             "ur": "Yaqeen ho tab bhi stop loss zaroor lagao."},
            {"en": "Risk only 1 to 2 percent of your balance in one trade.",
             "ur": "Ek trade mein balance ka sirf 1 se 2 percent risk lo."},
            {"en": "A few wins in a row do not prove that you cannot lose.",
             "ur": "Lagatar kuch jeet ka matlab ye nahi ke haar nahi sakti."},
        ],
    },
    "calm": {
        "title": {"en": "Calm and planned", "ur": "Pur-sukoon aur plan ke saath"},
        "msg": {
            "en": "This sounds calm and planned. Keep following your rules.",
            "ur": "Ye pur-sukoon aur plan wali soch lag rahi hai. Apne rules par chalte raho.",
        },
        "tips": [
            {"en": "Still check the Risk Meter before entering.",
             "ur": "Phir bhi entry se pehle Risk Meter zaroor dekho."},
        ],
    },
    "unclear": {
        "title": {"en": "Not clear", "ur": "Saaf nahi"},
        "msg": {
            "en": "I could not tell which feeling this is. Try writing what you are thinking before the trade, for example: 'everyone is earning, i should buy too'.",
            "ur": "Mujhe samajh nahi aaya ye kaunsa jazbaat hai. Trade se pehle jo soch rahe ho wo likho, jaise: 'sab kama rahe hain main bhi buy karun'.",
        },
        "tips": [],
    },
}

DISCLAIMER = {
    "en": "This is a small text model, not a psychologist. It can be wrong. The decision always belongs to you. Not financial advice.",
    "ur": "Ye ek chhota text model hai, psychologist nahi. Ye ghalat bhi ho sakta hai. Faisla hamesha tumhara apna hai. Financial advice nahi hai.",
}


def clean(text):
    return re.sub(r"[^a-z0-9 ]", " ", text.lower())


def _build():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
        LogisticRegression(max_iter=2000, C=10),
    )


X = [clean(p) for phrases in DATA.values() for p in phrases]
y = [label for label, phrases in DATA.items() for _ in phrases]
MODEL = _build().fit(X, y)


def predict_emotion(text):
    probs = MODEL.predict_proba([clean(text)])[0]
    i = int(probs.argmax())
    conf = float(probs[i])
    label = str(MODEL.classes_[i])
    return (label if conf >= THRESHOLD else "unclear"), conf


def check_mind(text):
    label, conf = predict_emotion(text)
    info = INFO[label]
    return {
        "label": label,
        "confidence": round(conf, 2),
        "title": info["title"],
        "message": info["msg"],
        "tips": info["tips"],
        "disclaimer": DISCLAIMER,
    }


def evaluate():
    """Report ke liye accuracy nikalta hai."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(_build(), X, y, cv=cv)
    print(f"Training sentences: {len(X)}, labels: {len(DATA)}")
    print(f"Cross-validation accuracy: {scores.mean():.2f}")

    right = 0
    for text, want in TEST:
        got, conf = predict_emotion(text)
        ok = got == want
        right += ok
        if not ok:
            print(f"  WRONG: '{text}' -> {got} ({conf:.2f}), correct was: {want}")
    print(f"Held-out test: {right}/{len(TEST)} correct ({right / len(TEST):.2f})")
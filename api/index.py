import json
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from api.ai_chat import ask_ai, allowed, fallback, MAX_CHARS
from api.binance import BASE_URLS, get_candles
from api.chat import answer
from api.emotion import check_mind
from api.explain import explain
from api.indicators import add_indicators
from api.patterns import find_patterns
from api.risk import calc_risk

app = FastAPI(title="Lumen")

PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"


class AiRequest(BaseModel):
    message: str
    symbol: str = "BTCUSDT"
    interval: str = "1h"
    history: list = []


@app.get("/api/hello")
def hello():
    return {"message": "Lumen server chal raha hai"}


@app.get("/api/prices")
def prices():
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]
    params = {"symbols": json.dumps(symbols, separators=(",", ":"))}
    last_error = None
    for base in BASE_URLS:
        try:
            r = httpx.get(f"{base}/api/v3/ticker/24hr", params=params, timeout=10)
            r.raise_for_status()
            return [
                {
                    "symbol": d["symbol"],
                    "price": float(d["lastPrice"]),
                    "change": float(d["priceChangePercent"]),
                }
                for d in r.json()
            ]
        except Exception as e:
            last_error = e
    raise HTTPException(status_code=502, detail=f"Prices unavailable: {last_error}")


@app.get("/api/candles")
def candles(symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 100):
    try:
        df = get_candles(symbol.upper(), interval, limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    patterns = find_patterns(df)
    with_ind = add_indicators(df)
    risk = calc_risk(with_ind)
    explanation = explain(with_ind, patterns, risk, symbol.upper(), interval)

    full = with_ind.drop(columns=["time"])
    # NaN ko None banana zaroori hai, warna JSON mein error aata hai
    full = full.astype(object).where(full.notna(), None)
    records = full.to_dict(orient="records")

    return {
        "symbol": symbol.upper(),
        "interval": interval,
        "candles": records,
        "patterns": patterns,
        "latest": records[-1],
        "risk": risk,
        "explain": explanation,
    }


@app.get("/api/ask")
def ask(q: str, symbol: str = "BTCUSDT", interval: str = "1h"):
    try:
        return answer(q, symbol.upper(), interval)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.get("/api/emotion")
def emotion(text: str):
    return check_mind(text)


@app.post("/api/ai")
def ai(req: AiRequest, request: Request):
    message = req.message.strip()[:MAX_CHARS]
    if not message:
        raise HTTPException(status_code=400, detail="Empty message")
    symbol = req.symbol.upper()
    forwarded = request.headers.get("x-forwarded-for", "")
    ip = forwarded.split(",")[0].strip() or (request.client.host if request.client else "unknown")
    if not allowed(ip):
        out = fallback(message, symbol, req.interval)
        out["notice"] = "Hourly AI limit reached. Answered by the built-in rule-based assistant."
        return out
    return ask_ai(message, symbol, req.interval, req.history)


# Local par public folder ke pages serve hote hain. Vercel par ye folder function mein
# nahi hota (Vercel khud serve karta hai), isliye wahan mount skip hota hai.
if PUBLIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="public")
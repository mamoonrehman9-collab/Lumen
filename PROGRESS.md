# Lumen - Progress

**Project:** Lumen - a tool that examines the chart, the risk and the trader's own mindset before a trade, with explanations in Roman Urdu.
**Student:** Mamoon Rehman, Abasyn University Islamabad, NLP course (Sir Hafiz Muhammad Farhan)

## Done
- [x] Step 1-2: Created the Lumen folder and opened it in VS Code
- [x] Step 3: Created and activated the venv (Python 3.13.15)
- [x] Step 4: Installed fastapi, uvicorn, pandas, httpx, scikit-learn
- [x] Step 6: Created requirements.txt (ascii encoding)
- [x] Step 7: Created PROGRESS.md
- [x] Step 8: Hello server in api/index.py, /api/hello returned 200 OK
- [x] Step 10: Tested Binance public API, BTC price and candles received (no block)
- [x] Step 10-11: Created api/binance.py (get_candles) and the /api/candles route
- [x] Step 13: Dark candlestick chart in public/index.html (lightweight-charts), coin and timeframe dropdowns, time shown in Pakistan time (UTC+5)
- [x] Step 13: Added "/" route in index.py, chart works in the browser
- [x] Step 15: Created api/patterns.py (Doji, Hammer, Shooting Star, Bullish/Bearish Engulfing) and chart markers (38 patterns found in 100 candles)
- [x] Step 16: Zoom buttons (+, -, Reset) with ZOOM_SPEED, chart text changed to English
- [x] Step 17: Created api/indicators.py (EMA20, EMA50, RSI, MACD, Bollinger Bands) using pandas
- [x] Step 17: /api/candles now returns indicators and latest values; chart shows EMA and Bollinger lines and an info line with RSI, MACD, Signal, EMA20, EMA50

## Lumen 2.0 Plan
- [ ] Phase A: Indicators (done), Risk Meter, Roman Urdu explanation  <-- current phase
- [ ] Phase B: Website with 2 pages (Chart page, Account page)
- [ ] Phase C: Sign up / Login (Supabase free tier)
- [ ] Phase D: Free rule-based AI assistant (Roman Urdu, answers about chart and risk)
- [ ] Phase E: Chrome extension (reads coin and timeframe from the Binance page)
- [ ] Phase F: GitHub, Vercel, Word report, PPT

## Next
- [ ] Step 18: Risk Meter (0 to 100)

## Decisions
- The assistant is free and rule-based (no paid API key)
- The assistant will not say "buy" or "don't buy". It explains the chart, the risk, a possible stop loss and the doubtful points
- The extension will not place trades. It only reads and advises
- "Not financial advice" must appear on every page

## Notes for the report (limitations and honest results)
- Used lightweight-charts instead of Chart.js, because it is better for candlestick charts
- Pattern rules are simple (only body and wick size). 38 labels in 100 candles is a lot, so some labels may be false signals. Backtesting will measure how often they were right
- Mouse wheel zoom speed cannot be changed in the library, so the zoom buttons are faster
- The first candles of each indicator are empty (NaN), because averages need earlier candles. This is normal
- In a downtrend, RSI can stay oversold for a long time, so oversold is not a buy signal

## Step 18 update
- [x] Step 18: Created api/risk.py (Risk Meter 0-100: volatility 30, RSI 20, price vs average 20, volume 15, trend conflict 15)
- [x] /api/candles now returns a risk object; the page shows the score, level, bar and the 5 parts (tested: BTCUSDT 1m gave 41/100 Medium)
- [ ] Step 19: Roman Urdu explanation (templates)

## Risk Meter notes for the report (limitations)
- The weights and thresholds are my own choices, not scientifically tuned. The score is an estimate, not a prediction
- Volume uses the last closed candle, because the newest candle is still incomplete
- Trend conflict is all-or-nothing: when EMA20 and EMA50 are almost equal (seen on 1m), a tiny difference can trigger the full 15 points
- Multi-timeframe trend check (1h vs 1d) is not included yet. It can be added later
- Backtesting can check whether high-risk readings were followed by bigger price moves

## Step 19 update
- [x] Step 19: Created api/explain.py (template-based Roman Urdu explanation: trend, RSI, momentum, Bollinger, recent pattern, risk, stop-loss levels)
- [x] /api/candles now returns an explain object; the page shows it in a card under the Risk Meter (tested: BTCUSDT 1h, downtrend, risk 20/100 Low)
- [ ] Step 20: Intent detection (Roman Urdu questions) with scikit-learn

## Explanation notes for the report (limitations)
- The explanation is built from fixed templates and if/else rules, not a learned language model. It cannot say anything outside these templates
- It never says buy or sell. It describes the chart, the risk and levels to watch
- The 20-candle high/low levels are a simple idea for stop loss, not a tested strategy
- The Roman Urdu spelling is my own choice, because Roman Urdu has no standard spelling
- The Risk Meter measures instability, not direction: a calm downtrend can score Low (seen on BTCUSDT 1h, 20/100). Low risk does not mean safe
- Pattern detection ignores the earlier trend: a Shooting Star was labelled inside a downtrend, where it is less meaningful

## Step 20 update
- [x] Step 20: Created api/intents.py (TF-IDF char n-grams + Logistic Regression, 10 intents, about 126 training sentences)
- [x] Created api/chat.py (entity extraction for coin and timeframe with simple rules, glossary answers, advice refusal)
- [x] Added /api/ask route and an "Ask Lumen" box on the page
- [x] Evaluation: cross-validation accuracy XX, held-out test XX/16
- [ ] Step 21: Phase B - website with 2 pages (Chart page, Account page)

## NLP notes for the report (limitations)
- The training set is small and written by me, so the cross-validation accuracy is optimistic (many sentences are similar to each other)
- The held-out test has only 16 sentences, so the result is a rough estimate
- Roman Urdu has no standard spelling (kitna / kitnaa, ghante / ghanty). The model has seen only my spellings
- Coin and timeframe extraction uses simple rules and a small word list, not a learned model
- A confidence threshold of 0.25 decides when the answer is unknown. It was chosen by hand
- Questions that mix two intents get only one answer
- Advice questions (buy or sell) are deliberately not answered with a decision
- scikit-learn plus pandas make the Vercel package large. Check the size limit when deploying

## Step 20 update (Intent detection) and bilingual answers
- [x] Step 20: Created api/intents.py (TF-IDF char n-grams + Logistic Regression, 10 intents, 114 training sentences)
- [x] Created api/chat.py (coin and timeframe extraction with simple rules, glossary answers, advice refusal)
- [x] Added /api/ask route and an "Ask Lumen" box on the page
- [x] Evaluation: cross-validation accuracy 0.81, held-out test 16/16
- [x] Confidence threshold raised from 0.25 to 0.45 after "aaj mausam kaisa hai" was wrongly classified as summary (0.285)
- [x] All answers (Lumen's view card and Ask Lumen) are now English + Roman Urdu, with a language dropdown (Both / English / Roman Urdu)
- [ ] Step 21: Emotion Checker (FOMO warning)

## NLP notes for the report (limitations)
- The training set is small and written by me, so cross-validation (0.81) is optimistic
- Held-out 16/16 is optimistic too (only 16 sentences written by me); cross-validation 0.81 is the more honest number
- Threshold 0.45 was chosen by hand after testing only 2 out-of-domain questions
- Roman Urdu has no standard spelling (kitna / kitnaa, ghante / ghanty). The model has seen only my spellings
- Questions are understood only in Roman Urdu. English questions were not in the training data and may come back as unknown
- Coin and timeframe extraction uses simple rules and a small word list, not a learned model
- Questions that mix two intents get only one answer
- Advice questions (buy or sell) are deliberately not answered with a decision
- scikit-learn plus pandas make the Vercel package large. Check the size limit when deploying

## Step 21 update (Emotion Checker, English + Roman Urdu)
- [x] Step 21: Created api/emotion.py (TF-IDF char n-grams + Logistic Regression, 5 labels: fomo, revenge, panic, overconfidence, calm)
- [x] Training data: 120 sentences (60 Roman Urdu + 60 English); the model understands both languages
- [x] Added /api/emotion route and a "Mind Check" box (labels, placeholder, answers and tips in English + Roman Urdu)
- [x] Evaluation: cross-validation accuracy XX, held-out test XX/25 (15 Roman Urdu + 10 English)
- [ ] Step 22: Phase B - website with 2 pages (Chart page, Account page)

## Emotion Checker notes for the report (limitations)
- The training set is small (120 sentences) and written by me, so the accuracy is optimistic
- The held-out test has only 25 sentences written by me, so it is a rough estimate
- One sentence gets one label only; a real feeling can be a mix (for example FOMO plus overconfidence)
- It cannot detect sarcasm, and it has seen only my Roman Urdu and English spellings
- Mixed Roman Urdu + English sentences (code-mixing) were not tested separately
- Threshold 0.40 was chosen by hand
- It is not a psychology test. It only gives a warning and simple tips
- It does not use the chart: it reads only the words the trader writes

## Step 21 update (Emotion Checker, English + Roman Urdu)
- [x] Step 21: Created api/emotion.py (TF-IDF char n-grams + Logistic Regression, 5 labels: fomo, revenge, panic, overconfidence, calm)
- [x] Training data: 120 sentences (60 Roman Urdu + 60 English); the model understands both languages
- [x] Added /api/emotion route and a "Mind Check" box (answers and tips in English + Roman Urdu)
- [x] Tested in the browser with Roman Urdu and English sentences
- [x] Evaluation: cross-validation accuracy 0.64, held-out test 24/25 (0.96)
- [ ] Step 22: Phase B - website with 2 pages (Chart page, Account page)

## Emotion Checker notes for the report (limitations)
- Cross-validation accuracy (0.64) is the more honest number. The held-out 24/25 (0.96) is optimistic: only 25 sentences, written by me in the same style as the training data
- The one wrong held-out sentence: 'price udd rahi hai peeche reh jaunga' was predicted as panic (0.49) but is FOMO. The model matches character patterns, it does not understand meaning
- The training set is small (120 sentences) and written by me. More and more varied sentences would likely improve it (future work)
- One sentence gets one label only; a real feeling can be a mix (for example FOMO plus overconfidence)
- It cannot detect sarcasm, and it has seen only my Roman Urdu and English spellings
- Mixed Roman Urdu + English sentences (code-mixing) were not tested separately
- Threshold 0.40 was chosen by hand
- It is not a psychology test. It only gives a warning and simple tips
- It does not use the chart: it reads only the words the trader writes

## Ask Lumen bilingual update
- [x] Added English training sentences to api/intents.py (total 216 sentences, 10 intents) and 16 English held-out test sentences (total 32)
- [x] chat.py now understands English timeframes (hours, minutes, days); chat.py was rewritten after an indentation error
- [x] Ask Lumen labels are bilingual; answers are English + Roman Urdu
- [x] Evaluation: cross-validation accuracy 0.89 (was 0.81), held-out test 29/32 (0.91)
- [x] Tested in the browser (risk, trend with 4 hours, learn, advice, unknown)
- [ ] Step 22: Phase B - website with 2 pages (Chart page, Account page)

## Notes for the report (limitations)
- Cross-validation 0.89 is the more honest number. The held-out test (32 sentences, written by me) is only a rough estimate
- 3 held-out errors: 'stop loss kis jagah lagaun' (0.45) and 'salam kya hal hai' (0.44) were correct but fell just below the 0.45 threshold; 'give me the whole picture of bitcoin' (0.29) used wording not seen in training
- The threshold is a trade-off: lowering it lets out-of-domain questions through, raising it rejects more valid ones
- Out-of-domain confidence rose a little after adding English data (weather: 0.285 to 0.34), so the threshold should be rechecked whenever training data changes
- English sentences were also written by me, so accuracy is optimistic
- Mixed Roman Urdu + English questions (code-mixing) were not tested separately
- Pattern rules label too many candles (3 labels in the last 3 candles on BTCUSDT 1h)

## Step 22 update (Phase B: multi-page website)
- [x] Website is now 4 pages: Landing (index.html), Dashboard (dashboard.html), Assistant (assistant.html), Account (account.html)
- [x] Shared dark neon theme in public/style.css and a top menu on every page
- [x] Landing page has floating coin cards with live prices from a new /api/prices route (Binance 24hr ticker)
- [x] Ask Lumen and Mind Check moved to the Assistant page; chart, risk and explanation stay on the Dashboard
- [x] Language choice (English + Roman Urdu / English / Roman Urdu) is remembered between pages (localStorage)
- [x] Account page is design only (sign up / login tabs); real login comes in Phase C
- [x] index.py now serves the public folder with StaticFiles (works on Vercel with the public folder name)
- [ ] Step 23: Phase C - Sign up / Login (Supabase free tier)

## Notes for the report
- Splitting one crowded page into 4 pages makes each page simpler and easier to use
- Live prices depend on Binance being reachable; the landing page shows a message if it is not
- The Account page does not store or check anything yet


## Rename
- [x] Project renamed from Parakh to Lumen (pages, api, PROGRESS.md). Folder name on Desktop is still Parakh for now.


## Step 23 update (Phase C: Sign up / Login)
- [x] Created Supabase project (Lumen), email confirmation turned off for testing
- [x] Account page does real Sign up, Login, Logout and shows the user name (supabase-js, publishable key only)
- [x] Account page text is simple English only (no Roman Urdu)
- [x] Tested in the browser: sign up, logout, login, session kept after refresh
- [ ] Next: GitHub push and Vercel deploy (or Trade Journal first)

## Notes for the report (limitations)
- Email confirmation is off for testing, so anyone can sign up with any email without verifying it. A real product should turn it on
- Only the public publishable key is in the frontend; the secret key is never used
- Dashboard and Assistant stay open to everyone; login does not protect anything yet
- Free Supabase plan limits how many emails can be sent

## Live link
- Live site: https://lumen-liart.vercel.app
- GitHub: https://github.com/mamoonrehman9-collab/Lumen
- [x] Supabase Site URL and Redirect URLs set to the Vercel link
- [ ] Next: backtesting and accuracy results for the report

## Backtesting final results
- [x] Baseline (any candle, BTCUSDT 1h, 2999 candles, 2026-08-15 to 2026-12-17): price higher after 1/3/6 candles = 48.7% / 49.3% / 49.5%
- [x] Bullish Engulfing n=313: hit 41.5% / 49.2% / 47.3%. Bearish Engulfing n=285: 52.6% / 51.2% / 45.6%
- [x] Bearish hit rate means price went down, so its baseline is about 51%
- [x] Conclusion: no pattern clearly beat the baseline; Bullish Engulfing and Shooting Star were worse than baseline at 1 candle. Patterns are hints, not signals
- [x] Risk Meter tracks volatility (Low 0.669%, Medium 1.074%, High 1.744%), not direction
- Caveat: many patterns and horizons were tested, so some differences can be luck. Raw results are saved in backtest_results.txt
- [ ] Next: Word report and PPT

## Backtesting final results
- [x] Baseline (any candle, BTCUSDT 1h, 2999 candles, 2026-08-15 to 2026-12-17): price higher after 1/3/6 candles = 48.7% / 49.3% / 49.5%
- [x] Bullish Engulfing n=313: hit 41.5% / 49.2% / 47.3%. Bearish Engulfing n=285: 52.6% / 51.2% / 45.6%
- [x] Bearish hit rate means price went down, so its baseline is about 51%
- [x] Conclusion: no pattern clearly beat the baseline; Bullish Engulfing and Shooting Star were worse than baseline at 1 candle. Patterns are hints, not signals
- [x] Risk Meter tracks volatility (Low 0.669%, Medium 1.074%, High 1.744%), not direction
- Caveat: many patterns and horizons were tested, so some differences can be luck. Raw results are saved in backtest_results.txt
- [ ] Next: Word report and PPT (optional backend work: trend check for patterns, position size calculator)

## Product and business decisions (for the course project)
- [x] Name: Lumen. Tagline: Check before you trade.
- [x] Problem: beginner crypto traders in Pakistan decide on FOMO and panic, do not understand chart and risk, and most tools are English-only
- [x] Target audience: beginner retail crypto traders aged 18 to 35 (students, new traders); secondary: trading academies and Telegram/WhatsApp learning communities
- [x] Pricing (illustrative): Free PKR 0 (4 coins, chart, Risk Meter, limited questions); Pro PKR 999/month (more coins, unlimited assistant, Mind Check history); Educator PKR 4,999/month (academies, many students)
- [x] Revenue model: freemium subscription (SaaS)
- [x] Competitive advantage: English + Roman Urdu answers, Mind Check (FOMO/panic warnings), honest design (no buy/sell signals; backtesting showed simple patterns do not beat the baseline)
- [x] Model evaluation done: intent CV 0.89 (macro F1 0.89), emotion CV 0.64 (macro F1 0.64); see metrics_results.txt
- [ ] Course checklist still to do: 3-slide presentation, 5-page documentation, poster with QR code, 1 to 2 minute promo video, 4 social pages (30 followers each), submission document with all links
- [ ] Optional: more emotion training sentences (calm and revenge are confused), Gemini assistant

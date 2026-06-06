from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf

app = Flask(__name__)
CORS(app)  # 모바일에서 접근 허용

# ── 상수 ──────────────────────────────────────────
SP500_TICKERS = {
    "Technology":        ["MSFT","AAPL","NVDA","AVGO","AMD","ORCL","MU","AMAT","TXN","ADI"],
    "Consumer Cyclical": ["AMZN","TSLA","HD","MCD","NKE","SBUX"],
    "Communication":     ["GOOGL","META","NFLX","DIS"],
    "Financial":         ["JPM","BRK.B","V","MA","BAC","WFC"],
    "Healthcare":        ["LLY","UNH","JNJ","ABT","PFE"],
    "Industrials":       ["GE","CAT","BA","HON","RTX"],
    "Consumer Defensive":["WMT","PG","COST","KO","PEP"],
    "Energy":            ["XOM","CVX","COP"],
}

KOSPI_TICKERS = {
    "반도체·IT":   ["005930.KS","000660.KS","066570.KS"],
    "바이오":      ["207940.KS","068270.KS"],
    "금융":        ["105560.KS","055550.KS"],
    "자동차":      ["005380.KS","000270.KS"],
}

KR_NAMES = {
    "005930.KS":"삼성전자","000660.KS":"SK하이닉스","066570.KS":"LG전자",
    "207940.KS":"삼성바이오","068270.KS":"셀트리온",
    "105560.KS":"KB금융","055550.KS":"신한지주",
    "005380.KS":"현대차","000270.KS":"기아",
}

SP500_KR = {
    "MSFT":"마이크로소프트","AAPL":"애플","NVDA":"엔비디아","AVGO":"브로드컴",
    "AMD":"에이엠디","ORCL":"오라클","MU":"마이크론","AMAT":"어플라이드",
    "TXN":"텍사스인스트루","ADI":"아날로그디바이","AMZN":"아마존","TSLA":"테슬라",
    "HD":"홈디포","MCD":"맥도날드","NKE":"나이키","SBUX":"스타벅스",
    "GOOGL":"구글","META":"메타","NFLX":"넷플릭스","DIS":"디즈니",
    "JPM":"JP모건","BRK.B":"버크셔해서웨이","V":"비자","MA":"마스터카드",
    "BAC":"뱅크오브아메리카","WFC":"웰스파고","LLY":"일라이릴리",
    "UNH":"유나이티드헬스","JNJ":"존슨앤존슨","ABT":"애보트","PFE":"화이자",
    "GE":"제너럴일렉트릭","CAT":"캐터필러","BA":"보잉","HON":"허니웰","RTX":"레이시온",
    "WMT":"월마트","PG":"P&G","COST":"코스트코","KO":"코카콜라","PEP":"펩시코",
    "XOM":"엑슨모빌","CVX":"쉐브론","COP":"코노코필립스",
}

COINS = ["BTC-USD","ETH-USD","SOL-USD","BNB-USD","XRP-USD","ADA-USD"]
COMMODITIES = ["GC=F","SI=F","CL=F","NG=F"]
FX_PAIRS = ["USDKRW=X","USDJPY=X","EURUSD=X","USDCNY=X"]

def fmt2(v):
    try:
        return round(float(str(v).split('e')[0]), 2)
    except:
        return 0.0

def get_price(ticker):
    try:
        tk = yf.Ticker(ticker)
        hist = tk.history(period="2d", interval="1d")
        if hist is not None and len(hist) >= 2:
            price = fmt2(float(hist["Close"].iloc[-1]))
            prev  = fmt2(float(hist["Close"].iloc[-2]))
        elif hist is not None and len(hist) == 1:
            price = fmt2(float(hist["Close"].iloc[-1]))
            prev  = price
        else:
            fi = tk.fast_info
            price = fmt2(fi.last_price or 0)
            prev  = fmt2(fi.previous_close or price)
        change = fmt2((price - prev) / prev * 100) if prev else 0.0
        return {"price": fmt2(price), "change": change}
    except:
        try:
            fi = yf.Ticker(ticker).fast_info
            price = fmt2(fi.last_price or 0)
            prev  = fmt2(fi.previous_close or price)
            change = fmt2((price - prev) / prev * 100) if prev else 0.0
            return {"price": fmt2(price), "change": change}
        except:
            return {"price": 0.0, "change": 0.0}

def get_market_data(tickers_dict, names_dict):
    result = []
    for sector, tickers in tickers_dict.items():
        stocks = []
        for t in tickers:
            d = get_price(t)
            stocks.append({
                "ticker": t,
                "name": names_dict.get(t, t),
                "price": d["price"],
                "change": d["change"],
                "sector": sector,
            })
        result.append({"sector": sector, "stocks": stocks})
    return result

# ── API 엔드포인트 ─────────────────────────────────
@app.route("/api/sp500")
def sp500():
    data = get_market_data(SP500_TICKERS, SP500_KR)
    return jsonify({"status": "ok", "data": data})

@app.route("/api/kospi")
def kospi():
    data = get_market_data(KOSPI_TICKERS, KR_NAMES)
    return jsonify({"status": "ok", "data": data})

@app.route("/api/coins")
def coins():
    result = []
    for t in COINS:
        d = get_price(t)
        result.append({"ticker": t, "price": d["price"], "change": d["change"]})
    return jsonify({"status": "ok", "data": result})

@app.route("/api/commodities")
def commodities():
    result = []
    for t in COMMODITIES:
        d = get_price(t)
        result.append({"ticker": t, "price": d["price"], "change": d["change"]})
    return jsonify({"status": "ok", "data": result})

@app.route("/api/fx")
def fx():
    result = []
    for t in FX_PAIRS:
        d = get_price(t)
        result.append({"ticker": t, "price": d["price"], "change": d["change"]})
    return jsonify({"status": "ok", "data": result})

@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=False)

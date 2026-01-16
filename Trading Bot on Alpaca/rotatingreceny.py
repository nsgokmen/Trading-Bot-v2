import pandas as pd
import time
from datetime import datetime
import alpaca_trade_api as tradeapi
from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
from datetime import datetime, timedelta, timezone

# === CONFIG ===
API_KEY = "katip arzuhalim"
API_SECRET = "yaz yare böyle"
BASE_URL = "https://paper-api.alpaca.markets"  # live için değiştir

# top10_recency_rotation_from_yours.py
import os, json, time
import pandas as pd
from datetime import datetime, timedelta, timezone
from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
import alpaca_trade_api as tradeapi



SYMBOLS = [
    'AMAT','ANET','APO','AXON','AVGO','BA','BKNG','CCL','CDNS','CEG','CMG','COIN','CRM','DASH','DELL',
    'ETN','GE','GOOG','GOOGL','GRMN','HWM','IBM','JPM','LRCX','META','MPWR','MSFT','MSI','NFLX','NOW',
    'ORCL','PANW','PLTR','PWR','RCL','STX','TPR','TTWO','UBER','VRSK','VST','VRTX','WDAY','WDC','WELL','AAPL','CAT'
]

TIMEFRAME = "1Hour"
BAR_COUNT = 200

# Sinyal eşiği (seninkiler)
BUY_THRESHOLD  = 4
SELL_THRESHOLD = 6
STOP_LOSS      = 0.40   
TAKE_PROFIT    = 1.80   

WEIGHTS = {"rsi":1, "macd":1, "ma_crossover":2, "bollinger":3}

# Portföy/işlem ayarları
TARGET_COUNT   = 7   
CASH_BUFFER_PCT = 0.01   # %1 nakit tampon
MIN_TRADE_VAL   = 20.0   # 20$ altı ayarlama yapma
STATE_PATH      = "signal_recency_state.json"  # BUY zamanlarını kaydet

# === INIT API ===
api = tradeapi.REST(API_KEY, API_SECRET, BASE_URL)

# === UTILS / LOG ===
def log(msg):
    print(msg)
    with open("trades.txt", "a") as f:
        f.write(f"{datetime.now()} | {msg}\n")

# === DATA ===
def fetch_recent_data(symbol, bars=BAR_COUNT, timeframe=TIMEFRAME):
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=30)
    start_str = start_time.strftime("%Y-%m-%dT%H:%M:%SZ")
    end_str = end_time.strftime("%Y-%m-%dT%H:%M:%SZ")

    df = api.get_bars(symbol, timeframe, start=start_str, end=end_str, feed='iex').df
    if df.empty:
        log(f"{symbol} için veri yok.")
        return pd.DataFrame()

    if 'symbol' in df.columns:
        df = df[df['symbol'] == symbol]

    df.columns = [c.lower() for c in df.columns]
    df.index = pd.to_datetime(df.index)
    return df.tail(bars) if len(df) >= bars else df

# === SIGNAL ENGINE ===
def get_technical_signals(df):
    signals = {
        "rsi": "neutral",
        "macd": "neutral",
        "ma_crossover": "neutral",
        "bollinger": "neutral"
    }

    close = df['close']
    print("za")
    if len(close) < 35:
        return signals

    # MA crossover
    fast = SMAIndicator(close, window=10).sma_indicator()
    slow = SMAIndicator(close, window=30).sma_indicator()

    if fast.iloc[-2] < slow.iloc[-2] and fast.iloc[-1] > slow.iloc[-1]:
        signals["ma_crossover"] = "buy"
    elif fast.iloc[-2] > slow.iloc[-2] and fast.iloc[-1] < slow.iloc[-1]:
        signals["ma_crossover"] = "sell"

    # RSI
    rsi = RSIIndicator(close, window=14).rsi()
    if rsi.iloc[-1] < 30:
        signals["rsi"] = "buy"
    elif rsi.iloc[-1] > 70:
        signals["rsi"] = "sell"

    # MACD
    macd = MACD(close).macd_diff()
    
    signals["macd"] = "buy" if macd.iloc[-1] > 0 else "sell"

    # Bollinger
    bb = BollingerBands(close, window=20, window_dev=2)
    if close.iloc[-1] < bb.bollinger_lband().iloc[-1]:
        signals["bollinger"] = "buy"
    elif close.iloc[-1] > bb.bollinger_hband().iloc[-1]:
        signals["bollinger"] = "sell"
    
    return signals

def score_signals(sig):
    s = 0
    for k,w in WEIGHTS.items():
        if sig[k] == "buy": s += w
        elif sig[k] == "sell": s -= w
    return s

# === STATE (BUY recency kalıcılık) ===
def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH,"r") as f:
            try:
                return json.load(f).get("last_buy_ts",{})
            except:
                return {}
    return {}

def save_state(last_buy_ts):
    with open(STATE_PATH,"w") as f:
        json.dump({"last_buy_ts": last_buy_ts}, f, indent=2)

def ranked_by_recency(last_buy_ts):
    # Zamansız filtre: daima en son 10 BUY (72 saat sınırı YOK)
    items = list(last_buy_ts.items())
    items.sort(key=lambda x: x[1], reverse=True)
    return items

# === BROKER HELPERS ===
def get_positions_map():
    out = {}
    for p in api.list_positions():
        out[p.symbol] = (float(p.qty), float(p.avg_entry_price))
    return out

def market_price(symbol):
    try:
        bar = api.get_latest_bar(symbol)
        return float(bar.c)
    except Exception:
        return None

def submit_order(symbol, qty, side):
    if qty <= 0: return
    api.submit_order(symbol=symbol, qty=qty, side=side, type="market", time_in_force="gtc")
    log(f"{side.upper()} {symbol} x{qty}")

# === EXIT RULES (stop/tp & güçlü SELL) ===
def apply_exits():
    pos = get_positions_map()
    for sym,(qty,avg) in pos.items():
        px = market_price(sym)
        if px is None: continue
        # Senin stop/tp oranların (çok geniş — istersen daralt)
        if px <= avg * STOP_LOSS or px >= avg * TAKE_PROFIT:
            submit_order(sym, int(qty), "sell")
            log(f"EXIT {sym} stop/tp px={px:.2f} avg={avg:.2f}")

# === REBALANCE: Top-10 eşit ağırlık ===
def rebalance_to(top_symbols):
    acct   = api.get_account()
    equity = float(acct.portfolio_value)
    cash   = float(acct.cash)

    target_cash = equity * CASH_BUFFER_PCT
    allocable   = max(equity - target_cash, 0.0)

    pos = get_positions_map()

    if len(top_symbols) == 0:
        # Hedef yoksa hepsini boşalt
        for sym,(qty,_) in pos.items():
            submit_order(sym, int(qty), "sell")
        return

    target_each_value = allocable / len(top_symbols)

    # Hedefte olmayanları sat
    for sym,(qty,_) in list(pos.items()):
        if sym not in top_symbols:
            submit_order(sym, int(qty), "sell")

    # Hedeftekileri eşitle
    for sym in top_symbols:
        px = market_price(sym)
        if px is None: 
            continue
        target_qty = int(target_each_value // px)
        if target_qty * px < MIN_TRADE_VAL:
            continue
        cur_qty = int(pos.get(sym,(0,0))[0])
        delta = target_qty - cur_qty
        if delta > 0:
            submit_order(sym, delta, "buy")
        elif delta < 0:
            submit_order(sym, -delta, "sell")

# === MAIN LOOP ===
def main_loop():
    last_buy_ts = load_state()

    log("Bot started (Top-10 recency rotation)")

    while True:
        try:
            clock = api.get_clock()
            if not clock.is_open:
                print("Market Kapalı.")
                time.sleep(60)  # market kapalıyken bekle
                continue

            # 1) Sinyal tara, BUY olanların zamanını güncelle
            for sym in SYMBOLS:
                df = fetch_recent_data(sym)
                sigs = get_technical_signals(df)
                score = score_signals(sigs)
                

                log(
                    f"{sym} | score={score} | "
                    f"RSI={sigs['rsi']} | "
                    f"MACD={sigs['macd']} | "
                    f"MAcross={sigs['ma_crossover']} | "
                    f"Bollinger={sigs['bollinger']}"
                )


                if score >= BUY_THRESHOLD:
                    last_buy_ts[sym] = time.time()

                # Güçlü SELL gelirse anında boşalt (opsiyonel)
                if score <= -SELL_THRESHOLD:
                    qty,_ = get_positions_map().get(sym,(0,0))
                    if qty > 0:
                        submit_order(sym, int(qty), "sell")
                        log(f"FORCE SELL {sym} strong sell score={score}")

            # 2) Top-10’u seç (en yeni BUY zamanı)
            ranked = ranked_by_recency(last_buy_ts)
            top_syms = [s for s,_ in ranked[:TARGET_COUNT]]
            save_state(last_buy_ts)

            # 3) Önce exit kuralları, sonra rebalance
            apply_exits()
            rebalance_to(top_syms)

        except Exception as e:
            log(f"ERROR: {e}")

        time.sleep(60*60)  # saatlik döngü

if __name__ == "__main__":
    main_loop()

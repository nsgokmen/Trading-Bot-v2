import pandas as pd
import time
from datetime import datetime
import alpaca_trade_api as tradeapi
from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
from datetime import datetime, timedelta, timezone

# config
API_KEY = "fill with yours"
API_SECRET = "same, i love my own keys private, i am kinda shy guy"
BASE_URL = "https://paper-api.alpaca.markets"  #must be changed for live


SYMBOLS = [
    'AMAT', 'ANET', 'APO', 'AXON', 'AVGO', 'BA', 'BKNG', 'CCL', 'CDNS', 'CEG',
    'CMG', 'COIN', 'CRM', 'DASH', 'DELL', 'ETN', 'GE', 'GOOG', 'GOOGL', 'GRMN',
    'HWM', 'IBM', 'JPM', 'LRCX', 'META', 'MPWR', 'MSFT', 'MSI', 'NFLX', 'NOW',
    'ORCL', 'PANW', 'PLTR', 'PWR', 'RCL', 'STX', 'TPR', 'TTWO', 'UBER', 'VRSK',
    'VST', 'VRTX', 'WDAY', 'WDC', 'WELL', 'AAPL', 'CAT'
]


TIMEFRAME= "1Hour"
BAR_COUNT = 200
BUY_THRESHOLD = 4
SELL_THRESHOLD = 6
STOP_LOSS = 0.4  # 
TAKE_PROFIT = 1.8  # grid searcchın elini ayağını möpeyim

WEIGHTS = {
    "rsi": 1,
    "macd": 1,
    "ma_crossover": 2,
    "bollinger": 3
}


api = tradeapi.REST(API_KEY, API_SECRET, BASE_URL)




from datetime import datetime, timedelta, timezone

def fetch_recent_data(symbol, bars=100, timeframe="1Hour"):
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=30)

    # RFC3339 format: 2025-06-29T16:22:00Z
    start_str = start_time.strftime("%Y-%m-%dT%H:%M:%SZ")
    end_str = end_time.strftime("%Y-%m-%dT%H:%M:%SZ")

    df = api.get_bars(
        symbol,
        timeframe,
        start=start_str,
        end=end_str,
        feed='iex'
    ).df

    if df.empty:
        log(f"{symbol} için hiç veri yok.")
        return pd.DataFrame()

    if 'symbol' in df.columns:
        df = df[df['symbol'] == symbol]

    df.columns = [col.lower() for col in df.columns]
    df.index = pd.to_datetime(df.index)

    if len(df) < bars:
        log(f"{symbol}: {len(df)} bar geldi (hedef: {bars})")
    else:
        df = df.tail(bars)

    return df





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

    
    fast = SMAIndicator(close, window=10).sma_indicator()
    slow = SMAIndicator(close, window=30).sma_indicator()

    if fast.iloc[-2] < slow.iloc[-2] and fast.iloc[-1] > slow.iloc[-1]:
        signals["ma_crossover"] = "buy"
    elif fast.iloc[-2] > slow.iloc[-2] and fast.iloc[-1] < slow.iloc[-1]:
        signals["ma_crossover"] = "sell"

    
    rsi = RSIIndicator(close, window=14).rsi()
    if rsi.iloc[-1] < 30:
        signals["rsi"] = "buy"
    elif rsi.iloc[-1] > 70:
        signals["rsi"] = "sell"

    
    macd = MACD(close).macd_diff()
    
    signals["macd"] = "buy" if macd.iloc[-1] > 0 else "sell"

    
    bb = BollingerBands(close, window=20, window_dev=2)
    if close.iloc[-1] < bb.bollinger_lband().iloc[-1]:
        signals["bollinger"] = "buy"
    elif close.iloc[-1] > bb.bollinger_hband().iloc[-1]:
        signals["bollinger"] = "sell"
    
    return signals


def check_position(symbol):
    try:
        pos = api.get_position(symbol)
        return float(pos.qty), float(pos.avg_entry_price)
    except:
        return 0, 0



def submit_order(symbol, qty, side):
    api.submit_order(
        symbol=symbol,
        qty=qty,
        side=side,
        type="market",
        time_in_force="gtc"
    )



def log(msg):
    print(msg)
    with open("trades.txt", "a") as f:
        f.write(f"{datetime.now()} | {msg}\n")


def trade_loop(SYMBOL):
    df = fetch_recent_data(SYMBOL, BAR_COUNT, TIMEFRAME)
    signals = get_technical_signals(df)

    score = 0
    for key, weight in WEIGHTS.items():
        if signals[key] == "buy":
            score += weight
        elif signals[key] == "sell":
            score -= weight

    qty, avg_price = check_position(SYMBOL)
    last_price = df["close"].iloc[-1]
    account = api.get_account()
    total_equity = float(account.equity)
    buying_power = float(account.buying_power)
    reserved_cash = total_equity * (1/len(SYMBOLS))

    qty_to_buy = int(reserved_cash / last_price)
    
    log(f"{SYMBOL} signals: {signals}")

    # Satış koşulları
    if qty > 0:
        if last_price <= avg_price * STOP_LOSS or last_price >= avg_price * TAKE_PROFIT or score <= -SELL_THRESHOLD:
            submit_order(SYMBOL, int(qty), "sell")
            log(f"{SYMBOL} SELL at {last_price:.2f} | Qty: {qty}")

    # Alım koşulları
    elif qty == 0 and score >= BUY_THRESHOLD:
        if qty_to_buy > 0 and qty_to_buy*last_price <= buying_power:
            submit_order(SYMBOL, qty_to_buy, "buy")
            log(f"{SYMBOL} BUY at {last_price:.2f} | Qty: {qty_to_buy}")
    else:
        print(score,SYMBOL,"HOLD")


# === BOT LOOP ===
if __name__ == "__main__":
    log("Bot started")
    while True:
      
        try:
            clock = api.get_clock()
            if clock.is_open:
                for SYMBOL in SYMBOLS:
                    trade_loop(SYMBOL)
        except Exception as e:
            log(f"ERROR: {e}")
        time.sleep(60*60)  # 60 dakika

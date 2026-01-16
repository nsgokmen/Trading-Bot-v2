import pandas as pd
from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

folder_of_data = "data"
# Teknik sinyal fonksiyonun olduğu gibi kullanılıyor
results_file = open("results.txt", "w", encoding="utf-8")
top_results = []  # (last_revenue, a, b, c, d, x, y)


def get_technical_signals(df):
    signals = {
        "rsi": "neutral",
        "macd": "neutral",
        "ma_crossover": "neutral",
        "bollinger": "neutral",
        "volume_factor": 1.0
    }

    close = df['close']
    volume = df['volume']

    

    fast = SMAIndicator(close, window=10).sma_indicator()
    slow = SMAIndicator(close, window=30).sma_indicator()

    prev_fast = fast.iloc[-2]
    new_fast = fast.iloc[-1]
    prev_slow = slow.iloc[-2]
    new_slow = slow.iloc[-1]

    if prev_fast > prev_slow and new_fast < new_slow:
        signals["ma_crossover"] = "sell"
    elif prev_fast < prev_slow and new_fast > new_slow:
        signals["ma_crossover"] = "buy"

    rsi = RSIIndicator(close, window=14).rsi()
    if rsi.iloc[-1] < 30:
        signals["rsi"] = "buy"
    elif rsi.iloc[-1] > 70:
        signals["rsi"] = "sell"

    macd = MACD(close).macd_diff()
    signals["macd"] = "buy" if macd.iloc[-1] > 0 else "sell"


    #BOLLİNGER BANDS

    bb = BollingerBands(close, window=20, window_dev=2)
    if close.iloc[-1] < bb.bollinger_lband().iloc[-1]:
        signals["bollinger"] = "buy"
    elif close.iloc[-1] > bb.bollinger_hband().iloc[-1]:
        signals["bollinger"] = "sell"

    return signals

sp500_first100 = [
    'MMM', 'AOS', 'ABT', 'ABBV', 'ACN', 'ADBE', 'AMD', 'AES', 'AFL', 'A',
    'APD', 'AKAM', 'ALB', 'ARE', 'ALGN', 'ALLE', 'LNT', 'ALL', 'GOOGL', 'GOOG',
    'MO', 'AMZN', 'AMCR', 'AEE', 'AAL', 'AEP', 'AXP', 'AIG', 'AMT', 'AWK',
    'AMP', 'AME', 'AMGN', 'APH', 'ADI', 'ANSS', 'AON', 'APA', 'AAPL', 'AMAT',
    'APTV', 'ACGL', 'ADM', 'AJG', 'AIZ', 'T', 'ATO', 'ADSK', 'AZO', 'AVB',
    'AVY', 'BKR', 'BALL', 'BAC', 'BBWI', 'BAX', 'BDX', 'BBY', 'BIO',
    'TECH', 'BIIB', 'BLK', 'BK', 'BA', 'BKNG', 'BWA', 'BXP', 'BSX', 'BMY',
    'AVGO', 'BR', 'BRO', 'BG', 'CDNS', 'CZR', 'CPT', 'CPB', 'COF',
    'CAH', 'KMX', 'CCL', 'CARR', 'CAT', 'CBOE', 'CBRE', 'CDW', 'CE',
    'CF', 'CRL', 'SCHW', 'CHTR', 'CVX', 'CMG', 'CB', 'CHD', 'CI', 'CINF'
]
top_20_sp500_mid2023 = [
  "AAPL", "MSFT", "AMZN", "GOOGL",
  "TSLA", "META", "GOOG", "JPM",
  "UNH", "LLY", "V", "MA", "HD",
  "NVDA",
  "XOM", "JNJ", "MCD", "CVX", "KO"
]

hepsi_amk = ['MMM', 'AOS', 'ABT', 'ABBV', 'ACN', 'ADBE', 'AMD', 'AES', 'AFL', 'A', 'APD', 'ABNB', 'AKAM', 'ALB', 'ARE', 'ALGN', 'ALLE', 'LNT', 'ALL', 'GOOGL', 'GOOG', 'MO', 'AMZN', 'AMCR', 'AEE', 'AEP', 'AXP', 'AIG', 'AMT', 'AWK', 'AMP', 'AME', 'AMGN', 'APH', 'ADI', 'AON', 'APA', 'APO', 'AAPL', 'AMAT', 'APTV', 'ACGL', 'ADM', 'ANET', 'AJG', 'AIZ', 'T', 'ATO', 'ADSK', 'ADP', 'AZO', 'AVB', 'AVY', 'AXON', 'BKR', 'BALL', 'BAC', 'BAX', 'BDX', 'BRK-B', 'BBY', 'TECH', 'BIIB', 'BLK', 'BX', 'BK', 'BA', 'BKNG', 'BSX', 'BMY', 'AVGO', 'BR', 'BRO', 'BF-B', 'BLDR', 'BG', 'BXP', 'CHRW', 'CDNS', 'CZR', 'CPT', 'CPB', 'COF', 'CAH', 'KMX', 'CCL', 'CARR', 'CAT', 'CBOE', 'CBRE', 'CDW', 'COR', 'CNC', 'CNP', 'CF', 'CRL', 'SCHW', 'CHTR', 'CVX', 'CMG', 'CB', 'CHD', 'CI', 'CINF', 'CTAS', 'CSCO', 'C', 'CFG', 'CLX', 'CME', 'CMS', 'KO', 'CTSH', 'COIN', 'CL', 'CMCSA', 'CAG', 'COP', 'ED', 'STZ', 'CEG', 'COO', 'CPRT', 'GLW', 'CPAY', 'CTVA', 'CSGP', 'COST', 'CTRA', 'CRWD', 'CCI', 'CSX', 'CMI', 'CVS', 'DHR', 'DRI', 'DDOG', 'DVA', 'DAY', 'DECK', 'DE', 'DELL', 'DAL', 'DVN', 'DXCM', 'FANG', 'DLR', 'DG', 'DLTR', 'D', 'DPZ', 'DASH', 'DOV', 'DOW', 'DHI', 'DTE', 'DUK', 'DD', 'EMN', 'ETN', 'EBAY', 'ECL', 'EIX', 'EW', 'EA', 'ELV', 'EMR', 'ENPH', 'ETR', 'EOG', 'EPAM', 'EQT', 'EFX', 'EQIX', 'EQR', 'ERIE', 'ESS', 'EL', 'EG', 'EVRG', 'ES', 'EXC', 'EXE', 'EXPE', 'EXPD', 'EXR', 'XOM', 'FFIV', 'FDS', 'FICO', 'FAST', 'FRT', 'FDX', 'FIS', 'FITB', 'FSLR', 'FE', 'FI', 'F', 'FTNT', 'FTV', 'FOXA', 'FOX', 'BEN', 'FCX', 'GRMN', 'IT', 'GE', 'GEV', 'GEN', 'GNRC', 'GD', 'GIS', 'GM', 'GPC', 'GILD', 'GPN', 'GL', 'GDDY', 'GS', 'HAL', 'HIG', 'HAS', 'HCA', 'DOC', 'HSIC', 'HSY', 'HES', 'HPE', 'HLT', 'HOLX', 'HD', 'HON', 'HRL', 'HST', 'HWM', 'HPQ', 'HUBB', 'HUM', 'HBAN', 'HII', 'IBM', 'IEX', 'IDXX', 'ITW', 'INCY', 'IR', 'PODD', 'INTC', 'ICE', 'IFF', 'IP', 'IPG', 'INTU', 'ISRG', 'IVZ', 'INVH', 'IQV', 'IRM', 'JBHT', 'JBL', 'JKHY', 'J', 'JNJ', 'JCI', 'JPM', 'K', 'KDP', 'KEY', 'KEYS', 'KMB', 'KIM', 'KMI', 'KKR', 'KLAC', 'KHC', 'KR', 'LHX', 'LH', 'LRCX', 'LW', 'LVS', 'LDOS', 'LEN', 'LII', 'LLY', 'LIN', 'LYV', 'LKQ', 'LMT', 'L', 'LOW', 'LULU', 'LYB', 'MTB', 'MPC', 'MKTX', 'MAR', 'MMC', 'MLM', 'MAS', 'MA', 'MTCH', 'MKC', 'MCD', 'MCK', 'MDT', 'MRK', 'META', 'MET', 'MTD', 'MGM', 'MCHP', 'MU', 'MSFT', 'MAA', 'MRNA', 'MHK', 'MOH', 'TAP', 'MDLZ', 'MPWR', 'MNST', 'MCO', 'MS', 'MOS', 'MSI', 'MSCI', 'NDAQ', 'NTAP', 'NFLX', 'NEM', 'NWSA', 'NWS', 'NEE', 'NKE', 'NI', 'NDSN', 'NSC', 'NTRS', 'NOC', 'NCLH', 'NRG', 'NUE', 'NVDA', 'NVR', 'NXPI', 'ORLY', 'OXY', 'ODFL', 'OMC', 'ON', 'OKE', 'ORCL', 'OTIS', 'PCAR', 'PKG', 'PLTR', 'PANW', 'PARA', 'PH', 'PAYX', 'PAYC', 'PYPL', 'PNR', 'PEP', 'PFE', 'PCG', 'PM', 'PSX', 'PNW', 'PNC', 'POOL', 'PPG', 'PPL', 'PFG', 'PG', 'PGR', 'PLD', 'PRU', 'PEG', 'PTC', 'PSA', 'PHM', 'PWR', 'QCOM', 'DGX', 'RL', 'RJF', 'RTX', 'O', 'REG', 'REGN', 'RF', 'RSG', 'RMD', 'RVTY', 'ROK', 'ROL', 'ROP', 'ROST', 'RCL', 'SPGI', 'CRM', 'SBAC', 'SLB', 'STX', 'SRE', 'NOW', 'SHW', 'SPG', 'SWKS', 'SJM', 'SW', 'SNA', 'SOLV', 'SO', 'LUV', 'SWK', 'SBUX', 'STT', 'STLD', 'STE', 'SYK', 'SMCI', 'SYF', 'SNPS', 'SYY', 'TMUS', 'TROW', 'TTWO', 'TPR', 'TRGP', 'TGT', 'TEL', 'TDY', 'TER', 'TSLA', 'TXN', 'TPL', 'TXT', 'TMO', 'TJX', 'TKO', 'TTD', 'TSCO', 'TT', 'TDG', 'TRV', 'TRMB', 'TFC', 'TYL', 'TSN', 'USB', 'UBER', 'UDR', 'ULTA', 'UNP', 'UAL', 'UPS', 'URI', 'UNH', 'UHS', 'VLO', 'VTR', 'VLTO', 'VRSN', 'VRSK', 'VZ', 'VRTX', 'VTRS', 'VICI', 'V', 'VST', 'VMC', 'WRB', 'GWW', 'WAB', 'WBA', 'WMT', 'DIS', 'WBD', 'WM', 'WAT', 'WEC', 'WFC', 'WELL', 'WST', 'WDC', 'WY', 'WSM', 'WMB', 'WTW', 'WDAY', 'WYNN', 'XEL', 'XYL', 'YUM', 'ZBRA', 'ZBH', 'ZTS']

coins = [
    "BTC-USD",
    "ETH-USD",
    "SOL-USD",
    "BNB-USD",
    "AVAX-USD",
    "MATIC-USD",
    "LINK-USD",
    "UNI-USD",
    "ATOM-USD",
    "LDO-USD"
]



print(len(sp500_first100))
x = 4
y = 6

stop_loss_percentage = 1


                
a = 1
b = 1
c = 2
d = 3
last_revenue= 0
for str in coins:
    # Manuel başlıkları veriyoruz çünkü dosyada başlık yok
    
    columns = ["Date", "Close", "High", "Low", "Open", "Volume"]

    df = pd.read_csv(
        folder_of_data + "/" + str + "_60m_real.csv",
        names=columns,         # elle başlık ver
        header=None,           # başlık satırı yok dedik
        parse_dates=["Date"]   # Date kolonunu datetime yap
    )

    df.set_index("Date", inplace=True)
    df.columns = [col.lower() for col in df.columns]  # küçük harfe çevir
    df = df.apply(pd.to_numeric, errors="coerce")     # sayısal yap

    

    # backtest sırasında





    initial_cash = 10000
    cash = initial_cash
    position = 0  # kaç hisse var
    position_price = 0

    portfolio_values = []





    
    for i in range(35, len(df)):  # minimum 30 SMA + 14 RSI + 20 BB için data lazım
        today = df.iloc[:i+1]  # bugüne kadar olan veriler
        close_price = today['close'].iloc[-1]
        date = pd.to_datetime(today.index[-1])  #  garanti datetime olur

        signals = get_technical_signals(today)

        # STRATEJİ: 2 veya daha fazla sinyal "buy" ise al, "sell" ise sat
        # weight map
        weights = {
            "rsi": a,
            "macd": b,
            "ma_crossover": c,
            "bollinger": d,
            "volume_factor": 1
        }

        score = 0

        if signals["rsi"] == "buy":
            score += weights["rsi"]
        elif signals["rsi"] == "sell":
            score -= weights["rsi"]
        
        if signals["macd"] == "buy":
            score += weights["macd"]
        elif signals["macd"] == "sell":
            score -= weights["macd"]
        
        if signals["ma_crossover"] == "buy":
            score += weights["ma_crossover"]
        elif signals["ma_crossover"] == "sell":
            score -= weights["ma_crossover"]
        
        if signals["bollinger"] == "buy":
            score += weights["bollinger"]
        elif signals["bollinger"] == "sell":
            score -= weights["bollinger"]
        

    
        action = "hold"
        if position > 0 and close_price < position_price*(1-stop_loss_percentage):
            cash = position * close_price
            position = 0
            action = "sell"
            print(str + "STOP LOSS ACTIVATED" + date.strftime('%Y-%m-%d %H:%M'))
            

        
        if score >= x and cash > 0 :
            position = cash / close_price
            position_price = close_price
            cash = 0
            action = "buy"
            print(str + " al " + date.strftime('%Y-%m-%d %H:%M'))
        elif ((score <= -y or close_price <= position_price*0.40 or close_price >= position_price*1.80 )and position > 0):
            cash = position * close_price
            position = 0
            action = "sell"
            print(str + " sat " + date.strftime('%Y-%m-%d %H:%M'))


        portfolio_value = cash + position * close_price
        portfolio_values.append((date.strftime('%Y-%m-%d'), close_price, action, round(portfolio_value, 2)))

    # === SONUÇLAR ===

    final_value = portfolio_values[-1][3]
    print(str)
    print("\n📊 BACKTEST SONUCU")
    print(f"Başlangıç: ${initial_cash}")
    print(f"Bitiş:     ${final_value}")
    print(f"Kar:       ${round(final_value - initial_cash, 2)}")
    
    last_revenue += final_value
    
    results_file.write(f"--- {str} ---\n")
    results_file.write(f"Final Portfolio Value: ${final_value:.2f}\n")
    
    print(last_revenue )
    print("\n📅 Günlük İşlemler:")
    for entry in portfolio_values[-10:]:
        print(f"{entry[0]} | Close: {entry[1]:.2f} | Action: {entry[2]} | Portfolio: ${entry[3]}")
print(last_revenue)
starting_value = len(top_20_sp500_mid2023)*10000
print(starting_value)
# results.txt'e yaz
results_file.write(f"Weights: RSI={a}, MACD={b}, MA_CROSS={c}, BOLL={d}\n")
results_file.write(f"Thresholds: BUY≥{x}, SELL≤{y}\n")
results_file.write(f"TOTAL PORTFOLIO VALUE: ${last_revenue:.2f}\n")
results_file.write("="*50 + "\n\n")

# en iyi 5 sonucu takip et
top_results.append((last_revenue, a, b, c, d, x, y))
top_results = sorted(top_results, reverse=True)[:5]
results_file.close()

with open("top_5.txt", "w", encoding="utf-8") as top_file:
    top_file.write("🏆 TOP 5 COMBINATIONS BY TOTAL PORTFOLIO VALUE\n")
    top_file.write("="*50 + "\n")
    for rank, (value, a, b, c, d, x, y) in enumerate(top_results, start=1):
        top_file.write(
            f"{rank}. TOTAL PORTFOLIO: ${value:.2f} | Weights: RSI={a}, MACD={b}, CROSS={c}, BOLL={d} | BUY≥{x}, SELL≤{y}\n"
        )


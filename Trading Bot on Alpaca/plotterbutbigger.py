import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# CSV dosyasını oku
columns = ["Date", "Close", "High", "Low", "Open", "Volume"]
df = pd.read_csv("AAPL_60m_real.csv", names=columns, header=None, parse_dates=["Date"])
df.set_index("Date", inplace=True)
df = df.apply(pd.to_numeric, errors="coerce")

# İşlem zamanları
trades = [
    ("2022-08-22 13:30", "buy"),
    ("2023-11-10 15:30", "sell"),
    ("2023-12-01 18:30", "buy"),
    ("2024-05-20 13:30", "sell"),
    ("2024-05-23 17:30", "buy"),
    ("2024-06-17 16:30", "sell"),
    ("2024-06-26 14:30", "buy"),
    ("2024-07-10 13:30", "sell"),
    ("2024-07-12 17:30", "buy"),
    ("2024-12-09 14:30", "sell"),
    ("2024-12-16 16:30", "buy"),
    ("2025-02-20 15:30", "sell"),
    ("2025-03-04 15:30", "buy"),
]

# En yakın zamanları bul
buy_dates = [pd.to_datetime(t[0]) for t in trades if t[1] == "buy"]
sell_dates = [pd.to_datetime(t[0]) for t in trades if t[1] == "sell"]

def find_nearest_rows(dates):
    indices = []
    for target_date in dates:
        deltas = (df.index - pd.Timestamp(target_date))
        seconds = np.abs(deltas / pd.Timedelta(seconds=1))  # saniyeye çevirme
        nearest_index = seconds.argmin()
        indices.append(df.index[nearest_index])
    return df.loc[indices]


nearest_buys = find_nearest_rows(buy_dates)
nearest_sells = find_nearest_rows(sell_dates)

# Plot
plt.figure(figsize=(14, 6))
plt.plot(df["Close"], label="Close Price", color="gray")
plt.scatter(nearest_buys.index, nearest_buys["Close"], marker="^", color="green", s=100, label="Buy")
plt.scatter(nearest_sells.index, nearest_sells["Close"], marker="v", color="red", s=100, label="Sell")
plt.title("AAPL - Buy/Sell Points")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

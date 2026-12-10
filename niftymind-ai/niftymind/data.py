import pandas as pd
import yfinance as yf

def fetch_history(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    data=yf.download(symbol,period=period,interval=interval,auto_adjust=True,progress=False,threads=False,prepost=False)
    if data is None or data.empty: return pd.DataFrame()
    if isinstance(data.columns,pd.MultiIndex):
        first=data.columns.get_level_values(0); last=data.columns.get_level_values(-1)
        data.columns=first if "Close" in first else last if "Close" in last else data.columns
    required=["Open","High","Low","Close","Volume"]
    if not all(c in data.columns for c in required): return pd.DataFrame()
    data=data[required].copy()
    for c in required: data[c]=pd.to_numeric(data[c],errors="coerce")
    return data.dropna(subset=["Open","High","Low","Close"]).loc[lambda x:~x.index.duplicated(keep="last")].sort_index()

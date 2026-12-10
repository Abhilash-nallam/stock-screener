import pandas as pd
from niftymind.indicators import add_indicators, classify_trend

def sample():
    idx=pd.date_range("2025-01-01",periods=100,freq="B")
    close=pd.Series(range(100,200),index=idx,dtype=float)
    return pd.DataFrame({"Open":close-.5,"High":close+1,"Low":close-1,"Close":close,"Volume":10000},index=idx)

def test_indicators_are_created():
    out=add_indicators(sample())
    for name in ["EMA20","EMA50","RSI","MACD","MACD_SIGNAL","ATR","VWAP"]:
        assert name in out.columns
    assert out.iloc[-1]["RSI"] > 50

def test_trend_returns_valid_label():
    out=classify_trend(add_indicators(sample()))
    assert out["label"] in {"Bullish","Bearish","Sideways / mixed","Insufficient data"}
    assert -5 <= out["score"] <= 5

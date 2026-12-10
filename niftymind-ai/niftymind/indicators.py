import numpy as np
import pandas as pd

def add_indicators(source: pd.DataFrame, intraday: bool=False) -> pd.DataFrame:
    if source is None or source.empty: return pd.DataFrame()
    df=source.copy(); c=df.Close; h=df.High; l=df.Low; v=df.Volume.fillna(0)
    df["EMA20"]=c.ewm(span=20,adjust=False).mean(); df["EMA50"]=c.ewm(span=50,adjust=False).mean()
    delta=c.diff(); gain=delta.clip(lower=0); loss=-delta.clip(upper=0)
    ag=gain.ewm(alpha=1/14,min_periods=14,adjust=False).mean(); al=loss.ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    rs=ag/al.replace(0,np.nan); df["RSI"]=100-100/(1+rs)
    df.loc[(al==0)&(ag>0),"RSI"]=100; df.loc[(al==0)&(ag==0),"RSI"]=50
    e12=c.ewm(span=12,adjust=False).mean(); e26=c.ewm(span=26,adjust=False).mean()
    df["MACD"]=e12-e26; df["MACD_SIGNAL"]=df.MACD.ewm(span=9,adjust=False).mean()
    pc=c.shift(1); tr=pd.concat([(h-l),(h-pc).abs(),(l-pc).abs()],axis=1).max(axis=1)
    df["ATR"]=tr.ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    tp=(h+l+c)/3
    if intraday:
        dates=pd.Series(df.index.date,index=df.index); pv=(tp*v).groupby(dates).cumsum(); vv=v.groupby(dates).cumsum().replace(0,np.nan)
        df["VWAP"]=pv/vv
    else:
        pv=tp*v; df["VWAP"]=pv.rolling(20,min_periods=1).sum()/v.rolling(20,min_periods=1).sum().replace(0,np.nan)
    return df.replace([np.inf,-np.inf],np.nan)

def classify_trend(df: pd.DataFrame) -> dict:
    if df is None or len(df)<5: return {"label":"Insufficient data","score":0,"summary":"Not enough candles.","evidence":[]}
    x=df.iloc[-1]; score=0; evidence=[]
    checks=[
        (x.Close>x.EMA20 if pd.notna(x.EMA20) else None,"Price above EMA 20.","Price below EMA 20.","EMA 20 unavailable."),
        (x.EMA20>x.EMA50 if pd.notna(x.EMA50) else None,"EMA 20 above EMA 50.","EMA 20 below EMA 50.","EMA alignment unavailable."),
        (x.MACD>x.MACD_SIGNAL if pd.notna(x.MACD) and pd.notna(x.MACD_SIGNAL) else None,"MACD above signal.","MACD below signal.","MACD unavailable."),
        (x.RSI>=50 if pd.notna(x.RSI) else None,f"RSI {x.RSI:.1f} at/above 50.",f"RSI {x.RSI:.1f} below 50.","RSI unavailable."),
        (x.Close>x.VWAP if pd.notna(x.VWAP) else None,"Price above VWAP / proxy.","Price below VWAP / proxy.","VWAP unavailable.")
    ]
    for condition,pos,neg,neutral in checks:
        if condition is True: score+=1; evidence.append({"positive":True,"negative":False,"text":pos})
        elif condition is False: score-=1; evidence.append({"positive":False,"negative":True,"text":neg})
        else: evidence.append({"positive":False,"negative":False,"text":neutral})
    label="Bullish" if score>=3 else "Bearish" if score<=-3 else "Sideways / mixed"
    summary=f"{label} technical alignment ({score:+d}/5). This is an indicator snapshot, not a forecast."
    return {"label":label,"score":score,"summary":summary,"evidence":evidence}

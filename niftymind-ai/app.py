import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from niftymind.data import fetch_history
from niftymind.indicators import add_indicators, classify_trend
from niftymind.universe import INDEXES, WATCHLISTS, STOCKS

st.set_page_config(page_title="NiftyMind AI", page_icon="📈", layout="wide")
st.markdown("""<style>.block-container{padding-top:1.4rem}.metric-card{border:1px solid #333;border-radius:12px;padding:12px}</style>""", unsafe_allow_html=True)
st.title("📈 NiftyMind AI")
st.caption("Indian market intelligence · Technical analysis · Paper analysis only")

@st.cache_data(ttl=300, show_spinner=False)
def load(symbol, period, interval):
    return fetch_history(symbol, period, interval)

with st.sidebar:
    st.header("Market controls")
    group=st.selectbox("Universe",list(WATCHLISTS))
    choices=WATCHLISTS[group]
    label=st.selectbox("Instrument",list(choices))
    symbol=choices[label]
    timeframe=st.radio("Timeframe",["Daily","5-minute intraday"])
    interval="1d" if timeframe=="Daily" else "5m"
    period="6mo" if interval=="1d" else "5d"
    st.divider()
    scan_group=st.selectbox("Scanner universe",list(STOCKS))
    scan_names=list(STOCKS[scan_group])
    selected=st.multiselect("Stocks to scan (max 15)",scan_names,default=scan_names[:8])
    scan=st.button("🔎 Run stock scan",use_container_width=True)
    if st.button("↻ Refresh cached data",use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("Yahoo Finance is an unofficial, potentially delayed data source.")

def chart(df,title):
    d=df.tail(180)
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True,vertical_spacing=.04,row_heights=[.75,.25])
    fig.add_trace(go.Candlestick(x=d.index,open=d.Open,high=d.High,low=d.Low,close=d.Close,name="Price"),row=1,col=1)
    for col,name in [("EMA20","EMA 20"),("EMA50","EMA 50"),("VWAP","VWAP / daily proxy")]:
        fig.add_trace(go.Scatter(x=d.index,y=d[col],name=name),row=1,col=1)
    fig.add_trace(go.Bar(x=d.index,y=d.Volume,name="Volume"),row=2,col=1)
    fig.update_layout(title=title,height=620,xaxis_rangeslider_visible=False,margin=dict(l=10,r=10,t=60,b=10))
    return fig

tabs=st.tabs(["📊 Market dashboard","🔍 Stock scanner","📘 Indicator guide"])
with tabs[0]:
    st.subheader("Market overview")
    cols=st.columns(3)
    for col,(name,ticker) in zip(cols,INDEXES.items()):
        with col:
            try:
                x=add_indicators(load(ticker,"3mo","1d"))
                if x.empty: col.metric(name,"Unavailable")
                else:
                    last=x.iloc[-1]; prev=x.iloc[-2]
                    col.metric(name,f"{last.Close:,.2f}",f"{(last.Close/prev.Close-1)*100:+.2f}%")
                    col.caption(classify_trend(x)["label"])
            except Exception: col.metric(name,"Unavailable")
    st.divider()
    try:
        raw=load(symbol,period,interval)
        df=add_indicators(raw,intraday=interval=="5m")
        if df.empty or len(df)<5: st.warning("Not enough candles returned. Try another instrument or daily timeframe.")
        else:
            result=classify_trend(df); last=df.iloc[-1]
            a,b,c,d=st.columns(4)
            a.metric("Latest close",f"{last.Close:,.2f}")
            b.metric("Trend",result["label"])
            c.metric("RSI 14",f"{last.RSI:.1f}" if pd.notna(last.RSI) else "—")
            d.metric("Score",f'{result["score"]:+d}/5')
            st.info(result["summary"])
            with st.expander("Evidence behind this classification",expanded=True):
                for e in result["evidence"]:
                    st.write(("🟢 " if e["positive"] else "🔴 " if e["negative"] else "⚪ ")+e["text"])
            st.plotly_chart(chart(df,f"{label} · {timeframe}"),use_container_width=True)
            st.dataframe(pd.DataFrame({"Indicator":["EMA20","EMA50","RSI14","MACD","MACD signal","ATR14","VWAP / proxy"],"Value":[last.EMA20,last.EMA50,last.RSI,last.MACD,last.MACD_SIGNAL,last.ATR,last.VWAP]}).round(3),hide_index=True,use_container_width=True)
            st.caption(f"Last candle: {df.index[-1]}")
    except Exception as exc:
        st.error("Market data could not be loaded. The free provider may be unavailable or rate-limited.")
        st.caption(str(exc)[:250])
with tabs[1]:
    st.subheader("Technical stock scanner")
    st.caption("Scans up to 15 selected stocks using EMA, RSI, MACD and VWAP alignment.")
    if scan:
        if not selected: st.warning("Select at least one stock.")
        elif len(selected)>15: st.warning("Maximum 15 stocks per scan.")
        else:
            rows=[]; bar=st.progress(0)
            for i,name in enumerate(selected):
                ticker=STOCKS[scan_group][name]
                try:
                    x=add_indicators(load(ticker,"6mo","1d"))
                    if len(x)<55: rows.append({"Stock":name,"Symbol":ticker,"Trend":"Insufficient data","Score":None,"Close":None,"RSI":None})
                    else:
                        r=classify_trend(x); z=x.iloc[-1]
                        rows.append({"Stock":name,"Symbol":ticker,"Trend":r["label"],"Score":r["score"],"Close":round(float(z.Close),2),"RSI":round(float(z.RSI),1) if pd.notna(z.RSI) else None,"Evidence":r["summary"]})
                except Exception as e: rows.append({"Stock":name,"Symbol":ticker,"Trend":"Unavailable","Score":None,"Close":None,"RSI":None,"Evidence":str(e)[:100]})
                bar.progress((i+1)/len(selected))
            out=pd.DataFrame(rows); st.dataframe(out,hide_index=True,use_container_width=True)
            st.download_button("Download CSV",out.to_csv(index=False),"niftymind_scan.csv","text/csv")
    else: st.info("Choose stocks in the sidebar and click Run stock scan.")
with tabs[2]:
    st.markdown("""### Indicator guide
- **EMA 20 / 50:** short- and medium-term trend alignment.
- **RSI 14:** momentum oscillator from 0–100; 50 is a common momentum reference.
- **MACD:** moving-average momentum; compare MACD with its signal line.
- **VWAP:** intraday volume-weighted average; resets each session.
- **ATR 14:** recent volatility range, not a directional forecast.

Daily candles do not have a true session VWAP; NiftyMind displays a rolling 20-session volume-weighted price proxy instead.

### Signal score
Five checks score +1 or -1: close vs EMA20, EMA20 vs EMA50, MACD vs signal, RSI vs 50, and close vs VWAP/proxy. Score ≥ +3 is labelled Bullish; score ≤ -3 Bearish; otherwise Sideways / mixed. These are rule-based labels, not calibrated probabilities.

### Data and safety
Yahoo Finance via yfinance is unofficial and may be delayed, incomplete or throttled. Verify quotes with your broker. Phase 1 is paper analysis only: no broker connection, options chain, order placement or investment advice.
""")
st.divider()
st.caption("NiftyMind AI · Phase 1 · Paper analysis only · Not investment advice")

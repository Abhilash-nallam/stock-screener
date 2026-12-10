import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from niftymind.groww_client import GrowwClient, GrowwAPIError
from niftymind.orderflow import depth_frame, depth_metrics, footprint_status
from niftymind.options import normalize_chain
from niftymind.paper import open_paper_trade, mark_to_market

st.set_page_config(page_title="NiftyMind AI", page_icon="📈", layout="wide")
st.title("📈 NiftyMind AI")
st.caption("Groww market data · Order-flow observation · Options Greeks · Paper trading only")

def get_token():
    try:
        return st.secrets.get("GROWW_ACCESS_TOKEN", "")
    except Exception:
        return ""

token = get_token()
if token:
    client = GrowwClient(token)
    st.sidebar.success("Groww credentials configured")
else:
    client = None
    st.sidebar.warning("Groww API not connected")
    st.sidebar.markdown("Add `GROWW_ACCESS_TOKEN` under Streamlit Cloud → App settings → Secrets after subscribing to Groww Trading API.")
st.sidebar.caption("No broker order placement is implemented. This app is paper-only.")

tab_market, tab_flow, tab_options, tab_paper = st.tabs([
    "📊 Market overview", "🧭 Order Flow", "🧮 Options Greeks", "📝 Paper Trading"
])

with tab_market:
    st.subheader("Live market snapshot")
    st.caption("Quotes are fetched from Groww when you press Refresh. Values are not streamed continuously in this first connector release.")
    symbol = st.selectbox("Index / instrument", ["NIFTY", "BANKNIFTY"])
    if st.button("↻ Refresh market quote", key="quote_refresh", disabled=client is None):
        try:
            quote = client.quote(symbol, "CASH")
            st.session_state["last_quote"] = quote
            st.session_state["last_quote_symbol"] = symbol
        except GrowwAPIError as exc:
            st.error(str(exc))
    quote = st.session_state.get("last_quote") if st.session_state.get("last_quote_symbol") == symbol else None
    if quote:
        ltp = quote.get("last_price")
        a,b,c,d = st.columns(4)
        a.metric("Last traded price", f"₹{float(ltp):,.2f}" if ltp is not None else "—")
        b.metric("Day change", f"{float(quote.get('day_change_perc') or 0):+.2f}%")
        c.metric("Traded volume", f"{int(quote.get('volume') or 0):,}")
        d.metric("Open interest", f"{int(quote.get('open_interest') or 0):,}")
        st.caption(f"Last trade time (provider): {quote.get('last_trade_time', 'Not supplied')}")
    elif not client:
        st.info("The dashboard is ready, but live values remain disabled until a Groww API subscription and access token are configured.")
    else:
        st.info("Press Refresh market quote to request the latest Groww snapshot.")

with tab_flow:
    st.subheader("Order Flow Intelligence")
    st.warning("Market depth is resting liquidity, not executed buyer/seller volume. Do not interpret it as true footprint Delta.")
    q = st.session_state.get("last_quote")
    if q:
        metrics = depth_metrics(q)
        a,b,c = st.columns(3)
        a.metric("Total bid quantity", f"{metrics['buy_qty']:,.0f}")
        b.metric("Total ask quantity", f"{metrics['sell_qty']:,.0f}")
        c.metric("Depth imbalance", f"{metrics['imbalance_pct']:+.1f}%" if metrics["imbalance_pct"] is not None else "—")
        st.write("**Liquidity observation:**", metrics["label"])
        ladder = depth_frame(q.get("depth"))
        if not ladder.empty:
            st.dataframe(ladder, use_container_width=True, hide_index=True)
            chart = px.bar(ladder, x="Price", y="Quantity", color="Side", orientation="v", title="Groww market depth snapshot")
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.info("No depth levels were returned in the last quote.")
    else:
        st.info("Fetch a market quote in Market overview to inspect its depth snapshot.")
    st.divider()
    st.subheader("Footprint / Volume Delta / CVD")
    st.info(footprint_status())
    st.caption("This version deliberately does not estimate executed buy/sell volume from OHLCV or order-book quantities.")

with tab_options:
    st.subheader("Options Chain & Greeks")
    underlying = st.selectbox("Underlying", ["NIFTY", "BANKNIFTY"], key="opt_underlying")
    if client:
        if st.button("Load available expiries", key="expiry_load"):
            try:
                st.session_state["expiries"] = client.expiries(underlying)
                st.session_state["expiry_underlying"] = underlying
            except GrowwAPIError as exc:
                st.error(str(exc))
    expiries = st.session_state.get("expiries", []) if st.session_state.get("expiry_underlying") == underlying else []
    if expiries:
        expiry = st.selectbox("Expiry date", expiries)
        if st.button("Fetch option chain", disabled=client is None):
            try:
                payload = client.option_chain(underlying, expiry)
                st.session_state["option_chain"] = payload
                st.session_state["option_chain_key"] = (underlying, expiry)
            except GrowwAPIError as exc:
                st.error(str(exc))
        payload = st.session_state.get("option_chain")
        if payload and st.session_state.get("option_chain_key") == (underlying, expiry):
            st.metric("Underlying LTP", f"₹{float(payload.get('underlying_ltp') or 0):,.2f}")
            frame = normalize_chain(payload)
            if not frame.empty:
                st.dataframe(frame, use_container_width=True, hide_index=True)
                st.download_button("Download option chain CSV", frame.to_csv(index=False), f"{underlying}_{expiry}_chain.csv", "text/csv")
                selected_type = st.radio("Show side", ["Both", "CE", "PE"], horizontal=True)
                view = frame if selected_type == "Both" else frame[frame["Type"] == selected_type]
                st.plotly_chart(px.scatter(view, x="Strike", y="Delta", color="Type", size="Volume", hover_data=["LTP","OI","Gamma","Theta","Vega","IV"], title="Strike-wise Delta"), use_container_width=True)
            else:
                st.warning("Groww returned no option strikes for this expiry.")
    else:
        st.info("Load expiries to select a contract date. This requires an active Groww data subscription.")
    st.caption("Greeks are provider values. Delta is option-price sensitivity to a ₹1 move in the underlying; Theta and Vega are model sensitivities, not guaranteed outcomes.")

with tab_paper:
    st.subheader("Paper Trading Simulator")
    st.caption("Simulated trades only. No orders are sent to Groww.")
    if "paper_trades" not in st.session_state:
        st.session_state["paper_trades"] = []
    with st.form("paper_open_form"):
        symbol = st.text_input("Instrument / option symbol", "NIFTY")
        side = st.selectbox("Side", ["BUY", "SELL"])
        entry = st.number_input("Entry premium / price", min_value=0.05, value=100.0, step=0.05)
        qty = st.number_input("Quantity (units)", min_value=1, value=1, step=1)
        stop = st.number_input("Stop-loss (optional; 0 = none)", min_value=0.0, value=0.0)
        target = st.number_input("Target (optional; 0 = none)", min_value=0.0, value=0.0)
        submit = st.form_submit_button("Open paper position")
    if submit:
        trade = open_paper_trade(symbol, side, entry, qty, stop or None, target or None)
        trade["id"] = len(st.session_state["paper_trades"]) + 1
        st.session_state["paper_trades"].append(trade)
        st.success("Paper position recorded.")
    if st.session_state["paper_trades"]:
        st.dataframe(pd.DataFrame(st.session_state["paper_trades"]), use_container_width=True, hide_index=True)
        st.subheader("Mark-to-market calculator")
        open_ids = [i for i,t in enumerate(st.session_state["paper_trades"]) if t["status"] == "OPEN"]
        if open_ids:
            idx = st.selectbox("Position", open_ids, format_func=lambda i: f"#{st.session_state['paper_trades'][i]['id']} · {st.session_state['paper_trades'][i]['symbol']}")
            mark = st.number_input("Current / exit price", min_value=0.0, value=float(st.session_state["paper_trades"][idx]["entry"]), step=0.05)
            st.metric("Gross simulated P&L", f"₹{mark_to_market(st.session_state['paper_trades'][idx], mark):,.2f}")
            st.caption("Excludes brokerage, taxes, slippage and option lot-size conversion. This is not a broker ledger.")
    else:
        st.info("No paper positions yet. Create a simulated position above.")

st.divider()
st.caption("Educational analysis only. Market data requires an active Groww Trading API plan. Never treat liquidity imbalance or option Greeks as a standalone trade signal.")

"""Local Streamlit-session paper trading only. No broker order methods."""
from datetime import datetime, timezone
import pandas as pd

def open_paper_trade(symbol, side, entry, quantity, stop=None, target=None):
    if side not in ("BUY", "SELL"):
        raise ValueError("Side must be BUY or SELL.")
    if float(entry) <= 0 or int(quantity) <= 0:
        raise ValueError("Entry and quantity must be positive.")
    return {
        "opened_at": datetime.now(timezone.utc).isoformat(),
        "symbol": str(symbol), "side": side, "entry": float(entry),
        "quantity": int(quantity), "stop": stop, "target": target,
        "status": "OPEN",
    }

def mark_to_market(trade, ltp):
    move = float(ltp) - trade["entry"]
    pnl = move * trade["quantity"] * (1 if trade["side"] == "BUY" else -1)
    return round(pnl, 2)

def trades_frame(trades):
    return pd.DataFrame(trades or [])

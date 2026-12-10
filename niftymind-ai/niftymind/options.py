"""Normalize Groww option-chain payloads for display and analysis."""
import pandas as pd

def normalize_chain(payload):
    rows = []
    for strike, sides in (payload or {}).get("strikes", {}).items():
        for option_type in ("CE", "PE"):
            item = (sides or {}).get(option_type)
            if not item:
                continue
            greeks = item.get("greeks") or {}
            rows.append({
                "Strike": float(strike), "Type": option_type,
                "Symbol": item.get("trading_symbol", ""),
                "LTP": item.get("ltp"), "OI": item.get("open_interest"),
                "Volume": item.get("volume"),
                "Delta": greeks.get("delta"), "Gamma": greeks.get("gamma"),
                "Theta": greeks.get("theta"), "Vega": greeks.get("vega"),
                "IV": greeks.get("iv"),
            })
    frame = pd.DataFrame(rows)
    if not frame.empty:
        for col in ("LTP","OI","Volume","Delta","Gamma","Theta","Vega","IV"):
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame

def delta_exposure(option_delta, quantity, lot_size):
    """Approximate underlying-equivalent exposure; quantity is number of lots."""
    return float(option_delta) * int(quantity) * int(lot_size)

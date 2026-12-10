"""Order-book analytics. These are liquidity metrics, NOT executed trade delta."""
import pandas as pd

def depth_frame(depth):
    rows = []
    for side in ("buy", "sell"):
        for level in (depth or {}).get(side, []) or []:
            rows.append({
                "Side": side.upper(),
                "Price": level.get("price"),
                "Quantity": level.get("quantity", 0),
            })
    frame = pd.DataFrame(rows)
    if not frame.empty:
        frame["Price"] = pd.to_numeric(frame["Price"], errors="coerce")
        frame["Quantity"] = pd.to_numeric(frame["Quantity"], errors="coerce").fillna(0)
        frame = frame.dropna(subset=["Price"]).sort_values("Price", ascending=False)
    return frame

def depth_metrics(quote):
    buy = float(quote.get("total_buy_quantity") or sum(
        float(x.get("quantity") or 0) for x in (quote.get("depth") or {}).get("buy", [])
    ))
    sell = float(quote.get("total_sell_quantity") or sum(
        float(x.get("quantity") or 0) for x in (quote.get("depth") or {}).get("sell", [])
    ))
    total = buy + sell
    return {
        "buy_qty": buy, "sell_qty": sell,
        "imbalance_pct": ((buy - sell) / total * 100) if total else None,
        "label": "Bid-side liquidity higher" if buy > sell else "Ask-side liquidity higher" if sell > buy else "Balanced / unavailable",
    }

def footprint_status():
    return (
        "Unavailable: Groww quote/depth snapshots expose resting bid/ask liquidity, "
        "not a trade-by-trade aggressor-side tape. True bid/ask footprint, executed "
        "volume delta and CVD are disabled until a supported trade-level feed is verified."
    )

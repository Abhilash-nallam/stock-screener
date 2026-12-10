# NiftyMind AI — Groww integration (paper-only)

This application is hosted on Streamlit Community Cloud and lives in the `niftymind-ai/` subdirectory. Work is isolated to the `NifityMind` branch; do not merge into the repository's production/default branch without review.

## Current implementation
- Read-only Groww REST connector for quote snapshots and option chains / Greeks.
- Order-book depth imbalance and bid/ask ladder, explicitly labelled as resting liquidity.
- Option chain table with Delta, Gamma, Theta, Vega, IV, LTP, OI and volume.
- Session-based paper position simulator; no order-placement code or broker execution.
- Tests for depth calculations, options normalization and paper P&L.
- Footprint / executed Volume Delta / CVD are explicitly unavailable until a verified trade-level aggressor-side feed is available. They are not fabricated from candle volume or market depth.

## Groww API access
Groww's current API documentation says live data and option chain access require an active Trading API subscription. This user has not subscribed yet, so the live panels remain disconnected until credentials are supplied.

1. Subscribe only if you accept Groww's current API fee.
2. Generate an access token in Groww Trading APIs.
3. In Streamlit Cloud, open App settings → Secrets and add:

```toml
GROWW_ACCESS_TOKEN = "your_access_token"
```

4. Save and reboot the app. Never commit tokens, API keys, or secrets to GitHub.
5. Access tokens expire daily (Groww documentation states 6:00 AM); renew the token in Streamlit Secrets when required.

## Deployment
- Repository: `Abhilash-nallam/stock-screener`
- Branch: `NifityMind`
- Main file: `niftymind-ai/app.py`
- Python: 3.11 or 3.12
- Requirements: `niftymind-ai/requirements.txt`

## Verification
Run `python -m unittest discover -s niftymind-ai/tests` in CI. Also verify Streamlit import and app startup. Live API verification cannot pass until an active Groww subscription and valid token are provided.

## Important limitations
- This release uses REST snapshots on button click; it is not a continuous WebSocket streaming dashboard.
- Market-depth imbalance measures displayed resting liquidity, not actual buyer-initiated versus seller-initiated trades.
- No live or paper recommendation is a guarantee of profit.
- Paper simulator state is held in the Streamlit session and is not a permanent trade journal.
- No broker order methods are imported or called.

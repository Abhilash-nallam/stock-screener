# NiftyMind AI — Phase 1

Cloud-hosted Indian-market technical-analysis dashboard. The existing stock-screener root app is not modified; this project lives in `niftymind-ai/`.

## Features
- Nifty 50, Bank Nifty and Nifty IT overview
- Daily and 5-minute charts
- EMA 20/50, RSI 14, MACD, ATR and VWAP
- Bullish / bearish / sideways technical classification with evidence
- Selected Nifty 50 and banking-stock scanner (up to 15 per run), CSV export
- No broker integration or order execution; paper analysis only

## Deploy on Streamlit Community Cloud
1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Create app using repository `Abhilash-nallam/stock-screener`.
3. Select branch `NifityMind`.
4. Set Main file path to `niftymind-ai/app.py`.
5. Advanced settings: Python 3.11 or 3.12. Deploy.

Streamlit reads dependencies from `niftymind-ai/requirements.txt` when the app is deployed from a subdirectory. No API keys are required for Phase 1.

## GitHub cloud checks
The repository workflow runs syntax checks and indicator unit tests for changes under this folder. GitHub Actions is CI, not an always-on hosting service.

## Data limitations and safety
Data comes from Yahoo Finance via yfinance, an unofficial feed that may be delayed, incomplete or throttled. Verify prices in your broker before making decisions. Daily VWAP is a rolling 20-session volume-weighted proxy, not true session VWAP. The app is educational, not investment advice. No option-chain/OI data or live order execution is included.

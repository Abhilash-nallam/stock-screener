"""Read-only Groww market-data client. Never exposes order-placement methods."""
from datetime import datetime, timedelta
from urllib.parse import quote
import requests

BASE = "https://api.groww.in/v1"

class GrowwAPIError(RuntimeError):
    pass

class GrowwClient:
    def __init__(self, access_token: str):
        if not access_token:
            raise GrowwAPIError("Groww access token is not configured.")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
            "X-API-VERSION": "1.0",
        })

    def _get(self, path, params=None):
        try:
            response = self.session.get(f"{BASE}{path}", params=params, timeout=12)
            response.raise_for_status()
            body = response.json()
        except requests.RequestException as exc:
            raise GrowwAPIError(f"Groww request failed: {exc}") from exc
        except ValueError as exc:
            raise GrowwAPIError("Groww returned an unreadable response.") from exc
        if body.get("status") == "FAILURE":
            raise GrowwAPIError(str(body.get("error", "Groww API returned FAILURE")))
        return body.get("payload", body)

    def quote(self, symbol="NIFTY", segment="CASH"):
        return self._get("/live-data/quote", {
            "exchange": "NSE", "segment": segment, "trading_symbol": symbol
        })

    def option_chain(self, underlying, expiry_date):
        return self._get(
            f"/option-chain/exchange/NSE/underlying/{quote(underlying, safe='')}",
            {"expiry_date": expiry_date},
        )

    def expiries(self, underlying):
        return self._get("/historical/expiries", {
            "exchange": "NSE", "underlying_symbol": underlying
        }).get("expiries", [])

    def candles(self, groww_symbol, start_time, end_time, interval="5minute", segment="CASH"):
        return self._get("/historical/candles", {
            "exchange": "NSE", "segment": segment, "groww_symbol": groww_symbol,
            "start_time": start_time, "end_time": end_time, "candle_interval": interval,
        }).get("candles", [])

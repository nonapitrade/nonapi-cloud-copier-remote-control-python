"""Add a trading account (MT5 by default).

Run with python trading_account/add_trading_account.py
Requires Python 3.9+. Fill in the settings below before running.
"""

import json
import sys
from pathlib import Path

script_path = Path(__file__)
script_path = script_path.resolve()
helper_directory = str(script_path.parents[1])
sys.path.insert(0, helper_directory)
from _remote_control import RemoteControlError, run_with_session


# Copier login settings
LOGIN_URL = "https://copier.example.com:443"  # replace with your cloud copier url
LOGIN_ACCOUNT_ID = ""  # your Cloud Copier user account ID for sign-in
LOGIN_PASSWORD = ""  # your Cloud Copier user account password
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
TRADING_ACCOUNT = "60072671"  # replace with your trading account name or number
PLATFORM = "MT5"  # cTrader, DxTrade, MatchTrader, MT4, MT5, TradeLocker, Tradovate
BROKER_SERVER = "Broker-Demo"  # broker server name, required for MT4/MT5
BROKER_USERNAME = ""  # broker sign-in username, required for platforms other than MT4/MT5
BROKER_LOGIN_URL = ""  # broker HTTPS login URL, required for DxTrade/MatchTrader (separate from LOGIN_URL above)
BROKER_URL = ""  # optional broker URL for TradeLocker
BROKER_ID = ""  # broker ID for TradeLocker
SYMBOLS = ""  # contract list, required for Tradovate
BROKER_PASSWORD = ""  # input your broker trading account password
TRADING_ACCOUNT_TYPE = "demo"  # replace with your trading account type (demo or live)
# DxTrade: TRADING_ACCOUNT must match the current chart account code (accountCode).
# MatchTrader: TRADING_ACCOUNT is the broker trading account ID.
# Both use BROKER_USERNAME and BROKER_LOGIN_URL; their display server is derived from login_url.


def main(client):
    if not BROKER_PASSWORD:
        raise RemoteControlError("Set BROKER_PASSWORD in this script.")

    payload = {
        "platform": PLATFORM,
        "name": TRADING_ACCOUNT,
        "password": BROKER_PASSWORD,
        "type": TRADING_ACCOUNT_TYPE,
    }
    if PLATFORM in ("DxTrade", "MatchTrader"):
        if not BROKER_USERNAME or not BROKER_LOGIN_URL:
            raise RemoteControlError("Set BROKER_USERNAME and BROKER_LOGIN_URL for DxTrade/MatchTrader.")
        payload.update(username=BROKER_USERNAME, login_url=BROKER_LOGIN_URL)
    else:
        payload["server"] = BROKER_SERVER
        if PLATFORM not in ("MT4", "MT5"):
            payload["username"] = BROKER_USERNAME
        if PLATFORM == "TradeLocker":
            payload.update(url=BROKER_URL, brokerId=BROKER_ID)
        elif PLATFORM == "Tradovate":
            payload["symbols"] = SYMBOLS
    result = client.request("add_trading_account", payload)
    formatted_result = json.dumps(result, indent=2, ensure_ascii=False)
    print(formatted_result)


if __name__ == "__main__":
    exit_code = run_with_session(
        main,
        server_address=LOGIN_URL,
        account_id=LOGIN_ACCOUNT_ID,
        password=LOGIN_PASSWORD,
        access_token=REMOTE_CONTROL_TOKEN,
    )
    sys.exit(exit_code)

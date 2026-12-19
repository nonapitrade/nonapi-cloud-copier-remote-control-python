"""Edit a trading account without changing its platform or account login/name.

Run with python trading_account/edit_trading_account.py
Requires Python 3.9+. Fill in the settings below before running.
"""

import json
import sys
from pathlib import Path

script_path = Path(__file__)
script_path = script_path.resolve()
helper_directory = str(script_path.parents[1])
sys.path.insert(0, helper_directory)
from _remote_control import run_with_session


# Copier login settings
LOGIN_URL = "https://copier.example.com:443"  # replace with your cloud copier url
LOGIN_ACCOUNT_ID = ""  # your Cloud Copier user account ID for sign-in
LOGIN_PASSWORD = ""  # your Cloud Copier user account password
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
TRADING_ACCOUNT_ID = "replace-with-trading-account-id"  # replace with the trading account ID from query_all_trading_accounts.py
SETTINGS = {"server": "Broker-Demo", "type": "demo"}  # replace with the trading account settings you want to change
# Editable settings: username, password, server, login_url, url, brokerId, type, symbols, enabled.
# DxTrade/MatchTrader example: SETTINGS = {"login_url": "https://broker.example/"}
# Their server name is derived from login_url. The url field is for TradeLocker.
# Omitted settings and an empty password keep their saved values.
# The platform, account login/name, and account ID cannot be changed.


def main(client):
    payload = {**SETTINGS, "id": TRADING_ACCOUNT_ID}
    result = client.request("edit_trading_account", payload)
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

"""Add an MT5 trading account.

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
PLATFORM = "MT5"  # replace with your trading platform
BROKER_SERVER = "Broker-Demo"  # replace with your broker server name
BROKER_PASSWORD = ""  # input your broker trading account password
TRADING_ACCOUNT_TYPE = "demo"  # replace with your trading account type (demo or live)


def main(client):
    if not BROKER_PASSWORD:
        raise RemoteControlError("Set BROKER_PASSWORD in this script.")

    payload = {
        "platform": PLATFORM,
        "name": TRADING_ACCOUNT,
        "server": BROKER_SERVER,
        "password": BROKER_PASSWORD,
        "type": TRADING_ACCOUNT_TYPE,
    }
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

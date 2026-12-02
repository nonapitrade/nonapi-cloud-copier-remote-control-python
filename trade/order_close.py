"""Close a position once and inspect the remaining volume.

Run with python trade/order_close.py
Requires Python 3.9+. Fill in the settings below before running.
"""

import sys
from pathlib import Path

script_path = Path(__file__)
script_path = script_path.resolve()
helper_directory = str(script_path.parents[1])
sys.path.insert(0, helper_directory)
from _remote_control import run_with_session
from _trade_actions import run_action


# Copier login settings
LOGIN_URL = "https://copier.example.com:443"  # replace with your cloud copier url
LOGIN_ACCOUNT_ID = ""  # your Cloud Copier user account ID for sign-in
LOGIN_PASSWORD = ""  # your Cloud Copier user account password
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
TRADING_ACCOUNT = "60072671"  # replace with your trading account name or number
PLATFORM = "MT5"  # replace with your trading platform
POSITION_ID = "123456789"  # replace with the position ID from the position query
SYMBOL = "MESZ6"  # replace with the Tradovate contract symbol when closing a Tradovate position
VOLUME = None  # input a partial-close volume or leave as None for a full close
POLL_ATTEMPTS = 5  # replace with the maximum number of checks to make after the request


def main(client):
    payload = {"account": TRADING_ACCOUNT, "platform": PLATFORM}
    if PLATFORM.lower() == "tradovate":
        payload["symbol"] = SYMBOL
    else:
        payload["positionId"] = POSITION_ID
    if VOLUME is not None:
        payload["volume"] = VOLUME
    run_action(client, "order_close", payload, POLL_ATTEMPTS)


if __name__ == "__main__":
    exit_code = run_with_session(
        main,
        server_address=LOGIN_URL,
        account_id=LOGIN_ACCOUNT_ID,
        password=LOGIN_PASSWORD,
        access_token=REMOTE_CONTROL_TOKEN,
    )
    sys.exit(exit_code)

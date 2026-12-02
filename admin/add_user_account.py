"""Add a copier user as an administrator.

Run with python admin/add_user_account.py
Requires Python 3.9+. Fill in the settings below before running.
"""

import json
import sys
from pathlib import Path

script_path = Path(__file__)
script_path = script_path.resolve()
helper_directory = str(script_path.parents[1])
sys.path.insert(0, helper_directory)
from _remote_control import RemoteControlError, encode_password, run_with_session


# Copier login settings
LOGIN_URL = "https://copier.example.com:443"  # replace with your cloud copier url
LOGIN_ACCOUNT_ID = ""  # input your account id used at cloud copier site
LOGIN_PASSWORD = ""  # input your password used at cloud copier site
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
NEW_ACCOUNT_ID = "new-copier-user"  # replace with the account ID for the new Cloud Copier user
NEW_ACCOUNT_PASSWORD = ""  # input the password for the new Cloud Copier user
MAX_TRADING_ACCOUNTS = 5  # replace with the trading account limit, or use None to use the default


def main(client):
    if not NEW_ACCOUNT_PASSWORD:
        raise RemoteControlError("Set NEW_ACCOUNT_PASSWORD in this script.")

    encoded_password = encode_password(NEW_ACCOUNT_PASSWORD)
    payload = {
        "account_id": NEW_ACCOUNT_ID,
        "password": encoded_password,
        "max_trading_accounts": MAX_TRADING_ACCOUNTS,
    }
    result = client.request("add_user_account", payload)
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

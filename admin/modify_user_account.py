"""Change a copier user's trading-account limit as an administrator.

Run with python admin/modify_user_account.py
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
LOGIN_ACCOUNT_ID = ""  # input your account id used at cloud copier site
LOGIN_PASSWORD = ""  # input your password used at cloud copier site
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
ACCOUNT_ID = "new-copier-user"  # replace with the Cloud Copier account ID to modify
MAX_TRADING_ACCOUNTS = 10  # replace with the trading account limit, or use None to restore the default


def main(client):
    payload = {
        "account_id": ACCOUNT_ID,
        "max_trading_accounts": MAX_TRADING_ACCOUNTS,
    }
    result = client.request("modify_user_account", payload)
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

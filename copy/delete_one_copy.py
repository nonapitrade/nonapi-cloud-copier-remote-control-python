"""Delete one copy pair.

Run with python copy/delete_one_copy.py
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
COPY_ID = "replace-with-id-from-query_all_copies"  # replace with the copy pair ID from query_all_copies


def main(client):
    payload = {"id": COPY_ID}
    result = client.request("delete_one_copy", payload)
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

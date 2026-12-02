"""Pause copy pairs and check their operation status.

Run with python copy/pause_one_copy.py
Requires Python 3.9+. Fill in the settings below before running.
"""

import sys
from pathlib import Path

script_path = Path(__file__)
script_path = script_path.resolve()
helper_directory = str(script_path.parents[1])
sys.path.insert(0, helper_directory)
from _remote_control import run_with_session
from _copy_actions import run_action


# Copier login settings
LOGIN_URL = "https://copier.example.com:443"  # replace with your cloud copier url
LOGIN_ACCOUNT_ID = ""  # your Cloud Copier user account ID for sign-in
LOGIN_PASSWORD = ""  # your Cloud Copier user account password
REMOTE_CONTROL_TOKEN = ""  # Generate this 40-character token in Settings panel of your user dashboard at browser

# Request settings
COPY_NAME = "Demo copy"  # replace with your copy pair name
POLL_ATTEMPTS = 5  # replace with the maximum number of checks to make after the request


def main(client):
    payload = {"name": COPY_NAME}
    run_action(client, "pause_one_copy", payload, "Paused", POLL_ATTEMPTS)


if __name__ == "__main__":
    exit_code = run_with_session(
        main,
        server_address=LOGIN_URL,
        account_id=LOGIN_ACCOUNT_ID,
        password=LOGIN_PASSWORD,
        access_token=REMOTE_CONTROL_TOKEN,
    )
    sys.exit(exit_code)

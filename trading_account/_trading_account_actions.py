"""Shared status polling for trading account start and pause samples."""

import json
import time

from _remote_control import RemoteControlError


def run_action(client, action, body, expected, attempts):
    action_result = client.request(action, body)
    formatted_action = json.dumps(action_result, indent=2, ensure_ascii=False)
    print(formatted_action)
    one = action.endswith("_one_account")
    for _ in range(attempts):
        time.sleep(1)
        if one:
            result = client.request("query_one_account", body)
        else:
            result = client.request("query_all_accounts")
        formatted_result = json.dumps(result, indent=2, ensure_ascii=False)
        print(formatted_result)
        trading_accounts = result["accounts"]
        if (trading_accounts or not one) and all(row["operation_status"] == expected for row in trading_accounts):
            return
    raise RemoteControlError("The requested trading account status was not confirmed. Query status before repeating the action.")

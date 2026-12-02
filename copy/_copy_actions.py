"""Shared status polling for copy start and pause samples."""

import json
import time

from _remote_control import RemoteControlError


def run_action(client, action, body, expected, attempts):
    action_result = client.request(action, body)
    formatted_action = json.dumps(action_result, indent=2, ensure_ascii=False)
    print(formatted_action)
    for _ in range(attempts):
        time.sleep(1)
        result = client.request("query_all_copies")
        formatted_result = json.dumps(result, indent=2, ensure_ascii=False)
        print(formatted_result)
        name = body.get("name")
        copies = [item for item in result["copies"] if name is None or item["name"] == name]
        if (copies or name is None) and all(row["operation_status"] == expected for row in copies):
            return
    raise RemoteControlError("The requested copy status was not confirmed. Query status before repeating the action.")

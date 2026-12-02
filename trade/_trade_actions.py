"""Submit an order once and inspect the trading account's subsequent positions."""

import json
import math
import time

from _remote_control import RemoteControlError


def trading_account_positions(client, selection):
    result = client.request("query_one_account_positions", selection)
    row, = result["accounts"]
    if row["status"] != "connected":
        raise RemoteControlError("The trading account is disconnected.")
    return result, row["positions"]


def find_position(positions, payload):
    platform = payload["platform"].lower()
    if platform == "tradovate":
        matches = (position for position in positions if position["symbol"] == payload["symbol"])
    else:
        matches = (position for position in positions if position.get("positionId") == payload["positionId"])
    return next(matches, None)


def signed_volume(positions, symbol):
    return sum(p["volume"] * (1 if p["side"] == "buy" else -1)
               for p in positions if p["symbol"] == symbol)


def run_action(client, action, payload, attempts):
    selection = {key: payload[key] for key in ("account", "platform")}
    _, before = trading_account_positions(client, selection)
    original = None if action == "order_entry" else find_position(before, payload)
    if action != "order_entry" and original is None:
        raise RemoteControlError("The requested position was not found.")
    action_result = client.request(action, payload)
    formatted_action = json.dumps(action_result, indent=2, ensure_ascii=False)
    print(formatted_action)

    for _ in range(attempts):
        time.sleep(1)
        result, positions = trading_account_positions(client, selection)
        formatted_result = json.dumps(result, indent=2, ensure_ascii=False)
        print(formatted_result)
        current = None if action == "order_entry" else find_position(positions, payload)
        if action == "order_entry":
            current_volume = signed_volume(positions, payload["symbol"])
            previous_volume = signed_volume(before, payload["symbol"])
            delta = current_volume - previous_volume
            size = payload["volume"] * (1 if payload["side"] == "buy" else -1)
            if math.isclose(delta, size, abs_tol=1e-7):
                return
        elif action == "order_close":
            close_volume = payload.get("volume", original["volume"])
            expected = max(0, original["volume"] - close_volume)
            remaining = current["volume"] if current else 0
            if math.isclose(remaining, expected, abs_tol=1e-7):
                return
        elif current:
            changed_stops_match = (
                math.isclose(current[key], payload[key], abs_tol=1e-7)
                for key in ("stopLoss", "takeProfit") if key in payload
            )
            if all(changed_stops_match):
                return
    raise RemoteControlError("The expected position change was not confirmed. Check positions before repeating the order.")

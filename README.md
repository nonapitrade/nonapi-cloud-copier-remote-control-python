# Nonapi Cloud Copier Remote Control Python examples

https://nonapicopier.com

Use Python to query and control a running Nonapi Cloud Copier over HTTPS.
The copier supports cTrader, DxTrade (DX), MatchTrader (MTR), MetaTrader 4,
MetaTrader 5, TradeLocker, and Tradovate. Each Cloud Copier user account has a separate workspace. The examples in
`trading_account/` manage the broker trading accounts in that workspace. Only the Admin
user account can run the examples in `admin/`, which manage Cloud Copier users.
In trading requests and responses, the fields `account` and `accounts` refer to trading accounts.

User guide https://nonapicopier.com/cloud-copier-docs

## Remote Control programming interface

The examples use Python 3.9+ and the standard library. In the cloud copier,
sign in with your Cloud Copier user account, enable **Remote control** in Settings, and
generate a **Remote control token**. Open the example you want to run and
fill in the login settings and any request settings at the top of that file.

| Variable | Value |
|---|---|
| `LOGIN_URL` | The copier's HTTPS address, for example `https://copier.example.com:443` |
| `LOGIN_ACCOUNT_ID` | Your Cloud Copier user account ID |
| `LOGIN_PASSWORD` | Your Cloud Copier user account password |
| `REMOTE_CONTROL_TOKEN` | The 40-character token generated in Settings |

The Python examples disable HTTPS certificate and hostname verification so they
can connect to a copier with a self-signed certificate. Use the copier's final HTTPS URL.

If you use Cloudflare as a proxy for your Cloud Copier site, include a
descriptive `User-Agent` header in every remote control request. Cloudflare's
default Browser Integrity Check can reject Python's default `urllib` user
agent with HTTP 403 (Cloudflare Error 1010). The shared Python client already
sends `NonapiCloudCopier-RemoteControl/1.0` as `User-Agent`.

## Sign in and refresh a session

Each example passes its login settings to `run_with_session()` in
`_remote_control.py`. The shared client signs in, refreshes its session when
due, and attempts to log out on exit. The client sends
`POST /rmi/login` with this JSON body.

```json
{"account_id":"copier-user","password":"b64:cGFzc3dvcmQ=","token":"GENERATED_TOKEN_FROM_SETTINGS"}
```

The Python helper adds `b64:` to the standard Base64 encoding of the UTF-8
password before sending it over HTTPS. A successful response includes
`success`, the 40-character session `token`, and `expires_in` in seconds.

The client uses `Authorization: Bearer SESSION_TOKEN` for authenticated
requests. A session expires after **90 minutes**. Before each request, the
client checks whether 60 minutes have elapsed since sign-in or the last
refresh. When due, it sends `POST /rmi/refresh` to extend the same session
by another 90 minutes. Long-running scripts can call
`client.refresh_if_due()` periodically while idle.

Each copier user can have up to **five active remote control sessions**.
Sign-in attempts are limited to **one per second per copier user**, across
all clients and sessions. HTTP 429 includes a `Retry-After` header. A
sixth session returns HTTP 409. Sessions are kept in memory and expired
sessions are automatically removed. `POST /rmi/logout` releases a slot
immediately.

Generating a new control token in Settings replaces the previous token and
invalidates sessions created with it. The generated token can be reused
across server restarts. Sign in again after a restart to get a new session.
Keep `_remote_control.py` with the examples. Request timeouts are 20 seconds.
The scripts exit with a nonzero code on failure.

## One-second enquiry rate limit

Each copier user can send **one enquiry per second**, shared across these six
routes and all clients and sessions signed in as that user.

| Endpoint | Enquiry |
|---|---|
| `GET /rmi/query_all_accounts` | List trading accounts |
| `POST /rmi/query_one_account` | Look up a trading account |
| `GET /rmi/query_all_copies` | List copy pairs |
| `GET /rmi/query_all_accounts_positions` | List positions across trading accounts |
| `POST /rmi/query_one_account_positions` | List positions for one trading account |
| `GET /rmi/server_resources` | Read the server hardware monitor |

The Python helper waits one second after the previous enquiry finishes before
sending another through the same client. This also covers the status and
position checks in the start, pause, and order examples. If enquiries for
the same user arrive less than a second apart, the server returns HTTP 429
(`rate_limited`) with `Retry-After: 1`. Wait one second before trying the
enquiry again. Sign-in has its own separate one-second limit.

## Query trading accounts

```sh
python trading_account/query_all_trading_accounts.py
python trading_account/query_one_trading_account.py
```

`GET /rmi/query_all_accounts` returns the trading accounts in your workspace.

```json
{
  "success": true,
  "accounts": [
    {
      "id": "a6c625dcc34c435c889879169aa0d6ab",
      "account": "60072671",
      "platform": "MT5",
      "connection_status": "Connected",
      "operation_status": "On"
    }
  ]
}
```

The list includes paused and disconnected trading accounts and excludes deleted trading accounts.
Trading account names are strings. Platforms are `cTrader`, `DxTrade`, `MatchTrader`,
`MT4`, `MT5`, `TradeLocker`, and `Tradovate`. Use these full platform names in
requests; `DX` and `MTR` are display labels. Operation status is `On` or `Paused`.

Set `TRADING_ACCOUNT` and optionally `PLATFORM` when querying one trading account.
It sends `POST /rmi/query_one_account` with a trading account selector like this.

```json
{"account":"60072671","platform":"MT5"}
```

Trading account names are case-sensitive. Platform matching is case-insensitive.
Omit the platform to include matches across platforms.

## Add, edit and delete trading accounts

```sh
python trading_account/add_trading_account.py
python trading_account/edit_trading_account.py
python trading_account/delete_trading_account.py
```

The add example sends `POST /rmi/add_trading_account`. In that script, set
`PLATFORM`, `TRADING_ACCOUNT`, `BROKER_PASSWORD`, and `TRADING_ACCOUNT_TYPE`, plus
the broker settings for your platform. The default example is MT5.
Set a breakpoint on the `client.request()` line to inspect
the payload, then step over it to inspect the result. For MT4 and MT5, the copier
uses the trading account number in `name` and requires `server`. Other platforms
use `username`. Use `type` of `demo` or `live`. TradeLocker supports
`url` and `brokerId`. Tradovate requires the contract list in `symbols`.

For DxTrade and MatchTrader, set `BROKER_USERNAME` to your broker sign-in username
and `BROKER_LOGIN_URL` to the broker's HTTPS login URL, sent as `login_url`.
This is separate from `LOGIN_URL`, which is the Cloud Copier's HTTPS address.
Set `TRADING_ACCOUNT` to the
broker trading account ID as a string, keeping it separate from the username and
the copier-generated internal account `id`. Both platforms are hedging-only.
Their display `server` is derived automatically from `login_url`; enter the broker
login URL in `login_url`, rather than in `server` or `url`.

DxTrade: set `platform` to `DxTrade` and `name` to the current chart account code
(`accountCode`) returned during broker login. The code can contain letters or
numbers. A mismatch fails login without selecting another account.

```json
{"platform":"DxTrade","name":"YOUR_CHART_ACCOUNT_CODE","username":"YOUR_BROKER_USERNAME","password":"YOUR_BROKER_PASSWORD","login_url":"https://dxtrade.broker.example/","type":"demo"}
```

MatchTrader: set `platform` to `MatchTrader` and `name` to the trading account ID.
Use the broker login URL, for example `https://platform.fundingpips.com/`.
That URL produces a display `server` of `Fundingpips`.

```json
{"platform":"MatchTrader","name":"YOUR_TRADING_ACCOUNT_ID","username":"YOUR_BROKER_USERNAME","password":"YOUR_BROKER_PASSWORD","login_url":"https://platform.fundingpips.com/","type":"demo"}
```

The copier returns the new trading account and its ID, and starts connecting it.

The edit example sends `POST /rmi/edit_trading_account`. Set
`TRADING_ACCOUNT_ID` from a query response and put the settings you want to change
in `SETTINGS`.

```json
{"id":"TRADING_ACCOUNT_ID","server":"Broker-Demo","type":"demo"}
```

| Editable field | Type |
|---|---|
| `username` | String; broker sign-in username for platforms other than MT4/MT5 |
| `password` | String; broker password, with an empty string keeping the saved password |
| `server` | String; broker server name, required for MT4/MT5; derived from `login_url` for DxTrade/MatchTrader |
| `login_url` | String; broker HTTPS login URL, required for DxTrade/MatchTrader |
| `url` | String; optional broker URL for TradeLocker |
| `brokerId` | String; broker ID for TradeLocker |
| `type` | `demo` or `live` |
| `symbols` | String; contract list, required for Tradovate |
| `enabled` | Boolean; `true` to start or `false` to pause |

Include at least one editable field. Omitted settings keep their saved values.
The platform (`platform`), trading account login/name (`name`), internal account ID
(`id`), and server creation time cannot be changed. The `id` field selects the
existing trading account. `LOGIN_ACCOUNT_ID` identifies the Cloud Copier user
signing in and is not an editable trading account setting. The response includes
the saved account without its password. Editing an active account restarts its
connection with the saved settings.

For example, change a DxTrade or MatchTrader login URL with
`{"id":"TRADING_ACCOUNT_ID","login_url":"https://broker.example/"}`.
Account exports and saved workspace data also use `login_url`. Older cloud
DxTrade/MatchTrader accounts and imports using `url` are migrated automatically.

Set `TRADING_ACCOUNT_ID` from a query response to delete a trading account.
`POST /rmi/delete_trading_account` takes `{"id":"TRADING_ACCOUNT_ID"}`.
Deleting a trading account also deletes its dependent copy pairs and frees a trading
account slot.

## Start and pause trading accounts

```sh
python trading_account/start_one_trading_account.py
python trading_account/pause_one_trading_account.py
python trading_account/start_all_trading_accounts.py
python trading_account/pause_all_trading_accounts.py
```

To start or pause one trading account, send its name and optionally its platform.
If you supply just the name, the action applies to every matching trading account in the workspace.
To start or pause all trading accounts, send `{}`. Keep
`trading_account/_trading_account_actions.py` with the examples. They send each action once
and poll status once per second up to five times. Inspect `connection_status`
separately from the requested operation status.

## Query, add and delete copy pairs

```sh
python copy/query_all_copies.py
python copy/add_one_copy.py
python copy/delete_one_copy.py
```

`GET /rmi/query_all_copies` returns `{"success":true,"copies":[...]}`
with copy IDs, names, operation status, leader and follower details, and
copy settings. Paused pairs are included.

`POST /rmi/add_one_copy` accepts the workspace's trading account IDs
from `trading_account/query_all_trading_accounts.py`.

```json
{"name":"Demo copy","leader":"LEADER_TRADING_ACCOUNT_ID","follower":"FOLLOWER_TRADING_ACCOUNT_ID","lotRatio":"1","copyTPSL":true,"enabled":false}
```

Set `ENABLED` to `True` in the script to start a new pair. The sample creates
a paused pair by default. The copier validates copy settings and trading account references. Query the
list to get the new copy ID. `POST /rmi/delete_one_copy` takes
`{"id":"COPY_ID"}` from that list.

## Start, pause and edit copy pairs

```sh
python copy/start_one_copy.py
python copy/pause_one_copy.py
python copy/start_all_copies.py
python copy/pause_all_copies.py
python copy/edit_one_copy.py
```

POST `{"name":"Demo copy"}` for a single-copy action or `{}` for all
copies. Copy name matching is case-sensitive. Keep `copy/_copy_actions.py`
with the start and pause scripts. They send each action once and poll operation
status. For edits, post the name and the fields you want to change to
`/rmi/edit_one_copy`.

```json
{"name":"Demo copy","lot_ratio":"2","copy_tp_sl":true}
```

| Editable field | Type |
|---|---|
| `lot_ratio` | Decimal string or `SYMBOL,RATIO;` list |
| `symbol_mapping_list` | String such as `EURUSD,EURUSDm;` |
| `applicable_symbols` | Comma-separated string |
| `reverse_trade` | Boolean |
| `applicable_magic_list` | Comma-separated string |
| `copy_tp_sl` | Boolean |
| `copy_price_mode` | `By Price` or `By Distance` |
| `suffix_removed_le` | Comma-separated string |
| `suffix_added_fl` | String |
| `fixed_lot` | Non-negative number, where 0 disables fixed lot |

Query the copy list to inspect the saved values.

## Query positions

```sh
python trade/query_all_trading_accounts_positions.py
python trade/query_one_trading_account_positions.py
```

`GET /rmi/query_all_accounts_positions` reports each trading account's status and
balance, if available. Connected trading accounts include a `positions` array.
To query one trading account, POST both `account` and `platform` to
`/rmi/query_one_account_positions`. Non-Tradovate positions include
`positionId`, `symbol`, `volume`, `side`, `stopLoss` and `takeProfit`.
Tradovate uses `symbol`, `volume` and `side`.
DxTrade and MatchTrader use the non-Tradovate position format. Keep `positionId`
as the exact string returned by the query; IDs can contain letters and punctuation.

## Enter, close or modify orders

```sh
python trade/order_entry.py
python trade/order_close.py
python trade/order_modify.py
```

Set the trading account and platform in the script. These commands are authenticated
POST requests to `/rmi/order_entry`, `/rmi/order_close`, or
`/rmi/order_modify`.
For DxTrade and MatchTrader, use the same scripts with `PLATFORM` set to
`"DxTrade"` or `"MatchTrader"` and `TRADING_ACCOUNT` set to the account's saved `name`.

- Entry requires `symbol`, `side` (buy or sell), and positive `volume`.
  Supply `stopLoss` and `takeProfit` as needed on supported platforms.
- Close uses `positionId`, or `symbol` for Tradovate. Omit `volume` for
  a full close. Volumes are lots, or contracts for Tradovate.
- Modify uses `positionId` and at least one of `stopLoss` or `takeProfit`.
  An omitted stop value stays as it was. Tradovate does not support this
  operation.

The trading account must be connected and permitted to trade. Keep
`trade/_trade_actions.py` with the scripts. Each sends the command once and
polls positions to inspect the result. If the response is lost or the expected
position change is not visible, check positions before repeating the command.

## Server resource usage

```sh
python server/server_resources.py
```

`GET /rmi/server_resources` is available to signed-in remote control users.
It returns the same cached `hardware` sample as the frontend, including CPU
(`cpu`), memory (`mem`), disk volumes (`dsk`), and the server-wide connected
trading account count (`con`). The sample includes its Unix timestamp
(`smp`) and sampling interval in seconds (`int`). The monitor samples every
10 seconds, and the endpoint shares the one-enquiry-per-second limit above.

## Manage Cloud Copier user accounts as Admin

```sh
python admin/add_user_account.py
python admin/modify_user_account.py
python admin/delete_user_account.py
```

Use the Admin user account and its remote control token. These POST
routes accept the following bodies under `/rmi/`.

| Endpoint | Body |
|---|---|
| `add_user_account` | `{"account_id":"new-user","password":"b64:...","max_trading_accounts":5}` |
| `modify_user_account` | `{"account_id":"new-user","max_trading_accounts":10}` |
| `delete_user_account` | `{"account_id":"new-user"}` |

Set `NEW_ACCOUNT_PASSWORD` in the add script. The shared password encoder
converts it to a UTF-8 Base64 string with the `b64:` prefix. The modify route
changes only the trading-account limit. Use JSON `null` to restore the
default. Lowering a limit affects new additions. Deleting a user revokes
their sessions and removes their saved workspace and logs. The Admin
user account is protected from deletion or modification through these routes.

"""HTTPS client for the Nonapi Cloud Copier Remote Control API."""

import base64
import json
import ssl
import sys
import time
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener


REFRESH_SECONDS = 60 * 60
TIMEOUT_SECONDS = 20
TOKEN_LENGTH = 40
ENQUIRY_INTERVAL_SECONDS = 1
ENQUIRY_ACTIONS = frozenset({
    "query_all_accounts",
    "query_one_account",
    "query_all_copies",
    "query_all_accounts_positions",
    "query_one_account_positions",
    "server_resources",
})


class RemoteControlError(Exception):
    """The server rejected or could not complete a request."""


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        raise RemoteControlError(f"HTTP {code}: use the copier's final HTTPS address.")


def encode_password(password):
    raw_password = password.encode("utf-8")
    encoded_password = base64.b64encode(raw_password)
    encoded_text = encoded_password.decode("ascii")
    return "b64:" + encoded_text


class RemoteControlClient:
    def __init__(self, server_address, account_id, password, access_token):
        address = urlsplit(server_address)
        if (address.scheme != "https" or not address.hostname or address.username is not None
                or address.path not in ("", "/") or address.query or address.fragment):
            raise RemoteControlError("Use an HTTPS address such as https://copier.example.com:443.")
        if not account_id or not password:
            raise RemoteControlError("Provide your Cloud Copier user account ID and password.")
        if len(access_token) != TOKEN_LENGTH:
            raise RemoteControlError("Generate the 40-character remote control token in Settings.")
        self.base = server_address.rstrip("/") + "/rmi/"
        self.account_id = account_id
        self.password = password
        self.access_token = access_token
        # Accept the copier's self-signed TLS certificate.
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        https_handler = HTTPSHandler(context=context)
        redirects = NoRedirects()
        self.opener = build_opener(redirects, https_handler)
        self.session_token = None
        self.refresh_at = 0
        self._enquiry_lock = Lock()
        self._next_enquiry_at = 0

    def _call(self, action, payload=None, token=None):
        headers = {"Accept": "application/json", "User-Agent": "NonapiCloudCopier-RemoteControl/1.0"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        body = None
        if payload is not None:
            serialized_payload = json.dumps(payload, allow_nan=False)
            body = serialized_payload.encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(self.base + action, data=body, headers=headers,
                          method="POST" if body is not None else "GET")
        try:
            with self.opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                result = json.load(response)
        except HTTPError as error:
            with error:
                try:
                    result = json.load(error)
                    message = result.get("message")
                    if not message:
                        message = result.get("error") or error.reason
                except (ValueError, UnicodeError, AttributeError):
                    message = error.reason
                delay = error.headers.get("Retry-After")
                retry = f" Retry after {delay} second(s)." if delay else ""
                message_text = str(message)
                message = message_text.rstrip(".")
                raise RemoteControlError(f"HTTP {error.code}: {message}.{retry}") from error
        if not isinstance(result, dict) or result.get("success") is not True:
            raise RemoteControlError("The copier returned an invalid response.")
        return result

    def _accept_session(self, result):
        token = result.get("token")
        if not isinstance(token, str) or len(token) != TOKEN_LENGTH:
            raise RemoteControlError("The copier returned an invalid session token.")
        self.session_token = token
        self.refresh_at = time.monotonic() + REFRESH_SECONDS

    def login(self):
        """Send the Cloud Copier user account ID, encoded web password and generated control token."""
        encoded_password = encode_password(self.password)
        payload = {
            "account_id": self.account_id,
            "password": encoded_password,
            "token": self.access_token,
        }
        result = self._call("login", payload)
        self._accept_session(result)

    def refresh(self):
        """Extend the current session for another 90 minutes."""
        token = self._require_session()
        result = self._call("refresh", {}, token)
        self._accept_session(result)

    def refresh_if_due(self):
        """Call this periodically in a long-running script, including while idle."""
        if self.session_token and time.monotonic() >= self.refresh_at:
            self.refresh()

    def _require_session(self):
        if not self.session_token:
            raise RemoteControlError("Call login() before making an authenticated request.")
        return self.session_token

    def request(self, action, payload=None):
        if not action.isascii() or not action.isidentifier():
            raise RemoteControlError("Pass an endpoint name without the /rmi/ prefix.")
        if action not in ENQUIRY_ACTIONS:
            self.refresh_if_due()
            token = self._require_session()
            return self._call(action, payload, token)

        with self._enquiry_lock:
            delay = self._next_enquiry_at - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            self.refresh_if_due()
            token = self._require_session()
            try:
                return self._call(action, payload, token)
            finally:
                self._next_enquiry_at = time.monotonic() + ENQUIRY_INTERVAL_SECONDS

    def logout(self):
        if self.session_token:
            try:
                self._call("logout", {}, self.session_token)
            finally:
                self.session_token = None


def run_with_session(operation, *, server_address, account_id, password, access_token):
    """Sign in, run an operation with the client, and release the session on exit."""
    client = None
    try:
        client = RemoteControlClient(server_address, account_id, password, access_token)
        client.login()
        operation(client)
        return 0
    except (RemoteControlError, URLError, TimeoutError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    finally:
        if client is not None:
            try:
                client.logout()
            except (RemoteControlError, URLError, TimeoutError, OSError, ValueError):
                pass  # The server releases the slot when the session expires.

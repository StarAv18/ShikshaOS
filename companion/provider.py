"""Native-only boundary. No web server, API-key argument, environment secret or logging."""

import http.client
import json
import re
import socket
import sys
from decimal import Decimal
from http.client import HTTPSConnection
from threading import Lock

# Release gate. No live BYOK until Windows integration and provider eligibility pass.
CLOUD_VERIFIED = False
LOCAL_MODEL = "qwen2.5:0.5b"
CLOUD_MODEL = "gpt-4.1-mini"
MAX_BYTES = 128_000


class Unavailable(RuntimeError):
    pass


def quota(limit, used, pending, worst):
    numbers = (limit, used, pending, worst)
    if any(type(x) is not int or x < 0 for x in numbers) or not limit or not worst:
        return "stop"
    ratio = Decimal(used + pending + worst) / limit
    return (
        "stop"
        if ratio >= Decimal(".90")
        else "warn"
        if ratio >= Decimal(".75")
        else "ok"
    )


class Cancellation:
    """Interrupt an active transport. A remote service might already be processing."""

    def __init__(self):
        self.lock = Lock()
        self.cancelled = False
        self.transport = None

    def check(self):
        if self.cancelled:
            raise Unavailable()

    def attach(self, transport):
        with self.lock:
            self.check()
            self.transport = transport

    def detach(self):
        with self.lock:
            self.transport = None

    def cancel(self):
        with self.lock:
            self.cancelled = True
            if self.transport is not None:
                try:
                    self.transport.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass


class Budget:
    """Single process only. All amounts in integer micro-USD. No default price."""

    def __init__(self, limit, used, input_rate, output_rate, input_bound):
        self.lock = Lock()
        self.limit = limit
        self.used = used
        self.pending = 0
        self.rates = (input_rate, output_rate)
        self.bound = input_bound
        self.unknown = False

    def cost(self, inputs, outputs):
        if any(type(n) is not int or n <= 0 for n in (*self.rates, self.bound)):
            raise Unavailable()
        if (
            type(inputs) is not int
            or type(outputs) is not int
            or not 0 < inputs <= self.bound
            or not 0 <= outputs <= 320
        ):
            raise Unavailable()
        return inputs * self.rates[0] + outputs * self.rates[1]

    def preview(self):
        with self.lock:
            amount = self.cost(self.bound, 320)
            level = quota(self.limit, self.used, self.pending, amount)
            if self.unknown or level == "stop":
                raise Unavailable()
            return (amount, level)

    def reserve(self, quote):
        with self.lock:
            amount = self.cost(self.bound, 320)
            level = quota(self.limit, self.used, self.pending, amount)
            if self.unknown or level == "stop" or quote != (amount, level):
                raise Unavailable()
            self.pending += amount
            return amount

    def settle(self, amount, usage):
        with self.lock:
            self.pending -= amount
            try:
                self.used += self.cost(usage["input_tokens"], usage["output_tokens"])
            except (Unavailable, KeyError, TypeError):
                self.unknown = True
                raise Unavailable() from None


# No verified provider rates, usage snapshot or enforced cap are configured.
PERSONAL_BUDGET = None


def valid_key(value):
    return (
        isinstance(value, str)
        and 0 < len(value) <= 512
        and all(33 <= ord(c) <= 126 for c in value)
    )


def device_vault(adapter, api):
    # The keyring backend otherwise defaults to enterprise persistence.
    local = api.CRED_PERSIST_LOCAL_MACHINE
    adapter.persist = local
    if adapter.persist != local:
        raise RuntimeError("Device-local persistence unavailable")
    return adapter


class Vault:
    """Prefer Windows Credential Manager. Else retain only a session reference."""

    account = ("ShikshaOS.Desktop.OpenAI", "personal")

    def __init__(self):
        self.memory = None
        self.blocked = False
        self.backend = None
        self.storage_errors = (
            ImportError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
            AttributeError,
        )
        if sys.platform == "win32":
            try:
                from keyring.backends.Windows import WinVaultKeyring, pywintypes, win32cred
                from keyring.errors import KeyringError

                self.storage_errors += (KeyringError, pywintypes.error)

                self.backend = device_vault(WinVaultKeyring(), win32cred)
            except self.storage_errors:
                self.backend = None

    def get(self):
        if self.blocked:
            raise Unavailable()
        if self.memory is not None or self.backend is None:
            return self.memory
        try:
            return self.backend.get_password(*self.account)
        except self.storage_errors:
            self.blocked = True
        raise Unavailable("Credential read failed.")

    def set(self, secret, persist):
        if (
            not valid_key(secret)
            or type(persist) is not bool
            or (persist and self.backend is None)
        ):
            raise Unavailable()
        self.clear()
        if not persist:
            self.memory = secret
            return
        try:
            self.backend.set_password(*self.account, secret)
            if self.backend.get_password(*self.account) == secret:
                return
        except self.storage_errors:
            self.blocked = True
        # A storage adapter may fail after writing. Remove just this app entry.
        self.clear()
        raise Unavailable("Credential storage failed.")

    def clear(self):
        self.memory = None
        self.blocked = True
        try:
            if (
                self.backend is not None
                and self.backend.get_password(*self.account) is not None
            ):
                self.backend.delete_password(*self.account)
                if self.backend.get_password(*self.account) is not None:
                    raise Unavailable()
            self.blocked = False
            return
        except self.storage_errors:
            self.blocked = True
        raise Unavailable("Credential removal could not be verified.")


def exchange(cloud, body, headers, cancel=None):
    if type(cloud) is not bool or headers.get("Content-Type") != "application/json":
        raise Unavailable()
    if cloud:
        auth = headers.get("Authorization", "")
        if (
            not CLOUD_VERIFIED
            or PERSONAL_BUDGET is None
            or set(headers) != {"Content-Type", "Authorization"}
            or not isinstance(auth, str)
            or not auth.startswith("Bearer ")
            or not valid_key(auth[7:])
            or set(body) != {"model", "input", "store", "max_output_tokens"}
            or body["model"] != CLOUD_MODEL
            or body["store"] is not False
            or body["max_output_tokens"] != 320
            or not isinstance(body["input"], str)
            or not 1 <= len(body["input"]) <= 1800
            or auth[7:] in body["input"]
        ):
            raise Unavailable()
    elif set(headers) != {"Content-Type"} or body.get("model") != LOCAL_MODEL:
        raise Unavailable()
    conn = (
        HTTPSConnection("api.openai.com", timeout=30)
        if cloud
        else http.client.HTTPConnection("127.0.0.1", 11434, timeout=45)
    )
    try:
        if cancel:
            cancel.check()
            conn.connect()
            cancel.attach(conn.sock)
        conn.request(
            "POST",
            "/v1/responses" if cloud else "/api/generate",
            json.dumps(body).encode(),
            headers,
        )
        response = conn.getresponse()
        if response.status != 200:
            raise Unavailable()
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise Unavailable()
        if cancel:
            cancel.check()
        return json.loads(raw)
    finally:
        if cancel:
            cancel.detach()
        conn.close()


def ask(prompt, mode, vault, *, approved=False, cancel=None, quote=None, receipt=None):
    if (
        mode not in ("local", "personal")
        or not isinstance(prompt, str)
        or not prompt.strip()
        or len(prompt) > 1500
    ):
        raise Unavailable()
    headers = {"Content-Type": "application/json"}
    try:
        if cancel:
            cancel.check()
        instruction = "Give the final answer first and one short justification in the question language. Maximum 40 words. No headings. Question — "
        if mode == "local":
            data = exchange(
                False,
                {
                    "model": LOCAL_MODEL,
                    "prompt": instruction + prompt,
                    "stream": False,
                    "options": {
                        "num_predict": 256,
                        "temperature": 0,
                        "num_ctx": 2048,
                        "num_thread": 3,
                    },
                },
                headers,
                cancel,
            )
            if data.get("done_reason") == "length":
                raise Unavailable()
            result = data["response"]
            counts = (data.get("prompt_eval_count"), data.get("eval_count"))
        else:
            if not CLOUD_VERIFIED or approved is not True or PERSONAL_BUDGET is None:
                raise Unavailable()
            if quote != PERSONAL_BUDGET.preview():
                raise Unavailable()
            secret = vault.get()
            if not valid_key(secret) or secret in prompt:
                raise Unavailable()
            headers["Authorization"] = "Bearer " + secret
            budget = PERSONAL_BUDGET
            reserved = budget.reserve(quote)
            usage = None
            try:
                data = exchange(
                    True,
                    {
                        "model": CLOUD_MODEL,
                        "input": instruction + prompt,
                        "store": False,
                        "max_output_tokens": 320,
                    },
                    headers,
                    cancel,
                )
                usage = data.get("usage")
            finally:
                budget.settle(reserved, usage)
            counts = (usage["input_tokens"], usage["output_tokens"])
            if data.get("status") != "completed":
                raise Unavailable()
            result = "\n".join(
                c["text"]
                for o in data["output"]
                if o.get("type") == "message"
                for c in o["content"]
                if c.get("type") == "output_text"
            )
            if (
                secret in result
                or secret in "".join(result.split())
                or re.search(r"(?i)\b(?:authorization\s*:|bearer\s+)", result)
            ):
                raise Unavailable()
        if not isinstance(result, str) or not result.strip():
            raise Unavailable()
        if cancel:
            cancel.check()
        if receipt is not None and all(
            type(count) is int and 0 <= count <= 10000000 for count in counts
        ):
            receipt.update(input_tokens=counts[0], output_tokens=counts[1])
        return result
    except (
        RuntimeError,
        OSError,
        ValueError,
        RecursionError,
        KeyError,
        AttributeError,
        TypeError,
        http.client.HTTPException,
    ):
        pass
    finally:
        headers.clear()
    # Raise outside the handler to avoid retaining the provider exception chain.
    raise Unavailable("Provider unavailable. No fallback was attempted.")

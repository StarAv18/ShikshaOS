"""Native-only boundary. No web server, API-key argument, environment secret or logging."""

import http.client
import json
import socket
import sys
from decimal import Decimal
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


class Vault:
    """Prefer Windows Credential Manager. Else retain only a session reference."""

    account = ("ShikshaOS.Desktop.OpenAI", "personal")

    def __init__(self):
        self.memory = None
        self.backend = None
        if sys.platform == "win32":
            try:
                from keyring.backends.Windows import WinVaultKeyring

                self.backend = WinVaultKeyring()
            except (ImportError, OSError, RuntimeError):
                self.backend = None

    def get(self):
        return self.memory or (
            self.backend and self.backend.get_password(*self.account)
        )

    def set(self, secret, persist):
        if (
            not secret
            or not secret.isascii()
            or any(not 33 <= ord(c) <= 126 for c in secret)
        ):
            raise Unavailable()
        if persist and self.backend is None:
            raise Unavailable()
        self.clear()
        if persist:
            self.backend.set_password(*self.account, secret)
        else:
            self.memory = secret

    def clear(self):
        self.memory = None
        if self.backend and self.backend.get_password(*self.account):
            self.backend.delete_password(*self.account)
            if self.backend.get_password(*self.account):
                raise Unavailable()


def exchange(cloud, body, headers, cancel=None):
    conn = (
        http.client.HTTPSConnection("api.openai.com", timeout=30)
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


def ask(prompt, mode, vault, *, approved=False, cancel=None, quote=None):
    if mode not in ("local", "personal") or not prompt.strip() or len(prompt) > 1500:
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
        else:
            if not CLOUD_VERIFIED or approved is not True or PERSONAL_BUDGET is None:
                raise Unavailable()
            secret = vault.get()
            if (
                not secret
                or not secret.isascii()
                or any(not 33 <= ord(c) <= 126 for c in secret)
            ):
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
            if data.get("status") != "completed":
                raise Unavailable()
            result = "\n".join(
                c["text"]
                for o in data["output"]
                if o.get("type") == "message"
                for c in o["content"]
                if c.get("type") == "output_text"
            )
            if secret in result:
                raise Unavailable()
        if not isinstance(result, str) or not result.strip():
            raise Unavailable()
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
        raise Unavailable("Provider unavailable. No fallback was attempted.") from None
    finally:
        headers.clear()

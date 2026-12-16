"""Native-only boundary. No web server, API-key argument, environment secret or logging."""

import http.client
import json
import sys
from decimal import Decimal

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


def exchange(cloud, body, headers):
    conn = (
        http.client.HTTPSConnection("api.openai.com", timeout=30)
        if cloud
        else http.client.HTTPConnection("127.0.0.1", 11434, timeout=45)
    )
    try:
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
        return json.loads(raw)
    finally:
        conn.close()


def ask(prompt, mode, vault, *, approved=False):
    if mode not in ("local", "personal") or not prompt.strip() or len(prompt) > 1500:
        raise Unavailable()
    headers = {"Content-Type": "application/json"}
    try:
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
            )
            if data.get("done_reason") == "length":
                raise Unavailable()
            result = data["response"]
        else:
            if not CLOUD_VERIFIED or not approved:
                raise Unavailable()
            secret = vault.get()
            if (
                not secret
                or not secret.isascii()
                or any(not 33 <= ord(c) <= 126 for c in secret)
            ):
                raise Unavailable()
            headers["Authorization"] = "Bearer " + secret
            data = exchange(
                True,
                {
                    "model": CLOUD_MODEL,
                    "input": instruction + prompt,
                    "store": False,
                    "max_output_tokens": 320,
                },
                headers,
            )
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
        KeyError,
        AttributeError,
        TypeError,
        http.client.HTTPException,
    ):
        raise Unavailable("Provider unavailable. No fallback was attempted.") from None
    finally:
        headers.clear()

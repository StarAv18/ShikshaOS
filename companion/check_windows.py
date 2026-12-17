"""Opt-in diagnostic. Uses only a random disposable Windows Credential Manager entry."""

import secrets
import subprocess
import sys
from pathlib import Path

from provider import Vault


def check():
    if sys.platform != "win32":
        print("Unavailable • requires a Windows user session.")
        return 2
    test_name = "ShikshaOS.SelfTest." + secrets.token_hex(16)
    vault = Vault()
    if vault.backend is None:
        print("Windows keyring backend unavailable. No credential was written.")
        return 2
    from keyring.backends.Windows import win32cred

    vault.account = (test_name, "diagnostic")
    if vault.get() is not None:
        return 2
    canary = secrets.token_urlsafe(32)
    try:
        vault.set(canary, True)
        persistence = win32cred.CredRead(
            TargetName=test_name, Type=win32cred.CRED_TYPE_GENERIC
        ).get("Persist")
        if persistence != win32cred.CRED_PERSIST_LOCAL_MACHINE:
            return 1
        if vault.get() != canary:
            return 1
        program = """from provider import Vault
import sys, hashlib
v=Vault()
v.account=(sys.argv[1],'diagnostic')
x=v.get()
print(hashlib.sha256(x.encode()).hexdigest() if x else 'empty')"""
        import hashlib

        def read():
            return subprocess.check_output(
                [sys.executable, "-c", program, test_name],
                cwd=Path(__file__).resolve().parent,
                timeout=15,
                text=True,
            ).strip()

        if read() != hashlib.sha256(canary.encode()).hexdigest():
            return 1
        vault.clear()
        if read() != "empty":
            return 1
    finally:
        vault.clear()
    print(
        "Windows device-local vault write, new process read and deletion passed. Cloud access stays off."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(check())

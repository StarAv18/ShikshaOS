# Desktop experiment

Use a Python 3 installation with Tk support. If you already have Ollama running on loopback with the local llama3.2:1b model installed, start the desktop app from the repository root.

```sh
python companion/desktop.py
```

This experiment sends a learner-selected question to that fixed loopback endpoint. There is no browser listener, hosted account or automatic download. Confirm the model runs locally and disable remote features in the local runtime. Use synthetic questions only. The tutor is independent of the website and its practice history. The model can be wrong.

## Cloud gate

Personal provider code is dormant. Never enter a key in the web application. The Windows adapter uses the optional Python keyring Windows backend and otherwise allows session memory only. There is no packaged or signed native release. A saved credential is not automatically reused after startup.

Before any cloud release, verify the provider terms and intended age group, run Windows tests for save, restart, cancellation, deletion, crash redaction and revocation, add cost estimates and in-flight cancellation, and review the native packaging. Keep cloud connections off without that evidence. Do not spend money to run tests. A user-owned provider receives any future authorised request and could charge that user.

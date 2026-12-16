# Desktop experiment

Use a Python 3 installation with Tk support. If you already have Ollama running on loopback with the local qwen2.5:0.5b model installed, start the desktop app from the repository root.

```sh
python companion/desktop.py
```

This experiment sends a learner-selected question to that fixed loopback endpoint. There is no browser listener, hosted account or automatic download. Confirm the model runs locally and disable remote features in the local runtime. Use synthetic questions only. The tutor is independent of the website and its practice history. The model can be wrong.

## Cloud gate

Personal provider code is dormant. Never enter a key in the web application. The Windows adapter uses the optional Python keyring Windows backend and otherwise allows session memory only. There is no packaged or signed native release. A saved credential is not automatically reused after startup.

Before any cloud release, verify the provider terms and intended age group, run Windows tests for save, restart, cancellation, deletion, crash redaction and revocation, add cost estimates and in-flight cancellation, and review the native packaging. Keep cloud connections off without that evidence. Do not spend money to run tests. A user-owned provider receives any future authorised request and could charge that user.

### Reproduce the CPU test

With Ollama installed, set OLLAMA_NO_CLOUD=1 in the server environment, keep loopback binding and start the server. If the small Qwen model is missing and you choose to download its approximately 398 MB of weights, run `ollama pull qwen2.5:0.5b`. Run `python companion/check_local.py` for direct model output. Check the wording manually. Number matching alone cannot establish correctness.

The desktop tutor separately handles narrowly phrased squares, speed and fourfold pendulum questions using formulas. Other replies are labelled drafts. The web app does not connect to the local server.

### Optional offline narration

On Python 3.12 install `espeakng-loader==0.2.4` for WAV export and `pocketsphinx==5.0.4` for the synthetic English test. Run `python companion/check_audio.py`. This uses a six-word grammar and synthesized test clips. It does not establish microphone accuracy or Hindi transcription quality.

### Local web launcher
With the model already running, start `python companion/local_studio.py` and open http://127.0.0.1:8173. Use **Ask local model**. This separate mode serves the same studio and accepts only question text from its own temporary session. Do not expose it to a LAN. Only synthetic inputs should be used in demos. Test via `python companion/live_studio_check.py`. The optional Tk window is a separate interface and keeps personal provider features disabled.

### Optional Windows check
In a Windows test session with Python and the keyring package already installed, `companion/windows-check.cmd` runs the Python suite and a credential diagnostic. The diagnostic writes a random throwaway value under a unique test name, reads it in a new Python process and removes just that entry. No API key or cloud service is used. Exit code 2 means the OS backend was unavailable.

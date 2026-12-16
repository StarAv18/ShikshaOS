# Desktop experiment

Use a Python 3 installation with Tk support. If you already have Ollama running on loopback with the local qwen2.5:0.5b model installed, start the desktop app from the repository root.

```sh
python companion/desktop.py
```

This experiment sends a learner-selected question to that fixed loopback endpoint. There is no browser listener, hosted account or automatic download. Confirm the model runs locally and disable remote features in the local runtime. Use synthetic questions only. The tutor is independent of the website and its practice history. The model can be wrong.

## Cloud gate

Personal provider code is dormant. Never enter a key in the web application. The Windows adapter uses the optional Python keyring Windows backend and otherwise allows session memory only. There is no packaged or signed native release. A saved credential is not automatically reused after startup.

Before any cloud release, verify the provider terms and intended age group, run Windows tests for save, restart, cancellation, deletion, crash redaction and revocation, validate estimated charges and cancellation with the approved provider, and review the native packaging. Keep cloud connections off without that evidence. Do not spend money to run tests. A user-owned provider receives any future authorised request and could charge that user.

### Reproduce the CPU test

With Ollama installed, set OLLAMA_NO_CLOUD=1 in the server environment, keep loopback binding and start the server. If the small Qwen model is missing and you choose to download its approximately 398 MB of weights, run `ollama pull qwen2.5:0.5b`. Run `python companion/check_local.py` for direct model output. Check the wording manually. Number matching alone cannot establish correctness.

The desktop tutor separately handles narrowly phrased squares, speed and fourfold pendulum questions using formulas. Other replies are labelled drafts. The web app does not connect to the local server.

### Optional offline narration

On Python 3.12 install `espeakng-loader==0.2.4` for WAV export and `pocketsphinx==5.0.4` for the synthetic English test. Run `python companion/check_audio.py`. This uses a six-word grammar and synthesized test clips. It does not establish microphone accuracy or Hindi transcription quality.

### Local web launcher
With the model already running, start `python companion/local_studio.py` and open http://127.0.0.1:8173. Use **Ask local model**. This separate mode serves the same studio and accepts only question text from its own temporary session. Do not expose it to a LAN. Only synthetic inputs should be used in demos. Test via `python companion/live_studio_check.py`. The optional Tk window is a separate interface and keeps personal provider features disabled.

### Optional Windows check
In a Windows test session with Python and the keyring package already installed, `companion/windows-check.cmd` runs the Python suite and a credential diagnostic. The diagnostic writes a random throwaway value under a unique test name, reads it in a new Python process and removes just that entry. No API key or cloud service is used. Exit code 2 means the OS backend was unavailable.

### Portable local studio

The default launcher opens a browser. Use `--no-browser` for a terminal session. Keep port 8173 for the same browser storage. A different port starts a separate browser origin. Close the server with Ctrl+C.

**Solve offline** accepts only known templates. Try `त्वरण -2 m/s से 4 m/s 3 s में` or `factor x² + 5x + 6`. A non-match prompts you to edit an example. This action never tries a model. **Ask local model** is separate. In the Tk tutor type `examples` or `मदद` to see supported patterns.

From a clean Git checkout with Python 3.12, Node 22+ and Git, choose an unused output directory outside the repository.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
python -m unittest discover -s companion
python -m pip install pyinstaller==6.22.3
python companion/build_studio.py ../portable
node tests/portable.cjs ../portable/ShikshaOS/ShikshaOS
```

On Windows append .exe to the last argument. Build on each target OS. Keep the whole output ShikshaOS folder together. The bundled executable runs the loopback studio with its own Python runtime. No model weights, signed installer or Tk credential UI are included. This is a local test build. Windows packaging still needs a passing Windows run.

In the Tk tutor, use Escape or **Cancel request** to interrupt an active model connection. Pending connection establishment can take until the socket timeout. Cancellation discards late answers. It cannot retract work a provider has received. Browser cancellation remains display-only. Cloud UI remains hidden and the personal budget is unset.

### Optional English voice examples in Tk

Use Python 3.12 with the speech dependencies above and run `python companion/desktop.py`. **Open WAV** accepts mono 16-bit PCM, 8–48 kHz, up to four seconds and 2 MB. Try a single word from gravity, speed, square, motion, pendulum or velocity. A compatible 16 kHz microphone adds **Record topic** with a separate consent dialog. Only approve if you want to record. Escape cancels. No audio file is created by the microphone path. Review the suggested example and edit its numbers before pressing Ask. A constrained decoder can incorrectly map unrelated speech to one of these words. Hindi narration and browser speech remain separate.

Run `python companion/check_audio.py` for synthetic clips, `python companion/check_desktop.py` on a test display for the Tk controls and `python companion/voice_input.py` for an optional device check. A live recording requires typing YES at the prompt. The portable web studio does not include these optional Tk dependencies.

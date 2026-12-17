# Desktop experiment

Use a Python 3 installation with Tk support. If you already have Ollama running on loopback with the local qwen2.5:0.5b model installed, start the desktop app from the repository root.

```sh
python companion/desktop.py
```

This experiment sends a learner-selected question to that fixed loopback endpoint. There is no browser listener, hosted account or automatic download. Confirm the model runs locally and disable remote features in the local runtime. Use synthetic questions only. The tutor is independent of the website and its practice history. The model can be wrong.

## Cloud gate

Personal provider code is dormant. Never enter a key in the web application. The Windows adapter uses the optional Python keyring Windows backend and otherwise allows session memory only. The portable Tk build excludes keyring. No signed installer has been released. A saved credential is not automatically reused after startup.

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

In the Tk tutor, use Escape or **Cancel request** to interrupt an active model connection. Pending connection establishment can take until the socket timeout. Cancellation discards late answers. It cannot retract work a provider has received. The local studio also closes the active model transport when the browser disconnects. A model engine may still finish work already received. Cloud UI remains hidden and the personal budget is unset.

### Optional English voice examples in Tk

Use Python 3.12 with the speech dependencies above and run `python companion/desktop.py`. **Open WAV** accepts mono 16-bit PCM, 8–48 kHz, up to four seconds and 2 MB. Try a single word from gravity, speed, square, motion, pendulum, velocity, subtraction, substitution, parabola or quadratic. A compatible 16 kHz microphone adds **Record topic** with a separate consent dialog. Only approve if you want to record. Escape cancels. No audio file is created by the microphone path. Review the suggested example and edit its numbers before pressing Ask. A constrained decoder can incorrectly map unrelated speech to one of these words. Hindi narration and browser speech remain separate.

Run `python companion/check_audio.py` for synthetic clips, `python companion/check_desktop.py` on a test display for the Tk controls and `python companion/voice_input.py` for an optional device check. A live recording requires typing YES at the prompt. The portable web studio does not include these optional Tk dependencies.

### Portable Tk tutor

This separate local executable has no HTTP listener. Use a Python 3.12 environment with Tk and PyInstaller 6.22.3 on the target operating system. Run from the checkout and choose fresh output directories outside the project.

```sh
python companion/build_desktop.py ../native-lite
python companion/build_desktop.py ../native-voice --voice
```

The second command additionally requires espeakng-loader 0.2.4, pocketsphinx 5.0.4, sounddevice 0.5.6 and a working PortAudio installation. Linux needs the PortAudio runtime and development link during packaging. The builder starts the resulting executable with `--self-test` in an empty directory. Add `--window` on a test display to check visible Tk controls. Preserve the entire ShikshaTutor directory including symlinks. Use `ShikshaTutor --self-test` for offline checks or launch without arguments to open the tutor. Use `ShikshaTutor.exe` on Windows. A successful adapter import alone cannot confirm microphone input.

On Windows with Git, Python 3.12 including Tk and a desktop session, `companion\windows-build.cmd` builds both the browser studio and the basic Tk tutor. It downloads PyInstaller into a temporary virtual environment and runs the Python suite and smoke checks. The command prints the two output paths. Move the folders before temporary cleanup. No key, model download or credential write is required. The separate opt-in `windows-check.cmd` exercises the disposable Windows vault diagnostic. Windows execution is still unverified. These are local test builds. Review all bundled dependency licences before redistribution.

### Check the credential boundary

Run `python -m unittest discover -s companion -p test_privacy.py -v`. OpenSSL is required for the disposable localhost certificate. The Windows check also looks in the standard Git for Windows installation. No certificate is installed on the system. The tests use a random marker and an in-process fixture on 127.0.0.1. The fixture replaces the destination in the test process only. It checks TLS trust, request headers and body, redirect refusal, echo handling and sanitized tracebacks. Never supply a real credential. These tests give no evidence of eligibility, provider billing, Windows persistence or OS crash-dump behavior.

The native UI shows input and output token counts only when available. A formula result or malformed count does not produce a receipt. Counts belong to the current answer and are excluded from narration and the browser’s lesson export. Disconnect cancels a pending personal request and attempts to delete the application credential. Failed removal blocks further reads in the current vault instance. Revocation at a provider is a separate operation. The personal connection UI stays off.

### WAV-only desktop build

Install Python 3.12 with Tk and Git. In a fresh virtual environment, run from the project root with a new output directory outside the checkout.

```sh
python -m pip install pyinstaller==6.22.3 espeakng-loader==0.2.4 pocketsphinx==5.0.4
python companion/build_desktop.py ../native-wav --wav
```

Use Open WAV to select a short mono clip. Say “parabola” for the vertex example or “quadratic” for factorisation. Check the suggested numbers before asking. All ten commands work as topic shortcuts. They do not transcribe arbitrary speech. The build excludes the microphone adapter and keyring. Its executable self-test checks ten synthetic English clips, their lesson numbers and audible Hindi narration. A physical recording and the visible window require separate testing.

The separate Windows source diagnostic expects keyring 25.6.0 and pywin32-ctypes 0.2.3. It checks the actual persistence metadata for a disposable entry before testing a second process and deletion. The adapter must accept device-local persistence. No personal key is required.

# ShikshaOS
AI Learning Infrastructure for Bharat

## Learning Studio • browser prototype

Study ten original notes in English, Hinglish or Hindi, practise substitution and mechanics, and try eight interactive labs. Search uses sparse text vectors and a small phrase dictionary on the device. Results link to their source notes and prerequisite topics. A local Ollama option is available through a separate Python launcher. The hosted site uses no model API.

Try `y = (x − 3)² − 1` in Learn and open the matching graph. After missing a question with prerequisites, see the 24-hour review schedule in Learn or Progress. Inspect sample answers in the teacher demo. Both classes are synthetic and separate from personal progress.

### Run

The web runtime needs only the static files in `dist/`. Use a dedicated local port.

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

On Windows use `py` in place of `python3`. Open [localhost:8080](http://localhost:8080). Search for “jhula”, follow the pendulum note and change gravity. Switch to Practice, submit an answer and check Progress. The original [Algebra Lab](dist/algebra.html) has its own history.

### Study modes

- **Offline** — extract the files together, then open `dist/index.html`. A browser may limit saved progress for local files. The core lessons and labs need no internet. Search .txt or .md notes in memory and inspect the source lines.
- **Quiz** — take a five-question check on the home page. It prioritises due topics, then unseen topics, then weaker upcoming ones. Leaving early keeps submitted answers.
- **Local model** — with a local-only Ollama instance and qwen2.5:0.5b installed, run `python companion/local_studio.py` and open [the local studio](http://127.0.0.1:8173). No paid endpoint or remote fallback is enabled.
- **Teacher demo** — compare synthetic classes and explore the fitted seven-day return model. Recreate the model with `python -m pip install -r ml/requirements.txt` in a virtual environment, then `python ml/experiment.py`. Results apply only to this synthetic experiment.

### Test

Use Node 22 or 24, npm and Python 3.11+. The DOM suite uses jsdom only in development. No cloud account is required.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
python3 -m unittest discover -s companion
```

For optional browser regression on a development machine, install Playwright in a virtual environment, run `python -m playwright install chromium`, then run `python tests/browser.py`.

### Privacy and scope

- No student accounts, real class records, owner API keys or paid services. Teacher demo works from two synthetic cohorts. Data stays in the browser profile, so use separate profiles on shared computers.
- Practice questions and hints are available in English, Hinglish and Hindi. Speech needs an installed local voice or recognition pack. If unavailable, type. The hosted private preview does not cache authenticated pages for offline use.
- The [local web launcher and native app](companion/README.md) run on your device. Live cloud requests are disabled. No provider key belongs in the website.
- Progress estimates are illustrative. A quiz score, a mastery estimate and a teacher check-in suggestion describe different things.

### Engineering notes

[Roadmap](docs/ROADMAP.md) · [Instructions](AGENTS.md) · [Architecture](docs/ARCHITECTURE.md) · [Cost policy](COST_POLICY.md) · [Learning notebook](docs/LEARNING_NOTEBOOK.md) · [Test ledger](docs/TEST_LEDGER.md) · [Release procedure](docs/DEPLOYMENT.md)

Developed by Aman Kumar | IIT Delhi

[Demo walkthrough](docs/DEMO_SCRIPT.md) · [Interview questions](docs/INTERVIEW_QA.md) · [Results](docs/BENCHMARKS.md) · [Math](docs/AI_ML_MATH.md) · [Known issues](docs/BUG_DIARY.md) · [Storage](docs/DATABASE.md) · [Decisions](docs/DECISIONS.md)

### Offline worked examples

Use Python 3.12 and run `python companion/local_studio.py`. Pick one of ten examples, edit the numbers and choose **Solve offline**. This works without Ollama, an API key or internet access. The separate **Ask local model** option can use a local Ollama installation. The private hosted site is unchanged. See [portable build instructions](companion/README.md). The npm test suite now also requires Python on PATH.

### Recover practice and retry mistakes

Open Progress after a miss. Review the linked prerequisite or retry the same question. Correct retries close the item and preserve both attempts. Learn resumes the last practised topic. Settings → Export JSON saves a local practice backup. On another device open Settings → Restore a lesson backup. Confirm the replacement only after exporting any history you want to keep. Lab scores and notes stay separate.

The optional Tk tutor can turn ten English voice commands into editable practice examples. See [voice setup and checks](companion/README.md). It never automatically submits a recording or generated question.

### Verify lesson sources

Search for “turning point” and expand Check the source for the card, edition and language. The source excerpt comes directly from the matching lesson. The prerequisite section links to both Squares and Substitution. Try “७ का वर्ग क्या है?” or “त्वरण १४ m/s से २ m/s ३ s में” for local calculations. Run `node tests/evidence.cjs` to check the graph and all 30 SHA-256 fingerprints. After intentionally reviewing changed original material, regenerate the manifest with `node tests/evidence.cjs --write` and review its diff.

### Desktop build and verification

See [portable Tk instructions](companion/README.md) for a basic arithmetic tutor or a version with optional local voice support. Build on the target OS. Windows users with Python 3.12 and Git can run `companion\windows-build.cmd` from a checkout. The portable builds exclude personal cloud access. The existing hosted app is independent of these local tools.

### Native privacy checks

Run `python -m unittest discover -s companion` with Python 3.12 and an OpenSSL executable supporting `req -addext`. On Windows Git for Windows can supply OpenSSL. The local test server receives synthetic requests only. Personal cloud use stays disabled. The Tk tutor displays valid model-reported token counts for the current answer without exporting them.

For a desktop tutor with file-based speech and no microphone adapter, follow the [WAV-only build instructions](companion/README.md). For offline browser regression testing, install Python Playwright and its Chromium browser, then run `python tests/browser.py`. Set CHROMIUM_PATH to use an installed Chromium executable. This test starts its own temporary loopback server and uses fresh browser contexts.

### Desktop practice without a model

From an extracted project folder on Windows with Python 3.12, Tk and the Python launcher installed, double-click `companion/windows-start.cmd`. On Linux use `python companion/desktop.py`. Choose one of 20 English or Hindi examples, edit the numbers and press **Ask**. Unsupported questions stay on the device. **Ask Ollama** is a separate action for a local model that you have already installed. Neither the launcher nor Ask installs packages or downloads weights.

### Editable offline examples

Open Learn and choose **Edit a worked example**. Pick English or Hindi, edit the numbers and press Search. All ten lessons have examples in both languages. For example, try `परास १० m/s ४५ डिग्री g=१० m/s²`. The result is 10 m for level ground without drag. Change the launch speed to 20 m/s to get 40 m. A vertex can be calculated outside the graph controls. Only supported settings get a link into Algebra. The local Python launcher shares this picker and also provides Solve offline.

## Reproduce the v8 release checks

Use a clean checkout, Node with npm, Python 3.12 in a virtual environment, OpenSSL and Chromium. Supply the original ZIP and a separate checkout of the site files. The [release report](docs/RELEASE_REPORT.md) records the tested revisions.

```sh
npm ci --ignore-scripts --no-audit --no-fund
python -m pip install -r ml/requirements.txt playwright
python -m playwright install chromium
python tests/release.py ../ShikshaOS_Offline_v8.zip --site-dist ../site/dist
```

If Chromium is already installed, set CHROMIUM_PATH to the executable and skip its installation. The comparison expects the flat v8 asset layout. The browser test serves the site copy on loopback. No account or API key is required.

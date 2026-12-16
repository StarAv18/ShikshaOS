# ShikshaOS
AI Learning Infrastructure for Bharat

## Learning Studio • browser prototype

Study ten original notes in English, Hinglish or Hindi, practise substitution and mechanics, and try three interactive labs. Search uses sparse text vectors and a small phrase dictionary on the device. Results link to their source notes and prerequisite topics. A general-purpose chatbot is outside this release.

### Run

The web runtime needs only the static files in `dist/`. Use a dedicated local port.

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

On Windows use `py` in place of `python3`. Open [localhost:8080](http://localhost:8080). Search for “jhula”, follow the pendulum note and change gravity. Switch to Practice, submit an answer and check Progress. The original [Algebra Lab](dist/algebra.html) has its own history.

### Test

Use Node 22 or 24, npm and Python 3.11+. The DOM suite uses jsdom only in development. No cloud account is required.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
python3 -m unittest discover -s companion
```

For optional browser regression on a development machine, install Playwright in a virtual environment, run `python -m playwright install chromium`, start the local server and run `python tests/browser.py`.

### Privacy and scope

- No student accounts, real class records, owner API keys or paid services. Teacher demo works from two synthetic cohorts. Data stays in the browser profile, so use separate profiles on shared computers.
- English practice questions have multilingual lesson explanations. Speech needs an installed local voice or recognition pack. If unavailable, type. The hosted private preview does not cache authenticated pages for offline use.
- The [experimental desktop app](companion/README.md) is separate. Live cloud requests are disabled. No provider key belongs in the website.
- Progress estimates are illustrative. A quiz score, a mastery estimate and a teacher check-in suggestion describe different things.

### Engineering notes

[Roadmap](docs/ROADMAP.md) · [Instructions](AGENTS.md) · [Architecture](docs/ARCHITECTURE.md) · [Cost policy](COST_POLICY.md) · [Learning notebook](docs/LEARNING_NOTEBOOK.md) · [Test ledger](docs/TEST_LEDGER.md) · [Release procedure](docs/DEPLOYMENT.md)

Developed by Aman Kumar | IIT Delhi

# ShikshaOS
AI Learning Infrastructure for Bharat

## Algebra Lab · Class 10

Explore **y = a(x − h)² + k** by changing curvature and moving the vertex. Switch between English and Hinglish explanations, predict y and check the substitution step by step.

Try this experiment. Start with the default graph, set h to 3 and leave k at −1. The minimum moves one unit right. What happens to the minimum when a becomes negative?

## Run locally

Use Node.js for checks and Python 3 for a local static server. There are no packages to install.

```sh
node --check dist/app.js
node test.cjs
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

On Windows, substitute `py` for `python3`. Open [localhost:8080](http://localhost:8080). The tracked files in `dist/` are the application source.

## Data and costs

The lab stores correct and total attempt counts in the browser when storage is available. Clear history resets them. The application makes no AI requests and requires no API keys. See the [cost policy](COST_POLICY.md).

## Project notes

- [Roadmap](docs/ROADMAP.md) and [Codex instructions](AGENTS.md)
- [Hinglish learning notebook](docs/LEARNING_NOTEBOOK.md)
- [Test ledger](docs/TEST_LEDGER.md)

The current release covers the interactive lab. Voice tutoring, AI retrieval, user-owned keys and teacher analytics are planned.

Developed by Aman Kumar | IIT Delhi

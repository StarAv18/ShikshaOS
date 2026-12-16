# ShikshaOS | Codex operating instructions
Read before editing. Preserve the existing working lab and user changes. Use the accompanying build guide as the backlog. Implement in seven milestones. Finish each with tests, an evidence log, a Hinglish notebook entry and a focused commit. Never substitute a mock for a live integration.

## Hard limits
- Owner spend must stay at INR 0. No payment methods, paid subscriptions, automatic upgrades, overages, trials, rented GPUs, metered CI or developer-funded AI keys. Keep cloud services off unless enforced free caps are verified and recorded in COST_POLICY.md. Warn at 75 percent, halt at 90 percent or if usage is unknown. Never fall back to a paid route. Keep downloaded practice available.
- Use synthetic data only in demos. No child data or external AI for student accounts until privacy, consent and provider eligibility are reviewed. No punitive decisions. Only licensed content with traceable citations.
- BYOK requires an explicit user choice. Keys enter only through the trusted native companion, stay in OS-protected storage or session memory and travel over TLS only to the chosen approved provider. No secrets in DOM, browser storage, backend, logs, reports, telemetry, URLs, Git or exports. Reject redirects, unknown providers and unauthenticated calls. Disable cloud BYOK if tests fail. No silent billing.
- Footer on every screen must credit Developed by Aman Kumar | IIT Delhi. Support keyboard, mobile, accessible errors, reduced motion and text fallback. No fake analytics or disabled controls pretending to work.

## Pipeline
1. Inspect git status and project instructions. Use a feature branch on the authorized GitHub repository. Never change visibility, force push, overwrite user work or print secrets.
2. Preserve the lab, then build retrieval, voice, simulations, learning analytics, native BYOK and release checks in that order. Track each feature as passed, failed, blocked or pending. Hide incomplete paths.
3. Run node --check dist/app.js and node test.cjs on the starter. Add automated tests for every new component, including isolation, budget exhaustion and provider failure. Run all applicable suites and a clean build. Fix failures and retest. Never suppress required checks.
4. Update docs/LEARNING_NOTEBOOK.md in Hinglish with intuition, equations, examples, implementation, alternatives, real bugs and interview questions. Maintain README, cost register, architecture, test ledger and rollback notes.
5. Inspect staged changes for credentials. Push only to the intended GitHub branch. Verify remote SHA. Respect required reviews. Publish only the tested revision to an authorized zero-cost destination. Verify live behavior and roll back to a known good revision on regression. Report actual URL, SHA, tests and gaps. No live proof means unverified.

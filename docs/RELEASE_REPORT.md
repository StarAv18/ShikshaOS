# ShikshaOS v8 · 17 December 2026

The existing [owner-only deployment](https://shikshaos-algebra-682f99.iitd-8306.chatgpt.site) remains unchanged. The release checks use the [application at PR #11](https://github.com/StarAv18/ShikshaOS/commit/227aaed9f21ec1653f47b5ced62500154bb8213c) and site checkout `5abcec1da38255b46095554d2972d8c4f122ef5c`. See the [reproduction commands](../README.md#reproduce-the-v8-release-checks).

## Passed locally

| Check | Evidence |
| --- | --- |
| Distribution | 19 web assets identical in the repository, site checkout and ShikshaOS_Offline_v8.zip. A changed script and an unexpected ZIP entry each failed comparison. |
| Offline Chromium 158 | At 360, 768 and 1440 px, search, source, Hindi lesson, Earth and Moon lab, reset, quiz and progress worked offline. Reload kept the score with storage allowed and cleared it at 360 px with storage denied. |
| Web and retrieval | 2,646 evaluations, 378 graph round trips, 240 synthetic answers, 30 evidence hashes and 20 bilingual templates passed. Hybrid top result matched 20 of 20 curated queries versus 13 for keywords. |
| Synthetic model | Recomputed the saved benchmark with scikit-learn 1.8.0. AUROC was 0.703 versus 0.640 for the baseline. Brier score was 0.220 versus 0.235. These compare simulated outcomes only. |
| Companion | 37 Python tests passed. Packaged Linux studio and Tk builds exercised 20 editable examples, unsupported queries, cancellation, Hindi narration and 10 generated English speech commands. |

ZIP SHA-256 `7e8ed9f886bbc4489f7109ef1f51032df5224dfdc24f543aec0a78339d78b895`

## Evidence still needed

- Hosted session — verify the same journey after owner sign-in, including reload and offline caching under the host's actual response headers.
- Windows — require a successful Windows job covering credential persistence and packaging. The Linux virtual display cannot establish either result.
- Physical speech — check permission denial, a real recording, interruption and audible playback on a supported device.
- Cloud BYOK — stays disabled. No verified hard free limit or eligible live provider session was available. Synthetic TLS checks cover local behavior only.
- Learning outcomes — no learner data collected. Before a field study, review consent, privacy and eligibility. Use equivalent pre-test and post-test questions, a delayed assessment and report attrition. Keep student data out of this repository.

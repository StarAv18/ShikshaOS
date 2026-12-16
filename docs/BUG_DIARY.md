# Debug diary

| Observation | Change | Evidence |
| --- | --- | --- |
| Two consecutive vertex questions could repeat the same answer | Vary the second parameter on successive attempts | Node regression compares the first two targets |
| Local model stopped mid-explanation | Shorter prompt and larger token cap | Raw CPU integration returned concise answers |
| Local model answered 1 s for a fourfold change in length from a 2 s period | Route the supported pattern to the formula solver | Response now shows 2 × √4 = 4 s |
| Returning from Algebra Lab opened a directory when launched from disk | Target index.html explicitly | File-only integration checks the resolved URL |
| Recognition events could arrive after cancellation | Invalidate the previous turn when stopping audio | Voice test ignores a delayed transcript |

Pending checks include a real microphone on Windows, OS credential storage, provider eligibility and authenticated browser testing on the private host. Simulated recognition and vault mocks do not cover these.

# Evidence summary

| Check | Observed | Limits |
| --- | --- | --- |
| Quadratic evaluation | 2,646 numerical checks over 378 parameter sets | Generated grid |
| Lesson retrieval | 6/10 keyword, 10/10 hybrid top-1 | Curated queries, includes known aliases |
| Quiz translations | 1,200 topic, parameter and language combinations | Consistency and presence, no independent language assessment |
| Synthetic prediction | Held-out AUROC 0.703 vs 0.640, Brier 0.220 vs 0.235 | Artificial outcomes, 1,200 train and 300 test learners |
| CPU Qwen sample | 2.41 s, 0.81 s, 2.07 s for three requests | One numerical error, no throughput claim |
| Synthetic speech | 10/10 English commands recognised, Hindi and English speech rendered | Restricted grammar, generated input |

Run npm test, Python unittest discovery under companion and the optional scripts documented in companion/README.md. The synthetic ML benchmark is frozen in dist/benchmark.js. No accelerator, paid API or performance claims on real classrooms.

The additional bilingual and Hinglish regression set in tests/evidence.cjs has one target per query. Keyword top-1 was 13/20 and Recall@4 was 14/20. Reciprocal rank fusion plus prerequisite expansion achieved 20/20 for both. These are curated examples with alias overlap. Expansion can include a correct prerequisite even when the first result is wrong. This comparison does not isolate individual feature effects.

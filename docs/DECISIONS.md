# Engineering decisions

1. **Static runtime.** A small curriculum and deterministic simulations need no hosted service. Plain scripts make the offline file distribution possible. Additional dependencies are confined to development and optional device tools.
2. **Curated retrieval.** Every matched lesson has an inspectable source and prerequisite chain. The dictionary has finite coverage. Show unrecognised requests honestly.
3. **Computation before generation.** Arithmetic and assessment scoring use explicit functions. A small local model may supply a draft and cannot change scores.
4. **Separate local launcher.** The private website never probes loopback. The optional Python server is limited to the same computer. It exposes no provider secrets or arbitrary proxy. It assumes a trusted single-user machine.
5. **Synthetic demo only.** Teacher views cannot observe individual practice sessions. A real pilot needs access control, consent, verified provider suitability, privacy review and real validation. No synthetic model should inform a decision about an actual learner.

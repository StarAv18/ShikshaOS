"""Live free loopback check. Requires the locally installed model."""

import re
from time import monotonic

from provider import LOCAL_MODEL, ask

examples = [
    ("Compute 3 squared. Give just the result.", 9),
    (
        "A pendulum has a period of 2 s. Its length quadruples. Because the period scales with the square root of length, its period doubles. What is the new period in seconds?",
        4,
    ),
    (
        "Calculate the average speed in metres per second for 60 metres in 5 seconds.",
        12,
    ),
]
if __name__ == "__main__":
    print(LOCAL_MODEL)
    for prompt, number in examples:
        start = monotonic()
        answer = ask(prompt, "local", None)
        assert answer.strip()
        print(
            round(monotonic() - start, 2),
            "s",
            "contains expected number"
            if re.search(r"(?<![\d.])" + str(number) + r"(?!\d)", answer)
            else "needs review",
            answer[:180],
        )

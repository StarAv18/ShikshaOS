"""Answer narrow, verifiable patterns first. Model guesses are never used for grading."""

import re

from formulas import worked
from provider import ask


def solve(question):
    q = " ".join(question.lower().split()).strip(" ?.।").replace("−", "-")
    answer = worked(q)
    if answer:
        return answer
    num = r"(\d{1,5}(?:\.\d{1,3})?)"
    match = re.fullmatch(
        r"(?:compute |what is )?(-?\d{1,5})(?: squared|²|\^2)(?:\. give just the result)?",
        q,
    )
    if match:
        v = int(match[1])
        if v < 0 and "squared" not in q:
            return None
        return f"({v}) × ({v}) = {v * v}. Field note 03 · Squares."
    match = re.fullmatch(
        r"(?:calculate the average speed in metres per second for |speed )?"
        + num
        + r" (?:m|metres|meters) in "
        + num
        + r" (?:s|seconds)",
        q,
    )
    if match:
        d, t = map(float, match.groups())
        if t == 0:
            return "Elapsed time must be positive."
        return f"Average speed = {d:g} ÷ {t:g} ≈ {d / t:.6g} m/s. Field note 06."
    match = re.fullmatch(
        r"(?:a )?pendulum (?:has a period of |period )"
        + num
        + r" (?:s|seconds)[.,]? (?:its )?length quadruples(?:\. because the period scales with the square root of length, its period doubles)?(?:\. what is the new period(?: in seconds)?)?",
        q,
    )
    if match:
        t = float(match[1])
        if t <= 0:
            return "The period must be positive."
        return f"New period = {t:g} × √4 = {2 * t:g} s. Small swings, unchanged gravity. Field note 10."
    return None


def reply(text, target, vault, approved=False, cancel=None, quote=None, receipt=None):
    if target in ("local", "offline"):
        result = solve(text)
        if result:
            return "Formula check\n" + result
        if target == "offline":
            return (
                "No matching formula. Choose an example and edit its numbers. "
                "No question was sent.\nउदाहरण चुनें और उसके अंक बदलें।"
            )
    return "Generated draft • verify with the lesson notes\n" + ask(
        text,
        target,
        vault,
        approved=approved,
        cancel=cancel,
        quote=quote,
        receipt=receipt,
    )

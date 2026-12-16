"""Reproducible synthetic experiment. No identifiable learners or external inputs."""

import json
import math
import random
from pathlib import Path

from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score


def simulate():
    rng = random.Random(3107)
    records = []
    for student in range(1500):
        gap = rng.randrange(13)
        score = rng.randint(3, 10)
        ability = rng.gauss(0, 0.85)
        # Days until next visit, measured after this learner's snapshot.
        rate = math.exp(-1.6 - 0.15 * gap + 0.19 * (score - 6) + ability)
        wait = int(rng.expovariate(rate)) + 1
        records.append((student, student // 100, gap, score, wait))
    return records


def run():
    rows = simulate()
    train = [r for r in rows if r[1] < 12]
    test = [r for r in rows if r[1] >= 12]
    assert not {r[0] for r in train} & {r[0] for r in test}
    assert max(r[1] for r in train) < min(r[1] for r in test)

    def measure(columns):
        matrix = lambda data: [[r[k] for k in columns] for r in data]
        target = lambda data: [int(r[4] > 7) for r in data]
        model = LogisticRegression().fit(matrix(train), target(train))
        predicted = model.predict_proba(matrix(test))[:, 1]
        actual = target(test)
        rates, means = calibration_curve(
            actual, predicted, n_bins=4, strategy="quantile"
        )
        return {
            "weights": model.coef_[0].round(7).tolist(),
            "bias": round(float(model.intercept_[0]), 7),
            "auc": round(float(roc_auc_score(actual, predicted)), 3),
            "brier": round(float(brier_score_loss(actual, predicted)), 3),
            "calibration": list(zip(means.round(3).tolist(), rates.round(3).tolist())),
        }

    result = {
        "synthetic": True,
        "train": len(train),
        "test": len(test),
        "gapOnly": measure([2]),
        "model": measure([2, 3]),
    }
    result["returns"] = [sum(r[4] <= d for r in test) for d in (7, 30, 90)]
    assert result["returns"] == sorted(result["returns"])
    return result


if __name__ == "__main__":
    payload = json.dumps(run(), ensure_ascii=True, allow_nan=False, indent=2)
    Path(__file__).resolve().parents[1].joinpath("dist/benchmark.js").write_text(
        "const benchmark = " + payload + ";\n"
    )
    print(payload)

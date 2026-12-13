import pytest
import numpy as np
from dataclasses import FrozenInstanceError
from src.thresholds import lock


@pytest.mark.parametrize(
    "n,limit,explore", [(1999, 19, True), (2000, 20, False), (38546, 385, False)]
)
def test_budget(n, limit, explore):
    y = [0] * n + [1]
    s = [0.4] * n + [0.8]
    rule = lock(y, s, 0.01, source="validation")
    assert rule.budget == limit and rule.exploratory == explore
    if n == 38546:
        assert lock(y, s, 0.05, source="validation").budget == 1927
    with pytest.raises(FrozenInstanceError):
        rule.threshold = 0
    assert rule.evaluate([0, 1], [0.9, 0.8]) == dict(fpr=1.0, recall=1.0, exceeded=True)


@pytest.mark.parametrize("s", [[1, np.nan], [1, np.inf], [1, -np.inf], [1]])
def test_bad(s):
    with pytest.raises(ValueError):
        lock([0, 1], s, 0.01, source="validation")


def test_source_and_classes():
    for source, y in [
        ("test", [0, 1]),
        ("inner_train", [0, 1]),
        ("validation", [1, 1]),
        ("validation", [0, 0]),
    ]:
        with pytest.raises(ValueError):
            lock(y, [1, 2], 0.01, source=source)


def test_ties_and_none():
    rule = lock([0, 1], [0.7, 0.7], 0.01, source="validation")
    assert np.isposinf(rule.threshold)
    assert rule.evaluate([0, 1], [1, 1])["recall"] == 0
    y = [0] * 100 + [1, 1, 1]
    s = [0.2] * 98 + [0.7, 0.6] + [0.9, 0.7, 0.6]
    rule = lock(y, s, 0.01, source="validation")
    assert rule.threshold == 0.7 and rule.evaluate(y, s)["recall"] == 2 / 3
    assert (
        lock([0] * 100 + [1], [0.2] * 100 + [0.9], 0.05, source="validation").threshold
        == 0.9
    )


def test_lowest_fp_for_same_tp():
    assert (
        lock(
            [0] * 100 + [1], [0.7] + [0.2] * 99 + [0.9], 0.01, source="validation"
        ).threshold
        == 0.9
    )


@pytest.mark.parametrize("scores", [[0.1, 0.9], [0.7, 0.7]])
def test_standard_json(scores):
    import json
    from src.thresholds import Locked

    obj = lock([0, 1], scores, 0.01, source="validation")
    encoded = json.dumps(obj.to_dict(), allow_nan=False)
    assert Locked.from_dict(json.loads(encoded)) == obj
    assert ('"+Infinity"' in encoded) == (scores[0] == scores[1])


@pytest.mark.parametrize(
    "change",
    [
        {"threshold": v}
        for v in [
            float("nan"),
            float("inf"),
            -float("inf"),
            None,
            True,
            "inf",
            "0.5",
            {},
        ]
    ]
    + [
        {"budget": False},
        {"budget": -1},
        {"budget": 1},
        {"target": 0.03},
        {"normal_validation": 0},
        {"extra": 1},
    ],
)
def test_bad_record(change):
    from src.thresholds import Locked

    record = lock([0, 1], [0, 1], 0.01, source="validation").to_dict()
    with pytest.raises(ValueError):
        Locked.from_dict({**record, **change})
    with pytest.raises(ValueError):
        Locked.from_dict({})

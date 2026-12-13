import numpy as np
import pytest
from src.preprocessing import Preprocessor, assert_disjoint


def fixture(model="logistic_regression"):
    p = Preprocessor("ciciomt", "main", model)
    return p, {k: np.array([1.0, np.nan, 3.0]) for k in sorted(p.allowed)}


def test_train_statistics():
    p, x = fixture()
    for source in ("test", "validation"):
        with pytest.raises(ValueError):
            p.fit(x, source=source)
    p.fit(x, source="inner_train")
    a = p.transform(x)
    assert np.allclose(a.mean(axis=0), 0) and np.allclose(a.std(axis=0), 1)
    assert (p.transform({k: np.array([100.0]) for k in x}) > 100).all()
    assert np.array_equal(a, p.transform(x))
    with pytest.raises(ValueError):
        p.fit(x, source="inner_train")
    with pytest.raises(ValueError):
        p.transform(dict(reversed(list(x.items()))))
    with pytest.raises(ValueError):
        p.transform({k: v.astype("f4") for k, v in x.items()})


@pytest.mark.parametrize(
    "name", ["Label", "Attack Category", "filename", "family", "IAT", "row_id"]
)
def test_forbidden(name):
    p, x = fixture()
    x[name] = np.zeros(3)
    with pytest.raises(ValueError):
        p.fit(x, source="inner_train")


def test_tree_and_overlap():
    p, x = fixture("random_forest")
    a = p.fit(x, source="inner_train").transform(x)
    assert np.array_equal(a[:, 0], [1, 2, 3])
    assert_disjoint([a], [a + 10])
    with pytest.raises(ValueError):
        assert_disjoint([a], [np.full_like(a, 2.0)])


def test_unseen():
    p = Preprocessor("wustl", "main", "catboost")
    x = {
        k: np.array(["a", "a"], object) if k in p.cats else np.ones(2)
        for k in sorted(p.allowed)
    }
    p.fit(x, source="inner_train")
    before = p.transform(x)
    x["Dir"][:] = ["other", None]
    after = p.transform(x)
    assert before.shape == after.shape and not np.array_equal(before, after)
    assert np.array_equal(after[0], after[1])

import json
import numpy as np
import pytest
import yaml
from src.validation_split import partition, conditions, POLICY, ROOT, build


def test_integrity_and_numeric_groups():
    x = np.array(
        [[float("1"), -0.0], [float("1.0"), 0.0]] + [[i, 2.0] for i in range(50)]
    )
    y = np.arange(len(x)) % 2
    val, stats = partition(x, y)
    assert stats["mixed_groups"] == 1 and stats["shared_vectors"] == 0
    assert val[0] == val[1] and val.dtype == bool
    assert sorted(np.r_[np.where(val)[0], np.where(~val)[0]]) == list(range(len(x)))
    assert np.array_equal(val, partition(x, y)[0])
    assert np.bincount(y[val]).tolist() == [5, 5]


def test_excluding_iat_joins_rows():
    x = np.array([[1.0, 3.0], [1.0, 4.0], [2.0, 3.0], [3.0, 4.0]])
    y = np.array([0, 0, 1, 1])
    assert partition(x, y)[1]["groups"] == 4
    val, stats = partition(x[:, :1], y)
    assert stats["groups"] == 3 and val[0] == val[1]


def test_collision(monkeypatch):
    class Collision:
        def digest(self):
            return bytes(16)

    monkeypatch.setattr(
        "src.validation_split.hashlib.blake2b", lambda *a, **kw: Collision()
    )
    with pytest.raises(ValueError, match="collision"):
        partition(np.arange(6).reshape(3, 2), np.array([0, 1, 1]))


def test_reject_external_folder(tmp_path):
    (tmp_path / "test.csv").touch()
    with pytest.raises(ValueError, match="train only"):
        build(tmp_path, tmp_path)


@pytest.mark.parametrize("dataset", ["ciciomt", "wustl"])
def test_real_schema(dataset):
    policy = yaml.safe_load(POLICY.read_bytes())
    meta = json.loads((ROOT / "docs/veri_denetimi.json").read_bytes())[dataset]
    cols = meta.get("columns", meta["feature_columns"])
    sets = conditions(policy, dataset, cols)
    for group in sets.values():
        assert set(group).isdisjoint(policy["never_input"])
    if dataset == "wustl":
        assert not set(sets["main"]).intersection(
            ["SrcMac", "DstMac", "SrcAddr", "DstAddr"]
        )
    else:
        assert set(sets["control"]) - set(sets["main"]) == {"IAT"}
    with pytest.raises(ValueError):
        conditions(policy, dataset, cols + ["filename"])


@pytest.mark.parametrize("feature", ["Attack Category", "filename", "family"])
def test_no_target_derivatives_even_in_control(feature):
    from src.split_guards import safe_model_feature_columns

    with pytest.raises(ValueError, match="Target"):
        safe_model_feature_columns(
            ["x", feature, "Label"], "Label", [], allow_suspected=True
        )

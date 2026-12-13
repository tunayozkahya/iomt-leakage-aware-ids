import math
import json
import runpy
import numpy as np
import yaml
from src.validation_split import ROOT


def test_plans():
    plan, search = [
        yaml.safe_load((ROOT / "configs" / f).read_bytes())
        for f in ["deney.yaml", "model_arama.yaml"]
    ]
    assert plan["models"] == list(search["models"])
    assert search["trials"] == 20 and search["seed"] == 11
    for cfg in search["models"].values():
        assert not set(cfg["fixed"]).intersection(cfg["grid"])
        assert math.prod(len(set(values)) for values in cfg["grid"].values()) >= 20
    assert len(plan["models"]) * 2 * search["trials"] == 200
    assert len(plan["models"]) * 2 * len(plan["seeds"]) == 50
    assert plan["resource_benchmark"]["threads"] == search["resources"]["threads"] == 4


def test_sensitivity():
    funcs = runpy.run_path(str(ROOT / "scripts/05_duyarlilik.py"))
    x = np.array([[1.0, 0.0], [1.0, 1.0], [2.0, 3.0]])
    assert len(funcs["groups"](x)[1]) == 3
    assert len(funcs["groups"](x, 1)[1]) == 2
    y = np.array([0] * 99 + [1])
    r = funcs["sensitivity"](y.astype(float), y)
    assert r["dominant"] and r["zero"] == r["residual"] == 1


def test_real_summaries():
    m, o, n = [
        json.loads((ROOT / "docs" / f).read_bytes())
        for f in [
            "bolme_20261214.json",
            "duyarlilik_overlap.json",
            "duyarlilik_nmi.json",
        ]
    ]
    assert o["train44_unique"] == m["groups"] and o["train44_excess"] == m["excess"]
    assert o["train45_unique"] + o["train45_excess"] == 7160831
    assert np.array_equal(
        np.add(o["test_overlap"], o["test_retained"]), [37607, 1576575]
    )
    assert len(n["features"]) == 45 and n["source"] == "inner_train"
    plan = yaml.safe_load((ROOT / "configs/deney.yaml").read_bytes())
    assert plan["test"]["keep_sha256"] == o["keep_sha256"]


def test_c_compatibility():
    from src.validation_split import check_policy, POLICY, conditions, digest
    import pytest

    text = POLICY.read_text(encoding="utf8")
    m = json.loads((ROOT / "docs/bolme_20261214.json").read_bytes())
    c = json.loads((ROOT / "docs/kosul_c_42.json").read_bytes())
    check_policy(m, text)
    with pytest.raises(ValueError):
        check_policy(m, text.replace("seed: 11", "seed: 12"))
    sets = conditions(yaml.safe_load(text), "ciciomt", m["columns"])
    assert len(sets["sensitivity"]) == 42
    assert set(sets["main"]) - set(sets["sensitivity"]) == {"Number", "Weight"}
    assert c["policy_v1"] == m["policy"] and digest(text.encode()) == c["policy_v2"]
    assert c["validation_sha256"] == m["validation_mask_sha256"]
    assert c["shared_internal"] == c["mixed_train"] == 0
    assert (
        c["keep_sha256"]
        == json.loads((ROOT / "docs/duyarlilik_overlap.json").read_bytes())[
            "keep_sha256"
        ]
    )


def test_c_audit_flags_conflict():
    audit = runpy.run_path(str(ROOT / "scripts/06_kosul_c.py"))["audit"]
    x = np.array([[1.0, 2.0], [1.0, 3.0], [1.0, 4.0], [2.0, 4.0]])
    r, keep = audit(x, np.array([0, 1, 1, 0]), 2, np.array([False, True]), [1])
    assert r["mixed_train"] == r["shared_internal"] == 1
    assert r["simulation_only"]["shared_vectors"] == 0
    assert keep.tolist() == [False, True]


def test_budget_and_cpu():
    plan, search = [
        yaml.safe_load((ROOT / "configs" / f).read_bytes())
        for f in ["deney.yaml", "model_arama.yaml"]
    ]
    h = plan["hyperparameter_search"]
    assert (
        h["search_fits"] + h["final_fits"] + h["sensitivity_fits"]
        == h["total_fits"]
        == 275
    )
    assert search["C"]["trials"] == 0 and search["C"]["inherit_parameters"] == "B"
    assert search["pre_import_environment"] == {
        k + "_NUM_THREADS": 4 for k in ["OMP", "MKL", "NUMEXPR", "OPENBLAS"]
    }

import numpy as np
import pytest
from src.feature_audit import audit, summarize, nmi


@pytest.mark.parametrize("source", ["validation", "test", "provider_train"])
def test_refuse_other_sources(tmp_path, source):
    with pytest.raises(ValueError, match="Inner train"):
        audit(tmp_path, {"source": source})


def test_information():
    assert nmi(np.array([[2, 0], [0, 2]])) == pytest.approx(1)
    assert nmi(np.array([[2, 2], [2, 2]])) == pytest.approx(0)
    result = summarize(np.ones(20), np.arange(20) % 2)
    assert result["constant"] and result["nmi"] == 0


def test_tied_quantiles():
    x = np.r_[np.zeros(9900), np.arange(100), np.nan]
    r = summarize(x, np.arange(len(x)) % 2)
    assert r["low_variation"] and r["nonfinite"] == 1
    assert r["method"] == "quantile" and r["bins"] <= 21
    assert np.sum(r["normal_attack_by_bin_missing_last"]) == len(x)


def test_tampered_training_cache(tmp_path):
    (tmp_path / "features.npy").write_bytes(b"validation")
    with pytest.raises(ValueError, match="Cache mismatch"):
        audit(tmp_path, {"source": "inner_train", "cache": {"features.npy": "wrong"}})

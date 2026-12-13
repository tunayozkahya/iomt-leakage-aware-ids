"""Fit once on inner training. Transform bounded batches in manifest order."""
import numpy as np
import yaml
from src.validation_split import POLICY, conditions


class Preprocessor:
    def __init__(self, dataset, condition, model):
        policy = yaml.safe_load(POLICY.read_bytes())
        cfg = policy[dataset]
        allowed = sum(
            (cfg[k] for k in ("identity", "proxy", "suspect", "traffic", "targets")), []
        )
        self.allowed = set(conditions(policy, dataset, allowed)[condition])
        if model not in (
            "logistic_regression",
            "random_forest",
            "xgboost",
            "lightgbm",
            "catboost",
        ):
            raise ValueError("Unknown model")
        self.scale = model == "logistic_regression"
        self.cats = (
            set()
            if dataset == "ciciomt"
            else set(
                [
                    "Dir",
                    "Flgs",
                    "SrcAddr",
                    "DstAddr",
                    "SrcMac",
                    "DstMac",
                    "Sport",
                    "Dport",
                ]
            )
        )
        self.schema = None

    def _check(self, columns):
        if set(columns) != self.allowed or len(columns) != len(self.allowed):
            raise ValueError("Unexpected or forbidden columns")
        schema = tuple((k, columns[k].dtype.str) for k in columns)
        if self.schema is not None and schema != self.schema:
            raise ValueError("Order or dtype drift")
        if len({len(v) for v in columns.values()}) != 1:
            raise ValueError("Length mismatch")
        for k, v in columns.items():
            if (
                v.ndim != 1
                or not len(v)
                or v.dtype.kind not in ("UO" if k in self.cats else "fiu")
            ):
                raise ValueError("Invalid column type")
        return schema

    @staticmethod
    def _tokens(v):
        return [
            ""
            if t is None or (isinstance(t, (float, np.floating)) and np.isnan(t))
            else str(t)
            for t in v
        ]

    def fit(self, columns, *, source):
        if source != "inner_train" or self.schema is not None:
            raise ValueError("Fit only once on inner_train")
        schema = self._check(columns)
        self.stats = {}
        self.vocab = {}
        for k, v in columns.items():
            if k in self.cats:
                self.vocab[k] = sorted(set(self._tokens(v)) - {""})
            else:
                finite = np.isfinite(v)
                if not finite.any():
                    raise ValueError("Entirely missing training feature")
                median = float(np.median(v[finite]))
                z = np.where(finite, v, median).astype("f8", copy=False)
                self.stats[k] = (median, float(z.mean()), float(z.std()) or 1.0)
        self.schema = schema
        return self

    def transform(self, columns):
        if self.schema is None:
            raise ValueError("Not fitted")
        self._check(columns)
        width = len(self.stats) + sum(len(v) + 1 for v in self.vocab.values())
        out = np.zeros((len(next(iter(columns.values()))), width), dtype="f8")
        j = 0
        for k, v in columns.items():
            if k in self.vocab:
                mapping = {t: i + 1 for i, t in enumerate(self.vocab[k])}
                codes = [mapping.get(t, 0) for t in self._tokens(v)]
                out[np.arange(len(v)), j + np.array(codes)] = 1
                j += len(mapping) + 1
            else:
                median, mean, std = self.stats[k]
                out[:, j] = np.where(np.isfinite(v), v, median)
                if self.scale:
                    out[:, j] -= mean
                    out[:, j] /= std
                j += 1
        if not np.isfinite(out).all():
            raise ValueError("Nonfinite output")
        return out


def assert_disjoint(left, right):
    """Compare transformed rows in bounded batches using one digest set per pair."""
    from hashlib import blake2b

    def keys(batches):
        for block in batches:
            a = np.asarray(block, dtype="<f8")
            if a.ndim != 2 or not np.isfinite(a).all():
                raise ValueError("Bad block")
            for row in np.where(a == 0, 0.0, a):
                yield blake2b(row, digest_size=16).digest()

    seen = set(keys(left))
    if any(k in seen for k in keys(right)):
        raise ValueError("Possible transformed overlap")

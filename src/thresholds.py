"""Attack-positive operating points with tied scores kept together."""
from dataclasses import dataclass
from decimal import Decimal
import math
import numpy as np


def checked(y, scores):
    y, s = np.asarray(y), np.asarray(scores)
    if (
        y.ndim != 1
        or s.shape != y.shape
        or s.dtype.kind not in "fiu"
        or not np.isfinite(s).all()
        or not np.isin(y, [0, 1]).all()
        or not (y == 0).any()
        or not (y == 1).any()
    ):
        raise ValueError("Finite scores and both binary classes required")
    return y, s.astype(float, copy=False)


@dataclass(frozen=True)
class Locked:
    threshold: float
    target: float
    normal_validation: int
    budget: int

    def __post_init__(self):
        if (
            type(self.normal_validation) is not int
            or self.normal_validation <= 0
            or type(self.budget) is not int
            or type(self.target) is not float
            or self.target not in (0.01, 0.05)
            or self.budget != int(Decimal(str(self.target)) * self.normal_validation)
            or type(self.threshold) not in (float, int)
            or not (-math.inf < self.threshold <= math.inf)
            or (type(self.threshold) is int and abs(self.threshold) > 2**53)
        ):
            raise ValueError("Invalid operating point")

    def to_dict(self):
        return dict(
            threshold="+Infinity" if self.threshold == math.inf else self.threshold,
            target=self.target,
            normal_validation=self.normal_validation,
            budget=self.budget,
        )

    @classmethod
    def from_dict(cls, data):
        if type(data) is not dict or set(data) != {
            "threshold",
            "target",
            "normal_validation",
            "budget",
        }:
            raise ValueError("Invalid fields")
        t = data["threshold"]
        if type(t) is str and t == "+Infinity":
            t = math.inf
        elif type(t) not in (int, float) or not -math.inf < t < math.inf:
            raise ValueError("Invalid threshold encoding")
        return cls(t, data["target"], data["normal_validation"], data["budget"])

    @property
    def exploratory(self):
        return self.target == 0.01 and self.normal_validation < 2000

    def evaluate(self, y, scores):
        y, s = checked(y, scores)
        positive = s >= self.threshold
        fpr = float(positive[y == 0].mean())
        return dict(
            fpr=fpr, recall=float(positive[y == 1].mean()), exceeded=fpr > self.target
        )


def lock(y, scores, target, *, source):
    if source != "validation" or target not in (0.01, 0.05):
        raise ValueError("Validation only, target 1% or 5%")
    y, s = checked(y, scores)
    n = int((y == 0).sum())
    budget = int(Decimal(str(target)) * n)
    order = np.argsort(s)[::-1]
    s = s[order]
    ends = np.r_[np.flatnonzero(s[:-1] != s[1:]), len(s) - 1]
    tp = np.r_[0, np.cumsum(y[order], dtype=np.int64)[ends]]
    fp = np.r_[0, ends + 1] - tp
    # Descending thresholds: first maximal TP also minimizes FP and maximizes threshold.
    i = int(tp[: np.searchsorted(fp, budget, side="right")].argmax())
    return Locked(
        float(s[ends[i - 1]]) if i else float("inf"), float(target), n, budget
    )

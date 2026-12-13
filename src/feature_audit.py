"""Descriptive statistics on the frozen inner-training cache only."""
import hashlib
import numpy as np
from src.validation_split import digest

REVIEW = {
    "IAT": ("Paketler arası zaman", "Yakalama düzeni veya trafik ritmi"),
    "Duration": ("Süre alanı", "Senaryo uzunluğu ve üretim tanımı doğrulanmalı"),
    "Rate": ("Trafik hızı", "Senaryo yükü veya gerçek saldırı yoğunluğu"),
    "Srate": ("Kaynak yönü hız göstergesi", "Yön ve trafik üreticisi etkisi"),
    "Drate": ("Hedef yönü hız göstergesi", "Yön ve trafik üreticisi etkisi"),
    "Number": ("Sayı göstergesi", "Pencere oluşum düzeni araştırılmalı"),
    "Weight": ("Ağırlık göstergesi", "Pencere büyüklüğü veya toplulaştırma etkisi"),
}
MEANINGS = {
    "Header_Length": "Başlık uzunluğu",
    "Protocol Type": "Protokol türü göstergesi",
    "Tot sum": "Toplam göstergesi",
    "Min": "Minimum",
    "Max": "Maksimum",
    "AVG": "Ortalama",
    "Std": "Standart sapma",
    "Tot size": "Toplam boyut",
    "Magnitue": "Büyüklük göstergesi",
    "Radius": "Yarıçap istatistiği",
    "Covariance": "Kovaryans",
    "Variance": "Varyans",
}


def describe(name):
    if name in REVIEW:
        return REVIEW[name]
    if name.endswith(("_number", "_count")):
        return (
            name.split("_")[0].upper() + " bayrak göstergesi",
            "Trafik davranışı, senaryo bileşimi etkileyebilir",
        )
    if name in MEANINGS:
        return MEANINGS[name], "Trafik özeti, doğrudan hedef türetimi saptanmadı"
    return name + " protokol göstergesi", "Protokol dağılımı senaryoya özgü olabilir"


def nmi(table):
    p = table / table.sum()
    x = p.sum(axis=1)
    y = p.sum(axis=0)
    if np.count_nonzero(x) < 2 or np.count_nonzero(y) < 2:
        return 0.0
    positive = p > 0
    mutual = (p[positive] * np.log(p[positive] / np.outer(x, y)[positive])).sum()
    entropy = sum(-np.dot(z[z > 0], np.log(z[z > 0])) for z in (x, y))
    return float(np.clip(2 * mutual / entropy, 0, 1))


def summarize(values, y):
    missing = ~np.isfinite(values)
    finite = values[~missing]
    unique, counts = np.unique(finite, return_counts=True)
    distinct = len(unique)
    discrete = distinct <= 20
    if discrete:
        bounds = unique[1:]
    else:
        edges = np.unique(np.quantile(finite, np.arange(1, 20) / 20, method="linear"))
        bounds = edges[edges > unique[0]]
    codes = np.searchsorted(bounds, values, side="right")
    codes[missing] = len(bounds) + 1
    table = np.bincount(2 * codes + y, minlength=2 * (len(bounds) + 2)).reshape(-1, 2)
    mode = float(max(counts.max(initial=0), missing.sum()) / len(values))
    return dict(
        dtype=str(values.dtype),
        distinct=distinct,
        distinct_ratio=distinct / len(values),
        nonfinite=int(missing.sum()),
        constant=mode == 1,
        mode_fraction=mode,
        low_variation=mode >= 0.99,
        nmi=nmi(table),
        bins=int((table.sum(axis=1) > 0).sum()),
        method="exact" if discrete else "quantile",
        lower_bounds=bounds.tolist(),
        normal_attack_by_bin_missing_last=table.tolist(),
    )


def audit(cache, manifest):
    if manifest["source"] != "inner_train":
        raise ValueError("Inner train required")
    for name in ("features.npy", "labels.npy", "validation.npy"):
        with (cache / name).open("rb") as stream:
            if (
                hashlib.file_digest(stream, "sha256").hexdigest()
                != manifest["cache"][name]
            ):
                raise ValueError("Cache mismatch")
    x = np.load(cache / "features.npy", mmap_mode="r")
    y = np.load(cache / "labels.npy")
    mask = np.load(cache / "validation.npy")
    if (
        digest(mask) != manifest["validation_mask_sha256"]
        or mask.dtype != np.bool_
        or x.shape != (len(y), len(manifest["columns"]))
        or (~mask).sum() != len(y)
        or np.bincount(y).tolist() != manifest["counts_normal_attack"]["inner_train"]
    ):
        raise ValueError("Population mismatch")
    results = {}
    for i, name in enumerate(manifest["columns"]):
        meaning, risk = describe(name)
        results[name] = dict(
            **summarize(x[:, i].copy(), y),
            meaning=meaning,
            review=risk,
            main=name in manifest["conditions"]["main"],
            control=name in manifest["conditions"]["control"]
        )
        print(name, results[name]["nmi"], flush=True)
    return dict(
        source="inner_train",
        n=len(y),
        features=results,
        mask_sha256=manifest["validation_mask_sha256"],
        new_exclusions=[],
        rule="configs/ozellikler.yaml v1",
        bins="[-inf,b1), [b1,b2), ..., [bk,inf), nonfinite last",
    )

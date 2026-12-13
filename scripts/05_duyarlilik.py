"""Read-only source checks. Only membership in the test sensitivity subset is derived."""
import hashlib, json, sys, time
from itertools import islice
from pathlib import Path
import numpy as np
import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.validation_split import digest
from src.feature_audit import nmi

CACHE = ROOT / "results/dec14"
STEP = 150000


def groups(x, drop=None):
    h = np.empty(len(x), "V16")
    for i in range(0, len(x), STEP):
        block = x[i : i + STEP]
        if drop is not None:
            block = np.ascontiguousarray(np.delete(block, drop, 1))
        h[i : i + len(block)] = np.fromiter(
            (hashlib.blake2b(r, digest_size=16).digest() for r in block),
            "V16",
            len(block),
        )
    order = h.argsort(kind="stable")
    h = h[order]
    ties = np.flatnonzero(h[1:] == h[:-1])
    for i in range(0, len(ties), STEP):
        t = ties[i : i + STEP]
        a, b = x[order[t]], x[order[t + 1]]
        if drop is not None:
            a[:, drop] = b[:, drop] = 0
        if not np.array_equal(a, b):
            raise ValueError("Hash collision")
    starts = np.r_[0, np.flatnonzero(h[1:] != h[:-1]) + 1]
    return order, starts


def read_sources(base, m):
    files = json.loads((ROOT / "docs/kaynak_manifesti.json").read_bytes())["ciciomt"]
    files = sorted(files, key=lambda f: f["split"] == "test")
    if [f["filename"] for f in files if f["split"] == "train"] != m["files"]:
        raise ValueError("Order")
    n = sum(f["rows"] for f in files if f["split"] == "train")
    x = np.empty((sum(f["rows"] for f in files), 45), "<f8")
    y = np.empty(len(x), "u1")
    pos = 0
    for f in files:
        first = pos
        with (base / f["split"] / f["filename"]).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != f["sha256"]:
                raise ValueError(f["filename"])
            stream.seek(0)
            if stream.readline().decode("utf-8-sig").strip().split(",") != m["columns"]:
                raise ValueError("Schema")
            while stream.peek(1):
                z = np.loadtxt(
                    islice(stream, STEP), delimiter=",", ndmin=2, comments=None
                )
                if z.shape[1] != 45 or not np.isfinite(z).all():
                    raise ValueError("Bad row")
                z[z == 0] = 0
                x[pos : pos + len(z)] = z
                pos += len(z)
        if pos - first != f["rows"]:
            raise ValueError("Rows")
        y[first:pos] = f["label"]
        print(pos, flush=True)
    return x, y, n


def integrity(base, m):
    x, y, n = read_sources(base, m)
    _, s = groups(x[:n])
    out = {"train45_unique": len(s), "train45_excess": n - len(s)}
    print(out, flush=True)
    order, s = groups(x, m["columns"].index("IAT"))
    train = order < n
    a = np.logical_or.reduceat(train, s)
    b = np.logical_or.reduceat(~train, s)
    if a.sum() != m["groups"]:
        raise ValueError("Group drift")
    shared = np.empty(len(x), bool)
    shared[order] = np.repeat(a & b, np.diff(np.r_[s, len(x)]))
    keep = ~shared[n:]
    np.save(CACHE / "test_keep44.npy", keep)

    def counts(labels, mask):
        return np.bincount(labels[mask], minlength=2).tolist()

    out.update(
        train44_unique=int(a.sum()),
        train44_excess=int(n - a.sum()),
        test44_unique=int(b.sum()),
        shared44=int((a & b).sum()),
        train_overlap=counts(y[:n], shared[:n]),
        test_overlap=counts(y[n:], ~keep),
        test_retained=counts(y[n:], keep),
        classes=["normal", "attack"],
        keep_sha256=digest(keep),
        order="kaynak_manifesti.json test files then original rows, True=keep for both A/B",
    )
    return out


def sensitivity(v, y):
    # Always compare zero vs nonzero. At >=90% mode isolate mode,
    # then use up to 20 linear quantiles on residual nonzero values.
    def score(c):
        return nmi(
            np.bincount(
                2 * c.astype(np.int64) + y, minlength=2 * (int(c.max()) + 1)
            ).reshape(-1, 2)
        )

    zero = score(v != 0)
    mode = np.median(v)
    dominant = np.mean(v == mode) >= 0.90
    rest = (v != 0) & ((v != mode) if dominant else True)
    c = (v != 0).astype("i4")
    if rest.any():
        t = v[rest]
        edges = np.unique(np.quantile(t, np.arange(1, 20) / 20, method="linear"))
        c[rest] = 2 + np.searchsorted(edges, t, side="right")
    return dict(zero=zero, residual=score(c), dominant=bool(dominant))


def inner(m):
    if m["source"] != "inner_train":
        raise ValueError("Source")
    for name, h in m["cache"].items():
        with (CACHE / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != h:
                raise ValueError(name)
    x = np.load(CACHE / "features.npy", mmap_mode="r")
    y = np.load(CACHE / "labels.npy")
    if np.bincount(y).tolist() != m["counts_normal_attack"]["inner_train"]:
        raise ValueError("Labels")
    return {k: sensitivity(x[:, i].copy(), y) for i, k in enumerate(m["columns"])}


if __name__ == "__main__":
    start = time.perf_counter()
    m = json.loads((ROOT / "docs/bolme_20261214.json").read_bytes())
    if sys.argv[1] == "overlap":
        report = integrity(Path(sys.argv[2]), m)
    elif sys.argv[1] == "nmi":
        report = dict(source="inner_train", features=inner(m))
    else:
        raise ValueError("overlap or nmi")
    report.update(
        seconds=round(time.perf_counter() - start, 3),
        peak_bytes=psutil.Process().memory_info().peak_wset,
        numpy=np.__version__,
    )
    print(str(report)[-700:])
    (ROOT / "docs" / ("duyarlilik_" + sys.argv[1] + ".json")).write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )

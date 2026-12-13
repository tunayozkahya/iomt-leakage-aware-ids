"""Provider train only. Version 1: numeric equality after float64 parsing."""
import hashlib
import json
from itertools import islice
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "configs/ozellikler.yaml"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def conditions(policy, dataset, columns):
    cfg = policy[dataset]
    allowed = sum((cfg[k] for k in ("identity", "proxy", "suspect", "traffic")), [])
    if (
        len(set(columns)) != len(columns)
        or set(columns) != set(allowed + cfg["targets"])
        or set(allowed).intersection(policy["never_input"] + cfg["targets"])
    ):
        raise ValueError("Unexpected schema or target")
    return {
        key: [c for c in columns if c in allowed and c not in cfg[key + "_drop"]]
        for key in ("main", "control", "sensitivity")
        if key + "_drop" in cfg
    }


def check_policy(manifest, text):
    """Replay the exact v1 LF bytes after removing only the approved v2 delta."""
    policy = yaml.safe_load(text)
    if policy["version"] == 2:
        if policy["ciciomt"]["sensitivity_drop"] != ["IAT", "Number", "Weight"]:
            raise ValueError("Changed C policy")
        text = text.replace("version: 2", "version: 1", 1).replace(
            "  sensitivity_drop: [IAT, Number, Weight]\n", "", 1
        )
    if digest(text.encode()) != manifest["policy"]:
        raise ValueError("Changed baseline")
    sets = conditions(policy, "ciciomt", manifest["columns"])
    if (
        sets["main"] != manifest["group_key"]
        or any(sets[k] != v for k, v in manifest["conditions"].items())
        or policy["seed"] != manifest["seed"]
        or policy["validation_fraction"] != manifest["fraction"]
    ):
        raise ValueError("Incompatible membership policy")


def partition(x, y, seed=11, fraction=0.2):
    """Sort 128-bit digests, verify all ties, permute groups by PCG64.
    Within each binary label signature choose nearest prefix to row quota.
    """
    if len(x) != len(y) or not np.isin(y, [0, 1]).all() or not 0 < fraction < 1:
        raise ValueError("Invalid population")
    a = np.ascontiguousarray(x, dtype="<f8")
    if not np.isfinite(a).all():
        raise ValueError("Nonfinite grouping data")
    a[a == 0] = 0.0
    hashes = np.fromiter(
        (hashlib.blake2b(row, digest_size=16).digest() for row in a),
        dtype="V16",
        count=len(a),
    )
    order = hashes.argsort(kind="stable")
    h = hashes[order]
    same = h[1:] == h[:-1]
    ties = np.flatnonzero(same)
    for i in range(0, len(ties), 100000):
        t = ties[i : i + 100000]
        if not np.array_equal(a[order[t]], a[order[t + 1]]):
            raise ValueError("Digest collision")
    starts = np.r_[0, np.flatnonzero(~same) + 1]
    sizes = np.diff(np.r_[starts, len(y)])
    signature = np.bitwise_or.reduceat(1 << y[order], starts)
    rng = np.random.Generator(np.random.PCG64(seed))
    chosen = np.zeros(len(starts), bool)
    for s in (1, 2, 3):
        ids = rng.permutation(np.flatnonzero(signature == s))
        cumulative = np.r_[0, sizes[ids].cumsum()]
        k = np.abs(cumulative - fraction * cumulative[-1]).argmin()
        chosen[ids[:k]] = True
    val = np.empty(len(y), bool)
    val[order] = np.repeat(chosen, sizes)
    shared = int(np.count_nonzero(val[order[ties]] != val[order[ties + 1]]))
    if shared:
        raise ValueError("Shared groups")
    return val, dict(
        groups=len(starts),
        mixed_groups=int(np.count_nonzero(signature == 3)),
        shared_vectors=shared,
        excess=len(y) - len(starts),
    )


def build(train, cache, expected_mask=None):
    p = yaml.safe_load(POLICY.read_text(encoding="utf-8-sig"))
    files = [
        f
        for f in json.loads((ROOT / "docs/kaynak_manifesti.json").read_bytes())[
            "ciciomt"
        ]
        if f["split"] == "train"
    ]
    labels = [
        f
        for f in json.loads((ROOT / "configs/ciciomt_labels.json").read_bytes())[
            "files"
        ]
        if f["split"] == "train"
    ]
    if (
        len(labels) != 51
        or [{k: f[k] for k in l} for f, l in zip(files, labels)] != labels
        or len(files) != 51
    ):
        raise ValueError("Label mismatch")
    if {f.name for f in train.glob("*.csv")} != {f["filename"] for f in files}:
        raise ValueError("Expected provider train only")
    n = sum(f["rows"] for f in files)
    x = np.empty((n, 45), "<f8")
    y = np.empty(n, "u1")
    pos = 0
    for f in files:
        path = train / f["filename"]
        start = pos
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != f["sha256"]:
                raise ValueError(path.name)
            stream.seek(0)
            header = stream.readline().decode("utf-8-sig").strip().split(",")
            if not start:
                cols = header
                sets = conditions(p, "ciciomt", cols)
            if header != cols:
                raise ValueError("Schema drift")
            while stream.peek(1):
                block = np.loadtxt(
                    islice(stream, p["chunk"]), delimiter=",", ndmin=2, comments=None
                )
                if block.shape[1] != len(cols):
                    raise ValueError("Row width")
                x[pos : pos + len(block)] = block
                pos += len(block)
        if pos - start != f["rows"]:
            raise ValueError("Row count")
        y[start:pos] = f["label"]
        print(path.name, pos, flush=True)
    if pos != n or not np.isfinite(x).all():
        raise ValueError("Invalid population")
    key = [c for c in sets["main"] if c in sets["control"]]
    val, stats = partition(
        np.delete(x, [i for i, c in enumerate(cols) if c not in key], 1),
        y,
        p["seed"],
        p["validation_fraction"],
    )
    counts = {}
    for name, mask in [("inner_train", ~val), ("validation", val)]:
        counts[name] = np.bincount(y[mask], minlength=2).tolist()
    if expected_mask and digest(val) != expected_mask:
        raise ValueError("Changed split: separate protocol version required")
    cache.mkdir(parents=True, exist_ok=True)
    np.save(cache / "validation.npy", val)
    for name, data in [("features", x[~val]), ("labels", y[~val])]:
        np.save(cache / (name + ".npy"), data)
    return dict(
        version="numeric-blake2b128-pcg64-v1",
        seed=p["seed"],
        fraction=p["validation_fraction"],
        columns=cols,
        conditions=sets,
        group_key=key,
        counts_normal_attack=counts,
        order="docs/kaynak_manifesti.json train order, then CSV row order",
        files=[f["filename"] for f in files],
        source_sha256=digest(json.dumps(files, sort_keys=True).encode()),
        validation_mask_sha256=digest(val),
        source="inner_train",
        **stats
    )

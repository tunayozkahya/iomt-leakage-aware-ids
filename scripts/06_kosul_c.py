"""Verify C on fixed membership. No model or feature selection."""
import runpy, sys, json
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.validation_split import POLICY, digest, partition, check_policy

tools = runpy.run_path(str(ROOT / "scripts/05_duyarlilik.py"))
cache = tools["CACHE"]


def audit(x, y, n, val, drop):
    order, s = tools["groups"](x, drop)
    parts = np.full(len(y), 2, dtype="u1")
    parts[:n] = val

    def anygroup(mask):
        return np.logical_or.reduceat(mask[order], s)

    inner, valid, test = [anygroup(parts == k) for k in range(3)]
    train = inner | valid
    mixed = anygroup((parts != 2) & (y == 0)) & anygroup((parts != 2) & (y == 1))

    def expand(groups):
        mask = np.empty(len(y), bool)
        mask[order] = np.repeat(groups, np.diff(np.r_[s, len(y)]))
        return mask

    cross = expand(inner & valid)
    external = expand(train & test)

    def counts(mask):
        return np.bincount(y[mask], minlength=2).tolist()

    out = dict(
        classes=["normal", "attack"],
        train_unique=int(train.sum()),
        train_excess=n - int(train.sum()),
        inner_unique=int(inner.sum()),
        validation_unique=int(valid.sum()),
        mixed_train=int(mixed.sum()),
        shared_internal=int((inner & valid).sum()),
        inner_affected=counts(cross & (parts == 0)),
        validation_affected=counts(cross & (parts == 1)),
        test_unique=int(test.sum()),
        shared_external=int((train & test).sum()),
        train_affected=counts(external & (parts != 2)),
        test_affected=counts(external & (parts == 2)),
        retained=counts(~external & (parts == 2)),
    )
    if cross.any():
        alternate, stats = partition(np.delete(x[:n], drop, 1), y[:n], 11)
        out["simulation_only"] = dict(
            validation=counts(np.r_[alternate, np.zeros(len(y) - n, bool)]),
            changed=int((alternate != val).sum()),
            **stats
        )
    return out, ~external[n:]


if __name__ == "__main__":
    manifest = json.loads((ROOT / "docs/bolme_20261214.json").read_bytes())
    val = np.load(cache / "validation.npy")
    old = np.load(cache / "test_keep44.npy")
    p = POLICY.read_text(encoding="utf8")
    check_policy(manifest, p)
    remove = yaml.safe_load(p)["ciciomt"]["sensitivity_drop"]
    if (
        remove != ["IAT", "Number", "Weight"]
        or digest(val) != manifest["validation_mask_sha256"]
        or digest(old)
        != json.loads((ROOT / "docs/duyarlilik_overlap.json").read_bytes())[
            "keep_sha256"
        ]
    ):
        raise ValueError("Policy or mask mismatch")
    x, y, n = tools["read_sources"](Path(sys.argv[1]), manifest)
    out, keep = audit(x, y, n, val, [manifest["columns"].index(c) for c in remove])
    if (keep & ~old).any():
        raise ValueError("Unexpected mask expansion")
    out.update(
        policy_v1=manifest["policy"],
        policy_v2=digest(p.encode()),
        validation_sha256=digest(val),
        keep_sha256=digest(keep),
        additional_excluded=int((old & ~keep).sum()),
        order="kaynak_manifesti.json test order, True=retain for AC and BC",
    )
    np.save(cache / "test_keep42.npy", keep)
    print(out)
    (ROOT / "docs/kosul_c_42.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf8"
    )

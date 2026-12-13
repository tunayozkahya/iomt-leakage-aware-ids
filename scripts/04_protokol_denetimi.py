"""Run split TRAIN_DIR then audit. Local cache lives under ignored results/."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

import numpy as np
import psutil
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.validation_split import check_policy, build, POLICY, digest

CACHE = ROOT / "results/dec14"
MANIFEST = ROOT / "docs/bolme_20261214.json"


def fingerprint(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["split", "audit"])
    parser.add_argument("train", nargs="?", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    if args.stage == "split":
        if not args.train:
            parser.error("train directory required")
        previous = json.loads(MANIFEST.read_bytes()) if MANIFEST.exists() else {}
        if previous:
            check_policy(previous, POLICY.read_text(encoding="utf8"))
        report = build(args.train, CACHE, previous.get("validation_mask_sha256"))
        report["cache"] = {
            f: fingerprint(CACHE / f)
            for f in ("features.npy", "labels.npy", "validation.npy")
        }
        report["policy_hash_format"] = "SHA256 UTF-8 LF"
        report["policy"] = digest(POLICY.read_text(encoding="utf8").encode())
        dest = MANIFEST
    else:
        from src.feature_audit import audit

        manifest = json.loads(MANIFEST.read_bytes())
        check_policy(manifest, POLICY.read_text(encoding="utf8"))
        report = audit(CACHE, manifest)
        dest = ROOT / "docs/nmi_20261214.json"
    report.update(
        seconds=round(time.perf_counter() - start, 3),
        peak_working_set_bytes=psutil.Process().memory_info().peak_wset,
        versions=[
            platform.python_version(),
            np.__version__,
            yaml.__version__,
            psutil.__version__,
        ],
    )
    if dest.exists():
        dest = CACHE / ("replay_" + dest.name)
    dest.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )
    print(dest, report["seconds"], report["peak_working_set_bytes"])


if __name__ == "__main__":
    main()

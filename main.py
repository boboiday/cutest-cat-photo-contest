#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Copies the bundled cat illustration (entry.png, rendered at build time)
to /output/entry.png and verifies its integrity before finishing.
Standard library only, so it runs in the grader's pinned Python image.
"""
import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "14c17851656f27049c2605e8badb83584e88312382e1b508e7fcf5703f39fb60"
EXPECTED_BYTES = 204936


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, target)

    # Reject anything that is not a real PNG before the size/hash checks.
    with open(target, "rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("not a PNG file: refusing to submit a corrupt image", file=sys.stderr)
        return 1

    digest = hashlib.sha256()
    size = 0
    with open(target, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)

    if size != EXPECTED_BYTES:
        print(f"size mismatch: got {size}, expected {EXPECTED_BYTES}", file=sys.stderr)
        return 1
    if digest.hexdigest() != EXPECTED_SHA256:
        print("sha256 mismatch: copied file is not the bundled illustration", file=sys.stderr)
        return 1

    print(f"wrote {target} ({size} bytes, sha256 verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

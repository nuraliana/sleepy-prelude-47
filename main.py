#!/usr/bin/env python3
"""Melody in Frame — variant B entry point (stdlib only).

Copies the pre-rendered entry.png into MAKEFUN_OUTPUT_DIR and verifies
it is a valid PNG byte-identical to the bundled source. No third-party
imports, no network.
"""
import hashlib
import os
import shutil
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1

    data = src.read_bytes()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a valid PNG", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    shutil.copyfile(src, dst)

    written = dst.read_bytes()
    if written != data:
        print("copied entry.png differs from source", file=sys.stderr)
        return 1
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        print("sha256 mismatch after copy", file=sys.stderr)
        return 1

    print("ok: wrote", dst, len(written), "bytes, sha256",
          hashlib.sha256(written).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""The Cake Was Never Touched - One Image: The Fridge at 3 A.M.

Writes the finished fridge-night image to /output/entry.png.

The image itself is shipped in this repository as entry.png; this
program copies it to the output path the gate expects.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    size = os.path.getsize(dest)
    print(f"wrote {dest} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

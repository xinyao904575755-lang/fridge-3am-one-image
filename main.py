#!/usr/bin/env python3
"""The Cake Was Never Touched - One Image: The Fridge at 3 A.M.

Writes the finished fridge-night image to /output/entry.png.

The image itself is shipped in this repository as entry.png; this
program copies it to the output path the gate expects.
"""

import os
import sys
import tempfile

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_PNG_BYTES = 1024 * 1024  # 1 MiB
CHUNK_BYTES = 64 * 1024


def resolve_output() -> tuple[str, str]:
    """Return (output_dir, dest_path) from the environment.

    MAKEFUN_OUTPUT_DIR, OUTPUT_DIR, and OUTPUT_PATH are honoured in
    that order; the default is /output.  A value ending in .png is
    treated as the destination file itself, anything else as the
    directory that should contain entry.png.
    """
    raw = (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or os.environ.get("OUTPUT_PATH")
        or "/output"
    )
    if raw.lower().endswith(".png"):
        dest = os.path.abspath(raw)
        return os.path.dirname(dest) or ".", dest
    out_dir = os.path.abspath(raw)
    return out_dir, os.path.join(out_dir, "entry.png")


def validate_png(path: str) -> int:
    """Check the source is a plausibly-sized PNG; return its size."""
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError(f"{path} is empty")
    if size > MAX_PNG_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB limit")
    with open(path, "rb") as fh:
        header = fh.read(len(PNG_SIGNATURE))
    if header != PNG_SIGNATURE:
        raise ValueError(f"{path} does not start with a PNG signature")
    return size


def copy_atomically(source: str, dest: str, expected_size: int) -> int:
    """Copy source to dest in chunks via a temp file + rename.

    The destination only appears once the copy is complete, so a
    reader never sees a partial image.  The result is chmod 0644.
    """
    out_dir = os.path.dirname(dest)
    fd, tmp_path = tempfile.mkstemp(prefix=".entry-", suffix=".tmp", dir=out_dir)
    written = 0
    try:
        with os.fdopen(fd, "wb") as out, open(source, "rb") as inp:
            while True:
                chunk = inp.read(CHUNK_BYTES)
                if not chunk:
                    break
                out.write(chunk)
                written += len(chunk)
            out.flush()
            os.fsync(out.fileno())
        if written != expected_size:
            raise IOError(
                f"copied {written} bytes, expected {expected_size}"
            )
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, dest)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return written


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    try:
        size = validate_png(source)
        out_dir, dest = resolve_output()
        os.makedirs(out_dir, exist_ok=True)
        written = copy_atomically(source, dest, size)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({written} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

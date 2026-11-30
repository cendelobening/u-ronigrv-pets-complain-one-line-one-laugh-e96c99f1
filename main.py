#!/usr/bin/env python3
"""Pets Complain: One Line, One Laugh.

Writes a single original line, in a pet cat's voice, complaining about
its human, to entry.txt in the output directory.

Pure standard library only. The output file is written atomically via a
temporary file in the same directory, then moved into place, so a reader
never sees a half-written line.
"""

import os
import sys
import tempfile

# The line: one cat, one grievance, one joke. The human bought a pet
# camera to watch the cat while away; the cat answers with a
# performance review of its own — a hairball, delivered on camera.
# Fresh angle: surveillance, not walks, dinner or the vacuum.
LINE = (
    "You bought a camera to spy on me while you're gone, so I stared "
    "into it, knocked it over, and left a hairball as my review."
)

MAX_CHARS = 140


def validate(line):
    """Check the line against the competition gate."""
    if not line:
        raise ValueError("line is empty")
    if line != line.strip():
        raise ValueError("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line contains control characters")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "line is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    if "  " in line:
        raise ValueError("line contains double spaces")
    if not line.strip():
        raise ValueError("line is only whitespace")
    # Must be valid UTF-8 text.
    line.encode("utf-8")


def main():
    validate(LINE)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    data = LINE.encode("utf-8")

    # Write to a temp file in the same directory, chmod 0644, then
    # atomically replace the target so the file is world-readable.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)

    # Read back and verify byte-for-byte equality, UTF-8 validity,
    # no trailing newline, and the 0644 mode.
    with open(target, "rb") as fh:
        written = fh.read()
    if written != data:
        raise RuntimeError("verification failed: file differs from the line")
    if written.endswith(b"\n"):
        raise RuntimeError("verification failed: trailing newline present")
    written.decode("utf-8")
    mode = os.stat(target).st_mode & 0o777
    if mode != 0o644:
        raise RuntimeError("verification failed: mode is %o, expected 0644" % mode)

    print(
        "wrote %d chars (%d bytes) to %s; verified %d bytes, mode 0644, "
        "no trailing newline" % (len(LINE), len(data), target, len(written))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

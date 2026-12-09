#!/usr/bin/env python3
"""Write the competition entry to $MAKEFUN_OUTPUT_DIR/entry.txt.

One line, 1-140 UTF-8 characters, no trailing newline. Standard library only.
"""

import argparse
import hashlib
import os
import sys

ENTRY = "I approved my own pull request at 1:58 AM, then shipped the feature flag to 100% of users. The flag was inverted. Ship it, I said."


def validate(text: str) -> None:
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not 1 <= len(text) <= 140:
        raise ValueError(f"entry must be 1-140 characters, got {len(text)}")
    # The sealed scorer reads entry.txt as UTF-8 text: reject any control
    # character that would make the file unreadable as plain text.
    if any(ord(ch) < 0x20 for ch in text):
        raise ValueError("entry must not contain control characters")


def entry_bytes() -> bytes:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    return data


def output_path(out: str | None) -> str:
    if out:
        return out
    base = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(base, "entry.txt")


def write_entry(path: str) -> bytes:
    data = entry_bytes()
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    # Read back and verify byte-for-byte.
    with open(path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise RuntimeError("verification failed: entry.txt does not match")
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the entry to entry.txt")
    parser.add_argument("--check", action="store_true",
                        help="only validate the entry, do not write")
    parser.add_argument("--out", default=None,
                        help="explicit path for entry.txt")
    args = parser.parse_args(argv)

    try:
        data = entry_bytes()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.check:
        print(f"ok: {len(ENTRY)} chars, {len(data)} bytes, "
              f"sha256={hashlib.sha256(data).hexdigest()}")
        return 0

    path = output_path(args.out)
    try:
        write_entry(path)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path}: {len(ENTRY)} chars, {len(data)} bytes, "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

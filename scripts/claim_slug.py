#!/usr/bin/env python3
"""Atomically claim a fresh output/<slug>/ folder and print its name.

Usage: python3 scripts/claim_slug.py <base-slug> [--output-dir output]

Creates output/<base-slug>/ with a plain (non-exist_ok) mkdir, which is atomic,
so concurrent runs can never both win the same folder. If it is taken, tries
<base>-b, <base>-c, ... <base>-z, then <base>-aa, ... and prints the slug it
actually created. A run must never write into a folder it did not create.
"""
import argparse
import itertools
import os
import re
import string
import sys

SLUG_OK = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def _suffixes():
    yield ""
    for n in (1, 2):
        for combo in itertools.product(string.ascii_lowercase, repeat=n):
            yield "-" + "".join(combo)


def claim(base: str, output_dir: str = "output") -> str:
    if not SLUG_OK.match(base):
        raise ValueError(f"bad slug {base!r}: use lowercase letters, digits, hyphens")
    os.makedirs(output_dir, exist_ok=True)
    for i, suffix in enumerate(_suffixes()):
        if i == 1:
            continue  # skip "-a": the first retry is "-b"
        slug = base + suffix
        try:
            os.mkdir(os.path.join(output_dir, slug))
            return slug
        except FileExistsError:
            continue
    raise RuntimeError(f"no free slug for {base!r}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--output-dir", default="output")
    a = ap.parse_args(argv)
    try:
        print(claim(a.base, a.output_dir))
    except (ValueError, RuntimeError) as e:
        print(f"claim_slug: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

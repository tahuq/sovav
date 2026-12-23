#!/usr/bin/env python3
"""sovav: Reports INI sections opened twice and keys repeated inside one section, with the line of the first copy.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import re

SECTION = re.compile(r"^\[([^\]]+)\]$")


def check(text, base="."):
    """Return (line, message) for repeated sections and keys."""
    out, section, keys, sections = [], None, {}, {}
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s[0] in "#;":
            continue
        m = SECTION.match(s)
        if m:
            section = m.group(1).strip()
            low = section.lower()
            if low in sections:
                out.append((n, f"section [{section}] already opened on line {sections[low]}"))
            else:
                sections[low] = n
            keys = {}
            continue
        if "=" not in s and ":" not in s:
            out.append((n, "line is neither a section, a comment nor key = value"))
            continue
        key = re.split(r"[=:]", s, maxsplit=1)[0].strip().lower()
        if key in keys:
            out.append((n, f"key '{key}' repeated in [{section}] (first on line {keys[key]})"))
        else:
            keys[key] = n
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="sovav", description="Reports INI sections opened twice and keys repeated inside one section, with the line of the first copy.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"sovav: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())

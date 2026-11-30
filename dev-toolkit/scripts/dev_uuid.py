#!/usr/bin/env python3
"""Generate UUID v4 identifiers or short random IDs in batches.

Pure standard library. Short IDs use secrets hex of a configurable length.
Optional prefix/suffix and one-per-line output for easy piping.
"""
import argparse
import sys
import uuid
import secrets

def main(argv=None):
    p = argparse.ArgumentParser(description="Generate UUID v4 or short random IDs.")
    p.add_argument("--count", type=int, default=10, help="how many IDs (default 10)")
    p.add_argument("--kind", choices=("uuid4", "hex", "token"), default="uuid4")
    p.add_argument("--length", type=int, default=8, help="hex chars for --kind hex (default 8)")
    p.add_argument("--prefix", default="", help="prefix for each ID")
    p.add_argument("-o", "--output", help="write to file instead of stdout")
    ns = p.parse_args(argv)
    if ns.count < 1 or ns.count > 10000:
        p.error("--count must be between 1 and 10000")
    lines = []
    for _ in range(ns.count):
        if ns.kind == "uuid4":
            value = str(uuid.uuid4())
        elif ns.kind == "hex":
            value = secrets.token_hex(max(1, ns.length // 2))[:ns.length]
        else:
            value = secrets.token_urlsafe(16)
        lines.append(ns.prefix + value)
    text = "\n".join(lines) + "\n"
    if ns.output:
        with open(ns.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0

if __name__ == "__main__":
    sys.exit(main())

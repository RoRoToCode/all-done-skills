#!/usr/bin/env python3
"""Test a regular expression against text and report every match and group.

Pure standard library. Reads inline text or a file, prints match count, spans
and capture groups, with an optional cap on reported matches.
"""
import argparse
import sys
import re

def main(argv=None):
    p = argparse.ArgumentParser(description="Test a regex and list matches and groups.")
    p.add_argument("pattern", help="regular expression")
    p.add_argument("--text", help="inline text to search")
    p.add_argument("--input", help="file to search")
    p.add_argument("--flags", default="", help="flag letters: i (ignorecase), m (multiline), s (dotall)")
    p.add_argument("--limit", type=int, default=50, help="max matches to print (default 50)")
    ns = p.parse_args(argv)
    if not ns.text and not ns.input:
        p.error("provide --text or --input")
    flags = 0
    if "i" in ns.flags:
        flags |= re.IGNORECASE
    if "m" in ns.flags:
        flags |= re.MULTILINE
    if "s" in ns.flags:
        flags |= re.DOTALL
    try:
        rx = re.compile(ns.pattern, flags)
    except re.error as exc:
        print("Invalid regex: %s" % exc, file=sys.stderr)
        return 2
    text = open(ns.input, encoding="utf-8", errors="replace").read() if ns.input else ns.text
    matches = list(rx.finditer(text))
    print("MATCHES %d" % len(matches))
    for i, m in enumerate(matches[:ns.limit], 1):
        print("#%d span=%d-%d text=%r" % (i, m.start(), m.end(), m.group(0)))
        if m.groups():
            print("   groups=%r" % (m.groups(),))
    if len(matches) > ns.limit:
        print("... %d more matches not shown" % (len(matches) - ns.limit))
    return 0

if __name__ == "__main__":
    sys.exit(main())

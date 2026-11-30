#!/usr/bin/env python3
"""Generate high-strength random passwords with guaranteed character classes.

Pure standard library (secrets). Control length and which character sets to
include; guarantees at least one character from each enabled set.
"""
import argparse
import secrets
import string
import sys

SETS = {
    "lower": string.ascii_lowercase,
    "upper": string.ascii_uppercase,
    "digits": string.digits,
    "symbols": "!@#$%^&*()-_=+[]{};:,.?/",
}

def main(argv=None):
    p = argparse.ArgumentParser(description="Generate a strong random password.")
    p.add_argument("--length", type=int, default=16, help="password length (default 16)")
    p.add_argument("--no-symbols", action="store_true", help="exclude symbols")
    p.add_argument("--no-digits", action="store_true", help="exclude digits")
    p.add_argument("--no-upper", action="store_true", help="exclude uppercase")
    p.add_argument("--exclude", default="", help="extra characters to exclude")
    p.add_argument("--count", type=int, default=1, help="how many passwords")
    ns = p.parse_args(argv)
    enabled = dict(SETS)
    if ns.no_symbols:
        enabled.pop("symbols")
    if ns.no_digits:
        enabled.pop("digits")
    if ns.no_upper:
        enabled.pop("upper")
    exclude = set(ns.exclude)
    pools = {k: "".join(c for c in v if c not in exclude) for k, v in enabled.items()}
    if any(not v for v in pools.values()):
        print("Exclusion removed every character from a required class.", file=sys.stderr)
        return 2
    if ns.length < len(pools):
        p.error("--length too small for the enabled character classes")
    allchars = "".join(pools.values())
    for _ in range(ns.count):
        chars = [secrets.choice(pool) for pool in pools.values()]
        chars += [secrets.choice(allchars) for _ in range(ns.length - len(chars))]
        secrets.SystemRandom().shuffle(chars)
        print("".join(chars))
    return 0

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Encode text or a file to Base64, or decode Base64 back to text/bytes.

Pure standard library. Reads from a file or inline text; writes to a new file
or stdout. Never overwrites the input. URL-safe Base64 is supported with --url.
"""
import argparse
import base64
import sys

def main(argv=None):
    p = argparse.ArgumentParser(description="Base64 encode/decode text or files.")
    p.add_argument("action", choices=("encode", "decode"))
    p.add_argument("--text", help="inline text to encode/decode")
    p.add_argument("--input", help="input file")
    p.add_argument("-o", "--output", help="output file (default: stdout)")
    p.add_argument("--url", action="store_true", help="use URL-safe Base64")
    ns = p.parse_args(argv)
    if not ns.text and not ns.input:
        p.error("provide --text or --input")
    enc = "utf-8"
    if ns.input:
        with open(ns.input, "rb") as f:
            raw = f.read()
    else:
        raw = ns.text.encode(enc)
    if ns.action == "encode":
        out = (base64.urlsafe_b64encode(raw) if ns.url else base64.b64encode(raw))
        result = out.decode("ascii")
    else:
        data = ns.text.encode("ascii") if ns.text else raw
        try:
            out = base64.urlsafe_b64decode(data) if ns.url else base64.b64decode(data, validate=False)
        except Exception as exc:
            print("Invalid Base64 input: %s" % exc, file=sys.stderr)
            return 2
        try:
            result = out.decode(enc)
        except UnicodeDecodeError:
            sys.stdout.buffer.write(out)
            return 0
    if ns.output:
        with open(ns.output, "wb") as f:
            f.write(result.encode(enc) if isinstance(result, str) else result)
    else:
        print(result)
    return 0

if __name__ == "__main__":
    sys.exit(main())

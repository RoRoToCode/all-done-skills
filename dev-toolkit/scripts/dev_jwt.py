#!/usr/bin/env python3
"""Decode a JWT token and print its header and payload without verifying it.

Pure standard library. Splits the three dot-separated parts, Base64URL-decodes
header and payload, and pretty-prints JSON. Clearly states that no signature
verification is performed.
"""
import argparse
import base64
import json
import sys

def decode_part(part):
    data = part + "=" * (-len(part) % 4)
    return base64.urlsafe_b64decode(data.encode("ascii"))

def main(argv=None):
    p = argparse.ArgumentParser(description="Decode (not verify) a JWT token.")
    p.add_argument("token", help="the JWT string")
    p.add_argument("--show-signature", action="store_true", help="print the signature part")
    ns = p.parse_args(argv)
    parts = ns.token.strip().split(".")
    if len(parts) != 3:
        print("Not a JWT: expected 3 dot-separated parts, got %d" % len(parts), file=sys.stderr)
        return 2
    try:
        header = json.loads(decode_part(parts[0]))
        payload = json.loads(decode_part(parts[1]))
    except Exception as exc:
        print("Failed to decode JWT: %s" % exc, file=sys.stderr)
        return 2
    print("HEADER")
    print(json.dumps(header, ensure_ascii=False, indent=2))
    print("PAYLOAD")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if ns.show_signature:
        print("SIGNATURE")
        print(parts[2])
    print("NOTE: signature is NOT verified. Do not trust these claims without verification.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

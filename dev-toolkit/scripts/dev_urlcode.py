#!/usr/bin/env python3
"""URL-encode/decode strings and parse query parameters.

Pure standard library. Encode/decode whole URLs or individual components,
and split a query string into a readable key/value table (JSON or text).
"""
import argparse
import json
import sys
from urllib.parse import quote, unquote, urlparse, parse_qsl, urlencode

def main(argv=None):
    p = argparse.ArgumentParser(description="URL encode/decode and query parsing.")
    p.add_argument("action", choices=("encode", "decode", "parse"))
    p.add_argument("value", help="URL, component, or query string")
    p.add_argument("--component", action="store_true",
                   help="encode/decode a single component (quote/unquote)")
    p.add_argument("--json", action="store_true", help="parse: emit JSON")
    ns = p.parse_args(argv)
    if ns.action == "encode":
        print(quote(ns.value, safe="") if ns.component else urlencode({"q": ns.value})[2:])
    elif ns.action == "decode":
        print(unquote(ns.value))
    else:
        query = ns.value
        if "?" in query:
            query = urlparse(query).query
        pairs = parse_qsl(query, keep_blank_values=True)
        if ns.json:
            print(json.dumps(dict(pairs), ensure_ascii=False, indent=2))
        else:
            for k, v in pairs:
                print("%s = %s" % (k, v))
    return 0

if __name__ == "__main__":
    sys.exit(main())

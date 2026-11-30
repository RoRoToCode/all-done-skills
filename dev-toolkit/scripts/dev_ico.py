#!/usr/bin/env python3
"""Convert a PNG/JPG image to a Windows ICO file with multiple sizes.

Requires Pillow, installed locally. Produces a new .ico file; the input is
never modified. Default sizes are the common Windows icon set.
"""
import argparse
import sys

def main(argv=None):
    try:
        from PIL import Image
    except ImportError:
        print("Missing dependency: Pillow\nInstall it locally with: pip install Pillow", file=sys.stderr)
        return 3
    p = argparse.ArgumentParser(description="Convert PNG/JPG to a multi-size ICO.")
    p.add_argument("input", help="source image")
    p.add_argument("-o", "--output", required=True, help="output .ico path")
    p.add_argument("--sizes", default="16,32,48,64,128,256",
                   help="comma-separated sizes (default 16,32,48,64,128,256)")
    ns = p.parse_args(argv)
    try:
        img = Image.open(ns.input).convert("RGBA")
    except Exception as exc:
        print("Cannot open image: %s" % exc, file=sys.stderr)
        return 2
    sizes = []
    for token in ns.sizes.split(","):
        try:
            n = int(token.strip())
            if 1 <= n <= 256:
                sizes.append((n, n))
        except ValueError:
            continue
    if not sizes:
        print("No valid sizes given.", file=sys.stderr)
        return 2
    try:
        img.save(ns.output, format="ICO", sizes=sizes)
    except Exception as exc:
        print("Cannot write ICO: %s" % exc, file=sys.stderr)
        return 2
    print("Wrote %s with sizes %s" % (ns.output, ", ".join(str(s[0]) for s in sizes)))
    return 0

if __name__ == "__main__":
    sys.exit(main())

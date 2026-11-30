#!/usr/bin/env python3
"""Convert between HEX, RGB and HSL colour values and show a harmony palette.

Pure standard library (colorsys). Accepts #RRGGBB or three channel numbers and
prints the other representations. Optional complementary/triadic palettes.
"""
import argparse
import colorsys
import sys

def hex_to_rgb(text):
    s = text.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError("expected #RGB or #RRGGBB")
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

def main(argv=None):
    p = argparse.ArgumentParser(description="HEX/RGB/HSL colour conversion.")
    p.add_argument("value", help="colour such as #4A90E2 or '74 144 226'")
    p.add_argument("--harmony", choices=("none", "complement", "triadic"),
                   default="none", help="also print a harmony palette")
    ns = p.parse_args(argv)
    try:
        if ns.value.strip().startswith("#") or len(ns.value.strip()) in (3, 6):
            r, g, b = hex_to_rgb(ns.value)
        else:
            r, g, b = (int(x) for x in ns.value.replace(",", " ").split())
            if not all(0 <= c <= 255 for c in (r, g, b)):
                raise ValueError("RGB channels must be 0-255")
    except Exception as exc:
        print("Invalid colour: %s" % exc, file=sys.stderr)
        return 2
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    print("HEX  #%02X%02X%02X" % (r, g, b))
    print("RGB  %d, %d, %d" % (r, g, b))
    print("HSL  %.1f, %.1f%%, %.1f%%" % (h * 360, s * 100, l * 100))
    if ns.harmony != "none":
        offsets = {"complement": (0.5,), "triadic": (1/3, 2/3)}[ns.harmony]
        for off in offsets:
            rh, rl, rs = colorsys.hls_to_rgb((h + off) % 1.0, l, s)
            print("PALETTE #%02X%02X%02X" % (round(rh*255), round(rl*255), round(rs*255)))
    return 0

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Convert values between units of length, weight, area, data and temperature.

Pure standard library. Uses an explicit category and from/to units; prints the
converted value with reasonable precision. Temperature uses affine formulas.
"""
import argparse
import sys

TABLE = {
    "length": {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
               "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344},
    "weight": {"mg": 1e-6, "g": 0.001, "kg": 1.0, "t": 1000.0,
               "oz": 0.0283495, "lb": 0.453592},
    "area": {"cm2": 1e-4, "m2": 1.0, "km2": 1e6, "ft2": 0.092903, "acre": 4046.86},
    "data": {"b": 1.0, "kb": 1000.0, "mb": 1e6, "gb": 1e9, "tb": 1e12,
             "kib": 1024.0, "mib": 1048576.0, "gib": 1073741824.0},
}

def temp(value, src, dst):
    c = value if src == "c" else (value - 32) * 5/9 if src == "f" else value - 273.15
    return c if dst == "c" else c * 9/5 + 32 if dst == "f" else c + 273.15

def main(argv=None):
    p = argparse.ArgumentParser(description="Convert units across common categories.")
    p.add_argument("value", type=float, help="value to convert")
    p.add_argument("src", help="source unit")
    p.add_argument("dst", help="target unit")
    p.add_argument("--category", choices=("length", "weight", "area", "data", "temperature"),
                   default="length", help="unit category")
    ns = p.parse_args(argv)
    if ns.category == "temperature":
        if ns.src not in ("c", "f", "k") or ns.dst not in ("c", "f", "k"):
            p.error("temperature units are c, f, k")
        out = temp(ns.value, ns.src, ns.dst)
    else:
        table = TABLE[ns.category]
        if ns.src not in table or ns.dst not in table:
            p.error("unknown unit; available: %s" % ", ".join(table))
        out = ns.value * table[ns.src] / table[ns.dst]
    print("%.10g" % out)
    return 0

if __name__ == "__main__":
    sys.exit(main())

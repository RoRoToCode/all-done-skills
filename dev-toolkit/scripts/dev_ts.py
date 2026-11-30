#!/usr/bin/env python3
"""Convert between Unix timestamps and human-readable dates.

Pure standard library. Supports seconds/milliseconds input, local time or UTC,
and a custom output format. Does not read or write files unless requested.
"""
import argparse
import datetime
import sys

def main(argv=None):
    p = argparse.ArgumentParser(description="Unix timestamp to date and back.")
    p.add_argument("value", help="timestamp (10/13 digits) or a date string")
    p.add_argument("--to", choices=("date", "ts"), default=None,
                   help="target: date or ts (default: inferred)")
    p.add_argument("--unit", choices=("s", "ms"), default="s", help="timestamp unit")
    p.add_argument("--utc", action="store_true", help="use UTC instead of local time")
    p.add_argument("--format", default="%Y-%m-%d %H:%M:%S", help="datetime output format")
    ns = p.parse_args(argv)
    tz = datetime.timezone.utc if ns.utc else None
    to = ns.to or ("ts" if not ns.value.lstrip("-").isdigit() else "date")
    try:
        if to == "date":
            number = float(ns.value)
            if ns.unit == "ms":
                number /= 1000.0
            dt = datetime.datetime.fromtimestamp(number, tz)
            print(dt.strftime(ns.format))
        else:
            text = ns.value.replace("T", " ")
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
                        "%Y/%m/%d %H:%M:%S", "%Y/%m/%d"):
                try:
                    dt = datetime.datetime.strptime(text, fmt)
                    break
                except ValueError:
                    continue
            else:
                print("Unrecognized date format: %s" % ns.value, file=sys.stderr)
                return 2
            if tz:
                dt = dt.replace(tzinfo=tz)
            stamp = dt.timestamp()
            out = int(stamp * 1000) if ns.unit == "ms" else int(stamp)
            print(out)
    except (ValueError, OSError, OverflowError) as exc:
        print("Conversion failed: %s" % exc, file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

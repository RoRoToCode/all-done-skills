#!/usr/bin/env python3
"""Explain a standard 5-field cron expression and list its next run times.

Pure standard library, no croniter. Supports *, lists, ranges, steps and names
for month/day-of-week. Prints a human-readable schedule and upcoming matches.
"""
import argparse
import datetime
import re
import sys

NAMES = {"jan":1,"feb":2,"mar":3,"apr":4,"may":5,"jun":6,"jul":7,"aug":8,
         "sep":9,"oct":10,"nov":11,"dec":12,"sun":0,"mon":1,"tue":2,
         "wed":3,"thu":4,"fri":5,"sat":6}

def parse_field(text, lo, hi):
    values = set()
    for part in text.split(","):
        part = part.lower()
        step = 1
        if "/" in part:
            part, s = part.split("/", 1)
            step = int(s)
        if part == "*":
            start, end = lo, hi
        elif "-" in part:
            a, b = part.split("-", 1)
            start, end = NAMES.get(a, int(a)), NAMES.get(b, int(b))
        else:
            start = end = NAMES.get(part, int(part))
        for v in range(start, end + 1, step):
            if lo <= v <= hi:
                values.add(v)
    return values

def main(argv=None):
    p = argparse.ArgumentParser(description="Explain a cron expression and show next runs.")
    p.add_argument("expression", help="5-field cron expression: minute hour dom month dow")
    p.add_argument("--count", type=int, default=5, help="how many next runs to show")
    ns = p.parse_args(argv)
    fields = ns.expression.split()
    if len(fields) != 5:
        p.error("expected 5 fields (minute hour day-of-month month day-of-week)")
    minute = parse_field(fields[0], 0, 59)
    hour = parse_field(fields[1], 0, 23)
    dom = parse_field(fields[2], 1, 31)
    month = parse_field(fields[3], 1, 12)
    dow = parse_field(fields[4], 0, 6)
    print("minute  : %s" % ", ".join(str(v) for v in sorted(minute)))
    print("hour    : %s" % ", ".join(str(v) for v in sorted(hour)))
    print("day     : %s" % ", ".join(str(v) for v in sorted(dom)))
    print("month   : %s" % ", ".join(str(v) for v in sorted(month)))
    print("weekday : %s" % ", ".join(str(v) for v in sorted(dow)))
    now = datetime.datetime.now().replace(second=0, microsecond=0)
    found = 0
    t = now + datetime.timedelta(minutes=1)
    limit = now + datetime.timedelta(days=400)
    while t < limit and found < ns.count:
        py_dow = (t.weekday() + 1) % 7
        if t.minute in minute and t.hour in hour and t.day in dom and t.month in month and py_dow in dow:
            print("NEXT %s" % t.strftime("%Y-%m-%d %H:%M"))
            found += 1
        t += datetime.timedelta(minutes=1)
    if not found:
        print("No matching time found within 400 days.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Shift a subtitle timeline forward or backward to fix sync drift.

Pure standard library. Typical use: the subtitles run 1.2 s early, so run
--by 1.2. Negative values move cues earlier; cues that would start before zero
are clamped and reported. The input file is never modified.
"""
import argparse
import os
import re
import sys

_TS = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")


def _ms(text):
    return (text + "000")[:3]


def parse(path):
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    matches = list(_TS.finditer(raw))
    cues = []
    for i, m in enumerate(matches):
        sh, sm, ss, sms, eh, em, es, ems = m.groups()
        start = int(sh) * 3600 + int(sm) * 60 + int(ss) + int(_ms(sms)) / 1000.0
        end = int(eh) * 3600 + int(em) * 60 + int(es) + int(_ms(ems)) / 1000.0
        eol = raw.find("\n", m.end())
        body_start = len(raw) if eol == -1 else eol + 1
        body_end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        lines = raw[body_start:body_end].split("\n")
        while lines and not lines[-1].strip():
            lines.pop()
        if lines and lines[-1].strip().isdigit():
            lines.pop()
        while lines and not lines[-1].strip():
            lines.pop()
        text = "\n".join(line.rstrip() for line in lines).strip("\n")
        cues.append({"start": start, "end": end, "text": text})
    return cues


def _hms(ts, sep, ms_sep):
    if ts < 0:
        ts = 0.0
    total = int(round(ts * 1000))
    h, rem = divmod(total, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return "%02d%s%02d%s%02d%s%03d" % (h, sep, m, sep, s, ms_sep, ms)


def fmt_srt(ts):
    return _hms(ts, ":", ",")


def fmt_vtt(ts):
    return _hms(ts, ":", ".")


def write(cues, path, fmt):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        if fmt == "srt":
            for i, c in enumerate(cues, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (
                    i, fmt_srt(c["start"]), fmt_srt(c["end"]), c["text"]))
        else:
            f.write("WEBVTT\n\n")
            for c in cues:
                f.write("%s --> %s\n%s\n\n" % (
                    fmt_vtt(c["start"]), fmt_vtt(c["end"]), c["text"]))


def main():
    ap = argparse.ArgumentParser(
        description="Shift all subtitle timings by a fixed number of seconds.")
    ap.add_argument("--input", required=True, help="source subtitle file (SRT or VTT)")
    ap.add_argument("--output", required=True, help="new subtitle file to write")
    ap.add_argument("--by", type=float, required=True,
                    help="seconds to add; use a negative value to move cues earlier (e.g. -0.8)")
    ap.add_argument("--only-from", type=float, default=None,
                    help="only shift cues whose start is at or after this second")
    ap.add_argument("--only-to", type=float, default=None,
                    help="only shift cues whose start is at or before this second")
    ap.add_argument("--to", default=None, choices=("srt", "vtt"),
                    help="target format (default: same as the output extension)")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        sys.stderr.write("Input file not found: %s\n" % args.input)
        return 2
    if os.path.abspath(args.input) == os.path.abspath(args.output):
        sys.stderr.write("Refusing to overwrite the input file; choose a different --output.\n")
        return 2

    fmt = (args.to or os.path.splitext(args.output)[1].lstrip(".")).lower()
    if fmt not in ("srt", "vtt"):
        sys.stderr.write("Unknown target format '%s'; use srt or vtt.\n" % fmt)
        return 2

    cues = parse(args.input)
    if not cues:
        sys.stderr.write("No subtitle cues parsed. Make sure the input is SRT or VTT.\n")
        return 3

    delta = args.by
    shifted = 0
    clamped = 0
    dropped = 0
    out = []
    for c in cues:
        if args.only_from is not None and c["start"] < args.only_from:
            out.append(c)
            continue
        if args.only_to is not None and c["start"] > args.only_to:
            out.append(c)
            continue
        c["start"] += delta
        c["end"] += delta
        shifted += 1
        if c["end"] <= 0:
            # the whole cue would sit before the start of the media
            dropped += 1
            continue
        if c["start"] < 0:
            c["start"] = 0.0
            clamped += 1
        if c["end"] < c["start"]:
            c["end"] = c["start"]
        out.append(c)
    cues = out
    if not cues:
        sys.stderr.write("Every cue fell before zero after shifting; nothing written.\n")
        return 3

    parent = os.path.dirname(os.path.abspath(args.output))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    write(cues, args.output, fmt)
    print("Wrote %s" % args.output)
    print("  cues=%d  shifted=%d  delta=%+.3fs" % (len(cues), shifted, delta))
    if clamped:
        print("  warning: %d cue(s) started before zero and were clamped to 00:00" % clamped)
    if dropped:
        print("  warning: %d cue(s) ended before zero and were dropped" % dropped)
    return 0


if __name__ == "__main__":
    sys.exit(main())

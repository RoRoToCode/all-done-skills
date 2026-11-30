#!/usr/bin/env python3
"""Rescale a subtitle timeline to match a frame-rate or speed change.

Pure standard library. When the same cut is released at a different frame rate
(23.976 <-> 24 <-> 25 <-> 29.97) the running time changes and subtitles drift
progressively. Give --from-fps and --to-fps (or an explicit --ratio) and every
cue is rescaled. The input file is never modified.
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
        description="Rescale subtitle timings for a frame-rate or speed change.")
    ap.add_argument("--input", required=True, help="source subtitle file (SRT or VTT)")
    ap.add_argument("--output", required=True, help="new subtitle file to write")
    ap.add_argument("--from-fps", type=float, default=None, help="frame rate of the subtitle's source (e.g. 23.976)")
    ap.add_argument("--to-fps", type=float, default=None, help="frame rate of the target video (e.g. 25)")
    ap.add_argument("--ratio", type=float, default=None,
                    help="explicit multiplier applied to all timings (overrides fps values)")
    ap.add_argument("--anchor", choices=("zero", "first"), default="zero",
                    help="keep the timeline based at zero, or pin the first cue's start (default: zero)")
    ap.add_argument("--to", default=None, choices=("srt", "vtt"),
                    help="target format (default: same as the output extension)")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        sys.stderr.write("Input file not found: %s\n" % args.input)
        return 2
    if os.path.abspath(args.input) == os.path.abspath(args.output):
        sys.stderr.write("Refusing to overwrite the input file; choose a different --output.\n")
        return 2

    if args.ratio is not None:
        ratio = args.ratio
    elif args.from_fps and args.to_fps:
        ratio = args.from_fps / args.to_fps
    else:
        sys.stderr.write("Give --from-fps and --to-fps, or an explicit --ratio.\n")
        return 2
    if ratio <= 0:
        sys.stderr.write("Ratio must be greater than zero.\n")
        return 2

    fmt = (args.to or os.path.splitext(args.output)[1].lstrip(".")).lower()
    if fmt not in ("srt", "vtt"):
        sys.stderr.write("Unknown target format '%s'; use srt or vtt.\n" % fmt)
        return 2

    cues = parse(args.input)
    if not cues:
        sys.stderr.write("No subtitle cues parsed. Make sure the input is SRT or VTT.\n")
        return 3

    anchor = 0.0 if args.anchor == "zero" else cues[0]["start"]
    for c in cues:
        c["start"] = anchor + (c["start"] - anchor) * ratio
        c["end"] = anchor + (c["end"] - anchor) * ratio

    parent = os.path.dirname(os.path.abspath(args.output))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    write(cues, args.output, fmt)
    print("Wrote %s" % args.output)
    print("  cues=%d  ratio=%.6f  anchor=%s" % (len(cues), ratio, args.anchor))
    print("  last cue ends at %s (was %s)" % (
        fmt_srt(cues[-1]["end"]), fmt_srt(cues[-1]["end"] / ratio)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Convert subtitle files between SRT, VTT, LRC, TXT and ASS.

Pure standard library. Reads an SRT or VTT file and writes a new file in the
format given by the output extension (or by --to). The input file is never
modified.
"""
import argparse
import os
import re
import sys

_TS = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")

FORMATS = ("srt", "vtt", "lrc", "txt", "ass")


def _ms(text):
    return (text + "000")[:3]


def parse(path):
    """Return a list of {start, end, text} cues. Seconds are floats."""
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
        # An SRT index line sits right before the next timestamp; drop it.
        if lines and lines[-1].strip().isdigit():
            lines.pop()
        while lines and not lines[-1].strip():
            lines.pop()
        text = "\n".join(line.rstrip() for line in lines).strip("\n")
        cues.append({"start": start, "end": end, "text": text})
    return cues


def _hms(ts, sep=":", ms_sep=","):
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


def fmt_lrc(ts):
    if ts < 0:
        ts = 0.0
    m = int(ts // 60)
    s = ts - m * 60
    return "[%02d:%05.2f]" % (m, s)


def fmt_ass(ts):
    if ts < 0:
        ts = 0.0
    total = int(round(ts * 100))
    h, rem = divmod(total, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return "%d:%02d:%02d.%02d" % (h, m, s, cs)


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,24,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,2,2,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def write(cues, path, fmt):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        if fmt == "srt":
            for i, c in enumerate(cues, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (
                    i, fmt_srt(c["start"]), fmt_srt(c["end"]), c["text"]))
        elif fmt == "vtt":
            f.write("WEBVTT\n\n")
            for c in cues:
                f.write("%s --> %s\n%s\n\n" % (
                    fmt_vtt(c["start"]), fmt_vtt(c["end"]), c["text"]))
        elif fmt == "lrc":
            for c in cues:
                first = c["text"].replace("\n", " ").strip()
                f.write("%s%s\n" % (fmt_lrc(c["start"]), first))
        elif fmt == "txt":
            for c in cues:
                f.write(c["text"].replace("\n", " ").strip() + "\n")
        elif fmt == "ass":
            f.write(ASS_HEADER)
            for c in cues:
                text = c["text"].strip().replace("\n", "\\N").replace("{", "(").replace("}", ")")
                f.write("Dialogue: 0,%s,%s,Default,,0,0,0,,%s\n" % (
                    fmt_ass(c["start"]), fmt_ass(c["end"]), text))


def main():
    ap = argparse.ArgumentParser(
        description="Convert subtitles between SRT, VTT, LRC, TXT and ASS.")
    ap.add_argument("--input", required=True, help="source subtitle file (SRT or VTT)")
    ap.add_argument("--output", required=True, help="new file to write; its extension picks the format")
    ap.add_argument("--to", default=None, choices=FORMATS,
                    help="target format, overriding the output extension")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        sys.stderr.write("Input file not found: %s\n" % args.input)
        return 2
    if os.path.abspath(args.input) == os.path.abspath(args.output):
        sys.stderr.write("Refusing to overwrite the input file; choose a different --output.\n")
        return 2

    fmt = (args.to or os.path.splitext(args.output)[1].lstrip(".")).lower()
    if fmt not in FORMATS:
        sys.stderr.write("Unknown target format '%s'; use one of: %s\n" % (fmt, ", ".join(FORMATS)))
        return 2

    cues = parse(args.input)
    if not cues:
        sys.stderr.write("No subtitle cues parsed. Make sure the input is SRT or VTT.\n")
        return 3

    parent = os.path.dirname(os.path.abspath(args.output))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    write(cues, args.output, fmt)
    print("Wrote %s" % args.output)
    print("  cues=%d  format=%s" % (len(cues), fmt))
    return 0


if __name__ == "__main__":
    sys.exit(main())

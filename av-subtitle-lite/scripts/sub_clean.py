#!/usr/bin/env python3
"""Clean a subtitle file: strip markup, tidy whitespace, drop empty cues,
remove duplicates, cap lines per cue and remove overlaps.

Pure standard library. Every repair is reported, and the input file is never
modified: the cleaned result goes to a new output path.
"""
import argparse
import os
import re
import sys

_TS = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*"
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")
_TAGS = re.compile(r"<[^>]+>|\{[^}]*\}")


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


def clean_text(text, strip_tags, collapse_spaces, cap_lines):
    body = text
    if strip_tags:
        body = _TAGS.sub("", body)
    lines = [ln.strip() for ln in body.split("\n")]
    lines = [ln for ln in lines if ln]
    if collapse_spaces:
        lines = [re.sub(r"[ \t]{2,}", " ", ln) for ln in lines]
    if cap_lines and len(lines) > cap_lines:
        lines = [" ".join(lines)]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(
        description="Clean subtitle markup, whitespace, duplicates, empty cues and overlaps.")
    ap.add_argument("--input", required=True, help="source subtitle file (SRT or VTT)")
    ap.add_argument("--output", required=True, help="new subtitle file to write")
    ap.add_argument("--keep-tags", action="store_true",
                    help="keep inline markup such as <i> or {\\an8} instead of stripping it")
    ap.add_argument("--no-dedupe", action="store_true",
                    help="keep repeated cues instead of dropping consecutive duplicates")
    ap.add_argument("--no-trim-overlaps", action="store_true",
                    help="keep overlapping cues instead of trimming the earlier one")
    ap.add_argument("--max-lines", type=int, default=2,
                    help="merge a cue into one line when it has more than this many lines (0 = keep)")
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

    stats = {"stripped": 0, "empty": 0, "duplicates": 0, "trimmed": 0, "merged": 0}
    out = []
    for c in cues:
        original = c["text"]
        text = clean_text(original, not args.keep_tags, True, args.max_lines)
        if text != original.strip():
            if not args.keep_tags and _TAGS.search(original):
                stats["stripped"] += 1
            if len(text.split("\n")) < len([ln for ln in original.split("\n") if ln.strip()]):
                stats["merged"] += 1
        if not text:
            stats["empty"] += 1
            continue
        c["text"] = text
        if out and not args.no_dedupe:
            prev = out[-1]
            if prev["text"] == text and c["start"] - prev["end"] <= 0.001:
                prev["end"] = max(prev["end"], c["end"])
                stats["duplicates"] += 1
                continue
        out.append(c)

    if not args.no_trim_overlaps:
        for a, b in zip(out, out[1:]):
            if a["end"] > b["start"] - 0.001:
                a["end"] = max(a["start"], b["start"] - 0.001)
                stats["trimmed"] += 1

    if not out:
        sys.stderr.write("Every cue became empty after cleaning; nothing written.\n")
        return 3

    parent = os.path.dirname(os.path.abspath(args.output))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    write(out, args.output, fmt)
    print("Wrote %s" % args.output)
    print("  cues in=%d  out=%d" % (len(cues), len(out)))
    print("  stripped_markup=%d  merged_lines=%d  dropped_empty=%d  dropped_dupes=%d  trimmed_overlaps=%d"
          % (stats["stripped"], stats["merged"], stats["empty"],
             stats["duplicates"], stats["trimmed"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Audit a subtitle file and report the defects that cause bad playback.

Pure standard library. Checks overlapping cues, negative or zero duration,
empty text, out-of-order timings, over-long or over-full lines, and reading
speed (characters per second). Prints a readable report, optionally writes it
to a file or as JSON, and exits non-zero when hard errors are found.
"""
import argparse
import json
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
    with open(path, "rb") as fb:
        head = fb.read(3)
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    crlf = "\r\n" in raw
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
    return cues, {"bom": head == b"\xef\xbb\xbf", "crlf": crlf}


def main():
    ap = argparse.ArgumentParser(
        description="Check a subtitle file for timing, layout and reading-speed problems.")
    ap.add_argument("--input", required=True, help="subtitle file to audit (SRT or VTT)")
    ap.add_argument("--report", default=None, help="also write the text report to this file")
    ap.add_argument("--json", default=None, help="also write machine-readable findings to this JSON file")
    ap.add_argument("--min-duration", type=float, default=0.7, help="shortest acceptable cue in seconds (default 0.7)")
    ap.add_argument("--max-duration", type=float, default=7.0, help="longest acceptable cue in seconds (default 7.0)")
    ap.add_argument("--max-chars", type=int, default=42, help="longest acceptable line in characters (default 42)")
    ap.add_argument("--max-lines", type=int, default=2, help="most lines per cue (default 2)")
    ap.add_argument("--max-cps", type=float, default=20.0, help="reading speed limit in chars per second (default 20)")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        sys.stderr.write("Input file not found: %s\n" % args.input)
        return 2

    cues, meta = parse(args.input)
    if not cues:
        sys.stderr.write("No subtitle cues parsed. Make sure the input is SRT or VTT.\n")
        return 3

    errors = []
    warnings = []

    def err(idx, code, msg):
        errors.append({"cue": idx, "code": code, "message": msg})

    def warn(idx, code, msg):
        warnings.append({"cue": idx, "code": code, "message": msg})

    prev = None
    prev_start = -1.0
    for i, c in enumerate(cues, 1):
        dur = c["end"] - c["start"]
        if c["start"] < prev_start:
            err(i, "out-of-order", "starts at %.3fs, before the previous cue" % c["start"])
        prev_start = c["start"]
        if dur <= 0:
            err(i, "bad-duration", "duration is %.3fs" % dur)
        elif dur < args.min_duration:
            warn(i, "too-short", "duration %.2fs is under %.2fs" % (dur, args.min_duration))
        elif dur > args.max_duration:
            warn(i, "too-long", "duration %.2fs is over %.2fs" % (dur, args.max_duration))
        if prev is not None and c["start"] < prev["end"] - 0.001:
            err(i, "overlap", "starts %.3fs before cue %d ends" % (prev["end"] - c["start"], i - 1))
        prev = c

        plain = _TAGS.sub("", c["text"]).strip()
        if not plain:
            err(i, "empty", "no visible text")
            continue
        lines = [ln for ln in plain.split("\n") if ln.strip()]
        if len(lines) > args.max_lines:
            warn(i, "too-many-lines", "%d lines (limit %d)" % (len(lines), args.max_lines))
        for ln in lines:
            if len(ln) > args.max_chars:
                warn(i, "long-line", "line of %d characters (limit %d)" % (len(ln), args.max_chars))
                break
        if dur > 0:
            cps = len(plain.replace("\n", " ").replace(" ", "")) / dur
            if cps > args.max_cps:
                warn(i, "fast-reading", "%.1f chars/s (limit %.1f)" % (cps, args.max_cps))

    out = []
    out.append("Subtitle audit: %s" % os.path.basename(args.input))
    out.append("  cues=%d  first=%s  last=%s" % (
        len(cues),
        "%.2fs" % cues[0]["start"],
        "%.2fs" % cues[-1]["end"]))
    if meta["bom"]:
        out.append("  note: file has a UTF-8 BOM")
    if meta["crlf"]:
        out.append("  note: file uses CRLF line endings")
    if not errors and not warnings:
        out.append("  result: clean - no timing, layout or reading-speed problems found")
    if errors:
        out.append("  errors (%d):" % len(errors))
        for e in errors:
            out.append("    cue %-5d %-14s %s" % (e["cue"], e["code"], e["message"]))
    if warnings:
        out.append("  warnings (%d):" % len(warnings))
        for w in warnings[:60]:
            out.append("    cue %-5d %-14s %s" % (w["cue"], w["code"], w["message"]))
        if len(warnings) > 60:
            out.append("    ... %d more warnings" % (len(warnings) - 60))
    out.append("  summary: %d error(s), %d warning(s)" % (len(errors), len(warnings)))
    text = "\n".join(out)
    print(text)

    if args.report:
        parent = os.path.dirname(os.path.abspath(args.report))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(args.report, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
    if args.json:
        parent = os.path.dirname(os.path.abspath(args.json))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        payload = {
            "input": os.path.abspath(args.input),
            "cues": len(cues),
            "last_end": round(cues[-1]["end"], 3),
            "bom": meta["bom"],
            "crlf": meta["crlf"],
            "errors": errors,
            "warnings": warnings,
        }
        with open(args.json, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, indent=2, ensure_ascii=True)
            f.write("\n")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

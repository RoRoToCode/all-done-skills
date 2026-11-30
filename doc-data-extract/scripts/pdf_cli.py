#!/usr/bin/env python3
"""Pure-local PDF reading entry point.

Kept as a thin wrapper so this skill's existing callers (ingest.py and
extract_tables.py) need no changes. No host CLI, no downloaded binary and no
network: text and tables come from locally installed PyMuPDF.

Exit 127 means "required local library missing"; callers should give an
install hint instead of pretending success.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_local_core as core  # noqa: E402

NO_LOCAL_LIB = core.NO_LOCAL_LIB


def command_prefix():
    """Compatibility shim: a truthy value means the local engine is usable."""
    return ["local"] if core.pymupdf_module() is not None else None


def build_parser():
    p = argparse.ArgumentParser(description="Local PDF reader (PyMuPDF)")
    sub = p.add_subparsers(dest="action", required=True)
    r = sub.add_parser("read")
    r.add_argument("input")
    r.add_argument("-o", "--output", required=True)
    r.add_argument("-f", "--format", default="md",
                   choices=["md", "md-plain", "txt", "structure", "table"])
    r.add_argument("--image-dir")
    r.add_argument("--table-format", default="json", choices=["json", "csv"])
    r.add_argument("-p", "--password")
    return p


def to_args(ns):
    out = [ns.input, "-o", ns.output, "-f", ns.format]
    if ns.image_dir:
        out += ["--image-dir", ns.image_dir]
    if ns.format == "table":
        out += ["--table-format", ns.table_format]
    if ns.password:
        out += ["-p", ns.password]
    return out


def run_action(argv):
    ns = build_parser().parse_args([str(x) for x in argv])
    if command_prefix() is None:
        print(json.dumps({
            "status": "error", "code": "no_local_pdf_lib",
            "message": "缺 PyMuPDF：python -m pip install pymupdf"
        }, ensure_ascii=False), file=sys.stderr)
        return NO_LOCAL_LIB
    return core.read_document(ns)


if __name__ == "__main__":
    sys.exit(run_action(sys.argv[1:]))

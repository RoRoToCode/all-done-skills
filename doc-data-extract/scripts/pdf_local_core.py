#!/usr/bin/env python3
"""Pure-local PDF engine shared by this skill's PDF entry points.

No host CLI, no downloaded binary, no network. Text / tables / images / render
use PyMuPDF when available; merge / split / encrypt / decrypt use pypdf. Every
function returns 0 on success and a nonzero code on failure so thin wrappers
can forward the exit status unchanged.

Exit codes mirror the old CLI wrapper so callers behave the same:
  0   success
  2   unsupported / invalid arguments
  127 required local library missing
"""

import csv
import json
import re
import sys
from pathlib import Path

NO_LOCAL_LIB = 127
UNSUPPORTED = 2

PAGE_MARK = re.compile(r"<!--\s*page\s+(\d+)\s*-->", re.IGNORECASE)


def pymupdf_module():
    """PyMuPDF >= 1.24 exposes `pymupdf`; older builds use `fitz`."""
    for name in ("pymupdf", "fitz"):
        try:
            mod = __import__(name)
            if hasattr(mod, "open"):
                return mod
        except Exception:
            pass
    return None


def require_pymupdf():
    mod = pymupdf_module()
    if mod is None:
        print(json.dumps({
            "status": "error", "code": "no_local_pdf_lib",
            "message": "缺 PyMuPDF：python -m pip install pymupdf"
        }, ensure_ascii=False), file=sys.stderr)
        return None
    return mod


def pypdf_modules_quiet():
    """True when pypdf is importable, without emitting any error output."""
    import importlib.util
    return importlib.util.find_spec("pypdf") is not None


def pypdf_modules():
    try:
        from pypdf import PdfReader, PdfWriter
        return PdfReader, PdfWriter
    except Exception:
        print(json.dumps({
            "status": "error", "code": "no_local_pdf_lib",
            "message": "缺 pypdf：python -m pip install pypdf"
        }, ensure_ascii=False), file=sys.stderr)
        return None


def open_doc(mod, path, password=None):
    doc = mod.open(str(path))
    if doc.needs_pass:
        if not doc.authenticate(password or ""):
            raise RuntimeError("PDF 已加密，需要正确的密码")
    return doc


def _page_chunks(doc, fmt):
    """Return [(page_no, text)] with an explicit page marker per page."""
    chunks = []
    for index in range(doc.page_count):
        text = doc[index].get_text("text") or ""
        chunks.append((index + 1, text.strip()))
    return chunks


def _md_body(chunks, markdown):
    parts = []
    for number, text in chunks:
        body = text
        if markdown:
            body = re.sub(r"(?m)^\s*(#{1,6})\s+", r"\1 ", body)
        parts.append("<!-- page %d -->\n\n%s" % (number, body))
    return "\n\n".join(parts) + "\n"


def read_document(args):
    """read: text / markdown / structure / tables from a local PDF."""
    mod = require_pymupdf()
    if mod is None:
        return NO_LOCAL_LIB
    fmt = getattr(args, "format", "md") or "md"
    try:
        doc = open_doc(mod, args.input, getattr(args, "password", None))
        if fmt == "table":
            return _read_tables_local(doc, args)
        text = _md_body(_page_chunks(doc, fmt), fmt in ("md", "md-plain"))
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        image_dir = getattr(args, "image_dir", None)
        if image_dir:
            _extract_images(doc, Path(image_dir))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def _extract_images(doc, directory):
    directory.mkdir(parents=True, exist_ok=True)
    seen = set()
    count = 0
    for page_index in range(doc.page_count):
        page = doc[page_index]
        for item in page.get_images(full=True):
            xref = item[0]
            if xref in seen:
                continue
            seen.add(xref)
            try:
                info = doc.extract_image(xref)
            except Exception:
                continue
            if not info:
                continue
            count += 1
            name = "p%03d-img%03d.%s" % (page_index + 1, count,
                                         info.get("ext", "png"))
            (directory / name).write_bytes(info["image"])
    return count


def _read_tables_local(doc, args):
    """PyMuPDF find_tables(); writes one CSV per detected table."""
    outdir = Path(args.output)
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for page_index in range(doc.page_count):
        try:
            finder = doc[page_index].find_tables()
        except Exception:
            continue
        for table_index, table in enumerate(finder.tables, 1):
            rows = table.extract() or []
            rows = [[("" if cell is None else cell) for cell in row]
                    for row in rows]
            if not rows:
                continue
            name = "p%03d-t%02d.csv" % (page_index + 1, table_index)
            with (outdir / name).open("w", newline="", encoding="utf-8-sig") as fh:
                csv.writer(fh).writerows(rows)
            written.append(name)
    if not written:
        (outdir / "no-tables.txt").write_text(
            "本机 PyMuPDF 未识别到表格；合并单元格与无框表可能需人工核对。\n",
            encoding="utf-8")
    return 0


def render_document(args):
    mod = require_pymupdf()
    if mod is None:
        return NO_LOCAL_LIB
    fmt = getattr(args, "format", "png") or "png"
    if fmt not in ("png", "jpg"):
        return UNSUPPORTED
    outdir = Path(args.output)
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        doc = open_doc(mod, args.input, getattr(args, "password", None))
        dpi = int(getattr(args, "dpi", 150) or 150)
        for index in range(doc.page_count):
            pix = doc[index].get_pixmap(dpi=dpi, alpha=False)
            target = outdir / ("page-%03d.%s" % (index + 1, fmt))
            if fmt == "png":
                pix.save(str(target))
            else:
                pix.pil_save(str(target), format="JPEG",
                             quality=int(getattr(args, "jpeg_quality", 90) or 90))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def _open_reader(pair, path, password=None):
    reader_cls, _ = pair
    reader = reader_cls(str(path))
    if reader.is_encrypted and not reader.decrypt(password or ""):
        raise RuntimeError("PDF 已加密，需要正确的密码")
    return reader


def merge_documents(args):
    pair = pypdf_modules()
    if pair is None:
        return NO_LOCAL_LIB
    _, writer_cls = pair
    try:
        writer = writer_cls()
        for source in args.inputs:
            writer.append(_open_reader(pair, source, getattr(args, "password", None)))
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("wb") as fh:
            writer.write(fh)
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def split_document(args):
    pair = pypdf_modules()
    if pair is None:
        return NO_LOCAL_LIB
    _, writer_cls = pair
    try:
        reader = _open_reader(pair, args.input, getattr(args, "password", None))
        outdir = Path(args.output)
        outdir.mkdir(parents=True, exist_ok=True)
        for index, page in enumerate(reader.pages, 1):
            writer = writer_cls()
            writer.add_page(page)
            with (outdir / ("page-%03d.pdf" % index)).open("wb") as fh:
                writer.write(fh)
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def convert_document(args):
    """Local, layout-lossy conversion to docx / xlsx / pptx.

    Uses extracted text and PyMuPDF tables. It is deliberately described as
    approximate: complex layout is not rebuilt. dxf has no local path.
    """
    fmt = getattr(args, "format", "")
    if fmt == "dxf":
        print(json.dumps({
            "status": "error", "message": "DXF 没有纯本地转换通道；请用专业 CAD 工具。"
        }, ensure_ascii=False), file=sys.stderr)
        return UNSUPPORTED
    mod = require_pymupdf()
    if mod is None:
        return NO_LOCAL_LIB
    try:
        doc = open_doc(mod, args.input, getattr(args, "password", None))
        if fmt == "docx":
            if not _has_module("docx"):
                return NO_LOCAL_LIB
            import docx
            out = docx.Document()
            for number, text in _page_chunks(doc, False):
                out.add_heading("第 %d 页" % number, level=2)
                for line in text.splitlines():
                    if line.strip():
                        out.add_paragraph(line)
            out.save(str(args.output))
            return 0
        if fmt == "xlsx":
            if not _has_module("openpyxl"):
                return NO_LOCAL_LIB
            import openpyxl
            wb = openpyxl.Workbook()
            wb.remove(wb.active)
            for page_index in range(doc.page_count):
                ws = wb.create_sheet("page-%d" % (page_index + 1))
                try:
                    tables = doc[page_index].find_tables().tables
                except Exception:
                    tables = []
                if not tables:
                    for row_index, line in enumerate(
                            (doc[page_index].get_text("text") or "").splitlines(), 1):
                        ws.cell(row=row_index, column=1, value=line)
                for table in tables:
                    for row in table.extract() or []:
                        ws.append([c if c is not None else "" for c in row])
            wb.save(str(args.output))
            return 0
        if fmt == "pptx":
            if not _has_module("pptx"):
                return NO_LOCAL_LIB
            from pptx import Presentation
            prs = Presentation()
            for number, text in _page_chunks(doc, False):
                slide = prs.slides.add_slide(prs.slide_layouts[6])
                box = slide.shapes.add_textbox(0, 0, prs.slide_width, prs.slide_height)
                box.text_frame.text = "第 %d 页\n%s" % (number, text)
            prs.save(str(args.output))
            return 0
        return UNSUPPORTED
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def _has_module(name):
    import importlib.util
    return importlib.util.find_spec(name) is not None


def encrypt_document(args):
    pair = pypdf_modules()
    if pair is None:
        return NO_LOCAL_LIB
    _, writer_cls = pair
    try:
        reader = _open_reader(pair, args.input, getattr(args, "password", None))
        writer = writer_cls()
        for page in reader.pages:
            writer.add_page(page)
        writer.encrypt(user_password=args.new_password,
                       owner_password=getattr(args, "owner_password", None)
                       or args.new_password,
                       algorithm=getattr(args, "algorithm", "AES-256"))
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("wb") as fh:
            writer.write(fh)
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def decrypt_document(args):
    pair = pypdf_modules()
    if pair is None:
        return NO_LOCAL_LIB
    _, writer_cls = pair
    try:
        reader = _open_reader(pair, args.input, getattr(args, "password", None))
        writer = writer_cls()
        for page in reader.pages:
            writer.add_page(page)
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("wb") as fh:
            writer.write(fh)
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 1

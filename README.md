# All Done Skills

**Local by default. No automatic uploads. Fails honestly.**

A family of **10 free local-first agent skills (93 actions)** for documents, images,
data, archives, text, subtitles, and developer tasks. Every action is a pure-Python
CLI that runs on your own machine — no files are uploaded, no cloud APIs are called
by default, and when a dependency is missing the skill tells you exactly what to
install instead of pretending it succeeded.

MIT licensed. Designed and tested on WorkBuddy; works with any agent that reads
`SKILL.md` (Claude Code, Codex CLI, Cursor, Gemini CLI, Cline, …).

## Which one should I use?

| I want to… | Go here |
|---|---|
| Convert / merge a file right now, in the browser, no install | [roroto.com](https://roroto.com/) — 86 tools, nothing uploaded |
| Install one skill with a single command, or climb the skills.sh leaderboard | `npx skills add RoRoToCode/all-done-skills --skill <name>` → [skills.sh](https://www.skills.sh/rorotocode/all-done-skills) |
| Browse a curated listing, leave a review, or buy an advanced version | [Agensi marketplace](https://www.agensi.io/skills/files-all-done-12-offline-file-management-tools) |
| Read the source, verify there is no network call, or report an issue | This repository → [MIT](LICENSE) |

If a link above is broken, open an issue or email [RoRoToCode@gmail.com](mailto:RoRoToCode@gmail.com).

## Skills

| Skill | Actions | Covers | Extra deps |
|-------|--------|--------|-----------|
| `ocr-workshop` | 5 | Images / scanned PDF → Markdown, JSON, table CSV, searchable PDF | `rapidocr-onnxruntime` or Tesseract, `pymupdf` |
| `image-all-done` | 12 | Convert, compress, resize, crop, watermark, rotate, collage, background-remove, upscale, OCR, batch, strip EXIF | `Pillow`; optional `rembg`, `realesrgan` |
| `doc-data-extract` | 11 | Docs → text/CSV, tables, fields, KV, entities, templates, structure, batch, search, diff | `python-docx`, `openpyxl`, `python-pptx`, `beautifulsoup4`, `pymupdf` |
| `archive-all-done` | 13 | Create, extract, list, test, add/remove, format convert, encrypt, split, merge, batch | none (7z/rar optional) |
| `ai-prompt-reader` | 5 | Read prompt/seed/sampler/model back out of AI-generated images | none (stdlib) |
| `text-all-done` | 7 | Encoding convert, normalize, line dedup, regex replace, diff, stats, split | none (stdlib) |
| `file-all-done` | 12 | Dir inventory/tree, find, bulk rename (dry-run by default), hash dedup, checksum, classify, size report, dir diff, metadata, safe copy | none (stdlib) |
| `data-all-done` | 12 | CSV/TSV/JSON/NDJSON/XML/YAML/TOML/Markdown convert, validate, merge, filter, map, sort/dedup, profile, diff, schema, split, flatten | none (`PyYAML` optional) |
| `av-subtitle-lite` | 5 | SRT/VTT/LRC/TXT/ASS conversion, shift, frame-rate retime, overlap/duration check, cleanup | none (stdlib) |
| `dev-toolkit` | 11 | Base64, timestamps, UUID/tokens, URL encoding, passwords, JWT decode, ICO, colours, units, cron, regex | none (`Pillow` optional for ICO) |

`file-all-done` is the cleanest entry point — zero dependencies, Python stdlib only.

## Install

You can install **one**, **several**, or **all** skills. Each skill is a folder;
the Releases page also ships one ready-made `.zip` per skill.

### Option A — install with the skills CLI (recommended)

```bash
# one skill
npx skills add RoRoToCode/all-done-skills --skill file-all-done

# all ten
npx skills add RoRoToCode/all-done-skills --skill '*'
```

Requires Node.js 18+ (`npx` ships with npm); no prior npm install is needed.
Add `-g` for a user-level install, or `-a <agent>` to choose the target agent.
The CLI sends anonymous install counts, which is how skills appear on the
[skills.sh leaderboard](https://www.skills.sh/). Restart the session after installing.

### Option B — download a single skill zip

```bash
VER=v1.4.2
SKILL=file-all-done        # change to any of the 10 skill names
curl -L -o "$SKILL.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$SKILL.zip"
unzip -o "$SKILL.zip" -d ~/.workbuddy/skills/   # or your agent's skills dir
```

### Option C — download all 10

```bash
VER=v1.4.2
for s in ai-prompt-reader archive-all-done av-subtitle-lite data-all-done \
         dev-toolkit doc-data-extract file-all-done image-all-done \
         ocr-workshop text-all-done; do
  curl -L -o "$s.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$s.zip"
  unzip -o "$s.zip" -d ~/.workbuddy/skills/
done
```

### Option D — copy from a cloned repo

```bash
git clone https://github.com/RoRoToCode/all-done-skills.git
cd all-done-skills
cp -r <skill>/ ~/.workbuddy/skills/<skill>/     # WorkBuddy
cp -r <skill>/ <agent-skills-dir>/<skill>/      # any agent reading SKILL.md
```

PDF handling uses local PyMuPDF / pypdf (`pip install pymupdf pypdf`); no host-specific
CLI or environment variable is required.

## Compatibility

The `SKILL.md` files follow the open Agent Skills specification, so any agent that
loads skills by reading `SKILL.md` can use them. They are designed and tested on
WorkBuddy; on other agents the trigger keywords still load a skill, but you may need
to invoke it explicitly. All 10 skills run locally on Python 3.10+.

## Self-check

Each skill validates itself (read-only):

```bash
cd <skill> && python scripts/actions.py check
```

## About external references

This snapshot is built for WorkBuddy, so a few references point outside the repo:

- **`roroto.com`** — A related project by the same author (not an independent
  third party). Some skills list it as an *optional* online alternative in their
  `actions.json` (`online` field) and `SKILL.md`. These links appear only via
  `python scripts/actions.py online <id>` when a local dependency is missing, and
  only for actions that actually have a matching tool on that site (others are
  `null`). The skill never calls it automatically. This is informational only —
  the repo gives no guarantee and earns nothing from it. All processing is local
  by default; a file is sent out only if *you* open that link yourself, under
  that site's terms.

## Support this project

If these skills saved you time, a **star** is the cheapest way to help — it is the
main signal that brings other developers here. You can also leave an honest review
on the [Agensi listing](https://www.agensi.io/skills/files-all-done-12-offline-file-management-tools),
or open an issue with the workflow you want next.

## License

MIT — Copyright (c) 2026 RoRoTo. Third-party components keep their own licenses;
this repository does **not** redistribute their binaries, libraries, or model
weights. See each skill's `THIRD-PARTY.md`. Version history is kept in `CHANGELOG.md`
(written in Chinese).

> Issues opened here are **not guaranteed** to be answered. For best-effort contact:
> [RoRoToCode@gmail.com](mailto:RoRoToCode@gmail.com).

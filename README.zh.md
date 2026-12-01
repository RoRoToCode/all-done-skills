# 全搞定（All Done）本地技能包

**默认本地、无自动上传、诚实地失败。**

**10 个免费技能、93 个动作**，覆盖文档 / 图像 / 数据 / 压缩 / 文本 / 字幕 / 开发任务。
每个动作都是纯 Python CLI，在你自己的机器上运行——默认不上传文件、不调用云端 API；
缺依赖时会明确告诉你要装什么，而不是假装成功。

MIT 许可。在 WorkBuddy 上设计并测试；任何读取 `SKILL.md` 的 agent 都能用
（Claude Code、Codex CLI、Cursor、Gemini CLI、Cline 等）。

## 我该用哪个？

| 我想…… | 去这里 |
|---|---|
| 现在就在浏览器里转换 / 合并文件，不安装任何东西 | [roroto.com](https://roroto.com/) — 86 个工具，文件不上传 |
| 一条命令安装某个技能，或在 skills.sh 榜单上冲榜 | `npx skills add RoRoToCode/all-done-skills --skill <name>` → [skills.sh](https://www.skills.sh/rorotocode/all-done-skills) |
| 看精选介绍、留真实评价、或购买进阶版 | [Agensi 市场](https://www.agensi.io/skills/files-all-done-12-offline-file-management-tools) |
| 读源码、确认没有任何联网调用、或提 issue | 本仓库 → [MIT](LICENSE) |

上面任一链接失效，请提 issue 或发邮件到 [RoRoToCode@gmail.com](mailto:RoRoToCode@gmail.com)。

## 技能清单

| 技能 | 动作数 | 覆盖 | 额外依赖 |
|---|---|---|---|
| `ocr-workshop` | 5 | 图片 / 扫描 PDF → Markdown、JSON、表格 CSV、可搜索 PDF | `rapidocr-onnxruntime` 或 Tesseract，`pymupdf` |
| `image-all-done` | 12 | 转换、压缩、缩放、裁剪、水印、旋转、拼图、去背景、放大、OCR、批处理、去 EXIF | `Pillow`；可选 `rembg`、`realesrgan` |
| `doc-data-extract` | 11 | 文档 → 文本/CSV、表格、字段、KV、实体、模板、结构、批处理、搜索、比对 | `python-docx`、`openpyxl`、`python-pptx`、`beautifulsoup4`、`pymupdf` |
| `archive-all-done` | 13 | 创建、解压、列出、测试、增删、格式转换、加密、分卷、合并、批处理 | 无（7z/rar 可选） |
| `ai-prompt-reader` | 5 | 从 AI 生成图片里读出 prompt/seed/sampler/model | 无（标准库） |
| `text-all-done` | 7 | 编码转换、规范化、行去重、正则替换、比对、统计、切分 | 无（标准库） |
| `file-all-done` | 12 | 目录清单/文件树、查找、批量改名（默认预览）、哈希查重、校验、归类、体积报告、目录比对、元数据、安全复制 | 无（标准库） |
| `data-all-done` | 12 | CSV/TSV/JSON/NDJSON/XML/YAML/TOML/Markdown 互转、校验、合并、筛选、映射、排序去重、剖析、比对、schema、切分、展开 | 无（`PyYAML` 可选） |
| `av-subtitle-lite` | 5 | SRT/VTT/LRC/TXT/ASS 互转、时间平移、帧率重定时、重叠/时长检查、清理 | 无（标准库） |
| `dev-toolkit` | 11 | Base64、时间戳、UUID/令牌、URL 编码、密码、JWT 解码、ICO、颜色、单位、cron、正则 | 无（ICO 需 `Pillow`） |

`file-all-done` 是最干净的入口——零依赖，只用 Python 标准库。

## 安装

你可以安装**一个**、**几个**或**全部**技能。每个技能是一个文件夹；
Releases 页面也提供每个技能打包好的 `.zip`。

### 方式 A — skills CLI 安装（推荐）

```bash
# 单个技能
npx skills add RoRoToCode/all-done-skills --skill file-all-done

# 全部 10 个
npx skills add RoRoToCode/all-done-skills --skill '*'
```

需要 Node.js 18+（`npx` 随 npm 提供），无需预先 npm install。
加 `-g` 装到用户级，或用 `-a <agent>` 指定目标 agent。
CLI 会回传匿名安装计数——这就是技能出现在 [skills.sh 榜单](https://www.skills.sh/) 的机制。
装完请重启会话。

### 方式 B — 下载单个技能 zip

```bash
VER=v1.4.2
SKILL=file-all-done        # 换成 10 个技能中的任意一个
curl -L -o "$SKILL.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$SKILL.zip"
unzip -o "$SKILL.zip" -d ~/.workbuddy/skills/   # 或其他 agent 的 skills 目录
```

### 方式 C — 下载全部 10 个

```bash
VER=v1.4.2
for s in ai-prompt-reader archive-all-done av-subtitle-lite data-all-done \
         dev-toolkit doc-data-extract file-all-done image-all-done \
         ocr-workshop text-all-done; do
  curl -L -o "$s.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$s.zip"
  unzip -o "$s.zip" -d ~/.workbuddy/skills/
done
```

### 方式 D — 从克隆的仓库复制

```bash
git clone https://github.com/RoRoToCode/all-done-skills.git
cd all-done-skills
cp -r <skill>/ ~/.workbuddy/skills/<skill>/     # WorkBuddy
cp -r <skill>/ <agent-skills-dir>/<skill>/      # 任何读取 SKILL.md 的 agent
```

PDF 处理使用本地 PyMuPDF / pypdf（`pip install pymupdf pypdf`）；无需任何宿主专属 CLI 或环境变量。

## 兼容性

`SKILL.md` 遵循开放的 Agent Skills 规范，任何通过读取 `SKILL.md` 加载技能的 agent 都能使用。
在 WorkBuddy 上设计并测试；其它 agent 上触发词仍能加载技能，但可能需要显式调用。
全部 10 个技能在 Python 3.10+ 本地运行。

## 自检

每个技能都会自我校验（只读）：

```bash
cd <skill> && python scripts/actions.py check
```

## 关于外部引用

本快照为 WorkBuddy 构建，因此少量引用指向仓库之外：

- **`roroto.com`** — 同一作者的关联项目（非独立第三方）。部分技能在 `actions.json`
  （`online` 字段）和 `SKILL.md` 里把它列为*可选*在线替代。这些链接只在本地依赖缺失时、
  通过 `python scripts/actions.py online <id>` 显示，且仅针对该站确有对应工具的动作
  （其余为 `null`）。技能绝不会自动调用。这仅作信息参考——仓库不作任何保证，也不由此获利。
  默认全部本地处理；只有你**自己**打开那个链接时，文件才会按该站条款被送出。

## 支持这个项目

如果这些技能帮你省了时间，**点一个 star** 是最省成本的帮忙——这是把其他开发者带到这里的主要信号。
你也可以去 [Agensi 页面](https://www.agensi.io/skills/files-all-done-12-offline-file-management-tools)
留一条真实评价，或提 issue 告诉我们下一个想要的工作流。

## 许可

MIT — Copyright (c) 2026 RoRoTo。第三方组件各自保留许可；本仓库**不**分发其二进制、库或模型权重。
各技能的 `THIRD-PARTY.md` 有完整清单。版本历史见 `CHANGELOG.md`（中文）。

> 本仓库不保证 issue 一定被回复。如有紧急联系：[RoRoToCode@gmail.com](mailto:RoRoToCode@gmail.com)。

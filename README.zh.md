# 全搞定（All Done）本地技能包

**默认本地、无自动上传、诚实地失败。**

一组在本地运行的文档 / 图像 / 数据 / 压缩 / 文本 / 字幕 / 开发辅助技能，共 **10 个技能、93 个动作**，公开快照版本 **1.4.1**。
所有处理默认在本机完成，不主动上传原始文件；缺依赖时给本地安装指引，不伪装成功。

可选在线工具链见 [roroto.com](https://roroto.com/)：同一作者的相关项目（非独立第三方），仅在本地依赖缺失时作为备选参考列出，**不会自动调用**。详见 [关于外部引用](#关于外部引用)。

> **快照声明**：本仓库是免费技能的公开源码快照。这里提出的 Issue **不保证**会得到回复。

## 技能一览

| 技能 | 动作 | 做什么 | 额外依赖 |
| --- | --- | --- | --- |
| `ocr-workshop` | 5 | 图片/扫描 PDF 识别成 Markdown、JSON、表格 CSV，转可搜索 PDF | `rapidocr-onnxruntime`（或 Tesseract）、`pymupdf` |
| `image-all-done` | 12 | 格式转换、压缩、改尺寸、裁剪、水印、旋转、拼图、抠图、放大、OCR、批量、清 EXIF | `Pillow`；可选 `rembg`、`realesrgan` |
| `doc-data-extract` | 11 | 文档转文本/CSV、抽表格、字段、KV、实体、模板抽取、结构、批量、检索、比对 | `python-docx`、`openpyxl`、`python-pptx`、`beautifulsoup4`、`pymupdf` |
| `archive-all-done` | 13 | 压缩包创建、解压、列表、测试、增删、格式互转、加解密、分卷、合并、批量 | 无（7z 需 `py7zr`，rar 只读需 `rarfile`） |
| `ai-prompt-reader` | 5 | 从 AI 生成的图片里反读提示词、种子、采样器、模型 | 无（纯标准库） |
| `text-all-done` | 7 | 编码互转、规范化、按行去重、正则替换、diff、统计、切分 | 无（纯标准库） |
| `file-all-done` | 12 | 目录清单/树、条件查找、批量重命名（默认预览）、内容哈希查重、校验和复核、归类、体积报告、目录比对、元数据、安全复制 | 无（纯标准库） |
| `data-all-done` | 12 | CSV/TSV/JSON/NDJSON/XML/YAML/TOML/Markdown 互转、校验、合并、筛选、字段映射、排序去重、画像、比对、Schema、拆表、嵌套扁平化 | 无（YAML 可选 `PyYAML`） |
| `av-subtitle-lite` | 5 | SRT/VTT/LRC/TXT/ASS 互转、时间轴平移、按帧率校准、重叠/时长检查、清洗 | 无（纯标准库） |
| `dev-toolkit` | 11 | Base64、时间戳、UUID/令牌、URL 编解码、密码生成、JWT 解码、ICO、颜色、单位、cron、正则 | 无（ICO 可选 `Pillow`） |

## 安装

可以装**一个**、**多个**或**全部**。每个技能是一个文件夹；Releases 页也为每个技能提供了一个现成的 `.zip`。

### 方式 A — 只下一个技能（推荐给其它 agent）

```bash
VER=v1.4.1
SKILL=file-all-done        # 改成 10 个技能名中的任意一个
curl -L -o "$SKILL.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$SKILL.zip"
unzip -o "$SKILL.zip" -d ~/.workbuddy/skills/   # 或你的 agent 技能目录
```

### 方式 B — 一次下全部 10 个

```bash
VER=v1.4.1
for s in ai-prompt-reader archive-all-done av-subtitle-lite data-all-done \
         dev-toolkit doc-data-extract file-all-done image-all-done \
         ocr-workshop text-all-done; do
  curl -L -o "$s.zip" "https://github.com/RoRoToCode/all-done-skills/releases/download/$VER/$s.zip"
  unzip -o "$s.zip" -d ~/.workbuddy/skills/
done
```

### 方式 C — 从克隆的仓库拷贝

```bash
git clone https://github.com/RoRoToCode/all-done-skills.git
cd all-done-skills

# WorkBuddy（默认）
cp -r <技能名>/ ~/.workbuddy/skills/<技能名>/

# 其它读取 SKILL.md 的 agent（Claude Code、Codex CLI、Cursor、Gemini CLI、Cline 等）
cp -r <技能名>/ <agent-skills-dir>/<技能名>/
```

### 方式 D — 用 skills CLI 安装

```bash
# 安装单个技能
npx skills add RoRoToCode/all-done-skills --skill file-all-done

# 安装全部 10 个
npx skills add RoRoToCode/all-done-skills --skill '*'
```

需要 Node.js 18+（npx 随 npm 自带），无需事先安装任何 npm 包。
加 `-g` 安装到用户级目录，加 `-a <agent>` 指定目标智能体。
CLI 会上报匿名安装次数，用于 skills.sh 的公开榜单。

装完重启会话即可。PDF 处理走本机 PyMuPDF / pypdf（`pip install pymupdf pypdf`），
不依赖任何专用 CLI 或环境变量；各技能的可选依赖见对应 SKILL.md。
`file-all-done` 最干净——零依赖。

## 兼容性

`SKILL.md` 遵循开放的 Agent Skills 规范，任何按 `SKILL.md` 加载技能的 agent 都能用。
在 WorkBuddy 上设计验证；其它 agent 触发词同样能加载，但可能需要显式调用。

10 个技能均在本机运行：PDF 读取与转换使用 PyMuPDF / pypdf，OCR 使用可选的本地引擎；
不依赖任何专用组件或环境变量，也不会自动联网。
Python 3.10+ 即可，可选依赖按技能在 SKILL.md 中列明。

## 关于外部引用

本快照为 WorkBuddy 设计，因此有少量引用指向仓库之外：

- **`roroto.com`**：同一作者的相关项目（非独立第三方）。部分技能在 `actions.json`（`online` 字段）与
  `SKILL.md` 中把它列为*可选*的在线替代。这些链接只在本地依赖缺失时由
  `python scripts/actions.py online <id>` 给出，且仅对站点上确有对应工具的动作
  才非空（其余为 `null`）。技能默认绝不自动调用它。这仅供信息参考，本仓库不作
  担保、也不从中获利。所有处理默认本地完成——只有*你*主动打开该链接时，相关文件
  才会外传，并以该站点自身条款为准。

## 许可

MIT，版权 `Copyright (c) 2026 RoRoTo`。第三方组件各自适用其独立许可，本仓库不分发其二进制、
库或模型权重，详见各技能的 `THIRD-PARTY.md`。变更记录见 `CHANGELOG.md`。

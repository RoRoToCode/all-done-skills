# 更新日志

本文件记录公开发布的 10 个免费技能的版本变化。

## 1.4.3 (2026-12-02)

统一同步到最新功能基线：在 GitHub / skills.sh 免费技能线补齐今日已上线到 Agensi v1.3 的四项修复，并统一版本标识。

- `doc-data-extract`：KV key 正则允许内部空格，`Invoice Number:` / `Bill To:` 等英文键可识别；invoice 预设新增英文别名，`date` 支持美式 `01/15/2026` 与英文月份 `Feb 1, 2026`（标签后使用 `[ \t]`，避免跨行误匹配）。
- `ai-prompt-reader`：无元数据图片仍返回退出码 3，但输出明确说明这是预期成功、不是失败，避免代理误判为 Partly。
- `ocr-workshop`：SKILL.md 增加识别前预检步骤，要求先跑 `python scripts/actions.py engines` / `--dry-run` 确认本机 OCR 引擎；缺引擎属于环境限制，不报成部分成功。
- 全部 10 个免费技能的 SKILL.md 版本统一为 1.4.3，README / RELEASE_NOTES / PUBLISH 同步更新。

## file-all-done

### 1.4.2 (2026-12-01)

- `description` / `description_en` 改为官方推荐的触发式写法（"Use when the user asks to…"），补充 11 个英文触发词：`file inventory`、`file tree`、`find duplicate files`、`sha256 checksum`、`verify checksum`、`organize by extension`、`batch rename`、`safe copy`、`large files report`、`empty files`、`directory compare`，提升在 skills.sh / Agensi 的英文搜索命中率。
- 新增「常见用法」小节：把 12 个动作串成一条完整流程（清单 → 体积 → 查重 → 归类 → 校验 → 复核 → 改名），便于新手一次上手。
- 修正统一入口示例：子脚本只接受位置参数与 `-o`/`--output`，不接受 `--input`；原示例 `run <id> --input <in> --output <out>` 无法运行，已改为 `run <id> <in> -o <out>` 并加注说明。
- 无行为变更：全部动作仍为纯标准库、全程本地、默认预览、绝不删除或移动原文件。

### 1.4.1 及之前

见此前发布记录。

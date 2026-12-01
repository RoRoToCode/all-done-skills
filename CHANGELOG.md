# 更新日志

本文件记录公开发布的 10 个免费技能的版本变化。

## file-all-done

### 1.4.2 (2026-12-01)

- `description` / `description_en` 改为官方推荐的触发式写法（"Use when the user asks to…"），补充 11 个英文触发词：`file inventory`、`file tree`、`find duplicate files`、`sha256 checksum`、`verify checksum`、`organize by extension`、`batch rename`、`safe copy`、`large files report`、`empty files`、`directory compare`，提升在 skills.sh / Agensi 的英文搜索命中率。
- 新增「常见用法」小节：把 12 个动作串成一条完整流程（清单 → 体积 → 查重 → 归类 → 校验 → 复核 → 改名），便于新手一次上手。
- 修正统一入口示例：子脚本只接受位置参数与 `-o`/`--output`，不接受 `--input`；原示例 `run <id> --input <in> --output <out>` 无法运行，已改为 `run <id> <in> -o <out>` 并加注说明。
- 无行为变更：全部动作仍为纯标准库、全程本地、默认预览、绝不删除或移动原文件。

### 1.4.1 及之前

见此前发布记录。

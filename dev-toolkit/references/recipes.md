# 常用配方

命令都在技能根目录执行；`<in>` / `<out>` 换成实际路径，路径含空格要加引号。

## 列出与检查

```bash
python scripts/actions.py list
python scripts/actions.py describe <id>
python scripts/actions.py check
```

## 常用动作

```bash
python scripts/actions.py run dev-b64 <in> -o <out>
python scripts/actions.py run dev-ts <in> -o <out>
python scripts/actions.py run dev-uuid <in> -o <out>
python scripts/actions.py run dev-urlcode <in> -o <out>
```

各动作的完整参数见 `python scripts/<动作id>.py --help`。

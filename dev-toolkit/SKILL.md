---
name: "dev-toolkit"
display_name: "开发者工具箱"
display_name_en: "Developer Toolkit"
description: "Local developer toolkit — Base64 encode/decode, Unix timestamp conversion, UUID and token generation, URL encoding and query parsing, strong password generation, JWT header/payload decode (no signature verification), PNG/JPG to multi-size ICO, HEX/RGB/HSL colour conversion, unit conversion, cron expression explanation and regex testing. Triggers include 开发者工具箱 / /dev / Base64 / 时间戳 / UUID / 密码生成 / JWT解码 / 生成ICO / 颜色转换 / 单位换算 / cron / 正则测试. Pure standard library, runs entirely locally, nothing is uploaded."
version: "1.4.2"
agent_created: true
---

# 开发者工具箱

本机开发者工具箱。11 项动作统一从 `python scripts/actions.py` 调用，动作清单的唯一数据源是 `assets/actions.json`。除 ICO 转换需本机 Pillow 外，其余动作只用 Python 标准库，不联网、不上传。

## 统一入口

```bash
python scripts/actions.py list              # 全部动作
python scripts/actions.py describe <id>     # 说明与依赖
python scripts/actions.py check             # 解释器 + 依赖
python scripts/actions.py run <id> --input a.txt --output out.txt
python scripts/actions.py online <id>       # 在线替代（一律返回「无」）
```

需要精细参数时直接调脚本，见 `references/recipes.md`；退出码与排错见 `references/toolchain.md`。

## 动作 id

- 编码与时间：`dev-b64` `dev-ts` `dev-uuid` `dev-urlcode`
- 口令与安全：`dev-pwd` `dev-jwt`
- 格式与换算：`dev-ico` `dev-color` `dev-unit` `dev-cron` `dev-regex`

## 默认无需逐项确认

本技能默认无需逐项确认：不逐步询问，直接执行到出结果。输出重名自动加序号，不覆盖历史产物；输出等于输入一律拒绝。缺依赖不询问、不联网，只给本地安装指引。唯一不放行的是安全底线：不上传原始文件、不提供在线兜底、不做不可逆的原地改写。

## 约束

- 全程本地处理，原始文件不上传云端；不提供第三方在线兜底。
- 处理结果依赖输入质量，重要文件请保留原件并人工核对。
- 个别动作的可选依赖（如 ICO 转换的 Pillow）由使用者自行安装并适用其独立许可。

## 路由边界

- 本技能只处理本机层面的轻量任务：字幕文本与开发者常用转换，不涉及云端服务。
- 涉及文档/PDF/图片的重处理请用对应的专项技能。

## 交付

全部产物保存在本机输出目录，不上传、不自动分发。

## 免责声明

- **本地优先**：本技能默认在本机运行，原始文件不会主动上传任何第三方服务器；不提供自动上传或自动联网兜底。仅当你主动打开文档中列出的在线工具或自行指定端点时，相关数据的处理与隐私以该服务自身条款为准。缺依赖时只给出本地安装指引，不伪装成功。
- **结果仅供参考**：处理结果依赖本机环境、算法与输入质量，可能存在误差或格式偏差；重要文件请保留原件并人工核对后再使用。
- **依赖与第三方组件**：核心动作只用 Python 标准库；可选依赖由使用者自行安装并各自适用其独立许可。本技能不分发第三方二进制、库或模型权重。
- **按现状提供**：本技能以 MIT 许可按「现状」提供，不提供任何明示或暗示的担保（含适用性、准确性、无中断、无损害）。因使用本技能产生的任何直接或间接损失，由使用者自行承担；处理前请自行备份原始文件。

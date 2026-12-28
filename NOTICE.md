# NOTICE

本仓库是 **Today 改造版**，以 [sergebulaev/linkedin-skills](https://github.com/sergebulaev/linkedin-skills) 的 `skills/linkedin-hook-extractor` 为上游改写（MIT，© 2026 Sergey Bulaev；2026-12-28 查询 8,232 ★）。

## 改了什么

- `SKILL.md`：重写为 Today 版入口——**输入从「LinkedIn 链接 + Apify 抓取」改成「粘贴正文」**；去掉 Apify token / MCP 连接器 / 宿主插件路径；保留 20 个公式的分类与拆解步骤、输出结构、2026 reach notes 体检要求、untrusted content 规则；输出模板改为中文 Markdown。
- `scripts/hook_lint.py`：**本项目新增**（MIT），纯标准库，把 `hook-formulas.md` 2026 reach notes 与 `voice-rules.md` 里可确定的规则做成体检：问句开头、Here's what/how 开头、Stop X start Y、The result?/Plot twist:、评论门槛、宣布式坦白、好奇缺口套话、AI 高频词、破折号密度、对比句密度、全大写开头、首行无数字/无日期、长度等。
- `references/hook-formulas.md`、`references/classification-rules.md`、`references/examples.md`、`references/untrusted-content.md`、`references/voice-rules.md`：**原样保留**（来自上游 `references/` 与 `skills/linkedin-hook-extractor/references/`）。

## 没搬什么

- `lib/`（Python 抓取库、Apify 客户端）、`scripts/`、`skills/` 下其他 11 个 LinkedIn 技能（发帖、评论、回复、人脉分析、thread 监控等，多需登录态或 Apify）；
- `references/` 里与本技能无关的运营文档（algorithm-heuristics、founder-topics、memory、voice-profile 等）；
- `memory.example`、`evals/`、`tests/`。

## 与上游的差异

- 不再解析 URL、不抓取帖子；拿不到正文时请用户粘贴。
- 新增本地确定性体检脚本（上游无对应脚本，体检要求写在 SKILL.md 文字里）。

## 版权

- 上游：© 2026 Sergey Bulaev，MIT，见 `LICENSE`。
- Today 改造部分（SKILL.md、scripts/hook_lint.py）：MIT。

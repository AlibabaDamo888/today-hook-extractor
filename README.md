# today-hook-extractor

```yaml
skill: hook-extractor
repo: https://github.com/AlibabaDamo888/today-hook-extractor
for: Today (todayai.cn) local skill
category: writing
what: "拆解爆款钩子：给一段英文帖子正文，判 F1–F20 钩子公式、拆结构、出空模板，并按 2026 规则标出不建议照抄的写法。"
use_when:
  - "贴来英文帖子问「为什么火 / 这个开头怎么写」"
  - "自己写之前找结构打底"
not_for:
  - "从零代写整篇稿"
  - "中文帖子打公式分（只做结构拆解）"
  - "抓 LinkedIn 链接（不联网、不要 Apify token）"
triggers:
  - "拆一下这个钩子"
  - "这条帖子为什么火"
  - "这个开头怎么写"
skill_path: ~/.today/skills/user/hook-extractor/SKILL.md
install: |
  git clone https://github.com/AlibabaDamo888/today-hook-extractor.git ~/.today/skills/user/hook-extractor
commands:
  - "python3 ~/.today/skills/user/hook-extractor/scripts/hook_lint.py 帖子.txt [--json|--strict]"
input: "英文帖子正文（纯文本，前 210 字符是钩子窗口）"
output: "公式判定 + 结构拆解 + 空模板 + 2026 体检结果（Markdown）"
runtime: "python3（标准库）；无网络"
upstream: https://github.com/sergebulaev/linkedin-skills
upstream_stars: "8,232"
upstream_license: MIT
license: MIT
modified_from_upstream: true
```

> 上面这段是给 AI 读的固定摘要（字段固定、可直接解析）；下面是人读的说明。

拆解爆款钩子：给一段英文帖子正文，判断它用的是 20 个经典钩子公式里的哪一个（F1–F20），拆结构、讲为什么有效、出可套用的空模板，并按 2026 规则标出原帖里**不该照抄**的写法。改造成 [Today](https://todayai.cn) 能直接用的本地技能。

改自 [sergebulaev/linkedin-skills](https://github.com/sergebulaev/linkedin-skills) 的 `linkedin-hook-extractor`（2026-12-28 查询：8,232 ★ · MIT）。

原版靠 Apify 抓 LinkedIn 链接；Today 版改成**粘贴正文**，另加一个纯本地确定性体检脚本 `scripts/hook_lint.py`。

## 装上就能用

```bash
git clone https://github.com/AlibabaDamo888/today-hook-extractor.git ~/.today/skills/user/hook-extractor
```

目录名必须是 `hook-extractor`。

## 怎么用

把帖子正文贴给 Today，说「拆一下这个钩子」。想先跑体检：

```bash
H=~/.today/skills/user/hook-extractor
python3 $H/scripts/hook_lint.py 帖子.txt          # 人话报告
python3 $H/scripts/hook_lint.py 帖子.txt --json   # 给程序读
python3 $H/scripts/hook_lint.py 帖子.txt --strict # 有 ✗ 级问题退出 1
```

## 体检查什么（2026 规则）

- ✗ 级：第一行是问句（约 -34% 中位点赞）· 钩子窗口出现 Here's what/how（约 -4.3%）· Stop X, start Y（约 -6.7%）· The result?/Plot twist:（约 -4.8%）· 评论换资料（2026-03 真实性更新点名，被举报可掉约 40% 曝光）· 全大写开头 · 陈词滥调开头
- ! 级：宣布式坦白 · 好奇缺口套话 · AI 高频词 · 破折号密度（约每 100 词 1 个）· 对比句超过 1 个 · 短破折号/双连字符
- · 级：首行没数字 · 没日期 · 不足 1000 字符 / 20 句 · 缺结尾问句

## 实测（2026-12-28，Today Linux 沙箱）

- 造了一条「什么坑都占」的帖：检出 ✗ 5 处（问句开头、Here's what、Stop-start、评论门槛、陈词滥调）、! 9 处（6 个 AI 高频词、破折号密度等）
- 造了一条规范帖：✗ 0、! 0，仅 3 条长度类 · 提示，`--strict` 退出 0
- 纯标准库，不联网

## 目录

```
├── SKILL.md                Today 技能入口（粘贴正文 → 拆解）
├── scripts/hook_lint.py    2026 规则确定性体检（本项目新增）
├── references/             hook-formulas.md（F1–F20 全库）、classification-rules.md、examples.md、voice-rules.md、untrusted-content.md
├── NOTICE.md
└── LICENSE                 上游 MIT（© 2026 Sergey Bulaev）
```

## 限制

- 只对英文帖子分类；中文只做结构拆解、不打公式分
- 不抓 LinkedIn 链接，不联网，不需要 Apify token
- 规则里的曝光百分比来自上游引用的第三方数据，仅作参考

## 致谢

- 上游：[sergebulaev/linkedin-skills](https://github.com/sergebulaev/linkedin-skills)

## 许可证

MIT，见 `LICENSE`。

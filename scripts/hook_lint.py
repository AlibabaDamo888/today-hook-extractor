#!/usr/bin/env python3
"""hook_lint.py — 给一条英文帖子（或提取出的模板）做确定性「钩子体检」。

规则全部来自 references/hook-formulas.md 的 2026 reach notes 与
references/voice-rules.md（阈值照抄，不联网、纯标准库）。

用法:
  python3 hook_lint.py 帖子.txt
  cat 帖子.txt | python3 hook_lint.py -
  python3 hook_lint.py 帖子.txt --json
退出码：总是 0（除非读不到文件）；--strict 时有 ✗ 级问题则退 1。
"""
import argparse, json, re, sys
from pathlib import Path

AI_VOCAB = ["leverage","utilize","facilitate","streamline","robust","seamless","delve",
            "navigate","unlock","harness","foster","cultivate","fundamentally","essentially",
            "ultimately","crucially","notably","landscape","ecosystem","paradigm","realm",
            "tapestry","journey","game-changer","deep dive","at the end of the day"]
CANDOR = [r"let me be honest", r"let's be honest", r"i'?ll be honest", r"to be honest",
          r"confession time", r"confession:", r"unpopular opinion", r"hot take:"]
CURIOSITY = [r"what nobody tells you", r"nobody tells you", r"most people miss",
             r"this is where it gets interesting", r"the real question is"]
GATE = [r"comment\s+[\"']?(yes|ready|me|link|\w+)[\"']?\s+(to get|and i|and i'll|below)",
        r"comment\s+[\"']?\w+[\"']?\s+and\s+i", r"dm me\s+[\"']?\w+", r"comment .* to (get|receive|unlock)"]

def check(text: str):
    t = text.replace("\r\n", "\n").strip()
    lines = [l for l in t.split("\n")]
    nonempty = [l.strip() for l in lines if l.strip()]
    first = nonempty[0] if nonempty else ""
    head = t[:210]
    words = len(re.findall(r"[A-Za-z0-9'’\-]+", t))
    chars = len(t)
    sentences = len([s for s in re.split(r"[.!?]+(?:\s|$)", t) if s.strip()])
    low = t.lower()
    issues = []
    def add(level, code, msg, hint=""):
        issues.append({"level": level, "code": code, "msg": msg, "hint": hint})

    # --- 开篇 ---
    if first.endswith("?") or "?" in first[:80]:
        add("block", "question-opener", "第一行是问句（question-first 约 -34% 中位点赞）",
            "把问句要的答案改成带数字的陈述放第一行，问句挪到结尾")
    if re.search(r"^\W*here'?s (what|how)\b", first, re.I) or re.search(r"\bhere'?s (what|how)\b", head, re.I):
        add("block", "heres-what-opener", "钩子窗口（前 210 字符）出现 \"Here's what / here's how\"（约 -4.3%）",
            "直接陈述改观或先放数字")
    if re.search(r"\bstop\b[^.\n]{1,60},\s*start\b", low):
        add("block", "stop-start", "\"Stop X, start Y\" 泛建议句式（约 -6.7%）", "换成具体动作 + 数字/日期")
    if re.search(r"\b(the result\??|plot twist)\s*[::]", low):
        add("block", "reveal-bridge", "\"The result?\" / \"Plot twist:\" 揭晓桥（约 -4.8%）", "用带数字的陈述句直接揭晓")
    if first.isupper() and sum(c.isalpha() for c in first) > 8:
        add("block", "all-caps-opener", "第一行全大写", "用词本身带力度，不要全大写")
    for pat in CURIOSITY:
        if re.search(pat, low):
            add("warn", "curiosity-gap-cliche", f"好奇缺口套话：/{pat}/（2026 AI-tell 名单）", "把缺口写具体，并在 2 行内兑现")
            break
    if not re.search(r"\d", first):
        add("info", "no-number-first-line", "第一行没有具体数字（首行具体数字约 +34%，如 $873.47 / 41% / 14 March）",
            "能加就加一个真实数字或日期")

    # --- 正文 ---
    for pat in CANDOR:
        m = re.search(pat, low)
        if m:
            add("warn", "announced-candor", f"宣布式坦白：\"{m.group(0)}\"（无具体日期事实时属 false vulnerability）",
                "删掉宣布语，直接上有日期的不舒服事实")
            break
    has_date = bool(re.search(r"\b(19|20)\d{2}\b|\b\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}\b", low))
    if not has_date:
        add("info", "no-dated-fact", "全文没找到日期/年份（带日期的收据是 2026 最强的护甲）", "至少补一个日期")
    for pat in GATE:
        m = re.search(pat, low)
        if m:
            add("block", "comment-gate", f"评论门槛/互动诱导：\"{m.group(0)[:40]}\"（2026-03 真实性更新点名；被举报可掉约 40% 曝光）",
                "改成真实交付物 + 针对读者处境的真问题，或把东西放首评")
            break
    contrast = len(re.findall(r"\bit'?s not\b[^.\n]{1,80}\b(it'?s|but)\b|\bnot (just )?[^.\n]{1,40},\s*(it'?s|but)\b|\bisn'?t\b[^.\n]{1,60}\b(it'?s|but)\b", low))
    if contrast == 0:
        contrast += len(re.findall(r"^(?!.*\bit'?s\b).*\bnot\b[^.\n]{1,40}\.\s*it'?s\b", low, re.M))
    if contrast >= 2:
        add("warn", "contrast-density", f"「It's not X, it's Y」类对比句出现约 {contrast} 次（每条帖子只允许 1 个对比，多一个就是 AI 味）",
            "只留一个对比，其余改成陈述")
    for w in AI_VOCAB:
        if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low):
            add("warn", "ai-vocab", f"AI 高频词：\"{w}\"", "换成一个具体名词或动词")
    em = t.count("—")
    cap = max(1, round(words / 100))
    if em > cap:
        add("warn", "em-dash", f"破折号 — 出现 {em} 次（上限约每 100 词 1 个，本次 ≤{cap}）", "改用逗号、冒号、括号；不要用 -- 或 –")
    if "–" in t:
        add("warn", "en-dash", "出现短破折号 –（句子间不用）", "换逗号或括号")
    if "--" in t:
        add("warn", "double-hyphen", "出现 --", "换逗号或括号")
    if "in today's fast-paced world" in low:
        add("block", "cliche-opener", "In today's fast-paced world …", "删掉")

    # --- 长度与结尾 ---
    if chars < 1000:
        add("info", "short", f"仅 {chars} 字符（1000+ 字符约 1.18x 曝光）", "补充具体细节/收据到 1000 字符以上")
    if sentences < 20:
        add("info", "few-sentences", f"约 {sentences} 句（20+ 句约 1.14x）", "拆短句、补细节")
    if nonempty and nonempty[-1].endswith("?"):
        add("info", "closing-question", "结尾是问句（结尾问句约 +3%，位置对）", "")
    elif not nonempty or not re.search(r"\?\s*$", t):
        add("info", "no-closing-question", "结尾没有问句（具体、贴着经验的结尾问句约 +3%）", "可考虑在最后加一句")
    if re.search(r"^p\.?s\.?", nonempty[-1], re.I) if nonempty else False:
        add("info", "ps-signoff", "有 P.S.（约 +7.5%）", "")
    return {"chars": chars, "words": words, "sentences": sentences, "em_dashes": em,
            "contrast_hits": contrast, "has_dated_fact": has_date, "issues": issues}

def render(r):
    mark = {"block": "✗", "warn": "!", "info": "·"}
    n_b = sum(1 for i in r["issues"] if i["level"] == "block")
    n_w = sum(1 for i in r["issues"] if i["level"] == "warn")
    n_i = sum(1 for i in r["issues"] if i["level"] == "info")
    out = [f"文本：{r['chars']} 字符 / {r['words']} 词 / 约 {r['sentences']} 句｜破折号 {r['em_dashes']}｜对比句 {r['contrast_hits']}｜有日期 {'是' if r['has_dated_fact'] else '否'}"]
    order = {"block": 0, "warn": 1, "info": 2}
    for i in sorted(r["issues"], key=lambda x: order[x["level"]]):
        out.append(f"  {mark[i['level']]} [{i['code']}] {i['msg']}")
        if i["hint"]: out.append(f"      → {i['hint']}")
    out.append(f"小结：✗ 必须改 {n_b} 处，! 提醒 {n_w} 处，· 可选 {n_i} 处")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser(description="英文帖子钩子体检（2026 规则，确定性）")
    ap.add_argument("file"); ap.add_argument("--json", action="store_true"); ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    r = check(text)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r))
    if a.strict and any(i["level"] == "block" for i in r["issues"]): sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
去AI味分层审稿工具 (check_article.py)
---------------------------------------
把《禁用表达台账》拆成两层执行：

  硬编码层 (hard)：能被字符串/正则精确命中的固定表达。
                   本脚本直接扫描、定位、报告，命中即强制处理，不依赖模型自觉。
                   —— 解决"告诉AI不要出现却去不掉"的核心问题：这类根本不该交给模型。

  软编码层 (soft)：无固定字符串、只能语义判断的结构性AI味（翻译腔、拆解腔、警醒腔…）。
                   本脚本不做匹配，而是把模式清单 + 文章正文打包成一份"送审提示词"，
                   你贴给豆包专家版 / codex 做第二层语义审查改写。

用法：
    python check_article.py 文章.md                # 终端看报告
    python check_article.py 文章.md --report out.md # 额外导出 markdown 报告
    python check_article.py 文章.md --prompt p.txt  # 额外导出软编码送审提示词
    python check_article.py 文章.md --json r.json   # 额外导出结构化 json
    python check_article.py 文章.md --rules my.json # 指定规则库(默认同目录 rules.json)

退出码：有硬编码命中返回 1，干净返回 0（方便接入自动化/CI）。
"""

import sys
import os
import re
import json
import argparse
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def load_rules(rules_path):
    with open(rules_path, "r", encoding="utf-8") as f:
        return json.load(f)


def scan_hard(text, hard_rules):
    """硬编码层：逐类扫描固定串(literals)和正则(patterns)。
    返回命中列表，每条含：行号、列、命中文本、类别、严重度、建议动作、匹配方式。"""
    lines = text.split("\n")
    hits = []
    for cat in hard_rules.get("categories", []):
        cid = cat["id"]
        cname = cat["name"]
        sev = cat.get("severity", "medium")
        action = cat.get("action", "")

        # 1) 固定子串精确命中
        for lit in cat.get("literals", []):
            if not lit:
                continue
            for ln, line in enumerate(lines, start=1):
                start = 0
                while True:
                    idx = line.find(lit, start)
                    if idx == -1:
                        break
                    hits.append({
                        "line": ln,
                        "col": idx + 1,
                        "match": lit,
                        "category_id": cid,
                        "category": cname,
                        "severity": sev,
                        "action": action,
                        "via": "literal",
                    })
                    start = idx + len(lit)

        # 2) 正则命中（抓固定串的变体，如 据.*报道 / 配图\d）
        for pat in cat.get("patterns", []):
            try:
                rgx = re.compile(pat)
            except re.error:
                continue
            for ln, line in enumerate(lines, start=1):
                for m in rgx.finditer(line):
                    hits.append({
                        "line": ln,
                        "col": m.start() + 1,
                        "match": m.group(0),
                        "category_id": cid,
                        "category": cname,
                        "severity": sev,
                        "action": action,
                        "via": "regex:" + pat,
                    })

    # 去重：同一行、同一列、同一命中文本只留一条
    seen = set()
    deduped = []
    for h in hits:
        key = (h["line"], h["col"], h["match"], h["category_id"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(h)
    deduped.sort(key=lambda h: (h["line"], h["col"]))
    return deduped


def summarize(hits):
    """按类别 + 严重度汇总命中数。"""
    by_cat = {}
    by_sev = {}
    for h in hits:
        by_cat[h["category"]] = by_cat.get(h["category"], 0) + 1
        by_sev[h["severity"]] = by_sev.get(h["severity"], 0) + 1
    return by_cat, by_sev


SEV_MARK = {"high": "●", "medium": "◐", "low": "○"}


def print_report(hits, by_cat, by_sev, article_path):
    print("=" * 60)
    print(f"去AI味硬编码扫描报告  |  {os.path.basename(article_path)}")
    print(f"扫描时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 60)

    if not hits:
        print("\n✓ 硬编码层未命中。固定套话已清干净。")
        print("  下一步：跑 --prompt 导出软编码送审提示词，做第二层语义审查。\n")
        return

    print(f"\n共命中 {len(hits)} 处。按严重度：", end="")
    print("  ".join(f"{SEV_MARK.get(s,'?')}{s} {n}" for s, n in
                     sorted(by_sev.items(), key=lambda x: x[0])))
    print("\n【按类别汇总】")
    for cat, n in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {n:>3}  {cat}")

    print("\n【逐条明细】(行:列  命中  →  建议)")
    print("-" * 60)
    last_cat = None
    for h in hits:
        if h["category"] != last_cat:
            print(f"\n[{h['category']}]  处理：{h['action']}")
            last_cat = h["category"]
        mark = SEV_MARK.get(h["severity"], "?")
        print(f"  {mark} {h['line']:>4}:{h['col']:<4} 「{h['match']}」")
    print()


def build_markdown_report(hits, by_cat, by_sev, article_path):
    lines = []
    lines.append(f"# 去AI味硬编码扫描报告")
    lines.append("")
    lines.append(f"- 文章：`{os.path.basename(article_path)}`")
    lines.append(f"- 时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    lines.append(f"- 命中总数：**{len(hits)}**")
    lines.append("")
    if not hits:
        lines.append("✓ 硬编码层未命中，固定套话已清干净。")
        return "\n".join(lines)

    lines.append("## 按类别汇总")
    lines.append("")
    lines.append("| 命中数 | 类别 |")
    lines.append("|---:|---|")
    for cat, n in sorted(by_cat.items(), key=lambda x: -x[1]):
        lines.append(f"| {n} | {cat} |")
    lines.append("")

    lines.append("## 逐条明细")
    lines.append("")
    last_cat = None
    for h in hits:
        if h["category"] != last_cat:
            lines.append(f"### {h['category']}")
            lines.append(f"> 处理方式：{h['action']}")
            lines.append("")
            lines.append("| 行:列 | 命中 | 严重度 |")
            lines.append("|---|---|---|")
            last_cat = h["category"]
        lines.append(f"| {h['line']}:{h['col']} | `{h['match']}` | {h['severity']} |")
    lines.append("")
    return "\n".join(lines)


def build_soft_prompt(text, soft_rules):
    """把软编码模式清单 + 文章正文，拼成一份可直接贴给大模型的送审提示词。"""
    p = []
    p.append("你是中文公众号资深审稿人，任务是逐段检查下面这篇文章里的『AI味』并给出改写。")
    p.append("只处理下列语义层面的问题（固定套话已由代码单独处理，这里不用管）。")
    p.append("对每一处命中，输出：①原句 ②问题类型 ③改写后的句子。改写要点：一句只讲一件事，")
    p.append("有具体主体+动作+对象+后果，删掉替读者下判断/升华/安抚的句子。")
    p.append("")
    p.append("=== 需要识别的AI味模式 ===")
    for i, sp in enumerate(soft_rules.get("patterns", []), start=1):
        p.append(f"{i}. 【{sp['name']}】")
        p.append(f"   识别信号：{sp['signal']}")
        p.append(f"   改写要求：{sp['instruction']}")
    p.append("")
    p.append("=== 待审文章 ===")
    p.append(text)
    p.append("")
    p.append("=== 输出格式 ===")
    p.append("逐条列出：原句 → 类型 → 改写。若某段落无问题，跳过不提。")
    return "\n".join(p)


def main():
    ap = argparse.ArgumentParser(description="去AI味分层审稿工具")
    ap.add_argument("article", help="待审文章路径 (.md/.txt)")
    ap.add_argument("--rules", default=None, help="规则库路径，默认同目录 rules.json")
    ap.add_argument("--report", default=None, help="导出 markdown 报告到指定路径")
    ap.add_argument("--prompt", default=None, help="导出软编码送审提示词到指定路径")
    ap.add_argument("--json", dest="json_out", default=None, help="导出结构化 json 结果")
    args = ap.parse_args()

    rules_path = args.rules or os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json")
    if not os.path.exists(rules_path):
        print(f"✗ 找不到规则库：{rules_path}", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(args.article):
        print(f"✗ 找不到文章：{args.article}", file=sys.stderr)
        sys.exit(2)

    rules = load_rules(rules_path)
    with open(args.article, "r", encoding="utf-8") as f:
        text = f.read()

    hits = scan_hard(text, rules.get("hard", {}))
    by_cat, by_sev = summarize(hits)
    print_report(hits, by_cat, by_sev, args.article)

    if args.report:
        md = build_markdown_report(hits, by_cat, by_sev, args.article)
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"→ markdown 报告已写入：{args.report}")

    if args.prompt:
        prompt = build_soft_prompt(text, rules.get("soft", {}))
        with open(args.prompt, "w", encoding="utf-8") as f:
            f.write(prompt)
        print(f"→ 软编码送审提示词已写入：{args.prompt}")

    if args.json_out:
        payload = {
            "article": os.path.basename(args.article),
            "scanned_at": datetime.now().isoformat(),
            "total": len(hits),
            "by_category": by_cat,
            "by_severity": by_sev,
            "hits": hits,
        }
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"→ json 结果已写入：{args.json_out}")

    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()

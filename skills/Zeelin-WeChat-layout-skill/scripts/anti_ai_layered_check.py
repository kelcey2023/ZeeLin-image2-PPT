#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
去AI味分层审稿工具 (anti_ai_layered_check.py)  v1.2
---------------------------------------------------
把《禁用表达台账》拆成两层执行：

  硬编码层 (hard)：能被字符串/正则精确命中的固定表达。
                   脚本直接扫描、定位、报告，命中即强制处理，不依赖模型自觉。
                   —— 解决"告诉AI不要出现却去不掉"的核心：这类根本不该交给模型。

  软编码层 (soft)：无固定字符串、只能语义判断的结构性AI味(翻译腔/拆解腔/警醒腔…)。
                   脚本不匹配，而是把模式清单+文章打包成"送审提示词"，
                   你贴给豆包专家版/codex 做第二层语义审查改写。

本脚本是唯一的措辞层检查器（禁用词/AI味/翻译腔固定串），规则库默认自动定位到
../references/anti_ai_layered_rules.json，无需 --rules。
结构与版式检查由 check_xzy_article.py 负责，两者各管一层、都要跑。

用法（在 skill 根目录下）：
    # 单篇扫描
    python scripts/anti_ai_layered_check.py 文章.md
    python scripts/anti_ai_layered_check.py 文章.md --report out.md --prompt p.txt --json r.json

    # 半自动修订：生成标注版(strip类直接删，annotate类就地标注建议)，供人工复核
    python scripts/anti_ai_layered_check.py 文章.md --fix 文章_修订版.md

    # 批量扫描整个目录(.md/.txt)，出一张汇总表
    python scripts/anti_ai_layered_check.py ./草稿箱 --batch
    python scripts/anti_ai_layered_check.py ./草稿箱 --batch --batch-report 汇总.md

退出码：任一硬编码命中返回 1，全干净返回 0（可接自动化/CI）。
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
    返回命中列表：行号、列、命中文本、类别、严重度、建议、修订模式、匹配方式。"""
    lines = text.split("\n")
    hits = []
    for cat in hard_rules.get("categories", []):
        cid = cat["id"]
        cname = cat["name"]
        sev = cat.get("severity", "medium")
        action = cat.get("action", "")
        fix_mode = cat.get("fix_mode", "annotate")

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
                        "line": ln, "col": idx + 1, "match": lit,
                        "category_id": cid, "category": cname,
                        "severity": sev, "action": action,
                        "fix_mode": fix_mode, "via": "literal",
                    })
                    start = idx + len(lit)

        for pat in cat.get("patterns", []):
            try:
                rgx = re.compile(pat)
            except re.error:
                continue
            for ln, line in enumerate(lines, start=1):
                for m in rgx.finditer(line):
                    if not m.group(0):
                        continue
                    hits.append({
                        "line": ln, "col": m.start() + 1, "match": m.group(0),
                        "category_id": cid, "category": cname,
                        "severity": sev, "action": action,
                        "fix_mode": fix_mode, "via": "regex:" + pat,
                    })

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
    by_cat, by_sev = {}, {}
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
        print("  下一步：--prompt 导出软编码送审提示词，做第二层语义审查。\n")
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
    L = []
    L.append("# 去AI味硬编码扫描报告\n")
    L.append(f"- 文章：`{os.path.basename(article_path)}`")
    L.append(f"- 时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    L.append(f"- 命中总数：**{len(hits)}**\n")
    if not hits:
        L.append("✓ 硬编码层未命中，固定套话已清干净。")
        return "\n".join(L)
    L.append("## 按类别汇总\n")
    L.append("| 命中数 | 类别 |")
    L.append("|---:|---|")
    for cat, n in sorted(by_cat.items(), key=lambda x: -x[1]):
        L.append(f"| {n} | {cat} |")
    L.append("\n## 逐条明细\n")
    last_cat = None
    for h in hits:
        if h["category"] != last_cat:
            L.append(f"### {h['category']}")
            L.append(f"> 处理方式：{h['action']}\n")
            L.append("| 行:列 | 命中 | 严重度 |")
            L.append("|---|---|---|")
            last_cat = h["category"]
        L.append(f"| {h['line']}:{h['col']} | `{h['match']}` | {h['severity']} |")
    L.append("")
    return "\n".join(L)


def build_soft_prompt(text, soft_rules):
    p = []
    p.append("你是中文公众号资深审稿人，任务是逐段检查下面这篇文章里的『AI味』并给出改写。")
    p.append("只处理下列语义层面的问题（固定套话已由代码单独处理，这里不用管）。")
    p.append("对每一处命中，输出：①原句 ②问题类型 ③改写后的句子。改写要点：一句只讲一件事，")
    p.append("有具体主体+动作+对象+后果，删掉替读者下判断/升华/安抚的句子。\n")
    p.append("=== 需要识别的AI味模式 ===")
    for i, sp in enumerate(soft_rules.get("patterns", []), start=1):
        p.append(f"{i}. 【{sp['name']}】")
        p.append(f"   识别信号：{sp['signal']}")
        p.append(f"   改写要求：{sp['instruction']}")
    p.append("\n=== 待审文章 ===")
    p.append(text)
    p.append("\n=== 输出格式 ===")
    p.append("逐条列出：原句 → 类型 → 改写。若某段落无问题，跳过不提。")
    return "\n".join(p)


def apply_fix(text, hits):
    """半自动修订：生成标注版。
    strip 类  → 直接删除命中文本；
    annotate 类 → 命中文本后就地插入 ⟦建议⟧，供人工改写。
    同一位置多类命中会合并标记。返回 (修订文本, 改动日志)。"""
    lines = text.split("\n")

    # 按 (line, col, match) 聚合，合并同位置多类命中
    agg = {}
    for h in hits:
        key = (h["line"], h["col"], h["match"])
        if key not in agg:
            agg[key] = {"line": h["line"], "col": h["col"], "match": h["match"],
                        "cats": [], "modes": set()}
        agg[key]["cats"].append(h["category"])
        agg[key]["modes"].add(h["fix_mode"])

    items_all = list(agg.values())

    # 去重叠：同一行内，若一个命中区间被另一更长命中完全覆盖，
    # 把短命中的类别并入长命中，只保留长的(避免相邻/嵌套双标记)。
    def span(it):
        return (it["col"], it["col"] + len(it["match"]))
    by_line_tmp = {}
    for it in items_all:
        by_line_tmp.setdefault(it["line"], []).append(it)
    kept = []
    for ln, items in by_line_tmp.items():
        items.sort(key=lambda x: len(x["match"]), reverse=True)
        survivors = []
        for it in items:
            s, e = span(it)
            covered = None
            for sv in survivors:
                ss, se = span(sv)
                if ss <= s and e <= se:
                    covered = sv
                    break
            if covered:
                for c in it["cats"]:
                    if c not in covered["cats"]:
                        covered["cats"].append(c)
                covered["modes"] |= it["modes"]
            else:
                survivors.append(it)
        kept.extend(survivors)

    # 逐行处理，同一行内从右往左替换避免位置偏移
    by_line = {}
    for item in kept:
        by_line.setdefault(item["line"], []).append(item)

    log = []
    for ln, items in by_line.items():
        items.sort(key=lambda x: -x["col"])  # 列大的先改
        line = lines[ln - 1]
        for it in items:
            col0 = it["col"] - 1
            m = it["match"]
            # 校验该位置确实是这个词(防止前面改动错位)
            if line[col0:col0 + len(m)] != m:
                idx = line.find(m)
                if idx == -1:
                    continue
                col0 = idx
            cats = "；".join(dict.fromkeys(it["cats"]))
            if "strip" in it["modes"] and "annotate" not in it["modes"]:
                # 纯 strip：删除，并清理紧邻的孤立标点(如删词后残留的 。，、空格)
                before, after = line[:col0], line[col0 + len(m):]
                after = re.sub(r"^[\s，。、；：,.;:]+", "", after)
                if before and before[-1] in "，。、；：,.;: " and \
                   (not after or after[0] in "，。、；：,.;: "):
                    before = before.rstrip("，。、；：,.;: ")
                line = before + after
                log.append((ln, "删除", m, cats))
            else:
                # annotate(或 strip+annotate 混合)：就地标注
                marked = f"{m}⟦改·{cats}⟧"
                line = line[:col0] + marked + line[col0 + len(m):]
                log.append((ln, "标注", m, cats))
        lines[ln - 1] = line

    log.sort(key=lambda x: x[0])
    fixed = "\n".join(lines)

    # 在文件头加修订日志
    header = ["<!-- ============ 去AI味半自动修订日志 ============",
              f"生成时间：{datetime.now():%Y-%m-%d %H:%M:%S}",
              f"改动 {len(log)} 处。⟦改·类别⟧=需人工改写；已删除=纯过程标记。",
              "复核完请删掉本日志块和所有 ⟦…⟧ 标记。", ""]
    for ln, act, m, cats in log:
        header.append(f"  行{ln:>4}  [{act}] 「{m}」  ← {cats}")
    header.append("============================================ -->\n")
    return "\n".join(header) + "\n" + fixed, log


def process_one(article_path, rules, args):
    with open(article_path, "r", encoding="utf-8") as f:
        text = f.read()
    hits = scan_hard(text, rules.get("hard", {}))
    by_cat, by_sev = summarize(hits)
    return text, hits, by_cat, by_sev


def run_single(article_path, rules, args):
    text, hits, by_cat, by_sev = process_one(article_path, rules, args)
    print_report(hits, by_cat, by_sev, article_path)

    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(build_markdown_report(hits, by_cat, by_sev, article_path))
        print(f"→ markdown 报告已写入：{args.report}")
    if args.prompt:
        with open(args.prompt, "w", encoding="utf-8") as f:
            f.write(build_soft_prompt(text, rules.get("soft", {})))
        print(f"→ 软编码送审提示词已写入：{args.prompt}")
    if args.json_out:
        payload = {"article": os.path.basename(article_path),
                   "scanned_at": datetime.now().isoformat(),
                   "total": len(hits), "by_category": by_cat,
                   "by_severity": by_sev, "hits": hits}
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"→ json 结果已写入：{args.json_out}")
    if args.fix:
        fixed, log = apply_fix(text, hits)
        with open(args.fix, "w", encoding="utf-8") as f:
            f.write(fixed)
        n_del = sum(1 for x in log if x[1] == "删除")
        n_mark = sum(1 for x in log if x[1] == "标注")
        print(f"→ 修订版已写入：{args.fix}  (删除 {n_del} 处，标注 {n_mark} 处待人工改)")

    return 1 if hits else 0


def run_batch(dir_path, rules, args):
    exts = (".md", ".txt")
    # 排除工具自身产物，避免把修订版/汇总/送审提示词再扫一遍
    skip_marks = ("_修订版", "_汇总", "_report", "_prompt", "送审", "汇总")
    files = []
    for root, _, names in os.walk(dir_path):
        for name in names:
            if not name.lower().endswith(exts):
                continue
            if name.startswith("_"):
                continue
            stem = os.path.splitext(name)[0]
            if any(mk in stem for mk in skip_marks):
                continue
            files.append(os.path.join(root, name))
    files.sort()
    if not files:
        print(f"✗ 目录下没有 .md/.txt 文件：{dir_path}", file=sys.stderr)
        return 2

    print("=" * 68)
    print(f"批量扫描  |  {dir_path}  |  共 {len(files)} 篇")
    print(f"扫描时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 68)

    rows = []
    total_hits = 0
    for fp in files:
        _, hits, by_cat, by_sev = process_one(fp, rules, args)
        total_hits += len(hits)
        top_cat = max(by_cat.items(), key=lambda x: x[1])[0] if by_cat else "-"
        rows.append({"file": os.path.relpath(fp, dir_path),
                     "total": len(hits),
                     "high": by_sev.get("high", 0),
                     "top": top_cat})

    rows.sort(key=lambda r: -r["total"])
    print(f"\n{'命中':>5} {'high':>5}  {'最多类别':<22} 文件")
    print("-" * 68)
    for r in rows:
        flag = "  " if r["total"] == 0 else ("⚠ " if r["total"] < 10 else "✗ ")
        print(f"{flag}{r['total']:>3} {r['high']:>5}  {r['top']:<22} {r['file']}")
    clean = sum(1 for r in rows if r["total"] == 0)
    print("-" * 68)
    print(f"合计命中 {total_hits} 处 | 干净 {clean}/{len(files)} 篇 | 需处理 {len(files)-clean} 篇\n")

    if args.batch_report:
        L = [f"# 批量去AI味扫描汇总\n",
             f"- 目录：`{dir_path}`",
             f"- 时间：{datetime.now():%Y-%m-%d %H:%M:%S}",
             f"- 篇数：{len(files)}，干净 {clean}，需处理 {len(files)-clean}",
             f"- 合计命中：**{total_hits}**\n",
             "| 命中 | high | 最多类别 | 文件 |",
             "|---:|---:|---|---|"]
        for r in rows:
            L.append(f"| {r['total']} | {r['high']} | {r['top']} | `{r['file']}` |")
        with open(args.batch_report, "w", encoding="utf-8") as f:
            f.write("\n".join(L))
        print(f"→ 批量汇总已写入：{args.batch_report}")

    return 1 if total_hits else 0


def main():
    ap = argparse.ArgumentParser(description="去AI味分层审稿工具 v1.2")
    ap.add_argument("path", help="单篇文章路径，或 --batch 时的目录路径")
    ap.add_argument("--rules", default=None, help="规则库路径，默认自动找同目录 rules.json 或 ../references/anti_ai_layered_rules.json")
    ap.add_argument("--report", default=None, help="[单篇] 导出 markdown 报告")
    ap.add_argument("--prompt", default=None, help="[单篇] 导出软编码送审提示词")
    ap.add_argument("--json", dest="json_out", default=None, help="[单篇] 导出结构化 json")
    ap.add_argument("--fix", default=None, help="[单篇] 生成半自动修订版(strip删/annotate标注)")
    ap.add_argument("--batch", action="store_true", help="批量模式：扫描目录下所有 .md/.txt")
    ap.add_argument("--batch-report", dest="batch_report", default=None, help="[批量] 导出汇总表")
    args = ap.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_candidates = [
        os.path.join(script_dir, "rules.json"),
        os.path.normpath(os.path.join(script_dir, "..", "references", "anti_ai_layered_rules.json")),
    ]
    rules_path = args.rules or next((p for p in default_candidates if os.path.exists(p)), default_candidates[-1])
    if not os.path.exists(rules_path):
        print(f"✗ 找不到规则库：{rules_path}", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(args.path):
        print(f"✗ 路径不存在：{args.path}", file=sys.stderr)
        sys.exit(2)
    rules = load_rules(rules_path)

    if args.batch:
        if not os.path.isdir(args.path):
            print(f"✗ --batch 需要目录，但给的是文件：{args.path}", file=sys.stderr)
            sys.exit(2)
        sys.exit(run_batch(args.path, rules, args))
    else:
        if os.path.isdir(args.path):
            print(f"✗ 这是目录，批量扫描请加 --batch：{args.path}", file=sys.stderr)
            sys.exit(2)
        sys.exit(run_single(args.path, rules, args))


if __name__ == "__main__":
    main()

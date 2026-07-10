#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""XZY 文章结构检查器（结构层）。

只做结构与版式检查：导读紧跟 H1、标题长度与节奏、正文字数、配图数量、
官方来源图、加粗编号小标题、事实来源不编号、HTML 16px、文件名与 H1 一致、
首屏与导读重复、首屏媒体来源开头、独立 sq 简写。

禁用词/AI味短语检查已全部并入 anti_ai_layered_check.py + anti_ai_layered_rules.json，
本脚本不再重复扫描。QA 时两个脚本都要跑：本脚本管结构，另一个管措辞。
"""
from __future__ import annotations
import argparse, json, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

OFFICIAL_IMAGE_HINTS = ["\u5b98\u65b9\u914d\u56fe", "\u5b98\u65b9\u6765\u6e90", "\u5b98\u7f51\u622a\u56fe", "\u539f\u59cb\u6765\u6e90", "official", "source", "official_source", "apple", "google", "meta", "gallup", "challenger", "wired", "sec", "ftc", "gov", "businessinsider", "deepmind"]
SOURCE_NUMBERED_RE = re.compile(r"(?m)^\s*(?:#{1,6}\s*)?(?:0?\d+|[\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d\u5341]+)[\.\u3001\s_-]*\u4e8b\u5b9e\u6765\u6e90\s*$")
MEDIA_SOURCE_RE = re.compile(
    r"(?:据\s*)?(?:TechCrunch|The Verge|Reuters|路透社|Business Insider|Axios|FT|Financial Times|金融时报|The Information|彭博社|Bloomberg|CNBC|华尔街日报|纽约时报|36氪|量子位|新智元)\s*(?:报道|报道称|消息|透露|援引|称)"
)
STANDALONE_SQ_RE = re.compile(r"(?i)(?<![A-Za-z0-9_-])sq(?![A-Za-z0-9_-])")
UNBOLD_NUMBERED_HEADING_RE = re.compile(r"(?m)^\s{0,3}#{2,4}\s+(?:0?[1-9]|[一二三四五六七八九十]+)[\.\s、_-]+(?!\*\*|<strong>|<b>)")
WINDOWS_ILLEGAL = str.maketrans({
    "<": "＜", ">": "＞", ":": "：", '"': "＂", "/": "／",
    "\\": "＼", "|": "｜", "?": "？", "*": "＊",
})

def strip_sources(text: str) -> str:
    m = re.search(r"(?m)^\s*(?:#{1,6}\s*)?\u4e8b\u5b9e\u6765\u6e90\s*$", text)
    if m: return text[:m.start()]
    m = SOURCE_NUMBERED_RE.search(text)
    return text[:m.start()] if m else text

def chinese_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))

def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as zf: xml = zf.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    return "\n".join([n.text or "" for n in root.findall(".//w:t", ns)])

def count_docx_images(path: Path) -> int:
    with zipfile.ZipFile(path) as zf:
        return len([n for n in zf.namelist() if n.startswith("word/media/")])

def count_markdown_images(text: str) -> int:
    return len(re.findall(r"!\[[^\]]*\]\([^)]+\)", text)) + len(re.findall(r"!\[\[[^\]]+\]\]", text)) + len(re.findall(r"<img\b", text, flags=re.I))

def has_official_image(text: str, path: Path) -> bool:
    if path.suffix.lower() == ".docx": return True
    refs = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", text)
    refs += [("", x) for x in re.findall(r"!\[\[([^\]]+)\]\]", text)]
    refs += [("", x) for x in re.findall(r"<img[^>]+src=[\"']([^\"']+)[\"']", text, flags=re.I)]
    blob = "\n".join([a + " " + s for a, s in refs]).lower()
    return any(h.lower() in blob for h in OFFICIAL_IMAGE_HINTS)


def lead_immediately_after_title(text: str) -> tuple[bool, int, str]:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.lstrip("\ufeff").startswith("# "):
            for j in range(i + 1, len(lines)):
                stripped = lines[j].strip()
                if not stripped:
                    continue
                ok = (
                    stripped.startswith("> [!important]")
                    or stripped.startswith(":::intro")
                    or stripped.startswith("> [!tip] ??")
                )
                return ok, j + 1, stripped[:80]
            return False, i + 1, "missing lead block after title"
    return True, 1, "no h1 title found"

def normalize_overlap(text: str) -> str:
    text = re.sub(r">?\s*\[!important\]\s*", "", text, flags=re.I)
    text = re.sub(r"[#>*_`\[\]（）()《》“”\"'：:，,。！？!?；;\s|—-]+", "", text)
    return text.strip()

def strip_lead_marker(line: str) -> str:
    line = re.sub(r"^\s*>\s*", "", line)
    line = re.sub(r"^\[!important\]\s*", "", line, flags=re.I)
    return line.strip()

def first_screen_parts(text: str) -> tuple[str, int, str, int, str, int]:
    lines = text.splitlines()
    title = ""; title_line = 1
    lead_lines = []; lead_line = 1
    body = ""; body_line = 1
    h1_index = -1
    for i, line in enumerate(lines):
        m = re.match(r"^\ufeff?\s*#\s+(.+?)\s*$", line)
        if m:
            title = m.group(1).strip(); title_line = i + 1; h1_index = i
            break
    if h1_index < 0:
        return title, title_line, "", lead_line, "", body_line
    i = h1_index + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i < len(lines):
        lead_line = i + 1
        if lines[i].lstrip().startswith(">"):
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                cleaned = strip_lead_marker(lines[i])
                if cleaned:
                    lead_lines.append(cleaned)
                i += 1
        else:
            lead_lines.append(lines[i].strip())
            i += 1
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped and not stripped.startswith("!") and not stripped.startswith("#") and not stripped.startswith(">"):
            body = stripped; body_line = i + 1
            break
        i += 1
    return title, title_line, "\n".join(lead_lines), lead_line, body, body_line

def first_screen_duplication_findings(text: str) -> list[dict[str, object]]:
    title, title_line, lead, lead_line, body, body_line = first_screen_parts(text)
    findings = []
    n_title = normalize_overlap(title)
    n_lead = normalize_overlap(lead)
    n_body = normalize_overlap(body)
    if n_title and n_lead and len(n_title) >= 14 and (n_title in n_lead or n_lead in n_title):
        findings.append({"kind": "lead_duplicates_title", "term": "lead box repeats the H1 instead of adding a new fact or consequence", "line": lead_line})
    lead_sentence = re.split(r"[。！？!?；;\n]", lead.strip())[0].strip()
    n_lead_sentence = normalize_overlap(lead_sentence)
    if n_lead_sentence and n_body and len(n_lead_sentence) >= 16 and n_lead_sentence in n_body:
        findings.append({"kind": "body_duplicates_lead", "term": "first body paragraph repeats the lead sentence; add a new fact or scene instead", "line": body_line})
    return findings

def source_attribution_findings(text: str) -> list[dict[str, object]]:
    findings = []
    title = extract_title(text, Path("article.md"))
    if title:
        for match in MEDIA_SOURCE_RE.finditer(title):
            findings.append({"kind": "source_attribution_in_title", "term": match.group(0), "line": 1})
    body = strip_sources(text)
    matches = list(MEDIA_SOURCE_RE.finditer(body))
    if len(matches) > 1:
        for match in matches[1:]:
            findings.append({"kind": "repeated_source_attribution", "term": f"source attribution repeated: {match.group(0)}", "line": line_number(body, match.start())})
    return findings

def read_text(path: Path) -> str:
    return read_docx(path) if path.suffix.lower() == ".docx" else path.read_text(encoding="utf-8", errors="replace")

def extract_title(text: str, path: Path) -> str:
    if path.suffix.lower() == ".docx":
        for line in text.splitlines():
            stripped = line.strip()
            if stripped:
                return stripped
        return ""
    m = re.search(r"(?m)^\ufeff?\s*#\s+(.+?)\s*$", text)
    return m.group(1).strip() if m else ""

def sanitize_filename_stem(title: str) -> str:
    stem = re.sub(r"\s+", " ", title).strip().translate(WINDOWS_ILLEGAL)
    stem = stem.rstrip(" .")
    return stem[:120].rstrip(" .")

TITLE_MIN_LEN = 24
TITLE_MAX_LEN = 45
TITLE_RHYTHM_RE = re.compile(r"[\uff01\uff0c\uff1a\uff1f]")
TITLE_ANCHOR_WORDS = [
    "\u521a\u521a", "\u7a81\u53d1", "\u9996\u4e2a", "\u9996\u6b21", "\u6700\u5927", "\u4e07", "\u4ebf", "\u7f8e\u5143",
    "\u878d\u8d44", "\u4e0a\u5e02", "\u53d1\u5e03", "\u5f00\u6e90", "\u53ec\u56de", "\u7981\u7528", "\u5b9e\u540d", "\u5237\u8138",
    "\u88c1\u5458", "\u6da8", "\u8dcc",
]
TITLE_ACTION_WORDS = [
    "\u53d1\u5e03", "\u63a8\u51fa", "\u4e0a\u7ebf", "\u66f4\u65b0", "\u5f00\u6e90", "\u6536\u8d2d", "\u878d\u8d44", "\u4e0a\u5e02",
    "\u4e0b\u67b6", "\u7981\u7528", "\u53ec\u56de", "\u8c03\u67e5", "\u8d77\u8bc9", "\u52a0\u5165", "\u79bb\u5f00", "\u8df3\u69fd",
    "\u84b8\u53d1", "\u66b4\u6da8", "\u66b4\u8dcc", "\u88c1\u5458", "\u6539\u5199", "\u4e89\u593a", "\u76ef\u4e0a", "\u6682\u505c",
    "\u5f00\u653e", "\u63a5\u5165", "\u5356\u7ed9", "\u4e0a\u4f4d", "\u51fa\u5c40",
]
TITLE_ANCHOR_RE = re.compile(r"(?:\d|[A-Za-z][A-Za-z0-9.-]{2,}|" + "|".join(re.escape(w) for w in TITLE_ANCHOR_WORDS) + r")")
TITLE_ACTION_RE = re.compile(r"(?:" + "|".join(re.escape(w) for w in TITLE_ACTION_WORDS) + r")")

def visible_title_length(title: str) -> int:
    return len(re.sub(r"\s+", "", title))

def title_quality_findings(title: str) -> list[dict[str, object]]:
    findings = []
    length = visible_title_length(title)
    if length < TITLE_MIN_LEN or length > TITLE_MAX_LEN:
        findings.append({"kind": "title_length_out_of_range", "term": f"title has {length} visible chars; target 28-38 and hard range {TITLE_MIN_LEN}-{TITLE_MAX_LEN}", "line": 1})
    if not TITLE_RHYTHM_RE.search(title):
        findings.append({"kind": "title_lacks_rhythm_punctuation", "term": "title should usually use one rhythm separator such as \uff01, \uff0c, \uff1a, or \uff1f", "line": 1})
    if not TITLE_ANCHOR_RE.search(title):
        findings.append({"kind": "title_lacks_specific_anchor", "term": "title should include a verified number, fresh timing, or canonical English model/company/product name when available", "line": 1})
    if not TITLE_ACTION_RE.search(title):
        findings.append({"kind": "title_lacks_action_or_conflict", "term": "title should include a concrete action, conflict, or consequence, not just a topic label", "line": 1})
    return findings

def line_number(text: str, start: int) -> int:
    return text.count("\n", 0, start) + 1


def shorthand_findings(text: str) -> list[dict[str, object]]:
    return [
        {
            "kind": "internal_shorthand_sq",
            "term": "standalone 'sq' is internal shorthand; write 'skill'",
            "line": line_number(text, match.start()),
        }
        for match in STANDALONE_SQ_RE.finditer(text)
    ]

def section_heading_bold_findings(text: str) -> list[dict[str, object]]:
    return [
        {
            "kind": "section_heading_not_bold",
            "term": "numbered section subheading must be bold, e.g. ## **01 小标题**",
            "line": line_number(text, match.start()),
        }
        for match in UNBOLD_NUMBERED_HEADING_RE.finditer(text)
    ]

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("path"); ap.add_argument("--json", action="store_true"); args=ap.parse_args()
    path=Path(args.path); text=read_text(path)
    image_count = count_docx_images(path) if path.suffix.lower()==".docx" else count_markdown_images(text)
    findings=[]
    findings += shorthand_findings(text)
    if path.suffix.lower() in {".md", ".html", ".htm"}:
        findings += section_heading_bold_findings(text)
    findings += source_attribution_findings(text)
    if path.suffix.lower() != ".docx":
        findings += first_screen_duplication_findings(text)
    body=strip_sources(text); body_chars=chinese_char_count(body)
    if body_chars < 1800: findings.append({"kind":"article_too_short","term":f"main body has {body_chars} Chinese chars; target 1800-2300","line":1})
    if image_count < 5: findings.append({"kind":"too_few_images","term":f"found {image_count} image(s); target at least 5","line":1})
    if path.suffix.lower() != ".docx" and image_count >= 1 and not has_official_image(text, path): findings.append({"kind":"missing_official_source_image","term":"at least one image must be an official/source visual","line":1})
    if path.suffix.lower() in {".html", ".htm"} and not re.search(r"font-size\s*:\s*16px", text, flags=re.I):
        findings.append({"kind":"html_body_font_not_16px","term":"WeChat HTML body prose must include font-size:16px styling","line":1})
    for m in SOURCE_NUMBERED_RE.finditer(text): findings.append({"kind":"numbered_source_heading","term":m.group(0).strip(),"line":line_number(text,m.start())})
    if path.suffix.lower() != ".docx":
        ok, lead_line, lead_value = lead_immediately_after_title(text)
        if not ok:
            findings.append({
                "kind": "lead_not_immediately_after_title",
                "term": f"title must be followed immediately by lead block; found: {lead_value}",
                "line": lead_line,
            })
    if path.suffix.lower() in {".md", ".docx", ".html", ".htm"}:
        title = extract_title(text, path)
        if title:
            findings += title_quality_findings(title)
            expected_stem = sanitize_filename_stem(title)
            if path.stem != expected_stem:
                findings.append({
                    "kind": "filename_not_title",
                    "term": f"main file stem must match sanitized H1 title: expected '{expected_stem}', got '{path.stem}'",
                    "line": 1,
                })
    payload={"path":str(path),"findings":findings,"count":len(findings),"main_body_chinese_chars":body_chars,"image_count":image_count}
    if args.json: print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        if findings:
            print(f"{path}: {len(findings)} finding(s)")
            for f in findings: print(f"- {f['kind']} line {f['line']}: {f['term']}")
        else: print(f"{path}: clean")
    return 1 if findings else 0
if __name__ == "__main__": raise SystemExit(main())


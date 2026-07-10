#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

BANNED_SCAFFOLD = [
    "报道核对", "反常识", "本文分享自微信公众号", "公众号QbitAI", "量子位 | 公众号 QbitAI", "发自凹非寺", "新智元报道", "新智元导读",
    "\u4e8b\u4ef6\u5148\u6446\u51fa", "\u4e8b\u4ef6\u5148\u6446\u51fa\u6765", "\u8fd9\u573a\u4e89\u8bae\u770b\u4e09\u4ef6\u4e8b",
    "\u666e\u901a\u4eba\u8be5\u770b\u61c2\u4ec0\u4e48", "\u666e\u901a\u4eba\u8be5\u600e\u4e48\u770b", "\u666e\u901a\u4eba\u8be5\u600e\u4e48\u5224\u65ad",
    "\u666e\u901a\u4eba\u6709\u4ec0\u4e48\u5173\u7cfb", "\u76ef\u4e09\u4e2a\u7ed3\u679c\u5c31\u591f\u4e86", "\u63a5\u4e0b\u6765\u600e\u4e48\u770b",
    "\u771f\u6b63\u503c\u5f97\u5173\u6ce8\u7684\u662f", "\u8fd9\u8bf4\u660e\u4e86\u4ec0\u4e48", "\u8bf4\u767d\u4e86", "\u4e00\u53e5\u8bdd\u603b\u7ed3", "\u503c\u5f97\u4e00\u63d0\u7684\u662f",
    "这意味着，读者上手前", "读者上手前先别急着", "这段说明很重要", "最后记住一个原则", "真正复用时",
    "现在能确认的是", "两个数字最抓眼", "这个数字要谨慎读", "这个数字要谨慎读。", "这件事的另一半", "这两天的信息流很吵", "信息流很吵",
    "每一条都能写成冲突很强的科技新闻", "对公众号作者、品牌运营和知识工作者来说",
    "还有一条更贴身的变化", "AI 正在改变网络文字的平均口气", "AI正在改变网络文字的平均口气",
    "这个案例最容易被讲成", "案例已经给出边界", "给出边界", "把收入结构拆开", "先把账拆开", "故事就没那么简单", "才有长期价值", "最容易被讲成",
    '链路图：', '判断图：', '原创信息图：', '核心事实', '文字图', '流程图', '逻辑图', 'PPT式封面', '纯文字封面',
    '配图1', '配图2', '配图3', '配图一', '配图二', '图片1', '图片2', '图1', '图2', '一句话看懂', '一句话判断', '一句话总结',
    '配图2建议放在', '避免正文只变成参数罗列', '这就是为什么我更愿意把', '看成一个分水岭',
    '这条新闻', '这条硅谷新闻', '落到中国读者', '读者',
    '建议停在屏幕上', '责任仍然清楚', '在下一层', '这句话戳到核心', '吸引力很明显',
    '这条边界很实在', '最稳的用法', 'OpenClaw的案例之所以值得放进今天的公众号',
    '之所以值得放进今天的公众号', '不是因为“AI会谈恋爱”', '不是因为“AI会谈恋爱”',
    '它会从约会开始', '也会进入求职、租房、客服、报名、报销、维权和内容运营',
    'AI账单挤压', '盯着，值得一看', '值得一看', '很硬', '真正值得看的',
    '购买门槛摆在台面上', '这篇文章说明了', '这个报道说明了', '说明了什么',
    '给读者说明了什么', '给普通用户说明了什么',
    '官网列出的关键数字包括', '这几个数字放在一起', '指向的不是',
    '没有驾驶室，成本结构才会变', '成本结构才会变', '这个担忧不能轻描淡写',
    '不要先问', '更好的问题是', '外媒援引消息称', '但它之所以值得写',
    '之所以值得', '值得放到', '提醒很直接', '这个提醒很直接',
    '这件事说明', '这类新闻说明',
    '今天这条新闻，看起来是', '但真正值得写的是', '如果只把它理解成',
    '就会错过背后的行业信号', '这不是一个孤立事件', '正在进入下一阶段',
    '过去大家盯着', '现在企业开始问另一个更现实的问题', '最容易误读的地方在于',
    '这篇文章不写情绪', '只回答三个问题', '发生了什么、为什么重要、普通人该怎么看',
    '先说结论', '平台边界先放在前面', '高点击版、稳妥版、搜索版', '标题不是摘要',
    '标题不是装饰', '摘要不是正文第一段的重复', '发布前自检', '知识库转化说明']
BANNED_SCAFFOLD += [
    "爆款公众号标题正文运营方法手册", "标题公式", "标题池", "标题总公式", "选题钩子", "爆款飞轮", "五段飞轮",
    "圈定人群", "痛点警告", "自我否定", "直接提问", "钩子模板", "高点击版", "稳妥版", "搜索版", "朋友圈版",
    "封面大字版", "发布前30项检查", "知识库样本", "知识库转化说明", "平台边界先放在前面", "标题不是摘要",
    "封面不是装饰", "摘要不是正文第一段的重复", "先说结论", "今天最值得写的AI热点", "最值得写的", "这件事值得写",
    "真正要看的不是", "不适合快写", "适合拆成", "先别急", "这条消息目前只能按传闻处理", "两个表述放在一起，边界就很清楚了",
    "这篇不能写成", "那样点击很强，风险也很高", "如果只看", "如果把", "像八卦", "没有那么突兀",
    "中国语境", "放在中国语境", "放到中国语境里", "这个价格放到中国家庭里", "外媒援引消息称", "但它之所以值得写", "之所以值得",
    "购买门槛摆在台面上", "这篇文章说明了", "这个报道说明了", "给读者说明了什么", "给普通用户说明了什么",
    "不要先问", "更好的问题是", "有没有一条", "有没有现成文档", "有没有明确的", "有没有办法",
    "AI账单挤压", "账单挤压", "盯着", "值得一看", "值得看", "值得关注", "值得放到", "值得放进",
    "很硬", "真正值得看的", "官网列出的关键数字包括", "这几个数字放在一起", "指向的不是", "这个担忧不能轻描淡写",
    "没有驾驶室，成本结构才会变", "成本结构才会变", "建议停在屏幕上", "在下一层", "这句话戳到核心",
    "吸引力很明显", "边界很实在", "最稳的用法", "这条新闻", "这类新闻说明", "这件事说明",
    "这套骗局拆开看", "这套骗局拆开看，其实很老", "AI是新的，骗局的骨架很老", "最后，钱出现了",
    "这就是AI诈骗最麻烦的地方", "它不只伪造一张脸，还会伪造一套关系氛围",
    "照片负责第一眼，情话负责陪伴感，视频负责确认身份，转账请求负责收割",
    "每一步都不复杂，但连起来，足以让人失去判断", "这件事给普通人最大的提醒",
    "视频验证这四个字要重新理解", "这句话听起来像技术判断，落到生活里就是一条很朴素的规则",
    "真正的破绽，常常在转账链条里", "很多诈骗并不是输在技术上，而是露在钱上",
    "普通人面对类似情况，可以记住几个非常简单的判断点", "只要对方把关系推进得很快", "先停",
    "这起事件最让人不舒服的地方", "不是骗子用了AI", "AI把“面对面”的安全感偷走了",
    "以前我们会说，别只看照片，要视频确认", "现在要加一句", "视频也不够",
]
AI_FLAVOR = [
    "\u6807\u5fd7\u7740", "\u51f8\u663e", "\u91cd\u5927\u8f6c\u6298", "\u6df1\u523b\u63ed\u793a", "\u63a5\u4e0b\u6765\u6211\u4eec\u6765\u770b\u770b",
    "\u6211\u4eec\u5148\u8bf4\u7ed3\u8bba", "\u771f\u6b63\u7684\u95ee\u9898\u662f", "\u5e95\u5c42\u903b\u8f91\u662f", "\u6838\u5fc3\u672c\u8d28\u662f",
    "\u672a\u6765\u503c\u5f97\u671f\u5f85", "\u666e\u901a\u4eba\u9700\u8981\u4fdd\u6301\u5173\u6ce8", "\u65f6\u4ee3\u5df2\u7ecf\u53d8\u4e86"
]
AI_FLAVOR += [
    "随着人工智能技术的快速发展", "在人工智能时代", "正在迎来前所未有的变革", "从工具到伙伴",
    "深层变革", "内容生态", "生产关系的重构", "既要看到", "也要警惕", "不能盲目乐观",
    "因噎废食", "未来已来", "让我们拭目以待", "这场变革才刚刚开始", "成为关键",
    "赋能", "重塑", "范式", "生态", "闭环", "底座", "全链路", "价值跃迁", "新质生产力",
]
BANNED_REGEX = [
    (re.compile(r"这(?:条|篇|个)(?:新闻|报道|文章|案例).{0,18}(?:值得|说明|看起来|最容易|不写|回答)"), "editor_side_article_reasoning"),
    (re.compile(r"(?:之所以|为什么).{0,12}值得(?:写|看|关注|放进|放到)"), "editor_side_worthiness"),
    (re.compile(r"(?:如果只看|如果只把|如果把).{0,28}(?:就|又|会|像)"), "editor_side_angle_setup"),
    (re.compile(r"(?:不要先问|更好的问题是|有没有一条|有没有现成|有没有明确|有没有办法)"), "questionnaire_scaffold"),
    (re.compile(r"这套.{0,12}(?:骗局|套路|话术).{0,10}拆开看"), "fraud_story_ai_trope"),
    (re.compile(r"这就是.{0,18}最麻烦的地方"), "ai_flavor_this_is_problem"),
    (re.compile(r"这(?:件|起).{0,18}给普通人.{0,10}提醒"), "generic_reader_reminder"),
    (re.compile(r"这句话听起来像.{0,18}落到生活里"), "translationese_life_bridge"),
    (re.compile(r"真正的破绽.{0,18}(?:里|上|链条)"), "generic_real_flaw"),
    (re.compile(r"普通人面对类似情况.{0,20}(?:记住|判断点|先停)"), "generic_ordinary_person_advice"),
    (re.compile(r"(?:标题|封面|摘要|导读|正文).{0,8}不是.{0,18}(?:摘要|装饰|重复|公式)"), "manual_template_leak"),
]
VAGUE_AUTHORITY = ["\u4e1a\u5185\u4eba\u58eb", "\u4e13\u5bb6\u8ba4\u4e3a", "\u6709\u89c2\u70b9\u6307\u51fa", "\u5e02\u573a\u4eba\u58eb\u8ba4\u4e3a", "\u5916\u754c\u8ba4\u4e3a", "\u4e0d\u5c11\u4eba\u8ba4\u4e3a"]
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

def find_terms(text: str, terms: list[str], kind: str) -> list[dict[str, object]]:
    findings=[]; occupied=[]
    for term in sorted(terms, key=len, reverse=True):
        for match in re.finditer(re.escape(term), text):
            span=match.span()
            if any(not (span[1] <= old[0] or span[0] >= old[1]) for old in occupied): continue
            occupied.append(span)
            findings.append({"kind":kind,"term":term,"line":line_number(text, match.start())})
    return findings

def regex_findings(text: str) -> list[dict[str, object]]:
    findings = []
    for pattern, kind in BANNED_REGEX:
        for match in pattern.finditer(text):
            findings.append({"kind": kind, "term": match.group(0), "line": line_number(text, match.start())})
    return findings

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
    findings += find_terms(text, BANNED_SCAFFOLD, "banned_scaffold")
    findings += find_terms(text, AI_FLAVOR, "ai_flavor")
    findings += find_terms(text, VAGUE_AUTHORITY, "vague_authority")
    findings += regex_findings(text)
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


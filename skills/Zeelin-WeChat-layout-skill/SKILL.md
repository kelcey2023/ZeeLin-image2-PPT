---
name: Zeelin-WeChat-layout-skill
description: Use when the user requests Zeelin or 清新研究 style Chinese WeChat public-account work — 爆款选题, article drafting, xiaohu 排版, Word/DOCX or HTML output, 官方配图 planning, 去AI味 review, or WeChat draftbox delivery — for AI, tech, business, policy, product, or workplace topics from links, screenshots, PDFs, DOCX drafts, image folders, or brief notes.
---

# Zeelin WeChat Layout Skill

## Overview

Create ready-to-publish Chinese WeChat public-account work in Zeelin / 清新研究 style: fact-checked article, evidence-led visuals, Word/DOCX or xiaohu HTML when requested, and draftbox-safe cleanup when uploading to WeChat.

Core principle: if a claim, number, image text, source interpretation, or reader consequence cannot be verified, remove it from the public artifact. Do not keep weak material for narrative flow or click-through value.

Enforcement is layered (see `references/anti_ai_layered_method.md`): fixed banned strings are enforced by scripts against `references/anti_ai_layered_rules.json` — never by memorizing lists; semantic patterns (翻译腔、拆解腔、警醒腔…) are the model's job; structural/layout rules are enforced by `scripts/check_xzy_article.py`. This SKILL.md carries only principles, workflow, and routing.

Paths below are relative to this skill's root directory (where this SKILL.md lives). Related skills when installed alongside: `wechat-article-proofreader`, `writing-humanizer`, `documents`, `imagegen`, `xiaohu-wechat-format`.

## Reference Routing

Read only the references needed for the current task:

| Situation | Read |
| --- | --- |
| Word/DOCX, HTML, title engineering, visual tokens, ZeeLin footer card, file naming | `references/xzy-layout-tokens.md` |
| AI/tech news, 爆款、公号风格、学习新智元/量子位、高传播标题 | `references/xzy-qbitai-high-traffic-patterns.md` |
| Research, education, report, score, distribution, before/after, study-based claims, or poor previous graphics | `references/research-card-visual-standard.md` |
| Account operations, self-learning, backend metrics, topic ledgers, title/cover experiments | `references/wechat-loop-evolution.md` |
| Topic selection, title/hook/body discipline, political/platform bottom-line review, full article QA, batch novelty, rumor handling, draftbox cleanup | `references/zeelin-production-qa.md` |
| Why a phrase is banned, category-by-category rationale (human-readable ledger) | `references/banned-expressions-ledger.md` |
| Layered anti-AI-flavor method: hard/soft split, `--fix` strip/annotate workflow, batch scan, rule maintenance | `references/anti_ai_layered_method.md` |

The machine-executable ban list is `references/anti_ai_layered_rules.json` — scripts read it; you should not paste its contents into prompts or public copy.

## Hard Gates

These rules apply before style preferences.

### Facts and sources

1. Browse before writing current news. Prefer official pages, company blogs, filings, regulator pages, research reports, product pages, and primary posts; reputable media second.
2. Build an internal fact ledger before drafting: `claim | source URL/date | confidence | keep/soften/remove`. Delete unsupported, contradicted, unverifiable, or false claims — do not hide weak evidence behind vague attributions (the checker flags 模糊信源托辞 such as `业内人士`).
3. Routine source attribution lives in `事实来源`, not in the title, lead, first paragraph, captions, or image text. Name the source in body only when a legal, disputed, leaked, or anonymous-source boundary requires it.
4. Social/video material: only public, traceable posts/videos from official accounts, named people, reputable reporters, or directly relevant users. Never invent comments, screenshots, view counts, or "网友热议". If X/Twitter is inaccessible, say so and use official video/source media.
5. Political, legal, financial, medical, privacy, copyright, minors, national-security, ethnic/religious, disaster/panic, defamation, and investment-advice risks are deletion-or-softening gates — run the three-layer bottom-line review in `references/zeelin-production-qa.md` before layout and before upload.

### Public-artifact safety

6. Public artifacts contain only article content: no prompt text, QA labels, production notes, internal strategy, user requirements, or proof/process wording. Internal shorthand `sq` is always written `skill`. Local writing manuals and sample articles are private standards — convert them into judgment, never paste their labels or template phrases into public copy. Fixed leak strings are enforced by the checker (categories: 文章制作说明泄漏, QA/校验/过程标记, 外部媒体样式标签).
7. Chinese-native rewrite gate for English-source material: first translate facts into plain private Chinese notes, then rewrite with Chinese public-account logic — concrete subject, concrete action, concrete consequence. Never keep English sentence order and polish the wording. Translate terms by function and register (`规则/约束/安全要求/准入条件/治理机制` as context requires), avoid false personification of tools/models/markets, and delete slogan metaphors, noun-chain abstractions, and warning-summary commentary. The fixed-string forms are enforced by the checker; the semantic variants are your job via the soft-layer pass (`references/anti_ai_layered_method.md`).
8. AI-writing-trace gate: no grand empty openings, transition flooding, forced three-part symmetry, fake emotion, corporate abstraction, low-density correct nonsense, flat rhythm, or mechanical punctuation. Details and rewrite habits in `references/zeelin-production-qa.md`.

### Anti-AI-flavor check (mandatory, one toolchain)

9. Every publishable article and every rewritten draft must pass the layered checker before delivery or draftbox upload:

   ```bash
   python scripts/anti_ai_layered_check.py "文章标题.md" --report "anti_ai_report.md" --prompt "anti_ai_prompt.txt" --json "anti_ai_result.json"
   ```

   The rules file is found automatically. Nonzero exit = hard-layer hits remain; fix and rerun until exit 0. If it reports hits, `--fix "文章标题_修订版.md"` produces a marked revision: `strip` deletions are safe; `⟦改·类别⟧` annotations must be rewritten with context, never mechanically deleted. After the hard layer is clean, run the soft-layer semantic pass (translationese, dissection tone, warning-summary tone, life-rule tone, editor commentary, big-word abuse, flat rhythm) using the `--prompt` output or `references/anti_ai_layered_method.md`. Do not claim a rewrite is done while either layer still finds problems. Never let markers, report headers, or fix logs enter any public artifact.

### Visuals

10. Every final article needs at least 5 visuals and at least 1 official/source visual. No decorative filler.
11. The cover is a standalone, event-related editorial image or strong official hero visual — never a text card, research card, logic diagram, timeline, flowchart, data card, or PPT-style layout. First image must not be dark; frame or reorder dark source visuals.
12. Do not ask image generation to render dense Chinese text, exact claims, badges, or chart labels — use deterministic layout for those. Crop or rebuild any image with large empty bottom space, clipped chart text, overlapping arrows, or phone-width unreadability. Image-text bans are in the checker's 图片内禁用文字 category plus the manual visual checks in `references/banned-expressions-ledger.md` §10.

### Layout (machine-checked by `scripts/check_xzy_article.py`)

13. Markdown H1 is followed immediately by a 2-3 line lead box — nothing in between. Final `事实来源` heading is unnumbered with one visible blank line before it. Section subheadings are bold numbered (`## **01 小标题**`). Main deliverables use the sanitized H1 as filename stem (`文章标题.md/.docx/.html`). WeChat HTML body prose is exactly `font-size:16px` (smaller only for captions/metadata/footnotes), with `text-indent:2em` on ordinary body paragraphs and no indent on headings, lead, lists, quotes, captions, sources, cards, tables, or the footer. Full tokens in `references/xzy-layout-tokens.md`.

### Footer, draftbox, cleanup

14. For 清新研究 WeChat drafts, append the ZeeLin footer exactly at the end: one normal audit line (`本文由ZeeLin生成，人工审核发布。`), then the light-blue footer card defined in `references/xzy-layout-tokens.md` (version number is pinned there — that file is the single source of truth). If editor styling is unstable, render the whole footer area as one tightly cropped screenshot/image. Never scatter footer copy as ordinary paragraphs or put it in covers/article images.
15. WeChat operations are read/analyze/draft by default. Publishing, deleting drafts, changing settings, mass messaging, payments, and other irreversible account actions require explicit user approval.
16. For draftbox delivery, local generated files are staging only: after the draft card, cover, and editable body are verified, delete generated covers, body images, screenshots, Markdown/DOCX/HTML, ZIPs, manifests, temp scripts, and output folders. Keep user originals, reusable skill/script/template files, and necessary `ops/` logs. A draftbox task is not complete until cleanup is complete.

## Article Workflow

Every publishable article runs the full editorial loop — topic score → title candidates → hook → thesis/evidence plan → visual/source plan → draft → humanized rewrite → layout → fact QA → bottom-line QA → draftbox QA → cleanup → metrics learning. Never jump from source notes to public prose. The full standard (knowledge-base writing gates, editorial growth gate, scorecards) is in `references/zeelin-production-qa.md`.

### 1. Intake

- Identify the event, date, company/person/product, key claim, source hints, audience, and requested output. Treat screenshots and social posts as clues until verified.
- For English pages, translate the facts into natural Chinese notes first; never write from English sentence order.
- If the user references an inaccessible thread, tweet, article, or workflow, ask for pasted text or screenshots instead of inventing it.

### 2. Source and ledger

- Ordinary article: at least 2 high-quality sources. Product, policy, report, lawsuit, funding, release, benchmark, or pricing claim: at least 1 official or primary source.
- Every `事实来源` entry: source name, date, URL when available. If sources conflict, keep the boundary only when it matters; otherwise remove the disputed claim.

### 3. Growth lane and angle

- Choose a lane before writing: everyday-stakes / tool tutorial / super-symbol consequence / report-research asset. Downgrade pure personnel, org, financing, or niche B-end stories unless they change a reader decision.
- Compress the angle into one private sentence: `event + affected group + changed decision`. Score the topic privately (reader demand, freshness, conflict, evidence density, share/search value, platform risk — details in `references/zeelin-production-qa.md`). A topic that cannot name one primary reader and one changed decision stays in the material pool.

### 4. Title and structure

- Generate 6+ private candidates across collision / utility / decision / search / safer-boundary lanes; pick the strongest promise the sources support. Calibration cues (length ~28-38 chars centered on 32, verified numbers, canonical English names, one rhythm separator) are in `references/xzy-layout-tokens.md` and `references/xzy-qbitai-high-traffic-patterns.md`. Never publish formula language, template urgency, or unsupported panic hooks.
- First 120 Chinese characters: actor, event, tension, changed decision. Open from a verified event, price, product action, scene, cost, risk, or contradiction — never from source names, era statements, or why-this-is-worth-writing reasoning.
- Default body 1800-2300 Chinese characters, numbered `01/02/03` sections with event-specific bold headings, ending on a concrete buying, job, learning, product, safety, workflow, or compliance decision.
- After layout, run a human-presence pass: every public paragraph contains a person, company, product, date, number, object, scene, action, conflict, or consequence — smooth paragraphs with no concrete payload are deleted, not polished.

### 5. Visual plan

Minimum set: ① event-related cover/hero; ② official/source screenshot (traceable filename or alt text like `official_source` / `官方配图`); ③ verified fact/data card; ④ timeline or mechanism diagram; ⑤ reader/workflow impact card or product/context image. For research/report/education/data pieces the main deterministic visual is a research card per `references/research-card-visual-standard.md`.

### 6. Output

- Local deliverables (default): create or reuse the dated Desktop folder per `references/xzy-layout-tokens.md` file-naming rules. Draftbox-direct requests: use a temp staging folder; generated files are not deliverables and are cleaned after verified upload.
- Word/DOCX: Microsoft YaHei or comparable Chinese font, 5+ visuals with one official/source visual, unnumbered `事实来源`.
- xiaohu WeChat HTML: run punctuation repair (`zh_punctuation_fix.py` from the `xiaohu-wechat-format` skill if installed), then the xiaohu formatter (normally `--theme newspaper --font-size 16`), then verify 16px body and `text-indent:2em` per the layout gate.

## QA

Before delivery or draftbox upload, from the skill root:

```bash
python scripts/check_xzy_article.py "文章标题.md"                                   # structure layer
python scripts/anti_ai_layered_check.py "文章标题.md" --report "anti_ai_report.md"  # wording layer
```

Both must exit 0. If the `wechat-article-proofreader` skill is installed, also run its `check_public_article.py "文章标题.md" --expect-sources`.

Then complete the manual gates in `references/zeelin-production-qa.md`: editorial growth pass, fact pass, political/platform bottom-line pass, AI-writing-trace pass, soft-layer semantic pass, internal-instruction leak check, image relevance, official/source visual, cover causality, batch novelty when applicable, Word/HTML parity, and draftbox cleanup.

If any gate fails, fix and rerun. Do not call a draft finished because it is close enough.

## Maintaining the ban rules

One source of truth: add new banned expressions to `references/anti_ai_layered_rules.json` (searchable string → `literals`; generalizable variants → `patterns`; judgment-only tone → `soft.patterns` with signal + rewrite instruction), and record the rationale in `references/banned-expressions-ledger.md`. Do not add phrase lists to this SKILL.md, to reference prose, or to script source — scripts read the rules file.

## Packaging

When the user asks to save, upload, or publish this skill: package only `SKILL.md`, `references/`, `scripts/`, and intentional agent config files. Exclude generated articles, Desktop outputs, caches, screenshots, imagegen outputs, temp staging folders, and `__pycache__/`. Commit or push only after the user asks and a git remote/login is available.

## Final Response

Return the final file/folder path, whether official/source visuals are included, QA result (both checkers' exit status), cleanup status for draftbox work, and GitHub push status or exact blocker when relevant.

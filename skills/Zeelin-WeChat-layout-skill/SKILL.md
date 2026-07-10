---
name: Zeelin-WeChat-layout-skill
description: Use when the user requests Zeelin or 清新研究 style Chinese WeChat public-account articles, 爆款选题, xiaohu 排版, Word/DOCX, HTML, 官方配图, or WeChat draftbox delivery for AI, technology, business, policy, product, workplace, internet news, screenshots, PDFs, DOCX drafts, image folders, or brief topic notes.
---

# Zeelin WeChat Layout Skill

## Overview

Create ready-to-publish Chinese WeChat public-account work in Zeelin / 清新研究 style: fact-checked article, evidence-led visuals, Word/DOCX or xiaohu HTML when requested, and draftbox-safe cleanup when uploading to WeChat.

Core principle: if a claim, number, image text, source interpretation, or reader consequence cannot be verified, remove it from the public artifact. Do not keep weak material for narrative flow or click-through value.

Use related skills when relevant: `wechat-article-proofreader`, `writing-humanizer`, `documents`, `imagegen`, and xiaohu formatter scripts.

## Reference Routing

Read only the references needed for the current task:

| Situation | Read |
| --- | --- |
| Word/DOCX, HTML, title rhythm, visual tokens, public text bans | `references/xzy-layout-tokens.md` |
| AI/tech news, 爆款、公号风格、学习新智元/量子位、高传播标题 | `references/xzy-qbitai-high-traffic-patterns.md` |
| Research, education, report, score, distribution, before/after, study-based claims, or poor previous graphics | `references/research-card-visual-standard.md` |
| Account operations, self-learning, backend metrics, topic ledgers, title/cover experiments | `references/wechat-loop-evolution.md` |
| Topic selection, 100k+ title/hook/body discipline, political/platform bottom-line review, knowledge-base writing standards | `references/zeelin-production-qa.md` |
| Full article QA, batch novelty checks, rumor handling, draftbox cleanup | `references/zeelin-production-qa.md` |
| User-requested banned expressions, AI味, 制作腔, 图片无关文字清单 | `references/banned-expressions-ledger.md` |
| Layered anti-AI-flavor checking, hard banned phrases, semantic rewrite audit | `references/ai_flavor_method.md` + `references/ai_flavor_rules.json` |
| Semi-automatic anti-AI-flavor marking, `fix_mode` strip/annotate workflow, batch scan | `references/anti_ai_layered_method.md` + `references/anti_ai_layered_rules.json` + `scripts/anti_ai_layered_check.py` |

## Hard Gates

These rules apply before style preferences:

1. Browse before writing current news. Prefer official pages, company blogs, filings, regulator pages, research reports, product pages, and primary posts; use reputable media second.
2. Build an internal fact ledger before drafting: `claim | source URL/date | confidence | keep/soften/remove`.
3. Delete unsupported, contradicted, unverifiable, or false claims. Do not hide weak evidence behind vague phrases such as `some reports`, `industry insiders`, or `online discussion`.
4. Keep routine source attribution in `事实来源`, not in the public title, lead, first paragraph, captions, or image text. Mention the source in body only when a legal, disputed, leaked, or anonymous-source boundary requires it.
5. Public artifacts contain only article content. No prompt text, QA labels, production notes, internal strategy, user requirements, `facts checked`, `source verified`, `QA passed`, `draft`, `cover`, `素材`, standalone shorthand such as `sq`, or similar proof/process wording. If an internal shorthand means skill, write `skill`.
6. Public prose must pass the AI-writing-trace gate in `references/zeelin-production-qa.md`: no grand empty openings, transition-word flooding, forced three-part symmetry, fake emotion, corporate abstraction, low-density correct nonsense, flat rhythm, or mechanical punctuation/formatting.
6a. Every publishable article and every rewritten draft must run the layered AI-flavor checker before delivery or draftbox upload: `python C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/scripts/check_ai_flavor.py "文章标题.md" --rules C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/references/ai_flavor_rules.json --report "ai_flavor_report.md" --prompt "ai_flavor_prompt.txt" --json "ai_flavor_result.json"`. A nonzero exit code means the hard-coded layer still found banned expressions; fix the article and rerun until the hard layer returns clean.
6b. For anti-AI revisions, use `references/ai_flavor_method.md` as the second semantic pass after the script: remove translationese, dissection tone, warning-summary tone, life-rule tone, editor commentary, big-word abuse, and flat rhythm. Do not claim a rewrite is done when either the script or the semantic pass still finds problems.
6c. For public-account drafts, also run the semi-automatic anti-AI marking tool before delivery or draftbox upload: `python C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/scripts/anti_ai_layered_check.py "文章标题.md" --rules C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/references/anti_ai_layered_rules.json --report "anti_ai_layered_report.md" --prompt "anti_ai_layered_prompt.txt" --json "anti_ai_layered_result.json"`. If it reports hits, run `--fix "文章标题_anti_ai_marked.md"` to create the marked revision. Respect each rule's `fix_mode`: `strip` is only for pure process markers and safe direct deletion; `annotate` inserts `⟦改·类别⟧` markers and must be rewritten with context, not mechanically deleted. After rewriting, remove every marker and rerun until the hard layer returns zero hits. Never let the marked revision, report header, prompt text, or fix log enter the article, image text, Word file, HTML, or WeChat draft.
7. English-source product news must pass the Chinese-native rewrite gate in `references/zeelin-production-qa.md`: translate source facts into ordinary Chinese consumption, work, family, money, service, risk, or workflow scenes before drafting. Do not publish literal source-page/reporting phrases such as `中国语境`, `这个价格放到中国语境里`, `给出的价格很直白`, `这对中国用户很关键`, `在产品页里把能力边界写得比较克制`, or `没有从“什么都能做”起步，而是`.
8. Literal-translation Chinese is a public-artifact failure. For English-source material, first translate facts into private plain-Chinese notes, then rewrite with Chinese public-account logic: concrete subject, concrete action, concrete consequence. Do not publish stiff calques, lazy bridge phrases, or editor-side angle explanations such as `AI账单挤压`, `AI 账单挤压`, `账单挤压`, `盯着`, `值得一看`, `值得看`, `值得写`, `值得关注`, `值得放到`, `之所以值得`, `建议`, `下一层`, `这句话戳到核心`, `吸引力很明显`, `边界很实在`, `最稳的用法`, `很硬`, `提醒很直接`, `这个提醒很直接`, `真正值得看`, `真正值得看的`, `官网列出的关键数字包括`, `这几个数字放在一起`, `指向的不是`, `没有驾驶室，成本结构才会变`, `成本结构才会变`, `这个担忧不能轻描淡写`, `不要先问`, `更好的问题是`, `外媒援引消息称`, `但它之所以值得写`, `购买门槛摆在台面上`, `这篇文章说明了`, `这个报道说明了`, `这件事说明`, `这类新闻说明`, `说明了什么`, `给读者说明了什么`, `给普通用户说明了什么`, `之所以值得放进今天的公众号`, `OpenClaw的案例之所以值得放进今天的公众号`, `不是因为“AI会谈恋爱”`, `它会从约会开始`, or similar filler. Replace them with event-specific Chinese verbs and consequences.
8a. Do not mechanically translate English terms. In AI/tech contexts, translate `rule` by function and register: use `规则`, `约束`, `安全要求`, `准入条件`, `治理机制`, `策略`, or `调用规则` as context requires; never default to loose `规矩`, and do not force `规则` when `机制/约束/准入条件` is more idiomatic. Avoid sentences like `是一套朴素但可执行的规矩`; write the concrete mechanism directly.
8b. Delete slogan-like metaphor sentences that sound polished but carry little factual payload, such as `大型模型不是装在发布会里的`, `不是装在发布会里的`, `这不是一场发布会里的胜利`, or similar "X不是装在Y里" constructions. Replace them with the concrete product, deployment, cost, safety, user, or business consequence.
8c. Delete noun-stacked, semantically broken phrases that readers cannot parse on first read, such as `制度前留下的确认`, `秩序前的验证`, `边界里的答案`, `时代里的注脚`, or similar abstract noun chains. Rewrite as a normal Chinese sentence with a subject, verb, object, date, actor, and consequence.
8d. Avoid false personification. Do not make tools, models, algorithms, products, markets, prices, reports, or policies perform human-only actions such as `发明`, `背叛`, `撒谎`, `偷走`, `审判`, `下注`, `开口`, `承认`, or `报复` unless the subject is a person or organization that actually did the act. For example, do not write `AI没有发明骗局，却...` or `AI发明骗局`; write `骗子用AI降低了伪造成本`, `AI工具被用于伪造头像和视频`, or another human-agent sentence.
8e. Delete warning-summary and "ordinary-user judgment" sentences that sound like after-class commentary, especially in phone security, spyware, fraud, privacy, and political-risk pieces. Do not publish phrases such as `这件事最该警醒的地方`, `不是“政治圈真复杂”`, `手机安全的常识又被推翻了一次`, `三条事实先放稳`, `先放稳`, `这件事的意义，不是让每个人都恐慌`, `更现实的判断是`, `这次事件给普通人的新判断`, `别把所有手机安全都压在“自律”上`, `一部手机被拿下，不只是通讯录泄露`, or similar "提醒/意义/判断" bridges in article text, captions, or images. Rewrite with verifiable facts only: who was targeted, what tool or vulnerability was involved, what device/account data may be exposed according to sources, what the platform/government/company confirmed, and what concrete protection step follows from a named expert or official source.
9. When using social reactions or video material, use only public, traceable posts/videos from official accounts, named people, reputable reporters, or directly relevant users. Never invent X/Twitter comments, screenshots, quote counts, or video claims. If X is inaccessible, use official video/source media and say social reactions were unavailable.
10. Every final article needs at least 5 visuals and at least 1 official/source visual. Do not use decorative filler.
11. The cover must be a standalone, event-related editorial image or strong official hero visual. It cannot be a pure text card, research card, logic diagram, timeline, flowchart, chain diagram, data card, or PPT-style layout.
12. First image must not be dark. If the best source visual is dark, use a light hero first or frame the dark source visual.
13. Do not ask image generation to render dense Chinese text, exact claims, badges, or chart labels. Use deterministic text/chart layout for those.
14. Crop or rebuild any image with large empty bottom space, unused canvas, clipped chart text, overlapping arrows, or unreadable phone-width text.
15. Markdown H1 must be followed immediately by a 2-3 line lead box. No subtitle, metadata, author line, image, blank prose, or ordinary paragraph may sit between them.
16. Final `事实来源` heading is unnumbered, and must have one visible blank line / spacing block before it so it does not stick to the previous paragraph or image.
17. WeChat HTML body prose must use `font-size:16px`; smaller text is allowed only for captions, metadata, footnotes, source notes, or intentional small UI labels.
17a. Ordinary body paragraphs must use a two-Chinese-character first-line indent by default (`text-indent:2em` in HTML, equivalent paragraph first-line indent in DOCX, or two full-width spaces in plain Markdown when no formatter is available). Do not indent H1/H2/H3 headings, the lead box, lists, blockquotes, captions, fact-source lines, source URLs, buttons, cards, tables, or the ZeeLin footer card.
18. All article section subheadings must be bold in Markdown, HTML, and DOCX. Numbered sections use bold `01/02/03` headings, for example `## **01 小标题**`, or equivalent `font-weight:700` styling after formatting.
19. Main deliverables use the final H1 title as the filename stem: `文章标题.md`, `文章标题.docx`, `文章标题.html`.
20. WeChat operations are read/analyze/draft by default. Publishing, deleting drafts, changing settings, mass messaging, payments, and other irreversible account actions require explicit user approval.
21. For 清新研究 WeChat drafts, append the ZeeLin footer exactly at the end, with one blank line before it. The first footer line stays as a normal paragraph: `本文由ZeeLin生成，人工审核发布。` Everything after that must be inside the light-blue ZeeLin footer card defined in `references/xzy-layout-tokens.md`, using version `0.1.2`. If WeChat line-height or card styling cannot be controlled reliably, this full footer block may be rendered as one cropped, legible footer screenshot/image at the very end. Do not leave the ZeeLin product copy as loose ordinary paragraphs. Do not put ZeeLin, 清新研究, author labels, dates, or footer language into covers or ordinary article images; only the dedicated final footer image/card is allowed.
22. For draftbox delivery, local generated files are staging only. After the draft card, cover, and editable body are verified, delete generated covers, body images, source screenshots, Markdown, DOCX, HTML, ZIPs, manifests, temp scripts, Desktop publish folders, `outputs/` packages, imagegen cache files, and temp asset folders. Keep user originals, reusable skill/script/template files, and necessary `ops/` logs or metrics.
23. For all skill documentation, article drafts, manifests, and public copy, normalize terminology to `skill`. Do not leave `sq` as a shorthand, label, filename stem, caption, or public phrase.
24. Every publishable article must run the full editorial production loop: topic score -> title candidates -> opening hook -> thesis and evidence plan -> visual/source plan -> draft -> humanized rewrite -> layout -> fact QA -> political/platform bottom-line QA -> draftbox QA -> cleanup -> metrics learning. Do not jump from source notes directly to public prose.
25. Apply the knowledge-base writing standard in `references/zeelin-production-qa.md` before drafting: topic first, title second, hook third, body promise delivery fourth, then layout, bottom-line review, and metrics learning. A draft that only follows news order, source order, or English sentence order fails even when the facts are correct.
26. Local writing manuals and sample articles are private standards, not public copy. Their labels, templates, course phrases, and example hooks must be converted into judgment and structure; never paste them into title, lead, body, captions, image text, source notes, manifests, or draftbox content.
27. Political, legal, financial, medical, privacy, copyright, minors, national security, ethnic/religious, disaster/panic, defamation, investment-advice, and platform-rule risks are deletion-or-softening gates. If a risky claim cannot be verified and phrased with a clear boundary, remove it from the article, title, caption, and image.
28. The local media-writing knowledge base is a production standard: pick the topic by reader demand, design titles as promises, build the first-screen hook from a real scene, make the body兑现 the title, then审校、排版、入草稿箱、复盘. It is not a phrase bank. Do not leak labels such as `选题钩子`, `爆款飞轮`, `标题公式`, `标题池`, `高点击版`, `稳妥版`, `搜索版`, or any course/manual wording into public copy.
29. A topic must name one primary reader and one changed decision before drafting. If the reader cannot forward, save, comment, search, buy, avoid, configure, learn, or judge differently after reading, keep the topic in the material pool instead of forcing a稿.
30. A title must be the strongest accurate promise the sources can support. Generate multiple candidates privately, but the public title must not sound like a template, warning poster, course headline, or exaggerated panic hook. Lower the title when evidence cannot support the stronger version.
31. The opening hook must start from a verified event, price, product action, workplace scene, user cost, safety risk, or contradiction. Do not open with source names, era statements, manual logic, or explanations of why the article is worth writing.
32. After layout, run a human-presence pass: every public paragraph should contain a person, company, product, date, number, object, scene, action, conflict, or consequence. Smooth paragraphs with no concrete payload are deleted, not polished.
33. When the user asks for 2023-before or old 10w+ WeChat style, write like a strong pre-AI public-account article: concrete event first, short Chinese sentences, visible life/work/money scene, no translation bridge, no `中国语境`, no source-order paraphrase, no "why this is worth writing" paragraph. If the article reads like a translated English brief, rewrite from private Chinese notes before uploading.

## Article Workflow

### 0. Editorial Production Loop

Apply this sequence before writing or uploading any public-account article:

1. **Choose the topic before the sentence.** Score the topic by reader closeness, urgency, novelty, conflict, practical value, evidence strength, share/search value, platform risk, and whether it touches a real need or under-served group. A hot event is not enough; it needs a reader scene, a changed decision, or a clear emotional/interest tension.
2. **Design the title as a promise.** Create candidates in collision, utility, and decision lanes. The final title must be backed by sourced facts and should combine a recognizable entity, verified number/date/product when available, action/conflict, and consequence. It must give the reader a reason to open, not just summarize the event.
3. **Build the hook from tension, not filler.** The first screen must show the actor, action, tension, and human/business consequence. Use a concrete scene, user cost, workplace change, product use, or risk; do not open with source names, era statements, editor reasoning, or a generic "this matters because" paragraph.
4. **Write one thesis, then prove it.** Each section needs one evidence point and one interpretation that only fits this story. The body must兑现 the title promise; remove interchangeable paragraphs that could be reused by swapping company names.
5. **Use mobile-native language.** Prefer concrete actions, objects, scenes, prices, product screens, work steps, user risks, and short human sentences. Rewrite `be`-style summaries into `do`-style actions.
6. **Plan visuals as evidence.** Collect official/source visuals, product screenshots, demo stills, charts, or realistic scene covers before final layout. Visuals must help readers verify or understand the article, not decorate it.
7. **Run the bottom-line review before draftbox.** Check political/platform risk, facts, copyright, privacy, financial/legal/medical advice, and sensitive groups before upload. Risk review is not keyword replacement.
8. **Close the loop after publishing.** Use real backend data only: reads, shares, saves, comments, new follows, title/cover performance, and reader feedback. Feed the learning into the next topic and title.
9. **Keep internal scaffolding private.** Formulas such as question hooks, reversal hooks, comparison hooks, and fear-of-loss hooks are planning tools only. Public prose must be rewritten into sourced facts, concrete scenes, and natural Chinese; if a sentence sounds like a course template, delete it.
10. **Finish with a reader action or judgment.** The closing should answer what the specific reader should check, change, avoid, buy, save, ask, or watch next. Do not end with a slogan, broad trend summary, or “future has arrived” uplift.

### 1. Intake

- Identify the event, date, company/person/product, key claim, source hints, user audience, and requested output.
- Treat screenshots and social posts as clues until verified.
- Remove placeholder text, prompt text, material cards, reviewer notes, and source-scoring notes from public prose.
- For English pages, first translate the facts into natural Chinese notes, then write from the Chinese notes. Do not write from the English sentence order or source-page labels.
- If the user references an inaccessible thread, tweet, article, newsletter, or workflow, ask for pasted text or screenshots instead of inventing it.

### 2. Source And Ledger

Collect enough evidence before drafting:

- ordinary article: at least 2 high-quality sources;
- product, policy, report, lawsuit, funding, acquisition, release, benchmark, or pricing claim: at least 1 official or primary source;
- every item in `事实来源`: source name, date, URL when available.

If sources conflict, preserve the boundary only when it matters; otherwise remove the disputed claim.

### 3. Growth Lane And Angle

Choose the lane before writing:

- everyday-stakes headline: money, jobs, children, fraud, education, calls, devices, consumer rights, workplace anxiety, ordinary-person risk;
- tool tutorial: repeatable steps, checklist, mistakes, reusable template/keyword/command;
- super-symbol consequence: OpenAI, Claude, Google, Meta, xAI, Musk, chips, policy, major models, but only when consequence is concrete;
- report/research asset: evidence card, source visual, searchable/collectible finding.

Downgrade or drop pure personnel, org, financing, or niche B-end feature stories unless they clearly change a reader decision.

Compress the angle into one private sentence: `event + affected group + changed decision`.

Before drafting, create a private scorecard:

- reader demand and account fit;
- freshness and conflict/reversal;
- evidence density and source quality;
- emotional tension without panic bait;
- forward/save/search reason;
- political/platform/commercial risk.

Only move a topic into writing when the scorecard supports a concrete reader decision. Otherwise keep it in the material pool.

### 4. Title And Structure

- Generate title candidates in three lanes before choosing: fact-forward, conflict-forward, utility/decision-forward.
- For important articles, generate at least 6 candidates before choosing: high-click, safer-boundary, search-friendly,朋友圈转发, practical-decision, and cover-compatible versions.
- For AI/tech news, target 28-38 visible Chinese characters, with roughly 32 as the center.
- Use the XZY-style headline calibration privately: strong AI/tech headlines often follow `entity / verified number / just-happened signal + action or conflict + consequence / ranking / affected group`. Prefer a named model, company, product, person, price, date, order, funding, benchmark, lawsuit, affected scale, or official action when verified. As an internal reference, recent samples cluster around 32 visible Chinese characters, use numbers often, and frequently keep English model/company names; do not force these if the fact base is weak. Exclamation marks and commas may help rhythm, but use them only when the sourced fact has real tension; never add punctuation for noise.
- Prefer one verified number, date, model version, price, ranking, affected scale, or canonical English entity name when available. Never invent numbers.
- Use one natural rhythm separator, usually `，`, `：`, `？`, or `！`.
- Treat title formulas as private prompts only. Public titles cannot include the formula language itself, cannot over-promise with `必看`, `封神`, `炸裂`, `改命`, or panic-style urgency unless the sourced facts and platform risk review support the exact claim.
- First 120 Chinese characters should include actor, event, tension, and changed decision.
- Default article length: 1800-2300 Chinese characters, excluding source links and captions.
- Use numbered `01`, `02`, `03` sections with event-specific bold headings, not generic scaffolding.
- End on a concrete buying, job, learning, product, safety, workflow, or compliance decision.
- Add one article-specific interaction hook when appropriate. For 清新研究 WeChat drafts, append the ZeeLin footer at the very end only: one normal audit line, then the light-blue footer card from `references/xzy-layout-tokens.md`; if editor styling is unstable, render that entire footer area as one cropped footer screenshot/image. Do not use footer wording as title, lead, section, ordinary article image text, or proof language.

### 5. Visual Plan

Plan visuals before export. Minimum set:

1. event-related cover/hero image;
2. official/source screenshot or asset;
3. verified fact/data card;
4. timeline or mechanism diagram;
5. reader/workflow impact card or product/context image.

For research/report/education/data pieces, make the main deterministic support visual a research card, not a generic workflow chart.

Official/source visuals should have traceable filenames or alt text such as `official_source`, `官方配图`, or `官方来源截图`.

If X/Twitter comments or video material are requested:

- prefer official demo videos, public X posts from the company/founder/reporter, or source-page videos that can be linked or downloaded lawfully;
- use short paraphrases for social reactions unless direct quoting is essential and sourced;
- do not add anonymous "网友热议" or generic reaction cards.

### 6. Output

If the user requests local deliverables or does not specify draftbox upload, create or reuse `C:/Users/<current-user>/Desktop/YYYY-MM-DD公众号` using the current local date. Use one dated folder per day for batches.

If the user asks to save directly to the WeChat draftbox, prefer a temp staging folder and do not treat Markdown/DOCX/HTML/images as final deliverables. Clean them after verified draftbox success.

For Word/DOCX:

- use Microsoft YaHei or another readable Chinese font;
- include 5+ visuals and one official/source visual;
- include unnumbered `事实来源`.

For xiaohu WeChat HTML:

1. Run punctuation repair:
   `python C:/Users/76518/.codex/skills/xiaohu-wechat-format/scripts/zh_punctuation_fix.py "文章标题.md" --write`
2. Run the xiaohu formatter, normally with `--theme newspaper --font-size 16` unless the user asks otherwise.
3. Verify visible and hidden/copy HTML body prose uses `font-size:16px`; add `text-indent:2em` to ordinary body paragraphs by default, while keeping headings, lead boxes, lists, captions, sources, cards, tables, and footer blocks unindented.

## QA

Before delivery or draftbox upload, run:

```bash
python C:/Users/76518/.codex/skills/wechat-article-proofreader/scripts/check_public_article.py "文章标题.md" --expect-sources
python C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/scripts/check_xzy_article.py "文章标题.md"
python C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/scripts/check_ai_flavor.py "文章标题.md" --rules C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/references/ai_flavor_rules.json --report "ai_flavor_report.md" --prompt "ai_flavor_prompt.txt" --json "ai_flavor_result.json"
python C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/scripts/anti_ai_layered_check.py "文章标题.md" --rules C:/Users/76518/.codex/skills/Zeelin-WeChat-layout-skill/references/anti_ai_layered_rules.json --report "anti_ai_layered_report.md" --prompt "anti_ai_layered_prompt.txt" --json "anti_ai_layered_result.json"
```

Then complete the manual gates in `references/zeelin-production-qa.md`: editorial growth pass, fact pass, political/platform bottom-line pass, AI-writing-trace pass, semi-automatic anti-AI marker review from `references/anti_ai_layered_method.md`, anti-AI semantic pass from `references/ai_flavor_method.md`, internal-instruction leak check, image relevance, official/source visual, cover causality, batch novelty when applicable, Word/HTML parity, and draftbox cleanup.

If any gate fails, fix and rerun. Do not call a draft finished because it is close enough.

## Packaging

When the user asks to save, upload, or publish this skill:

- package only `SKILL.md`, `references/`, `scripts/`, and intentional agent config files;
- exclude generated articles, Desktop outputs, browser caches, screenshots, imagegen outputs, temp staging folders, and `__pycache__/`;
- commit or push only after the user asks and a git remote/login is available.

## Final Response

Return the final file/folder path, whether official/source visuals are included, QA result, cleanup status for draftbox work, and GitHub push status or exact blocker when relevant.

# Zeelin 微信公号视觉 Tokens

Use these defaults when creating Word/DOCX and WeChat HTML outputs.

## Page And Body

- Page: A4 portrait for Word.
- Margins: top/bottom 0.66-0.75 in, left/right 0.70-0.78 in.
- Body font: Microsoft YaHei.
- Body size: 11-12.5 pt.
- Body line spacing: 1.28-1.35.
- Body color: `#1F2933`.
- WeChat HTML body paragraphs should use `text-indent:2em` when the user asks for首行缩进.
- WeChat HTML body prose font size: `16px` exactly. Captions, metadata, footnotes, source notes, and small UI labels may be smaller.

## File Naming

- Default output folder: when no explicit folder is provided, create `C:\Users\<current-user>\Desktop\YYYY-MM-DD公众号` using the current local date.
- Batch articles and same-day follow-up articles share the same dated Desktop folder; support assets may live in article subfolders.
- Do not create multiple same-date Desktop folders for different topics or batches unless the user explicitly asks for separate folders.
- Main publishable files must use the final H1 title as the filename stem.
- Required pattern: `文章标题.md`, `文章标题.docx`, and `文章标题.html`.
- Sanitize only Windows-illegal characters (`<>:"/\|?*`) and trailing spaces or periods.
- Do not deliver main files named `article.md`, `article.docx`, `draft.docx`, `output.docx`, or other generic names.


## High-Spread Title Cues

- Front-load one recognizable entity, product, person, or number.
- Prefer concrete verbs such as 发布, 推出, 接入, 付费, 融资, 上市, 登顶, 跑通, 曝光, 实测, 改写.
- One title should usually answer: who moved, what changed, why it matters.
- Do not use house-style labels from other accounts.

## Title Engineering

- Target final title length: 28-38 visible characters; 32 is the ideal center for AI tech news.
- Strong title rhythm usually uses one separator such as Chinese exclamation, comma, colon, or question mark; prefer colon or comma when the event has a clear collision.
- Prefer a verified number when available, but never fabricate one.
- Preserve canonical English model/company/product names when they carry recognition or search value.
- Default structure: `entity / number / fresh timing` + `action/conflict` + `consequence/ranking/concrete affected group`.
- Avoid vague public labels; use concrete people or roles instead.

## Title Block

- Metadata: 9.5-10 pt, muted gray or brand green.
- Title: 22-28 pt, bold, `#0B1220`.
- Subtitle: 12.5-14 pt, `#52606D`.
- First image must be light or light-framed, never a dark full-screen image.

## Official Source Visual

Every article needs at least one official/source visual.

Acceptable:

- official webpage screenshot;
- company blog product image;
- regulator or research report screenshot;
- product page visual;
- official press asset;
- source document excerpt.

Implementation:

- Save as `images/official_source.png` where possible.
- Markdown alt text should include `官方配图` or `官方来源截图`.
- Preserve enough page/source identity to make the image traceable.
- Do not use full article screenshots or large copyrighted reproductions.
- If the official page is dark, place it after the light hero or wrap it in a light frame.

## Lead Box
- Lead block must immediately follow the H1 title in Markdown; no subtitle, metadata, image, or body text may sit between title and lead.

- Fill: near-black `#111827`.
- Text: white, 11-12.5 pt.
- Content: 2-3 lines only.
- No process wording.

## Section Headings

- Format: bold `01 标题`; Markdown uses `## **01 标题**`, HTML/DOCX uses equivalent bold styling.
- Number/title: dark blue or black, bold. Never leave section subheadings in normal weight.
- Heading must name a concrete event, actor, product, conflict, or consequence.
- Do not use generic scaffolding headings.

## Data Cards

- Use 3 cards in one row for verified facts or contrasts.
- Fill: `#F2F7FF`, `#FFFFFF`, or a light theme color.
- Border: `#D9E2EC`.
- Card text must be sourced and short.
- Do not use card labels such as `素材卡`, `影响卡`, or `配图建议`.

## Research Cards

Use `research-card-visual-standard.md` for studies, education, reports, scores, distributions, before/after data, or user-provided high-performing research-card examples.

- Canvas: 1080 px wide; prefer 1350-1700 px high for long cards.
- Style: warm paper background, large black thesis title, muted rose/sage/blue data colors, visible source line.
- Content: one evidence chart, distribution, before/after comparison, or key-number block; not a generic workflow.
- Text and charts must be deterministic, not generated as bitmap text.
- Mobile QA: readable at 375 px wide, no right-edge clipping, no long URLs inside the public body.

## Diagrams

- Use separate cards/columns for timelines and mechanism maps.
- Arrows must stay in gutters or lanes and must not overlap text.
- If text is dense, remove arrows or use numbered steps instead.
- Public image captions may be omitted. Do not caption images with diagram-role labels, production notes, QA wording, or audience labels such as `链路图`, `判断图`, `原创信息图`, `核心事实`, or `读者`.

## Images

- Total visuals: at least 5 per publishable article.
- Use official/source visual + deterministic data card + timeline/mechanism card + reader/workflow card + hero/context image.
- For research/report/education/data articles, the deterministic data card should become a research card unless another sourced chart is stronger.
- Do not use irrelevant decorative images.
- Do not ask image generation to render dense Chinese text.

## Source Section

- Add one visible blank line or spacing block before the `事实来源` heading.
- Heading: `事实来源`.
- No numbering before source heading.
- Source entries include source name, date, and URL when available.

## ZeeLin Footer Card

For 清新研究 WeChat drafts, the tail must use this structure:

1. Add one blank line after the article/source section.
2. Add this normal paragraph outside the card:

```html
<p style="margin:24px 0 18px;font-size:16px;line-height:1.8;color:#111827;">本文由ZeeLin生成，人工审核发布。</p>
```

3. Put all product and follow-up copy inside one light-blue card. Use this inline HTML for Markdown/HTML outputs:

```html
<section class="zeelin-footer-card" style="margin:0 0 8px;padding:24px 22px;background:#EEF6FF;border:1px solid #BFD7FF;border-radius:6px;box-sizing:border-box;color:#1F2933;font-size:16px;line-height:1.85;">
  <p style="margin:0 0 16px;font-weight:700;color:#0B3B75;">ZeeLin自进化AI框架测试版已更新至0.1.2版本</p>
  <p style="margin:0 0 18px;">支持Windows和MacOS双平台。无论你是独立开发者、产品经理、内容创作者、企事业单位人员，还是团队管理者，都可以在ZeeLin中找到适合自己的AI工作方式。</p>
  <p style="margin:0 0 10px;text-align:center;">立即体验ZeeLin</p>
  <p style="margin:0 0 10px;text-align:center;">请用浏览器打开网址，一键安装：</p>
  <p style="margin:0 0 18px;text-align:center;word-break:break-all;"><a href="https://www.zeelin.cn/#/zeelin" style="color:#1A73E8;text-decoration:none;">https://www.zeelin.cn/#/zeelin</a></p>
  <p style="margin:0 0 10px;text-align:center;">操作手册：</p>
  <p style="margin:0 0 22px;text-align:center;word-break:break-all;"><a href="https://my.feishu.cn/wiki/KsGNwPkO5ijuuFknJJ5cFCubnRJ?from=from_copylink" style="color:#1A73E8;text-decoration:none;">https://my.feishu.cn/wiki/KsGNwPkO5ijuuFknJJ5cFCubnRJ?from=from_copylink</a></p>
  <hr style="border:0;border-top:1px solid #C9DDF6;margin:0 0 20px;">
  <p style="margin:0;">想看更多AI领域的深度内容，记得关注「清新研究」公众号和视频号。这里会持续更新前沿AI深度研究报告，也会分享AI音乐、AI视频、AI产品等方向的精彩洞察，干货不断，不要错过。</p>
</section>
```

Rules:

- Do not output the ZeeLin product copy as loose ordinary paragraphs.
- If WeChat editor styling makes line-height, borders, or card spacing unstable, render the whole footer area as one cropped footer screenshot/image at the article tail.
- Do not put the footer card in covers or ordinary article images; the only allowed image version is the dedicated final footer screenshot/image.
- Do not use dark backgrounds for the footer.
- If using a footer screenshot/image, crop tightly around the blue card area plus the audit line. No large blank canvas, no browser chrome, no editor UI, no unrelated text.
- Do not use version `0.1.1` in new drafts unless the user explicitly changes the version back.
- For DOCX, reproduce the same visual structure: one normal audit paragraph, then a light-blue bordered box with the same text and centered links.

## Public Text Bans

The full banned-expression list lives in `anti_ai_layered_rules.json` (machine-executable, scanned by `scripts/anti_ai_layered_check.py`) with rationale in `banned-expressions-ledger.md`. Do not re-list phrases here; run the checker instead.

Layout-specific reminders that the checker cannot see inside rendered images:

- No production labels (`素材卡`, `配图1`, `链路图`, diagram-role or audience labels) in captions, alt text, or image pixels.
- No QA/process words (`facts checked`, `已核查`, `draft`, `cover`) anywhere a reader can see.
- Standalone `sq` is always written `skill` (checked by `scripts/check_xzy_article.py`).

# Markdown Input Format Reference

ZeeLinImage2PPT reads standard Markdown with a few conventions for how the structure maps to slides.

## Frontmatter

YAML frontmatter at the top of the file is optional but recommended:

```yaml
---
title: Report Title       # Used as cover title; falls back to first H1
subtitle: A short tagline
author: Your Name
date: April 2026
---
```

## Headings

| Heading | Maps to |
|---------|---------|
| `# H1` | Document title (only the first H1 is used; the rest are ignored) |
| `## H2` | Top-level section — generates a section divider + content slide(s) |
| `### H3` | Subsection — handled within parent section's content; sometimes triggers two-column layout |
| `#### H4+` | Treated as plain content text |

## Special section headings

These headings get special-purpose layouts:

- **Executive summary**: `## Executive Summary`, `## Key Takeaways`, `## TL;DR`, `## 核心要点`, `## 摘要`, `## 关键发现`, `## 执行摘要`
- **Conclusion**: `## Conclusion`, `## Summary`, `## 结论`, `## 总结`, `## 建议` (exact match — `## 政策建议` is treated as regular content)
- **References**: `## References`, `## Bibliography`, `## Citations`, `## 参考文献`, `## 引用`

## Inline emphasis

| Markdown | Rendered as |
|----------|-------------|
| `**bold text**` | Bold (in primary-dark color, for emphasis) |
| `*italic text*` | Italic |
| `` `code` `` | Plain text (no special styling in v0.1) |

## Layout heuristics

ZeeLinImage2PPT decides which layout to use based on content patterns:

### Stats layout

Triggered when a section contains a bullet list of 2-6 items, most of which contain a strong stat (`78%`, `$2.4B`, `3x`, `2.5 亿`).

Example:
```markdown
## Market Snapshot
- **70%** of users report X
- $2.4B raised in 2025
- 3.2x growth YoY
```

### Process flow

Triggered when a section's first list is **ordered** (numbered) with 3-7 items, average item length under 120 characters.

Example:
```markdown
## Implementation Steps
1. Discovery and assessment
2. Design and architecture
3. Build and test
4. Deploy and monitor
```

### Two-column comparison

Triggered when a section has exactly 2 H3 subsections of similar length.

Example:
```markdown
## Pros and Cons

### Pros
Lorem ipsum dolor sit amet.
- Point 1
- Point 2

### Cons
Sed ut perspiciatis unde.
- Point A
- Point B
```

### Quote / pull-quote

Triggered when a section contains only a blockquote (no other content blocks).

Example:
```markdown
## Key Insight

> "The most reliable indicator of future performance is past performance, except when it isn't."
```

### Table

Triggered automatically when a markdown table is encountered.

Example:
```markdown
| Region | Revenue | Growth |
|--------|---------|--------|
| North  | $12M    | +14%   |
| South  | $8M     | +22%   |
```

## What gets skipped

- HTML tags inside markdown — passed through as plain text
- Code blocks (` ``` `) in `content` layout — skipped (intended for v0.3 `teaching_deck`)
- Image references (`![alt](url)`) — recognized but not rendered in v0.1 (planned v0.2)
- Footnotes (`[^1]`) — extracted but not displayed inline; appear in references slide

## Tips

1. **Use H2 generously**. Each `## Section` becomes a section divider + content. If you have 6 sections, you'll get a deck with clear chapter breaks.
2. **Keep paragraphs under ~700 characters**. Longer sections will split across multiple slides.
3. **Use frontmatter for cover metadata**. It's the cleanest way to set the cover title/subtitle/author.
4. **Bold sparingly**. `**bold**` is rendered in a strong accent color — overuse defeats the point.
5. **Citations as numbered list**. `## References` followed by `- [1] ...` works perfectly.

## Coming in v0.2

- `## Note: image_prompt: ...` directives to auto-generate slide-specific images
- `## Note: skip` to omit a section from the deck
- `<!-- gezhi-layout: stats -->` HTML comments to override layout decisions

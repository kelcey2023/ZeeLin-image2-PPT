# ZeeLin-image2-PPT

> 把 markdown 报告变成清华学术风的研究 PPT，封面 / 章节扉页 / 原创概念页用 gpt-image-2 自动配图。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## 它是什么

ZeeLin-image2-PPT 是一个 markdown → PPTX 工具。它和市面上工具（Gamma / Tome / ChatGPT 生 PPT）的差异化在两点：

1. **专门优化"沈阳团队学术 + 产业汇报型"风格** —— 白底黑字 + 蓝色重要内容 + 红色核心定律 + 微软雅黑/思源黑体 + 模块化版式。学生、老师、职场人、学者都能用的简约通用风。
2. **真接通 gpt-image-2 自动配图** —— 封面、章节扉页、原创概念页通过 BananaRouter API 调用 gpt-image-2，生成黑色实心剪影 + 钴蓝节点网络 + 红色焦点高亮的现代极简编辑插画。一张图 ¥0.04，13-15 张全套不到 ¥1。

输出标准 .pptx，可在 PowerPoint / Keynote / WPS 直接编辑。

## 效果预览

`examples/shenyang_2026/output.pptx` 是一个完整的 39 页 demo（基于沈阳团队 2026 年 4 月公开报道整理）。封面、各章节扉页、原创概念页都有 AI 配图，风格统一对标 NYT op-ed 编辑插画。

## 30 秒上手

```bash
git clone https://github.com/aggah/ZeeLin-image2-PPT
cd ZeeLin-image2-PPT
pip install -e .

# 配置 gpt-image-2 API key（用于生成配图）
cp .env.example .env
# 编辑 .env，填入 GEZHI_IMAGE_API_KEY

# 生成 PPT
im2ppt generate -i your_research.md -t tsinghua_academic -o deck.pptx
```

不想用配图时，把 `.env` 里 `GEZHI_GENERATE_IMAGES=0` 即可生成纯文字版。

## 8 大版式

每个 H2 章节通过 HTML 注释指定版式：

```markdown
## 章节标题
<!-- layout: pyramid -->
- 顶层
- 中间层
- 基础层
```

| Hint | 用途 | 示例 |
|------|------|------|
| `<!-- concept -->` | 原创概念 hero 页（红框公式 + 4 个要点 + 配图） | "人机隔离" / "检验比生成更重要" |
| `<!-- layout: chapter -->` | 章节扉页（大红数字 + 标题 + 配图） | 第一章 · 理论基座 |
| `<!-- layout: pyramid -->` | 金字塔架构（4 层堆叠） | AI 能力四层结构 |
| `<!-- layout: timeline -->` | 时间线 / 流程（3-7 步） | 六阶段研究链 |
| `<!-- layout: split -->` | 双栏对比（左蓝右红） | 一人公司 vs 零人公司 |
| `<!-- layout: matrix -->` | 矩阵网格（2×2 或 2×3） | 四大颠覆判断 |
| `<!-- layout: flywheel -->` | 飞轮 / 循环（中心 + 6 节点） | RSI 自我递归进化 |
| `<!-- layout: dashboard -->` | 数据仪表盘（4 个大数字） | 性能突破对比 |
| `<!-- layout: quote -->` | 金句页（黑字红色强调） | 维特根斯坦的启示 |
| `<!-- layout: closing -->` | 封底 | 结语 |

## 设计原则

- **白底黑字**：纯白背景，不加米色 / 渐变 / 装饰条
- **三色调**：黑（标题正文）+ 蓝 #1E40AF（重要内容）+ 红 #C8102E（核心定律 / 视觉锚点）
- **统一字号**：封面 44pt / 章节 36pt / 内容标题 28pt（全局一致）/ 正文 18pt / 页脚 12pt
- **模块化**：一页一个核心观点，行间距宽松，留白充足
- **反"AI slop"**：不加标题下划线、不加装饰彩条、不加粗体堆砌

## CLI

```bash
im2ppt list-templates              # 查看可用模板
im2ppt check-config                # 检查 API key 是否配置
im2ppt generate -i in.md -o out.pptx -t tsinghua_academic
```

## 技术栈

- python-pptx — PPTX 原生形状渲染（无 LibreOffice 依赖）
- BananaRouter gpt-image-2 — AI 配图，OpenAI 兼容协议
- click + rich — CLI 体验
- markdown-it-py — markdown AST 解析

## 路线图

- [x] **v0.1** — `tsinghua_academic` 模板 + 9 大版式 + gpt-image-2 集成
- [ ] v0.2 — OCR 配图核验（确保 prompt 中的 NO TEXT 强约束生效）
- [ ] v0.3 — 内置 ZeeLin DeSearch 调用（主题 → 深度报告 → PPT 一条龙）
- [ ] v0.4 — 更多模板：`teaching_deck`（科普向）/ `grant_proposal`（基金本子）

## 致谢

- 灵感来自 [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master)
- 设计参考清华大学新媒沈阳团队的学术汇报风格

## License

MIT — 见 [LICENSE](LICENSE)

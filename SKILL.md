---
name: talk-deck
description: 'Build or revise technical talk slides (PPT/pptx/幻灯片/演示文稿/讲稿配图) in the dark AMD template with python-pptx: deck_kit helpers for cards, tables, pipelines, timelines, native charts, decorative bands; draw diagrams (native shapes, SVG to PNG, charts); find and place web images (amd.com DAM, VS Code docs, arXiv CC BY) with captions; render to PNG in a container and inspect every changed slide. Use when making a new deck, adding or redesigning slides, drawing a slide diagram, laying out a page, or finding pictures for slides.'
argument-hint: '要做的页 / 要改的 deck 路径'
---

# Talk Deck（深色 AMD 模板技术分享）

把一场技术分享做成“一页一个观点、页面短、备注全、数字可追溯”的 pptx。全部由 Python 脚本生成，**不手改 pptx**。

## 资源
- [deck_kit.py](./scripts/deck_kit.py)：模板、配色、网格常量和全部绘图 / 排版函数。
- [render.sh](./scripts/render.sh)：容器里 pptx → PDF → PNG（LibreOffice + Noto CJK）。
- [find_images.py](./scripts/find_images.py)：列出 / 下载网页上的图片。
- [example_deck.py](./assets/example_deck.py)：每种页面类型各一页的最小示例，新 deck 从它复制。
- 样式规范 [style.md](./references/style.md) · 画图 [diagrams.md](./references/diagrams.md) · 找图 [images.md](./references/images.md)。

## 流程

### 0. 先问用哪个模板（每次新建 deck 都问，不要沿用默认）
- 用提问工具问用户：“这次用哪个 PPT 模板？请给出模板文件位置（.pptx 绝对路径）”，留自由输入框。
  - 改已有 deck 时：先读脚本里已写的模板路径，问用户“沿用 <路径>？”是 / 否 + 自由输入。
- 拿到路径后先检查：文件存在、是 .pptx；再列出版式：
  ```bash
  python3 ~/.agents/skills/talk-deck/scripts/deck_kit.py --layouts <模板路径>
  ```
- 把路径写进生成脚本（`TEMPLATE_PATH = "<路径>"`，`prs = new_deck(TEMPLATE_PATH)`），之后不再问。
- deck_kit 的版式编号按 AMD 深色模板设定（封面 0、内容 7、章节 26、结束 30）。用户给的是别的模板时，按 `--layouts` 输出重设
  `deck_kit.L_COVER / L_CONTENT / L_DIVIDER / L_END`；底色不是黑色时，还要跟用户确认是否调整配色常量（`WHITE`、`BODY` 等在浅底上不可读）。
- 渲染第一页内容页给用户看一眼，确认模板效果后再批量做页。

### 1. 先定故事，再做页
- 先写大纲（每页：标题结论句 + 页面要素 + 证据来源），和用户对齐后再写代码。
- 叙事要有严谨的因果递进（起承转合），用干净的工程语言：不堆抽象术语 / 公式，也不口语化讲故事。
- 自造的词第一次出现时用大白话定义。

### 2. 建脚本
```
<deck>/ppt/build_deck.py   # 从 example_deck.py 复制，填入第 0 步拿到的 TEMPLATE_PATH
<deck>/ppt/img/            # 图片 + SVG 源
<deck>/ppt/data/           # 图表数据（csv/json）
```
- 开头 `sys.path.insert(0, os.path.expanduser("~/.agents/skills/talk-deck/scripts"))`，`import deck_kit; from deck_kit import *`，并设 `deck_kit.IMG = Path(__file__).parent / "img"`。
- `OUT` 文件名带版本号 `_vN.pptx`。**每次较大改动都把 N 加 1**，旧版保留。
- 每页一个函数或一段；`notes=` 写论证、数字来源、口径、红线（例如“不讲某指令的具体位置”）。

### 3. 做页
- 按 [style.md](./references/style.md) 的网格和字号；页面类型速查见该文件末尾。
- 示意图按 [diagrams.md](./references/diagrams.md)：原生形状 > SVG → PNG > 原生图表。
- 配图按 [images.md](./references/images.md)：先查许可，再下载，必须写 caption。

### 4. 改已有 deck
1. 先备份：`cp build_deck.py /tmp/build_deck.bakNN`。
2. 改动用精确替换（替换工具，或 Python `assert s.count(old) == 1` 后再 `replace`），不要整段重写。
3. 把 `OUT` 版本号加 1。

### 5. 渲染并逐页检查（不可省）
```bash
python3 build_deck.py
~/.agents/skills/talk-deck/scripts/render.sh <deck>/..._vN.pptx 12 14   # 只渲染改动的页
```
- 用 `view_image` 看每一张改过的页：文字溢出、压到页脚 / logo、箭头方向、颜色可读性。
- 溢出修法顺序：删字 / 合并一行 → 加高容器 → 最后才缩字号。
- 定稿后整本渲染一次，把 PDF 复制到 deck 目录。

### 6. 交付回复
简短说明：改了哪几页（页码）、版本号、文件路径；列出页面上任何未核实或示意的内容。

## 规则
- 数字只取自实测记录 / 原始数据；示意比例必须在页面写“示意图，数字为虚构”；不确定的写“待核对”。
- 客户数据、客户输入不进对外材料；专利未提交的细节只放红线提醒，不上页面。
- 远程 SSH 工作区：文件工具用 `vscode-remote://ssh-remote%2B<别名>/<绝对路径>`。
- `slide()` 的 `DECOR` 按标题前缀匹配，同一标题只能命中一条（有断言）；改标题时同步改 `DECOR`。
- 模板左上角的分级标签（如 “Public”）来自母版，对内材料确认是否需要改成内部分级。
- LibreOffice 渲染和 PowerPoint 字体度量略有差异：文字离容器边缘留 ≥ 0.1 英寸余量。

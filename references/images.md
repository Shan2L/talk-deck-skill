# 网上找图并放进幻灯片

## 来源与许可（先看许可，再下载）
| 来源 | 用途 | 许可 / 规则 | caption 写法 |
|---|---|---|---|
| amd.com 官方页面（`/content/dam/amd/...`） | 装饰横幅、硬件照片、背景 | AMD 官方素材，内部 / 对外 AMD 材料可用 | 装饰条不写；产品图写“图：amd.com” |
| VS Code 文档（code.visualstudio.com/docs） | 产品截图、流程图 | CC BY 3.0（vscode-docs 仓库） | “VS Code 文档 · © Microsoft, CC BY 3.0” |
| arXiv 论文图 | 方法示意 | 看论文页面的 license：CC BY 4.0 可用；默认 arXiv license 不可直接复用 → 自己重画 | “图：作者, 标题, 会议年份 · CC BY 4.0” |
| Epoch AI 等数据集 | 图表数据 | CC BY 4.0 | “数据：Epoch AI, …（CC BY 4.0）” |
| 其他网站 / 新闻图 | — | 默认不用；需要时重画成原生形状 | — |

规则：
- 客户数据、客户输入画面不进对外材料。
- 图里有第三方 logo / 水印时不用。
- 每张非 AMD 图都要有 caption（出处 + 许可）。

## 找图步骤
1. 找到目标页面（AMD 产品 / 解决方案页、文档页、论文 HTML 页）。
2. 列出页面上的图片地址：
   ```bash
   python3 ~/.agents/skills/talk-deck/scripts/find_images.py https://www.amd.com/en/products/software/rocm.html --grep hero
   ```
   AMD 页面的图在 `/content/dam/amd/en/images/...`；`.../jcr:content/renditions/*-m.jpg` 是缩小版，脚本只列原图。
3. 下载到 deck 的 `img/`：加 `--download img/`，或 `curl -sLo img/<名字> <url>`。保留原文件名（AMD 资产编号前缀便于回溯）。
4. 检查尺寸：横幅宽 ≥ 1600 px；截图放大后文字要能读。
5. 在 `notes` 或 `img/SOURCES.md` 记下原始 URL 和许可。

## 放进页面
- **内容图**：`picture(s, name, x, y, w, panel=None, pad=0)`，按宽度等比缩放，返回底边 y，下一行接 `caption(s, x, yb + 0.08, w, "...")`。
  浅色截图 / 论文图加白底：`panel=WHITE, pad=0.12~0.25`。
- **装饰横幅**：`band(s, name, y, h, focus=0.5)` 裁成固定高度的横条；`focus` 控制垂直裁剪中心（0 顶部，1 底部）。
  批量配置用 `DECOR.append((标题前缀, 图片, y, h, focus))`，`slide()` 按标题前缀自动加。只给下方有 ≥ 0.8 英寸空白的页加。
- 先设 `deck_kit.IMG = Path("<deck>/img")`（模块变量，`from deck_kit import *` 之后要通过 `deck_kit.` 赋值）。

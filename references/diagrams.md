# 画图：三种方式，按优先级选

## 1. 原生形状（首选）
用 `rect / text / arrow / tl_block / card` 直接在幻灯片上画。可在 PowerPoint 里改字改色，字体与正文一致。

适合：流程、时间线、泳道、网格表、对比、层级结构。

### 常用配方
- **时间线 / 泳道**：横轴把 t∈[0,10] 映射到宽度 `tw`：`tl_block(s, t0, t1, y, h, fill, label, tx0, tw, fg, size)`。
  左侧 1.5 英寸写泳道名，每条泳道高 0.55、间距 0.25；下方加一条“归因条”或图例。
- **流水线网格**：行 = 阶段，列 = 轮次；单元格颜色 = 数据块编号；白边框跟踪同一块走对角线；红色竖线标同步点。
  例：GPU kernel 的“读显存 → 写共享内存 → 计算”三级流水，行 = 三站，列 = 轮次。
- **多卡 / 多 rank 匹配**：每个 rank 两条泳道（计算 / 通信），用虚线把匹配的通信连起来，块内写“等待 140 + 传输 120 µs”。
- **前后对比**：左右两卡 + 中间金色箭头，左卡 `color=HAIR` 表示“之前”。
- **层级下钻**：竖排 5 个窄条，从宽到窄，右侧写每层回答的问题。

### 要点
- 先在纸面上定坐标：标签列宽、单元格宽 = `(W0 - 标签列) / 列数`，所有坐标由这几个量算出，不要手填散落常数。
- 色块上的文字用 WHITE；浅色块（GOLD、ORANGE）上用 BLACK。
- 标签超过 2 行就缩短文字，不要缩字号到 10 以下。
- 示意比例 ≠ 实测比例：有实测数据就用实测（从 trace / JSON 读出来画），没有就在页面写“示意”。

## 2. SVG → PNG（复杂图）
形状太多（>150 个）、需要精确像素对齐或曲线时，手写 SVG（Python 生成字符串），再在渲染容器里转 PNG：

```bash
docker run --rm --network host --user $(id -u):$(id -g) -v "$PWD/img":/w slide-render:24.04 \
  sh -c 'cd /w && soffice --headless -env:UserInstallation=file:///w/.lo --convert-to png diagram.svg'
```

- SVG 根元素写 `font-family="Noto Sans CJK SC, sans-serif"`（容器里有该字体）。
- 深色页面用黑底版本（`*_dark.svg`），浅色文档另出一版。
- SVG 源文件和 PNG 一起放进 `img/`，改图改 SVG。
- 插入：`picture(s, "diagram_dark.png", X0, 1.85, W0)`。

## 3. 原生图表（数据图）
数据可视化用 python-pptx 原生 chart，PowerPoint 里能改数：
- 占比：`share_chart(s, x, y, w, h, cats, [(名称, 值列表, 颜色)])`（100% 堆叠条形）。
- 趋势：`trend_chart(...)`（对数纵轴 XY 折线）；多系列时对 `XyChartData` 多次 `add_series`，每条系列单独设色。
- 坐标轴统一用 `_axis_style`（灰色刻度、深灰网格线）。
- 数据放 `data/*.csv|json`，脚本读入，不在代码里手抄数字。

## 自检
每改一页都渲染该页并看图（`render.sh deck.pptx 12 12` → `view_image`）：
- 文字是否溢出卡片 / 底框（最常见：卡片 `h` 不够或正文换行）；
- 是否压到页脚 6.45 以下或 AMD logo 区（右下）；
- 箭头是否指对；色块文字是否可读。
溢出优先**删字 / 合并成一行**，其次加高容器，最后才缩字号。

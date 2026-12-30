---
name: 科研可视化工具
description: 美赛（MCM/ICM）Python 出版级英文科研绘图工具。覆盖选图决策、统一 SCI/Nature 样式、流程图绘制、布局程序自检、矢量 PDF/SVG + 300 DPI PNG 导出与目视检查。
---

# 科研可视化工具（MCM/ICM · Python）

## 路径

- 本目录为 `<SKILL_ROOT>/tools/figure/`，只读。
- Python 导入方式：
  ```python
  import os, sys
  sys.path.insert(0, os.path.join(SKILL_ROOT, "tools", "figure", "scripts"))
  from setup_style import setup_style
  from export_figure import export_figure
  from visual_qa import audit_layout, render_preview
  ```

## 美赛绘图核心原则

1. **高信息密度 2D 图优先**：优先使用热力图、带置信带的折线图、哑铃图、小提琴/箱线图、Pareto 前沿、网络拓扑图与多面板组合；**禁用**失真 3D 图、`rainbow`/`jet` 色图、饼图和遮挡数据的逐点大标记。
2. **全英文出版规范**：调用 `setup_style(journal='nature', lang='en')`，直接以最终论文尺寸（英寸 `figsize`）出图；坐标轴、图例、色标均使用规范英文与单位，**严禁出现中文或代码变量名**（如 `raw_q1`、`df_col`）。
3. **色盲友好与冗余编码**：使用 Okabe-Ito / `colorblind` 色板，并配合线型/标记差异；误差棒与阴影必须在图注说明口径（SD / SEM / 95% CI 与样本量 `n`）。
4. **图型多样且服务叙事**：全文建议 **1 幅总体建模流程图**（`fig_workflow`）+ **6–10 幅覆盖各子问题与敏感性分析的核心 2D 图**，图型种类 ≥ 3 种；每个面板回答一个明确问题，不重复展示相同数据。

## 快速工作流

1. **选图**：先写清本图要证明的一句话结论，查 `references/chart-types/chart_selection.md` 匹配图型（画总体流程图查 `references/chart-types/flowchart.md`）。
2. **配样式与绘制**：
   ```python
   setup_style(journal="nature", lang="en")
   # 按 references/api-templates/plot_recipes.md 的配方绘制
   ```
3. **导出矢量 PDF + 高清 PNG**：
   ```python
   export_figure(
       fig,
       basename="figures/fig_q1_stability",
       formats=["pdf", "png"],   # LaTeX 直接插矢量 PDF；PNG 供 read_file 目视检查
       size_inches=(6.5, 3.8),
       dpi=300,
       grayscale_preview=False,
   )
   ```
4. **程序与目视双检**：
   - 运行 `audit_layout(fig)` 或 `python3 "<SKILL_ROOT>/tools/figure/scripts/check_figure.py" "<PROJECT_ROOT>/figures" --strict` 检查 DPI、尺寸与布局。
   - **必须用 `read_file` 打开最终 PNG**，对照 `references/quality/visual_review.md` 检查裁切、遮挡、文字重叠与数值清晰度；有问题回到绘图代码修正并重跑。

## 常见绘图误区（主动拦截）

完整清单见 `references/design/viz_pitfalls.md`：

| 误区 | 替代方案 |
|---|---|
| `n < 10`/组 画均值柱状图 | 箱线图 + 散点（stripplot） |
| 3D 柱状图 / 3D 饼图 / 饼图占比 | 2D 排序横向柱状图或热力图 |
| 双 Y 轴强行叠加无关变量 | 上下双子图共享 X 轴 |
| 分类 X 轴用折线连接均值 | 点图 / 误差区间图 / 分组柱图 |
| `rainbow` / `jet` 色图 | `viridis` / `cividis` / `RdBu_r` |

## 按需查阅参考文档

| 文档 | 何时读 |
|---|---|
| `references/chart-types/chart_selection.md` | 选图不确定或需要按论证意图选图型 |
| `references/chart-types/flowchart.md` | 绘制总体建模流程图 `fig_workflow` |
| `references/api-templates/plot_recipes.md` | 各类常用科研图的可复制 Python 代码配方 |
| `references/design/viz_pitfalls.md` | 避坑清单（配色、坐标轴、误差棒、图例） |
| `references/quality/visual_review.md` | 出图后用 `read_file` 目视检查时的核对项 |

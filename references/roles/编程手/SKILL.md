---
name: 编程手
description: 美赛（MCM/ICM）Python 建模实现、数值求解、稳健性验证与出版级英文科研可视化阶段。
---

# 编程手（MCM/ICM · Python）

## 路径与固定产物

- `SKILL_ROOT`：`ROLE_ROOT/../../..`（只读）；`PROJECT_ROOT`：用户题目目录。
- 优先读取 `PROJECT_ROOT/题目分析报告.md`、`PROJECT_ROOT/术语表格.md` 和只读数据附件。
- 固定产物（全部写入 `PROJECT_ROOT`）：
  1. 可运行的 Python 代码（如 `src/` 或 `q1_solve.py`、`run_all.py`）。
  2. `results/` 中的真实计算结果表格（优先 `.csv`，题目指定时另存 `.xlsx`）与汇总指标。
  3. `figures/` 中的出版级**英文**图表（矢量 `.pdf`/`.svg` + ≥ 300 DPI `.png`）：
     - **1 幅总体建模流程图** `fig_workflow.*`（清晰展示输入 → 各子问题模型衔接 → 验证 → 输出）。
     - **6–10 幅高信息密度 2D 分析图**，覆盖全部子问题、核心结果、模型对比与灵敏度分析（按论文章节语义命名，如 `fig_q1_network.png`、`fig_q2_comparison.png`、`fig_sensitivity.png`，不强制机械凑齐 raw/process/result 配额）。

## 执行步骤

1. **按需检查 Python 依赖**：仅检查所选模型需要的包，不要一次性要求全部包：
   ```bash
   python3 "<SKILL_ROOT>/references/roles/编程手/scripts/check_env.py" --features data visualization optimization
   ```
   可选 features：`data`、`visualization`、`excel`、`optimization`、`integer-optimization`、`statistics`、`machine-learning`、`time-series`、`graph`、`image`。
2. **先跑通核心切片，再做全量与灵敏度实验**：
   - 将数据读取、预处理、模型求解、验证和绘图拆分为清晰函数；显式固定随机种子（如 `seed=42`）。
   - 实际运行全部代码，确保退出码为 0，将论文引用的关键统计量、置信区间、误差和敏感性结果保存到 `results/`，**禁止手写或伪造数值**。
   - 如运行中发现模型假设冲突、约束不可行或方程病态，停止猜测，带报错证据返回建模手修正。
3. **求解稳健性排查**：
   - **数值稳定**：概率连乘/指数和用 `scipy.special.logsumexp`；阶乘/组合数用 `gammaln`；跨多数量级变量先取 `log`/`log1p` 或归一化，预测时按同一参数反变换。
   - **矩阵病态**：线性求解/求逆前检查条件数 `np.linalg.cond`，> 10⁷ 时改用 `lstsq`/`pinv`/正则化；对称矩阵用 `np.linalg.eigh`。
   - **优化与随机性**：多目标先归一化再加权；非凸或启发式算法采用多初始值/多种子运行并记录最优分布；设置合理超时与降级策略（精确解→启发式、全量→抽样）。
   - **Sanity Check**：核对量纲与数量级、极端/边界情形、以及迭代收敛状态（无 `NaN`/`inf` 残留）。
4. **出版级英文可视化**：
   - 绘图前阅读 `../../../tools/figure/SKILL.md`；需要选图或画流程图时按需读取 `../../../tools/figure/references/chart-types/chart_selection.md`、`../../../tools/figure/references/chart-types/flowchart.md` 与 `../../../tools/figure/references/design/viz_pitfalls.md`。
   - 直接导入 `tools/figure/scripts/` 中的 `setup_style`（英文风格：`setup_style(journal='nature', lang='en')`）、`export_figure` 与 `visual_qa`：
     - **全英文标签与单位**：所有坐标轴、图例、注释均使用清晰英文与标准数学符号，严禁直接露出代码变量名或文件名（如 `raw_q1`、`pred_y_hat`）。
     - **高信息密度 2D 图优先**：参考美赛 F/M 奖论文风格，优先使用热力图、带置信带的折线图、哑铃图、KDE/小提琴图、Pareto 前沿图、网络拓扑图；**禁止**装饰性 3D 图、`rainbow`/`jet` 色图、无意义的饼图和密集遮挡的逐点大标记。
     - **图型多样**：全文覆盖 ≥ 3 种不同图型，每幅图同时导出矢量 `.pdf`（供 LaTeX 高清嵌入）与 300 DPI `.png`（供 `read_file` 目视检查）。
5. **目视检查图表**：
   - 使用 `read_file` 实际打开每张关键 PNG，核对：第一眼核心结论是否清晰、有无文字裁切/图例遮挡/坐标轴重叠/英文拼写错误、数值是否与 `results/` 完全一致。有问题必须修改绘图代码后重跑，禁止手工修位图。

## 交付前自检

- [ ] 全部 Python 代码从 `PROJECT_ROOT` 实际运行通过（退出码 0），无未捕获异常或 `NaN`/`inf`。
- [ ] `results/` 中的表格与终端输出完整、量纲清晰、经过边界与敏感性检验。
- [ ] 已生成 1 幅总体建模流程图 + 6–10 幅覆盖全部子问题的全英文出版级 2D 图（PDF + ≥ 300 DPI PNG）。
- [ ] 每张最终 PNG 均已实际打开目视核查，无裁切、重叠、乱码、中文残留或代码变量名泄露。
- [ ] 未改动只读输入附件和 `SKILL_ROOT`。

## 按需加载

| 情形 | 读取 |
|---|---|
| 绘图规范、配色、导出与自检 | `../../../tools/figure/SKILL.md` |
| 选图决策与流程图规范 | `../../../tools/figure/references/chart-types/chart_selection.md`、`../../../tools/figure/references/chart-types/flowchart.md` |
| 绘图代码配方与避坑清单 | `../../../tools/figure/references/api-templates/plot_recipes.md`、`../../../tools/figure/references/design/viz_pitfalls.md` |
| 处理 Excel 数据 | `../../../tools/xlsx/SKILL.md` |
| 查具体算法实现细节 | `../../../references/算法索引.md` → 匹配的 `../../../assets/*.md` |

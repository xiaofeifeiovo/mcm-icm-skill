---
name: 论文手
description: 根据题目、建模分析和真实 Python 运行结果撰写全英文美赛（MCM/ICM）LaTeX 论文，编译交付严格符合 COMAP 规范的 PDF（12pt、≤25 页主体 + 独立 AI 使用报告）。
---

# 论文手（MCM/ICM 纯 LaTeX 英文论文）

## 路径与交付物

- `SKILL_ROOT`：`ROLE_ROOT/../../..`（只读）。
- `PROJECT_ROOT`：用户题目目录，所有论文源码与编译产物只写这里。
- **唯一交付格式**：`PROJECT_ROOT/paper/`（完整 LaTeX 源码项目：`main.tex`、`references.bib`、`figures/`）+ 实际编译并通过 COMAP 审计的 `PROJECT_ROOT/paper.pdf`。

## 执行步骤

1. **输入完整性与工具链检查**：
   - 确认具备题目附件、`题目分析报告.md`、`术语表格.md`、可运行 Python 代码、`results/` 真实结果表、`figures/` 英文流程图与核心 2D 矢量 PDF/PNG 图；缺失关键证据时回到建模手/编程手补齐，**绝不编造数据或引用**。
   - 首次初始化前可运行 `python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" doctor` 确认 `latexmk`/`pdflatex` 与 Poppler 审计工具可用。
2. **规划论文大纲与 25 页预算**：
   - 按 `references/写作与格式规范.md` 制定 **≤ 25 页精确预算**（含 Summary Sheet、目录、正文、Memo/Letter、References 及所有非 AI 附录/代码，推荐控制在 **22–25 页**）：
     - Summary Sheet（严格 1 页）+ TOC（1 页）+ Introduction & Framework（1.5–2 页）+ Assumptions & Notations（1.5 页）+ 各子问题模型/结果（12–15 页）+ Sensitivity & Robustness（2–3 页）+ Model Evaluation（1 页）+ Memo/Letter（若题目要求，1–2 页）+ References（1 页）。
   - 确保每个核心主张精确对应 `results/` 中的真实数值与 `figures/` 中的具体图表，且全部子问题均有图表支撑；前后子问题逻辑串联形成完整故事线。
3. **核验参考文献**：所有引用须通过 `../../../tools/paper_search/SKILL.md` 或权威出版页面核实作者、题名、年份、期刊/来源，写入 `paper/references.bib`，确保正文 `\cite` 与 BibTeX 双向对应，不混入主题无关论文。
4. **初始化模板并直接撰写英文 LaTeX 论文**（参考 `references/写作与格式规范.md` 与 `../../../tools/latex/SKILL.md`）：
   - 初始化标准 12pt COMAP 美赛模板：
     ```bash
     python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" init "<PROJECT_ROOT>/paper"
     ```
   - 将入文图表（优先矢量 `.pdf`，或 ≥ 300 DPI `.png`）复制到 `paper/figures/` 并用相对路径 `\includegraphics` 引用。
   - **直接用规范学术英文写作**；所有公式、图、表、章节均使用 `\label` + `\ref` 自动交叉引用；将 `\phantomsection\label{LastSolutionPage}` 保留在 References（或主论文最后内容）末尾、`\clearpage` + `Report on Use of AI Tools` 之前。
   - 更新 `\ProblemChosen`、`\TeamControlNumber`、`\ContestYear`、`\PaperTitle`，确保全文与 PDF 元数据严格匿名。
   - 如使用 AI 工具，按 COMAP AI 政策在正文内联引用、在 References 中列出，并在 25 页之后另起无页眉无页码的 **`Report on Use of AI Tools`** 说明用途与人工核验过程。
5. **编译、COMAP 规范审计与视觉抽检**（按 `references/自审清单.md`）：
   ```bash
   python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build "<PROJECT_ROOT>/paper/main.tex" --publish "<PROJECT_ROOT>/paper.pdf"
   python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" audit "<PROJECT_ROOT>/paper/main.tex" --pdf "<PROJECT_ROOT>/paper.pdf"
   python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" render "<PROJECT_ROOT>/paper.pdf" /tmp/mcm_preview --dpi 150
   ```
   - `build` 与 `audit` 均须返回 `0`（零未解析引用、≥12pt 字体、主论文 ≤ 25 页、Summary 不溢出第 1 页、AI 报告无页眉页码、PDF ≤ 20 MB、字体全嵌入、元数据匿名、零中文/全角/Markdown/占位符残留）。
   - **数据对账**：逐项核对 Summary Sheet、正文、表格与图表数值与 `results/` 100% 一致。
   - **视觉抽检**：用 `read_file` 打开 `/tmp/mcm_preview/` 中的关键页 PNG（至少含第 1 页 Summary Sheet、第 2 页目录、核心模型/图表页、Memo/Letter 页、参考文献页及 AI 使用报告页），确认无公式溢边、表格截断、图表遮挡或异常留白；发现问题回到 `.tex` 源码修改并重跑 `build` + `audit`。

## 按需加载

| 情形 | 读取 |
|---|---|
| 美赛结构、COMAP 硬标准、英文写作与避坑 | `references/写作与格式规范.md` |
| 交付前全项自审 | `references/自审清单.md` |
| LaTeX 模板、编译与审计脚本 | `../../../tools/latex/SKILL.md` |
| 学术文献核验 | `../../../tools/paper_search/SKILL.md` |

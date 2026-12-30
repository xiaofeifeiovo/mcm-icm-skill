---
name: math-modeling
description: 当用户要求数学建模美赛（MCM/ICM）解题、建模分析、Python 代码求解、科研可视化或撰写英文 LaTeX 美赛论文时使用。精简聚焦美赛全流程（建模手 → 编程手 → 论文手），仅交付 LaTeX 编译的英文 PDF（严格符合 COMAP 12pt/≤25 页/匿名/独立 AI 使用报告规范）。
---

# 数学建模美赛 Skill（MCM/ICM · 纯 LaTeX 精简版）

本 Skill 专为 **美国大学生数学建模竞赛（MCM/ICM）** 设计，采用轻量化三阶段流程（**建模手 → 编程手 → 论文手**），**仅使用 Python 求解与 LaTeX 编译交付英文 PDF**，去除冗余的国赛规范、DOCX 分支、多轮 Subagent 门禁和提交运维流程。

## COMAP 美赛硬规则

1. **全英文学术论文**：正文、图表标签、图注、表格、参考文献全部使用规范学术英文；严禁残留中文字符、全角标点、Markdown 标记、未渲染 LaTeX 源码或代码变量名（如 `raw_q1`、`judge_save`）。
2. **12pt 字体与规范版面**：正文使用 **≥ 12pt** 可读字体（模板采用 `12pt` Times 风格 `newtxtext`/`newtxmath`，US Letter 纸型，1 英寸页边距），PDF 文件大小 **≤ 20 MB**，全部字体嵌入。
3. **25 页硬红线（仅 AI 报告不计页数）**：主论文（含第 1 页 Summary Sheet、目录、正文、Memo/Letter、参考文献及**所有非 AI 附录/代码**）严格 **≤ 25 页**；第 1 页 Summary Sheet 独立成页不溢出，第 2 页起页眉显示 `Team # XXXXXXX` 与 `Page X of Y`（`Y ≤ 25`）。
4. **严格匿名**：全文、页眉页脚、图表及 PDF 元数据（`pdfauthor`）不得出现队员姓名、指导教师、学校名称或机构信息，只允许出现 Team Control Number。
5. **AI 工具使用报告（COMAP 政策）**：如使用 AI 工具，须在正文内联引用、在 References 中列出，并在 25 页主体之后另起无页数限制、无页眉页码的 **`Report on Use of AI Tools`**（严禁出现 `Page 26 of 25`），同时说明团队对准确性的独立验证过程。
6. **真实数据与计算**：所有数值、统计量、图表均须来自实际运行的 Python 代码输出，禁止编造结果或未经核验的参考文献。

## 路径契约

- `SKILL_ROOT`：本 `SKILL.md` 所在目录，**只读**。
- `PROJECT_ROOT`：当前题目/工作区目录，所有代码、结果、图表和论文只写入这里；原始题目与附件保持只读。

## 路由与按需执行

| 用户意图 | 执行入口 | 说明 |
|---|---|---|
| 完成整道美赛题 | `建模手` → `编程手` → `论文手` | 顺序执行，单阶段发现模型/证据缺口直接回退修正 |
| 只做读题分析与选模 | `references/roles/建模手/SKILL.md` | 输出 `题目分析报告.md`、`术语表格.md` |
| 只写代码、求解与画图 | `references/roles/编程手/SKILL.md` | 输出 Python 代码、`results/`、`figures/` |
| 只写或修改英文 LaTeX 论文 | `references/roles/论文手/SKILL.md` | 交付 `paper/` 与 `paper.pdf` |

不要在单阶段任务中强行跑完所有阶段。

## 精简交付物

| 阶段 | 固定交付物（位于 `PROJECT_ROOT`） |
|---|---|
| 建模手 | `题目分析报告.md`（问题拆解、假设分级、模型数学定义、验证方案）、`术语表格.md`（中英术语、标准 LaTeX 符号、单位） |
| 编程手 | 可运行 Python 代码（`src/` 或 `q*.py`）、`results/*.csv`（或题目指定 `.xlsx`）、`figures/`（1 幅总体建模流程图 `fig_workflow.*` + 6–10 幅服务论文叙事的高质量 2D 英文图表，含矢量 PDF 与 300 DPI PNG） |
| 论文手 | `paper/`（完整 LaTeX 源码项目，含 `main.tex`、`references.bib`、`figures/`）+ 实际编译并通过 COMAP 审计的 `paper.pdf` |

## 渐进式加载

先读当前阶段角色文档，遇到具体任务再读取对应参考，不要一次性加载全部资料：

| 当前任务 | 读取入口 |
|---|---|
| 建模分析与选模 | `references/roles/建模手/SKILL.md` |
| 查具体算法 | `references/算法索引.md` → 仅读 1–2 个匹配的 `assets/*.md` |
| Python 求解与出图 | `references/roles/编程手/SKILL.md` |
| 科研绘图与避坑 | `tools/figure/SKILL.md` |
| 撰写与编译英文 LaTeX 论文 | `references/roles/论文手/SKILL.md` |
| LaTeX 模板、编译与 COMAP 审计 | `tools/latex/SKILL.md` |
| 检索可验证文献 | `tools/paper_search/SKILL.md` |
| 读取 PDF / 处理 Excel | `tools/pdf/SKILL.md` / `tools/xlsx/SKILL.md` |

完整索引见 `references/README.md`。

## 交付前最低验收（轻量化）

完成整题或论文交付前，主 Agent 须完成以下确定性检查（不强制拆分多轮 Subagent；仅在用户明确要求独立审稿时派发一次终审 Subagent）：

1. **代码可运行**：核心求解脚本实际跑通且退出码为 0，论文关键数值与 `results/` 输出逐一核对一致。
2. **LaTeX 编译与自动审计通过**：运行 `latex_paper.py build` 与 `latex_paper.py audit` 均返回 `0`（验证 12pt 字体、主体 ≤ 25 页、Summary 不溢出第 1 页、AI 报告无页眉页码、PDF ≤ 20 MB、字体全嵌入、元数据匿名、零中文/全角/占位符/未解析引用 `??`）。
3. **图表与 PDF 页面目视合格**：已用 `read_file` 打开关键图表 PNG 及 `latex_paper.py render` 渲染的 PDF 关键页（至少含 Summary Sheet、目录页、核心模型/图表页、末页与 AI 报告页），无裁切、重叠、溢边或乱码。

---
name: LaTeX工具
description: 美赛（MCM/ICM）纯 LaTeX 英文论文模板（COMAP 12pt 标准）、安全编译、COMAP 合规自动审计与页面渲染工具。
---

# LaTeX 工具（MCM/ICM · COMAP 规范）

## 一、内置模板标准

模板目录：`<SKILL_ROOT>/tools/latex/assets/templates/mcm-icm/`（含 `main.tex`、`references.bib`），严格对齐 COMAP 官方 MCM/ICM 规范：

- **字号与纸型**：`\documentclass[12pt,letterpaper]{article}`（满足 COMAP **≥ 12pt** 硬性要求）、1 英寸页边距（`headheight=15pt`）、`newtxtext` + `newtxmath` Times 风格字体。
- **匿名元数据**：`\hypersetup{pdfauthor={Team \TeamControlNumber}}`，防止 PDF 属性泄露姓名或本机用户名。
- **Summary Sheet（第 1 页）**：`\thispagestyle{empty}` 无页眉页码，内置红黑标准表头（Problem Chosen / Contest Year / Team Control Number），不手写 `\setcounter{page}{2}`，确保第 1 页溢出能被立刻发现。
- **目录与正文页眉（第 2 页至第 N 页，N ≤ 25）**：`tocloft` 居中标题与点线引导（含 `References`），`fancyhdr` 页眉左 `Team # XXXXXXX`、右 `Page \thepage\ of \pageref{LastSolutionPage}`。
- **独立 AI 工具使用报告**：位于 `\phantomsection\label{LastSolutionPage}` + `\clearpage` 之后，使用 `\pagestyle{empty}` 关闭页眉页码，标题严格采用 COMAP 规范 **`Report on Use of AI Tools`**（不计入 25 页，杜绝 `Page 26 of 25`）。
- **排印防错包**：预载 `microtype`、`booktabs`、`tabularx`、`caption`、`subcaption`、`xurl`（防长 URL 溢边）、`natbib`（`[numbers,sort&compress]` + `unsrtnat`）、`bookmark`、`tcolorbox`（可选 Memorandum/Letter 框）。

## 二、标准 CLI 工作流（`scripts/latex_paper.py`）

所有命令仅依赖 Python 标准库、TeX Live（`latexmk`/`pdflatex`/`bibtex`）与 Poppler（`pdfinfo`/`pdftotext`/`pdfimages`/`pdffonts`/`pdftoppm`），无需额外 Python 第三方包：

### 1. 环境诊断
```bash
python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" doctor
```

### 2. 初始化项目到 `PROJECT_ROOT/paper`
```bash
python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" init "<PROJECT_ROOT>/paper"
```
初始化后会复制模板并创建 `paper/figures/` 目录（拒绝写入 `SKILL_ROOT`；已存在时加 `--overwrite`）。

### 3. 安全编译与发布 PDF（默认 `pdflatex`，禁用 `-shell-escape`）
```bash
python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build \
  "<PROJECT_ROOT>/paper/main.tex" \
  --engine pdflatex \
  --publish "<PROJECT_ROOT>/paper.pdf"
```
自动检查退出码、未解析交叉引用/文献引用及 > 5pt 的严重 `Overfull \hbox` 警告。若需自定义系统字体，可传 `--engine xelatex`。

### 4. COMAP 全项合规自动审计
```bash
python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" audit \
  "<PROJECT_ROOT>/paper/main.tex" \
  --pdf "<PROJECT_ROOT>/paper.pdf"
```
一次完成以下硬性校验（任一 `errors` 均返回非零退出码）：
- 源码字号 ≥ 12pt、无危险命令（`\write18`/`shellesc`/`minted`）、无 `.svg`/`.eps` 直接嵌入；
- 无重复 `\label`、所有 `figure`/`table` 含 `\caption` 与 `\label` 且在正文 `\ref` 引用、`\cite` 与 `.bib` 完整匹配；
- 主论文（不含 `Report on Use of AI Tools`）严格 **≤ 25 页**，PDF 总大小 **≤ 20 MB**；
- 第 1 页包含 Summary Sheet 且第 2 页自然开始 Contents/Section 1；
- 第 2–N 页页眉显示 `Page X of Y`（`Y ≤ 25`），AI 报告页无 `Page X of Y` 页眉；
- PDF 元数据 `Author` 不泄露本机用户名；
- 全文 0 中文字符/全角标点、0 未解析 `??`/`[?]`、0 `[TODO` 占位符、0 Markdown 残留、0 内部流程术语；
- `pdffonts` 全部字体已嵌入（`emb=yes`），`pdfimages -list` 检查位图 DPI ≥ 300。

### 5. 渲染关键页供 `read_file` 视觉抽检
```bash
python3 "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" render \
  "<PROJECT_ROOT>/paper.pdf" /tmp/mcm_preview --dpi 150
```
可使用 `-f 1 -l 5` 指定页码范围，再用 `read_file` 打开检查版面细节。

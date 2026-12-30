# MCM/ICM Math Modeling Skill (LaTeX-Only Streamlined Edition)

专为 **美国大学生数学建模竞赛（MCM/ICM）** 精简打造的 Agent Skill。基于 [XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill) 裁剪与重构，聚焦 **Python 求解 + 出版级英文科研绘图 + 纯 LaTeX 编译交付 COMAP 规范 PDF**。

## 核心特点

- **100% 美赛专用**：完整覆盖 MCM A/B/C 与 ICM D/E/F 题型打法，去除国赛（CUMCM）、MATLAB、DOCX/Word 及其他平台插件冗余。
- **轻量化三阶段流程**：**建模手 → 编程手 → 论文手**，去除繁琐的 5 轮强制 Subagent 门禁、Checkpoint 压缩包运维、机械 9 图配额与资源哈希绑定流程，以确定性脚本校验和目视抽检保障质量。
- **COMAP 官方 LaTeX 标准模板**：内置 `12pt` US Letter、Times 风格（`newtxtext`/`newtxmath`）、红黑 Summary Sheet 表头、目录与正文页眉（`Team # / Page X of Y`）、PDF 匿名元数据以及严格独立于 25 页之外的无页眉 **`Report on Use of AI Tools`**。
- **零第三方 Python 依赖的自动审计工具**（`tools/latex/scripts/latex_paper.py`）：
  - `doctor`：一键检查 TeX Live 与 Poppler 工具链；
  - `init`：复制美赛 12pt LaTeX 模板到工作区；
  - `build`：安全编译（禁用 `-shell-escape`），检查未解析引用与严重 `Overfull \hbox`；
  - `audit`：校验 ≥12pt 字体、主论文 ≤25 页（自动排除 `Report on Use of AI Tools`）、Summary 不溢出第 1 页、AI 报告无 `Page 26 of 25`、PDF ≤20 MB、字体全嵌入、元数据匿名、位图 DPI ≥300、以及 0 中文/全角/占位符/Markdown 残留；
  - `render`：通过 `pdftoppm` 渲染关键页面 PNG 供视觉抽检。
- **内置 7 大类算法知识库**：覆盖优化、预测、评价、图论网络、统计数据处理、综合模拟与机器学习（`assets/01-*.md` ~ `07-*.md`）。

## 目录结构

```text
mcm-icm-skill/
├── SKILL.md                         # Skill 主入口
├── assets/                          # 7 大类数学建模算法参考库
├── references/
│   ├── README.md                    # 渐进式加载导航
│   ├── 算法索引.md
│   └── roles/
│       ├── 建模手/                  # 读题、假设分级、MCM/ICM A–F 模型设计
│       ├── 编程手/                  # Python 求解稳健性、依赖检查与可视化流程
│       └── 论文手/                  # 英文 LaTeX 论文结构、COMAP 规范与自审清单
└── tools/
    ├── figure/                      # Python SCI/Nature 风格绘图与质检脚本
    ├── latex/                       # COMAP 12pt 模板与 latex_paper.py 审计工具
    ├── paper_search/                # OpenAlex（免密钥）学术文献检索
    ├── pdf/                         # PDF 读取与转图辅助
    └── xlsx/                        # Excel 数据防误读工具
```

## 安装方式

将本仓库放入 Agent 的项目级或全局 Skills 目录（例如 `.agents/skills/math-modeling/`）：

```bash
# 方式一：本地复制 / 克隆到目标工作区
git clone <your-repo-url> .agents/skills/math-modeling

# 方式二：使用 skills CLI（推送到 GitHub 后）
npx skills add <your-github-repo-url> --skill math-modeling
```

## 环境要求

- **Python 3.10+**：常用建模与绘图包按需安装（`numpy`、`pandas`、`scipy`、`matplotlib`、`seaborn`、`scikit-learn`、`networkx`、`openpyxl`、`pdfplumber`、`pillow`）。
- **TeX Live**：`latexmk`、`pdflatex`（或 `xelatex`）、`bibtex`。
- **Poppler**（用于 `latex_paper.py audit` / `render`）：`pdfinfo`、`pdftotext`、`pdfimages`、`pdffonts`、`pdftoppm`。

快速自检：

```bash
python3 tools/latex/scripts/latex_paper.py doctor
```

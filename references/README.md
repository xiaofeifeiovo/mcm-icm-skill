# 参考资料导航（MCM/ICM 纯 LaTeX 精简版）

采用渐进式加载：先读取当前阶段角色入口，按需加载具体工具或算法文档。所有相对路径以所在 `SKILL.md` 为基准。

## 核心目录

- `SKILL_ROOT`：Skill 根目录，只读。
- `PROJECT_ROOT`：题目与项目目录，所有新产物写入这里。

## 三角色入口

| 阶段 | 入口 | 核心产物 |
|---|---|---|
| 建模手 | `roles/建模手/SKILL.md` | `题目分析报告.md`、`术语表格.md` |
| 编程手 | `roles/编程手/SKILL.md` | Python 代码、`results/`、`figures/`（流程图 + 高质量 2D 英文图） |
| 论文手 | `roles/论文手/SKILL.md` | `paper/`（LaTeX 源码）+ `paper.pdf` |

## 角色参考资料

| 任务 | 读取 |
|---|---|
| 美赛 A–F 题型打法与建模原则 | `roles/建模手/references/建模设计理论.md` |
| 常见模型组合模式 | `roles/建模手/references/常见模式.md` |
| 具体算法查阅 | `算法索引.md` → 匹配的 `../assets/*.md` |
| 美赛英文论文结构、COMAP 规范与避坑 | `roles/论文手/references/写作与格式规范.md` |
| 论文交付前自审清单 | `roles/论文手/references/自审清单.md` |

## 工具入口

| 工具 | 入口 |
|---|---|
| 科研可视化（Python） | `../tools/figure/SKILL.md` |
| LaTeX 编译、模板与 COMAP 审计 | `../tools/latex/SKILL.md` |
| 学术文献搜索（OpenAlex） | `../tools/paper_search/SKILL.md` |
| PDF 读取与转图 | `../tools/pdf/SKILL.md` |
| Excel 数据读取 | `../tools/xlsx/SKILL.md` |

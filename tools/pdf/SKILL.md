---
name: PDF工具
description: 美赛（MCM/ICM）PDF 读取、文本提取、页数检查与渲染转图指南（用于读赛题与视觉抽检最终成品 PDF）。
---

# PDF 工具（MCM/ICM）

## 常用操作

1. **直接阅读 PDF（推荐）**：
   - 使用 Agent 内置 `read_file` 读取赛题 PDF、参考论文或成品 PDF：
     - 纯快速扫文字：设置 `ContentLayers: ["page_text"]`；
     - 检查排版、图表与公式渲染：设置 `ContentLayers: ["page_image"]`。
2. **检查页数与纸型（25 页硬红线必用）**：
   ```bash
   pdfinfo "<PROJECT_ROOT>/paper.pdf" | grep -E "Pages|Page size"
   ```
3. **提取全文做纯净度扫描**：
   ```bash
   pdftotext "<PROJECT_ROOT>/paper.pdf" -
   ```
4. **将 PDF 页面转为 PNG 供视觉抽检**：
   ```bash
   pdftoppm -png -r 150 "<PROJECT_ROOT>/paper.pdf" /tmp/pdf_page
   ```
   （或使用 `python3 "<SKILL_ROOT>/tools/pdf/scripts/convert_pdf_to_images.py" input.pdf /tmp/pages`。）
5. **从赛题 PDF 提取表格数据**：
   ```python
   import pdfplumber
   with pdfplumber.open("problem.pdf") as pdf:
       for i, page in enumerate(pdf.pages, 1):
           for tbl in page.extract_tables():
               print(f"Page {i}:", tbl[:3])
   ```

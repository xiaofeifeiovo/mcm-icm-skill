---
name: Excel工具
description: 读取、校验和写出美赛（MCM/ICM）Excel（.xlsx）数据文件，避免默认表头推断导致丢行或错列。
---

# Excel 工具

## 核心原则

- 原始 `.xlsx` 附件严格只读；计算结果优先输出 `.csv`，仅当题目要求或需多工作表时输出 `.xlsx` 到 `PROJECT_ROOT/results/`。
- **禁止盲信 `pandas.read_excel()` 默认 `header=0`**：读取前先检查前几行确定是否有表头；第一行就是数据时显式使用 `header=None`，并核对工作表名、首末行与总行数。

## 常用读取示例

```python
import pandas as pd

# 查看所有工作表名称
xls = pd.ExcelFile("data/input.xlsx")
print(xls.sheet_names)

# 显式指定表头并校验行数
df = pd.read_excel("data/input.xlsx", sheet_name=0, header=0)
print(df.shape, df.columns.tolist())
print(df.head(3))
print(df.tail(3))
```

若需要无隐式类型/表头推断的逐行读取，可调用同目录 `scripts/read_rows.py`：

```python
from scripts.read_rows import read_excel_rows
rows = read_excel_rows("data/input.xlsx", header=False, expected_rows=1000)
```

## 校验要点

- 检查字段单位、缺失值（`NaN`）、异常值与 Excel 公式错误（`#VALUE!`、`#DIV/0!`、`#REF!`、`#N/A`）。

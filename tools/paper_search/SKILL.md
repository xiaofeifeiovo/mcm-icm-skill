---
name: 论文搜索工具
description: 使用 OpenAlex（免密钥）检索真实可追溯的学术文献，支持按需联合 AnySearch 或网络/arXiv 检索进行交叉核验。
---

# 学术文献搜索工具

## 检索方式

1. **OpenAlex（首选，无需 API Key）**：
   ```bash
   python3 "<SKILL_ROOT>/tools/paper_search/scripts/openalex_scholar.py" \
     --query "food web stability Jacobian self-regulation" --limit 8 --json
   ```
2. **双引擎混合检索（仅在已配置 `ANYSEARCH_API_KEY` 时使用）**：
   ```bash
   python3 "<SKILL_ROOT>/tools/paper_search/scripts/hybrid_scholar.py" \
     --query "robust optimization network resilience" --limit 10 --json
   ```
   未配置 `ANYSEARCH_API_KEY` 时直接使用 `scripts/openalex_scholar.py`，并可结合 Agent 自带的网页检索（`search_web`）或 arXiv 工具补充最新论文与官方数据源（UN、World Bank、NOAA、EPA 等）。

## 引用核验规则

1. **严禁凭记忆编造文献**：每条写入 `references.bib` 的文献必须来自实际检索结果，核对作者、年份、题名、期刊/会议名与 DOI/URL。
2. **强相关性优先**：不为了凑数引入主题无关的高被引论文（美赛评委极反感硬凑无关文献）。
3. **关键词组合**：查询词应组合具体领域对象 + 方法/机理名（如 `Lake Constance food web biomass carbon flux`），结果过少时逐步精简关键词。
4. **双向对应**：文末每条参考文献必须在正文 `\cite{...}` 中被真实引用，正文每次引用必须能在参考文献表中找到。

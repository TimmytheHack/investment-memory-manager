# 工作流记录

## 任务解析

这道题表面要求实现一个 `MemoryManager`，实际考察的是能否把投资经理 Bot 的记忆问题拆成一个可落地、可测试、可解释的轻量系统。

核心目标不是接入复杂 LLM 或大框架，而是用一个最小但完整的工程版本证明以下能力：

- 记忆分类：把 IM 反馈整理成不同 memory type。
- 写入流程：保存原始反馈，抽取 memory，去重或合并，按 `profile_id` 隔离。
- 读取流程：按 `profile_id + query` 找到相关 memory，并限制返回数量。
- 数据结构：每条 memory 有类型、内容、来源、关键词、实体、重要度、状态和时间字段。
- 测试与文档：用自动化测试证明关键行为，用 README 说明取舍和未来方向。

## 当前判断

推荐实现路线：

- 存储：SQLite，本地、稳定、无外部服务依赖，适合笔试题的轻量工程落地。
- 抽取：rule-based extractor，不依赖真实 LLM key，行为确定，方便测试。
- 检索：keyword overlap + type weight + importance + recency，避免一上来引入向量数据库。
- 去重：同 `profile_id`、同 `type` 下做 normalized content 和 token overlap 判断，重复则 merge。
- scope 控制：先完成最小可行版本，再在 README 里说明 embedding、LLM extraction、冲突处理、过期衰减等未来能力。

## 已完成

- 阅读 `Problem.md`，确认题目要求。
- 阅读现有 `README.md`，确认当前仓库只有最小占位说明。
- 确认当前仓库还没有 `memory_manager/`、`tests/`、`pyproject.toml`、`requirements.txt`。
- 建立工作流记录文档，用于后续持续更新。
- 建立项目结构记录文档，用于记录当前结构和目标结构。
- 建立 `memory_manager` 包。
- 实现 `MemoryManager.add_feedback()` 和 `MemoryManager.get_context()`。
- 实现 SQLite 存储层，包含 `feedback_messages` 和 `memories` 两张表。
- 实现规则抽取、关键词抽取、简单实体抽取和文本 normalize。
- 实现同 profile、同 type 下的重复 memory 合并。
- 实现关键词重合、类型权重、重要度、时间和命中次数组成的检索评分。
- 编写 5 个 pytest 测试。
- 更新 `.gitignore`，忽略 Python 缓存、pytest 缓存和本地 SQLite 文件。
- 完善 `README.md`，加入设计说明、运行方式、测试方式和未来策略。
- 运行测试，结果为 `5 passed in 0.03s`。
- 使用 Python 3.12.6 创建 `.venv` 虚拟环境。
- 在 `.venv` 中安装 `requirements.txt`。
- 使用 `.venv/bin/python -m pytest` 重新运行测试，结果为 `5 passed in 0.08s`。

## 待完成

- 做最终代码自检，确认没有无关改动。
- 可选：补充一个持久化 SQLite 的示例脚本。
- 可选：补充 conflict preference 测试和轻量实现。

## 推荐 memory 类型

第一版必须实现：

- `project_action`：项目推进类，例如“这个项目可以推进”。
- `long_term_preference`：长期偏好类，例如“以后少推太早期的海外项目”。
- `project_negative_feedback`：项目负反馈类，例如“商业化太弱”。

可选扩展：

- `project_history`：项目历史，例如“之前看过”。
- `market_signal`：市场信号，例如“最近 AI security 融资活跃”。

第一版建议只把前三类作为核心能力，额外类型放进 README 的 future work 或轻量预留。

## 推荐 memory 数据结构

```json
{
  "id": "mem_xxx",
  "profile_id": "ai_security",
  "session_id": "discord_ai_security",
  "type": "long_term_preference",
  "content": "少推荐太早期的海外项目",
  "source_message": "以后少推太早期的海外项目",
  "entities": ["海外项目", "早期项目"],
  "keywords": ["少推", "早期", "海外"],
  "created_at": "2026-05-09T10:00:00Z",
  "updated_at": "2026-05-09T10:00:00Z",
  "importance": 0.9,
  "hit_count": 1,
  "status": "active"
}
```

## 写入流程

```text
message
-> validate input
-> save raw feedback
-> classify memory type
-> extract content, keywords, entities
-> find duplicate memory under same profile_id and type
-> merge duplicate or insert new memory
-> return changed memories
```

## 读取流程

```text
profile_id + query
-> load active memories under profile_id
-> extract query keywords
-> score each candidate
-> sort by score desc and updated_at desc
-> return top-k context
```

## 检索评分草案

```text
score =
  keyword_overlap
  + type_weight
  + importance
  + recency_score
  - expired_penalty
```

建议权重：

```python
TYPE_WEIGHTS = {
    "long_term_preference": 1.2,
    "project_negative_feedback": 1.1,
    "project_action": 1.0,
}
```

## 测试清单

- `test_profile_isolation`
- `test_long_term_preference_retrieval`
- `test_project_negative_feedback_retrieval`
- `test_duplicate_feedback_merge`
- `test_limit_context`

可选：

- `test_conflict_preference`

## 当前用到的信息

- `Problem.md`：题目要求和评分方向。
- `README.md`：当前仓库已有的最小项目说明。
- 用户提供的中文方案：SQLite、规则抽取、轻量检索、测试和 README 的建议。
- Python 标准库：`sqlite3`、`dataclasses`、`uuid`、`json`、`datetime`。
- 测试工具：`pytest`。
- 本地 Python：`.venv` 使用 Python 3.12.6。

## 已采用的额外策略

- 返回 changed memories：`add_feedback()` 只返回本次新增或更新的 memory，便于评审观察 merge 行为。
- 保留 `score`：`get_context()` 返回的每条 memory 带 `score`，让检索排序可解释。
- 两层数据表：原始反馈和结构化 memory 分开保存，方便以后重跑 extractor。
- 避免中文分词依赖：第一版使用固定词表和子串匹配，降低环境复杂度。
- 保持三类核心 memory：不在 MVP 中扩展过多类型，避免实现发散。
- 把复杂能力放到 Future Work：embedding、LLM extractor、冲突处理、过期衰减都作为后续增强。

## 工作原则

- 全程用中文记录分析和决策。
- 先做最小可行版本，不引入 LangChain、向量数据库或真实 LLM key。
- 每次开始新阶段前更新本文档。
- 每次项目结构变化后更新 `docs/PROJECT_STRUCTURE.md`。

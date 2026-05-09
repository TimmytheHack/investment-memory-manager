# 投资经理 Bot 轻量记忆管理

一个面向投资经理 Bot 的轻量记忆管理模块。它把 IM 群里的人工反馈保存成结构化 memory，并在后续推荐或分析时按 `profile_id + query` 取回相关上下文。

## 项目目标

投资经理 Bot 每天会读取市场日报、搜索项目并向 IM 群推荐项目。人类反馈会越来越多，不能每次都把所有历史信息塞进 prompt。

这个项目实现一个最小可行版本：

- 保存原始反馈。
- 抽取结构化 memory。
- 对重复反馈做合并。
- 保证不同 `profile_id` 之间的记忆隔离。
- 按 query 返回少量高相关 memory，避免 prompt 过长。

## 设计选择

第一版选择 **SQLite + rule-based extractor + lightweight retrieval**。

原因：

- SQLite 是本地持久化方案，不需要外部服务，评审可以直接运行。
- 规则抽取是确定性的，不依赖真实 LLM key，方便测试和 debug。
- 检索使用关键词重合、类型权重、重要度和时间分数，足够覆盖题目要求。
- 不引入 LangChain、向量数据库或复杂 agent 框架，避免把笔试题做成过重系统。

## 记忆类型

当前实现三类核心 memory：

- `project_action`：项目推进类，例如“A项目可以推进”。
- `long_term_preference`：长期偏好类，例如“以后少推太早期的海外项目”。
- `project_negative_feedback`：项目负反馈类，例如“这个公司之前看过，商业化太弱”。

## 数据模型

每条 memory 返回为普通 dict，核心字段如下：

```json
{
  "id": "mem_xxx",
  "profile_id": "ai_security",
  "session_id": "discord_ai_security",
  "type": "long_term_preference",
  "content": "以后少推太早期的海外项目",
  "source_message": "以后少推太早期的海外项目",
  "entities": ["海外项目", "早期项目"],
  "keywords": ["少推", "早期", "海外", "项目"],
  "created_at": "2026-05-09T10:00:00Z",
  "updated_at": "2026-05-09T10:00:00Z",
  "importance": 0.9,
  "hit_count": 1,
  "status": "active"
}
```

`content` 会做轻度归一化，`source_message` 保留原文证据。例如“以后少推太早期的海外项目”会存成“少推荐太早期的海外项目”，但原始反馈仍保存在 `source_message`。

`get_context()` 额外返回 `score` 字段，用于解释排序结果。
如果 query 与 memory 没有关键词交集，该 memory 不会进入返回结果；返回项还会包含 `matched_keywords`，用于解释命中的关键词。

## 写入流程

```text
raw feedback
-> validate required fields
-> save raw feedback into feedback_messages
-> rule-based classification
-> extract content / keywords / entities
-> deduplicate under same profile_id and type
-> insert new memory or merge existing memory
-> return changed memories
```

重复判断第一版使用：

- 同 `profile_id`
- 同 `type`
- normalized content 相同，或 keyword Jaccard overlap 大于等于 `0.8`

重复命中后不会新增 memory，而是更新：

- `updated_at`
- `source_message`
- `keywords`
- `entities`
- `importance`
- `hit_count`

对长期偏好还支持一个简单冲突处理：

- 新旧 memory 都是 `long_term_preference`
- 关键词或实体有交集
- 偏好方向相反，例如 `少推 / 不要` vs `多推 / 更关注 / 可以多看`

命中时，旧 memory 会被标记为 `superseded`，后续 `get_context()` 默认只读取 active memory。

## 读取流程

```text
profile_id + query
-> load active memories under the profile
-> extract query keywords
-> drop candidates without keyword overlap
-> score candidates
-> sort by score desc and updated_at desc
-> return top-k memories
```

评分逻辑：

```text
score =
  keyword_overlap * 2.0
  + type_weight
  + importance
  + recency_score
  + hit_count_bonus
```

类型权重：

```python
TYPE_WEIGHTS = {
    "long_term_preference": 1.2,
    "project_negative_feedback": 1.1,
    "project_action": 1.0,
}
```

## 使用示例

```python
from memory_manager import MemoryManager

with MemoryManager("memory.db") as manager:
    manager.add_feedback({
        "profile_id": "ai_security",
        "session_id": "discord_ai_security",
        "message": "以后少推太早期的海外项目",
        "created_at": "2026-05-09T10:00:00Z",
    })

context = manager.get_context(
    profile_id="ai_security",
    query="推荐 AI security 海外早期项目",
    limit=5,
    mode="recommendation",
)

print(context)
```

## 运行测试

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m compileall memory_manager tests examples
.venv/bin/python -m pytest
```

## 运行示例

```bash
.venv/bin/python examples/basic_usage.py
.venv/bin/python -m memory_manager.demo --query "海外项目 商业化"
```

如果不需要虚拟环境，也可以直接运行：

```bash
python3 -m pytest
```

当前共有 84 个 pytest 测试，覆盖：

- profile 隔离。
- 同一条反馈在不同 profile 下不会合并。
- 长期偏好能被后续 query 取出。
- 项目负反馈能被相关 query 取出。
- 重复反馈不会无限生成重复 memory，而是更新 `hit_count`。
- `get_context(limit=2)` 最多返回 2 条。
- 空 query、无关 query 和 `limit <= 0` 返回空结果。
- 未分类反馈会保存 raw feedback，但不会生成 memory。
- 一句混合反馈可以抽取多条 memory，例如“可以推进，但太早期先别看”会同时产生项目推进和长期偏好。
- 方向相反的长期偏好会把旧 memory 标记为 `superseded`。
- content 轻度归一化和投资语境关键词别名，例如 `出海 -> 海外`、`种子轮/pre-seed -> 早期`、`GTM 弱 -> 商业化太弱`。
- `get_context()` 支持 `mode="recommendation"` 和 `mode="evaluation"`，用于调整 memory type 排序权重。
- `project_action` 默认 90 天 hard TTL；调用 `expire_memories(now)` 后会把过期 memory 标记为 `expired`。
- 非 mapping 输入、缺失字段、非字符串字段、非法时间和超长 message 会被拒绝。
- `profile_id` 和 `session_id` 只允许字母、数字、下划线和短横线。
- SQLite 文件关闭后重新打开仍能读取 memory。
- 旧 SQLite schema 缺少 `expires_at` 列时会自动迁移。
- `MemoryManager` 支持 context manager 使用方式。
- memory insert、merge 或 conflict status update 失败时，raw feedback 会随同事务回滚。
- 损坏的 JSON memory 字段和非法历史 timestamp 不会拖垮检索。
- `examples/basic_usage.py` 被纳入 smoke test，避免示例失效。
- `tests/fixtures/evaluation_cases.json` 提供离线评估集，防止检索质量回归。
- `tests/fixtures/dialogue_scenarios.md` 提供 60 个高变体 IM 对话场景，用于后续大规模测试。
- `tests/fixtures/dialogue_scenario_cases.json` 将部分对话场景拆成 `current_behavior` 和 `aspirational_quality` 两组机器可读 fixture。
- `tests/test_security.py` 覆盖 SQL 注入风格字符串和 profile 泄漏防护。
- `tests/test_performance.py` 覆盖 1000 条反馈的本地 workload smoke test。
- `docs/REQUIREMENTS_TEST_MATRIX.md` 将题目要求映射到现有测试和后续测试计划。

## API Key

当前 MVP 不调用 OpenAI API，不需要真实 key。

如果未来增加 LLM extractor 或 embedding，请只通过本地 `.env` 或 shell 环境变量提供 key，并保持 `.env` 不提交。仓库只保留 [.env.example](/Users/tz/Desktop/Projects/investment-memory-manager/.env.example) 作为变量名示例。

仓库包含 `MockLLMExtractor` 作为接口演示，它不调用外部 API，内部仍使用确定性规则抽取，方便测试保持本地可运行。

仓库也包含 `mock_embed()` / `cosine_similarity()` 作为 embedding 接口预留。它们是本地 deterministic mock，不代表真实语义向量，用于展示未来如何接入 hybrid retrieval。

## 策略说明

这个实现借鉴了 agent memory 系统里的几个思想，但保持本地轻量：

- `profile_id` 是 memory namespace，避免不同投资方向互相污染。
- `type` 控制 memory 的业务语义，方便后续按场景选择性注入 prompt。
- `importance` 和 `recency_score` 近似模拟记忆巩固与衰减。
- `hit_count` 让重复出现的反馈更稳定，而不是不断新增重复 memory。
- 保存 raw feedback 和 derived memory 两层数据，方便以后重新抽取或审计。

## 后续扩展

可以继续扩展，但不放进第一版核心 scope：

- embedding retrieval：用向量相似度补充关键词检索。
- LLM-based extraction：用 LLM 抽取更精细的实体、项目名和偏好条件。
- richer conflict handling：处理更复杂的多条件偏好冲突和局部覆盖。
- memory decay / expiration：对过期市场信号降权或失效。
- richer memory types：增加 `project_history`、`market_signal`、`temporary_state`。
- IM / MongoDB integration：接真实消息流和长期数据库。
- evaluation：用人工反馈或离线 query set 评估 retrieval quality。

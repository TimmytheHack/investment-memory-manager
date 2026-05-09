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
- 完成 P1 输入校验：message 必须是 mapping、字段类型、必填字段、ISO timestamp、message/profile_id/session_id 长度限制。
- 完成 P1 事务化写入：`save_feedback` 和 memory insert/merge 由 `MemoryManager.add_feedback()` 外层事务统一提交或回滚。
- 完成 P1 持久化测试：SQLite 文件关闭后重新打开仍能读取 memory。
- 完成 P1 事务回滚测试：memory 写入失败时 raw feedback 不会残留。
- 扩展测试到 12 个，使用 `.venv/bin/python -m pytest` 运行结果为 `12 passed in 0.04s`。
- 完成 P2 检索相关性过滤：空 query、无关键词 query 或无关键词交集的 memory 不进入 context。
- 完成 P2 未分类反馈测试：raw feedback 会保存，但不会生成 memory。
- 完成 P2 边界测试：`limit <= 0` 返回空结果。
- 扩展测试到 16 个，使用 `.venv/bin/python -m pytest` 运行结果为 `16 passed in 0.04s`。
- 完成 P2 简单冲突处理：方向相反且关键词/实体有交集的长期偏好会将旧 memory 标记为 `superseded`。
- 补充 conflict preference 测试。
- 扩展测试到 17 个，使用 `.venv/bin/python -m pytest` 运行结果为 `17 passed in 0.05s`。
- 完成 P3 去重候选查询优化：`list_memories()` 支持按 `memory_type` 过滤，去重和冲突检测先在 SQL 层缩小候选。
- 完成 P3 context manager 支持：可以使用 `with MemoryManager(...) as manager:`。
- 补充同文本不同 profile 不合并测试。
- 扩展测试到 19 个，使用 `.venv/bin/python -m pytest` 运行结果为 `19 passed in 0.06s`。
- 新增 `examples/basic_usage.py`，用于演示写入反馈、简单冲突处理和读取 context。
- 使用 `.venv/bin/python examples/basic_usage.py` 验证示例脚本可运行。
- 补强 `.gitignore`：忽略 `.env` 和 `.env.*`，保留 `.env.example` 可提交，降低 API key 误提交风险。
- 新增 `.env.example`，只保留 `OPENAI_API_KEY` 变量名示例，不包含真实 key。
- 完成 P1 标识符字符集约束：`profile_id` / `session_id` 只允许字母、数字、下划线和短横线。
- 完成 P1 异常数据容错：非法历史 timestamp 使用最低 recency score；损坏 JSON list 字段回退为空列表。
- 扩展测试到 23 个，使用 `.venv/bin/python -m pytest` 运行结果为 `23 passed in 0.05s`。
- 完成 P2 content 轻度归一化：保留 `source_message` 原文，同时将 `content` 规范成更适合 prompt 的表述。
- 完成 P2 同义词与领域词扩展：支持 `出海 -> 海外`、`种子轮/pre-seed/seed -> 早期`、`GTM/go-to-market -> 商业化`、`网络安全 -> security`。
- 扩展测试到 24 个，使用 `.venv/bin/python -m pytest` 运行结果为 `24 passed in 0.05s`。
- 完成 P2 一句反馈抽取多条 memory：按转折词/分隔符拆分反馈片段，分别分类和写入。
- 发现并补充词表缺口：`别看` / `先别看` 归为负向偏好。
- 扩展测试到 25 个，使用 `.venv/bin/python -m pytest` 运行结果为 `25 passed in 0.05s`。
- 完成 P2 业务场景检索模式：`recommendation` 提升长期偏好，`evaluation` 提升项目负反馈。
- 扩展测试到 26 个，使用 `.venv/bin/python -m pytest` 运行结果为 `26 passed in 0.04s`。
- 完成 P2 记忆生命周期：新增 `expired` 状态、`expires_at` 字段和 `expire_memories(now)` 接口。
- `project_action` 默认 90 天 hard TTL；长期偏好和项目负反馈默认不 hard expire。
- 扩展测试到 28 个，使用 `.venv/bin/python -m pytest` 运行结果为 `28 passed in 0.07s`。
- 完成 P2 端到端示例脚本测试：`examples/basic_usage.py` 被纳入 pytest smoke test。
- 扩展测试到 29 个，使用 `.venv/bin/python -m pytest` 运行结果为 `29 passed in 0.11s`。
- 完成 P3 包级 CLI demo：支持 `.venv/bin/python -m memory_manager.demo`。
- 补充 CLI demo smoke test。
- 扩展测试到 30 个，使用 `.venv/bin/python -m pytest` 运行结果为 `30 passed in 0.16s`。
- 完成 P3 mock LLM extractor 接口演示：`MockLLMExtractor` 不调用外部 API，内部委托确定性规则抽取。
- 扩展测试到 31 个，使用 `.venv/bin/python -m pytest` 运行结果为 `31 passed in 0.19s`。
- 完成 P3 embedding retrieval 接口预留：`mock_embed()` 和 `cosine_similarity()` 不调用外部模型。
- 扩展测试到 35 个，使用 `.venv/bin/python -m pytest` 运行结果为 `35 passed in 0.18s`。
- 完成 P3 离线 evaluation set：用 JSON 固定 feedback/query/expected 组合，防止检索质量回归。
- 扩展测试到 38 个，使用 `.venv/bin/python -m pytest` 运行结果为 `38 passed in 0.18s`。
- 完成 P3 轻量 CI：GitHub Actions 使用 Python 3.12，运行 compileall 和 pytest。
- 本地验证 CI 等价命令：`.venv/bin/python -m compileall memory_manager tests examples` 和 `.venv/bin/python -m pytest` 均通过。
- 完善 `pyproject.toml`：增加 build-system、README 元信息、空 runtime dependencies、`dev` optional dependency 和 setuptools package discovery。
- 再次验证 `.venv/bin/python -m compileall memory_manager tests examples` 和 `.venv/bin/python -m pytest`，结果为 `38 passed in 0.20s`。
- 完成轻量结构重构：拆出 `validation.py`、`rules.py`、`normalization.py`、`conflicts.py`、`lifecycle.py`，保持外部 API 不变。
- 重构后运行 `.venv/bin/python -m pytest`，结果为 `38 passed in 0.19s`。
- 完成大规模测试语料准备：新增 `tests/fixtures/dialogue_scenarios.md`，包含 60 个高变体 IM 对话场景。
- 完成机器可读对话测试夹具：新增 `tests/fixtures/dialogue_scenario_cases.json`，分为 `current_behavior` 和 `aspirational_quality`。
- 完成需求到测试矩阵：新增 `docs/REQUIREMENTS_TEST_MATRIX.md`，将 `Problem.md` 要求映射到现有测试、场景 ID 和后续测试工作。
- 完成 current behavior 对话场景批量测试：新增 `tests/test_dialogue_scenarios.py`，把当前可稳定支持的对话场景纳入 pytest。
- 完成 P1 输入校验场景测试：覆盖非法 `profile_id`、非法 `session_id`、缺失 `created_at` 和多种 timezone timestamp。
- 完成 P1 profile 隔离场景测试：使用重叠关键词验证不同 profile 不串 memory。
- 完成 P1 事务失败路径补强：覆盖 insert、merge 和 conflict status update 失败时 raw feedback 与 memory 回滚。
- 完成 P2 冲突和去重边界测试：覆盖不同地区偏好不误合并、同方向偏好不 supersede、不同 profile 冲突不互相影响。
- 完成 P2 recency 排序测试：在类型、重要度和关键词命中接近时，新 memory 排在旧 memory 前。
- 完成 SQLite 旧 schema 迁移测试：验证缺少 `expires_at` 列的旧数据库打开后可自动补列并继续写入读取。
- 扩展离线 evaluation set 到 12 个 case，并支持可选 `mode` 字段。
- 完成 P4 安全和 workload smoke test：注册 `security` / `slow` pytest markers，新增 SQL 注入风格字符串测试和 1000 条反馈 workload smoke test。
- 当前全量测试为 84 个，使用 `.venv/bin/python -m pytest` 运行结果为 `84 passed in 0.30s`。

## 待完成

- 可选：增加 ruff/mypy 等静态检查，但需要权衡依赖复杂度。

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
-> start transaction
-> save raw feedback
-> classify memory type
-> extract content, keywords, entities
-> supersede conflicting long-term preference when applicable
-> find duplicate memory under same profile_id and type
-> merge duplicate or insert new memory
-> commit transaction
-> return changed memories
```

## 读取流程

```text
profile_id + query
-> return [] when limit <= 0, empty profile_id, or empty query
-> load active memories under profile_id
-> extract query keywords
-> return [] when query has no known keywords
-> drop candidates without keyword overlap
-> score each candidate
-> sort by score desc and updated_at desc
-> return top-k context
```

## 当前检索评分

```text
score =
  keyword_overlap * 2.0
  + type_weight
  + importance
  + recency_score(updated_at)
  + hit_count_bonus
```

当前类型权重：

```python
TYPE_WEIGHTS = {
    "long_term_preference": 1.2,
    "project_negative_feedback": 1.1,
    "project_action": 1.0,
}
```

当前检索还有一个硬过滤：

```text
query keywords 与 memory keywords 没有交集
-> 不返回该 memory
```

## 当前测试覆盖

当前测试总数：`38`，分布在 `tests/test_memory_manager.py`、`tests/test_examples.py`、`tests/test_embeddings.py`、`tests/test_evaluation.py` 和 `tests/fixtures/evaluation_cases.json`。

- profile 隔离。
- 同文本不同 profile 不合并。
- 长期偏好、项目负反馈、项目推进检索。
- content 归一化、关键词 alias、多片段反馈抽取。
- 重复反馈 merge。
- limit 控制。
- 空 query、无关 query、`limit <= 0`。
- `recommendation` / `evaluation` 检索模式。
- 未分类反馈只保存 raw feedback。
- 简单冲突偏好 supersede。
- `project_action` TTL、`expires_at` 和 `expired` 状态。
- 输入校验：非 mapping、缺失字段、非法 timestamp、非法 profile/session id、非字符串字段、超长 message。
- SQLite 持久化重开。
- context manager 使用方式。
- 写入失败事务回滚。
- 损坏 JSON memory 字段和非法历史 timestamp 容错。
- MockLLMExtractor、mock embedding、CLI demo、basic example、离线 evaluation set。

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

## 补强路线图

### 已补强能力

- 安全性：SQL 全部使用参数绑定；不使用 `eval`、`subprocess`、网络请求或真实 API key；`.gitignore` 忽略 `.env`、`.env.*`、本地 SQLite 文件、虚拟环境和缓存。
- 可靠性：`add_feedback()` 使用事务封装 raw feedback 和 memory 写入；支持 SQLite 持久化重开；支持 context manager；memory 写入失败会回滚 raw feedback；非法历史 timestamp 不会拖垮检索。
- 鲁棒性：输入必须是 mapping；必填字段、字段类型、ISO timestamp、长度限制、标识符字符集都有测试；损坏 JSON list 字段会回退为空列表；未分类反馈只保存 raw feedback。
- 抽取质量：`content` 做轻度归一化，`source_message` 保留原文；投资语境同义词会展开为可检索关键词。
- 多记忆抽取：一句混合反馈可以拆成多个片段并产出多条 memory。
- 检索质量：按 profile 隔离；只读取 active memory；空 query、无关键词 query、无关键词交集时返回空；返回 `score` 和 `matched_keywords`。
- 场景排序：`get_context()` 支持 `mode="recommendation"` 和 `mode="evaluation"` 调整类型权重。
- 记忆生命周期：`project_action` 支持 90 天 hard TTL；`expire_memories(now)` 将过期 memory 标记为 `expired`。
- 冲突处理：长期偏好方向相反且关键词/实体有交集时，旧 memory 标记为 `superseded`。
- 工程交付：README、项目结构文档、工作流文档、示例脚本、CLI demo、CI 和 38 个测试已覆盖核心行为。
- 示例验证：`examples/basic_usage.py` 有 smoke test 覆盖。

### P1 安全与可靠性补强

- `db_path` 使用边界说明：当前作为本地库参数可接受；未来如果暴露成服务接口，应禁止用户直接控制路径。
- 可配置输入限制：当前 message/profile/session 长度是常量，后续可通过构造参数配置。

### P2 抽取与检索质量补强

- 分类优先级调整：当一句话同时包含偏好和负反馈时，考虑返回多条 memory，而不是只按固定优先级选一类。
- `min_score` 参数：当前使用关键词交集硬过滤；后续可以允许调用方设置更细粒度阈值。
- memory type 扩展：增加 `project_history`、`market_signal`、`temporary_state`，但要配套 TTL 和测试。

### P2 记忆生命周期补强

- 降权可配置：把 recency decay 参数从硬编码改成配置。
- 未来增加 `market_signal` 时应设置较短 TTL。

### P2 冲突处理补强

- 多条件冲突：处理“少推海外早期项目，但多看海外 growth 项目”这类局部覆盖。
- 局部 supersede：旧 memory 不是整条失效，而是按地区、阶段、行业拆分或部分覆盖。
- 冲突解释字段：记录 superseded reason，例如 `conflict_with=mem_xxx`。
- 冲突测试扩展：覆盖无交集不冲突、同方向不冲突、不同 profile 不冲突、局部交集冲突。

### P3 工程化补强

- CLI demo：提供 `python -m memory_manager.demo` 或 `memory-manager-demo`，展示写入和查询。
- 端到端示例测试：把 `examples/basic_usage.py` 纳入 pytest 或 smoke test。
- lint/type check：增加 ruff/mypy 或 pyright，但不要让依赖复杂度压过笔试主体。
- CI：增加 GitHub Actions 跑 pytest。
- pyproject 完善：已补充 package metadata、optional dev dependencies 和 setuptools package discovery。
- 评估集：已维护一组 query-memory expected results，用于检索质量回归；后续可以继续扩充样本。

### P3 LLM / Embedding 可选补强

- Mock LLM extractor：定义接口和 mock 实现，不调用真实 OpenAI API，不需要 key。
- 真实 LLM 接入方式：只从 `OPENAI_API_KEY` 环境变量读取；测试必须 mock；README 明确不要提交真实 key。
- Embedding 接口预留：已提供本地 deterministic mock；未来可在 memory 表增加 embedding 字段或单独表，但第一版不引入真实模型。
- Hybrid retrieval：关键词过滤作为第一层，embedding similarity 作为补充分数。

### 不建议现在做

- 不建议引入 LangChain、LlamaIndex、Mem0、Letta 作为核心依赖；可以在 README 解释借鉴思想。
- 不建议让测试依赖真实 OpenAI API、真实网络或真实 key。
- 不建议过早引入向量数据库；当前数据量和题目目标不需要。
- 不建议做复杂中文 NLP 依赖；固定词表加测试更稳。

## 工作原则

- 全程用中文记录分析和决策。
- 先做最小可行版本，不引入 LangChain、向量数据库或真实 LLM key。
- 每次开始新阶段前更新本文档。
- 每次项目结构变化后更新 `docs/PROJECT_STRUCTURE.md`。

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

## 待完成

- 可选：增加更完整的 CLI demo。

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

## 评估问题与补强计划

### 字段抽取标准

当前字段语义：

- `source_message`：原始证据，必须忠实保存用户原话，不做改写。
- `content`：可注入 prompt 的整理后记忆。当前 MVP 中基本等于原文，后续可以做轻度归一化。
- `entities`：业务对象或概念，例如 `海外项目`、`早期项目`、`商业化`。
- `keywords`：检索触发词，例如 `少推`、`早期`、`海外`、`项目`。

后续缺口：

- `content` 还没有做稳定归一化，例如把“以后少推太早期的海外项目”整理为“少推荐太早期的海外项目”。
- `entities` 和 `keywords` 依赖固定词表，同义词覆盖有限。
- 混合反馈目前只能抽一类 memory，不能从一句话里拆多条 memory。

### Mock LLM 与 Embedding

当前没有实现 mock LLM，也没有使用 embedding。

当前实现选择：

- 使用 rule-based extractor 作为 deterministic baseline。
- 使用 keyword overlap 作为 lightweight retrieval baseline。

这样做的理由：

- 不依赖真实 API key。
- 不需要下载模型。
- 评审可以直接运行。
- 行为可解释、可测试。

后续缺口：

- 如果需要演示 LLM 抽取接口，可以增加 `MockLLMExtractor`，但不要替代当前规则 baseline。
- 如果 memory 数量增长或 query 表达更发散，可以在 retrieval 层增加 embedding score。
- embedding 应作为关键词检索的补充，而不是第一版唯一检索依据。

### 安全性缺口

当前安全性较好：

- SQL 使用参数绑定，没有明显 SQL injection 风险。
- 没有 `eval`、`subprocess`、网络调用或真实 API key。
- SQLite 是本地依赖，外部攻击面小。

仍需补强：

- 更细的 `profile_id` / `session_id` 字符集约束，例如只允许字母、数字、下划线和短横线。
- 可配置的 message 长度上限。
- 如果未来把 `db_path` 暴露给外部用户，需要限制路径或由服务端配置。

### 可靠性缺口

当前可靠性对 MVP 足够，但还不是长期运行级别。

已实现：

- SQLite 本地持久化。
- 原始反馈和结构化 memory 分表保存。
- 重复 memory merge。
- profile 隔离。

仍需补强：

- `get_context()` 遇到非法 timestamp 会抛异常。
- 缺少 context manager 支持，调用方需要手动 `close()`。
- 缺少数据库 JSON 字段损坏时的容错策略。

### 鲁棒性缺口

当前规则抽取稳定，但语义覆盖有限。

已实现：

- 三类核心 memory 的关键词分类。
- 固定词表关键词和实体抽取。
- normalized content 去重。
- keyword Jaccard overlap 去重。

仍需补强：

- 双重否定会误判，例如“不要不推荐”。
- 混合反馈会丢信息，例如“海外项目可以推进，但太早期先别看”。
- 同义词覆盖不足，例如“出海”“种子轮”“GTM 弱”“go-to-market 弱”。
- 分类优先级固定，偏好词优先于负反馈词，可能覆盖更重要的负反馈。

### 检索质量缺口

当前检索逻辑：

```text
score =
  keyword_overlap * 2.0
  + type_weight
  + importance
  + recency_score
  + hit_count_bonus
```

已实现：

- profile-scoped candidate selection。
- active-only memory retrieval。
- 无 query keyword 或无关键词交集时不返回 memory。
- 返回 `matched_keywords` 解释命中原因。
- score 可解释。
- limit 控制 prompt 长度。

仍需补强：

- 还没有基于业务场景配置不同类型权重。
- 还没有 `min_score` 参数；当前采用关键词交集作为硬过滤。
- 排序没有业务场景开关，例如推荐项目时优先偏好，评估公司时优先负反馈。

### 记忆过期或降权

当前已实现：

- 基于 `updated_at` 的 `recency_score` 软降权。
- 越新的 memory 分数越高，旧 memory 时间分数逐渐降低。

当前未实现：

- hard expiration。
- TTL。
- `expired` status。
- 自动清理。
- 不同 memory type 的不同过期策略。

建议下一版：

- 增加 `expires_at` 或 `ttl_days`。
- 对 `market_signal` 使用较短 TTL。
- 对 `long_term_preference` 不硬过期，只做慢速降权。
- 对 `project_action` 根据项目周期设置中等 TTL。

### 冲突反馈处理

当前已预留：

- `status` 字段。
- `active` 和 `superseded` 常量。
- `get_context()` 默认只读取 active memory。
- 简单冲突规则：同为 `long_term_preference`、关键词或实体有交集、偏好方向相反时，旧 memory 标记为 `superseded`。

当前未实现：

- 多条件冲突，例如“少推海外早期项目，但多看海外 growth 项目”。
- 局部覆盖，例如只覆盖某个行业、地区或阶段。
- LLM/embedding 辅助的语义冲突判断。

当前简单规则：

```text
当新旧 memory 都是 long_term_preference
并且关键词或实体高度重合
并且方向词相反：
  少推 / 不要 / 降低关注
  vs
  多推 / 更关注 / 可以多看
则把旧 memory 标记为 superseded。
```

### 测试缺口

当前已有：

- `test_profile_isolation`
- `test_long_term_preference_retrieval`
- `test_project_negative_feedback_retrieval`
- `test_duplicate_feedback_merge`
- `test_limit_context`

建议补充：
- 可选：端到端示例脚本测试。

## 工作原则

- 全程用中文记录分析和决策。
- 先做最小可行版本，不引入 LangChain、向量数据库或真实 LLM key。
- 每次开始新阶段前更新本文档。
- 每次项目结构变化后更新 `docs/PROJECT_STRUCTURE.md`。

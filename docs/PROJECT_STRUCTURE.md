# 项目结构记录

## 当前结构

```text
investment-memory-manager/
├── .gitignore
├── memory_manager/
│   ├── __init__.py
│   ├── manager.py
│   ├── models.py
│   ├── storage.py
│   ├── extractor.py
│   ├── rules.py
│   ├── normalization.py
│   ├── retrieval.py
│   ├── validation.py
│   ├── conflicts.py
│   ├── lifecycle.py
│   ├── mock_llm.py
│   ├── embeddings.py
│   └── demo.py
├── tests/
│   ├── fixtures/
│   │   ├── dialogue_scenario_cases.json
│   │   ├── dialogue_scenarios.md
│   │   └── evaluation_cases.json
│   ├── test_embeddings.py
│   ├── test_dialogue_scenarios.py
│   ├── test_evaluation.py
│   ├── test_examples.py
│   ├── test_performance.py
│   ├── test_security.py
│   └── test_memory_manager.py
├── examples/
│   └── basic_usage.py
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   ├── REQUIREMENTS_TEST_MATRIX.md
│   └── WORKFLOW.md
├── Problem.md
├── README.md
├── requirements.txt
└── pyproject.toml
```

说明：

- `.gitignore` 忽略 Python 缓存、pytest 缓存、虚拟环境和本地 SQLite 文件。
- `.venv/` 是本地 Python 3.12.6 虚拟环境，已被 `.gitignore` 忽略。
- `Problem.md` 是题目文件，暂不改动。
- `README.md` 已补全项目目标、设计选择、流程、示例、测试方式和未来工作。
- `memory_manager/` 是核心包。
- `tests/` 包含 pytest 测试和小型离线 evaluation set。
- `examples/` 包含最小可运行示例。
- `docs/` 保存中文过程记录。

## 目标结构

```text
investment-memory-manager/
├── memory_manager/
│   ├── __init__.py
│   ├── manager.py
│   ├── models.py
│   ├── storage.py
│   ├── extractor.py
│   ├── rules.py
│   ├── normalization.py
│   ├── retrieval.py
│   ├── validation.py
│   ├── conflicts.py
│   ├── lifecycle.py
│   ├── mock_llm.py
│   ├── embeddings.py
│   └── demo.py
├── tests/
│   ├── fixtures/
│   │   ├── dialogue_scenario_cases.json
│   │   ├── dialogue_scenarios.md
│   │   └── evaluation_cases.json
│   ├── test_embeddings.py
│   ├── test_dialogue_scenarios.py
│   ├── test_evaluation.py
│   ├── test_examples.py
│   ├── test_performance.py
│   ├── test_security.py
│   └── test_memory_manager.py
├── examples/
│   └── basic_usage.py
├── .github/
│   └── workflows/
│       └── test.yml
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   ├── REQUIREMENTS_TEST_MATRIX.md
│   └── WORKFLOW.md
├── .env.example
├── .gitignore
├── Problem.md
├── README.md
├── requirements.txt
└── pyproject.toml
```

当前结构已经达到目标结构。

## 文件职责设计

- `memory_manager/__init__.py`：导出 `MemoryManager`。
- `memory_manager/manager.py`：对外主类，组合 storage、extractor、retrieval。
- `memory_manager/models.py`：memory type 常量、数据模型、序列化辅助函数。
- `memory_manager/storage.py`：SQLite 初始化、raw feedback 保存、memory CRUD、去重查询。
- `memory_manager/extractor.py`：反馈分段、分类调用、memory 数据抽取。
- `memory_manager/rules.py`：规则词表、关键词 alias、实体词表。
- `memory_manager/normalization.py`：content 归一化和文本 normalize。
- `memory_manager/retrieval.py`：query 关键词抽取、候选 memory 打分、排序。
- `memory_manager/validation.py`：输入字段、标识符和 timestamp 校验。
- `memory_manager/conflicts.py`：长期偏好冲突检测和 supersede 处理。
- `memory_manager/lifecycle.py`：memory 过期入口。
- `memory_manager/mock_llm.py`：不调用外部 API 的 mock LLM extractor 接口演示。
- `memory_manager/embeddings.py`：不调用外部模型的 deterministic mock embedding 接口。
- `memory_manager/demo.py`：包级 CLI demo，可用 `python -m memory_manager.demo` 运行。
- `tests/test_memory_manager.py`：核心行为测试。
- `tests/test_dialogue_scenarios.py`：读取 `dialogue_scenario_cases.json`，批量验证 current behavior 对话场景，并检查 aspirational cases 的文档结构。
- `tests/test_embeddings.py`：mock embedding 和 cosine similarity 测试。
- `tests/test_examples.py`：示例脚本和包级 demo smoke test。
- `tests/test_evaluation.py`：离线 evaluation set 回归测试。
- `tests/test_performance.py`：本地 1000 条反馈 workload smoke test，使用 `slow` marker。
- `tests/test_security.py`：SQL 注入风格字符串和 profile 泄漏防护测试。
- `tests/fixtures/dialogue_scenario_cases.json`：从高变体对话语料中抽取的机器可读测试候选，分为 `current_behavior` 和 `aspirational_quality` 两组。
- `tests/fixtures/dialogue_scenarios.md`：高变体 IM 对话语料，用于后续大规模分类、检索、冲突、鲁棒性和负例测试设计。
- `tests/fixtures/evaluation_cases.json`：固定 feedback/query/expected/mode 的离线检索质量回归集。
- `examples/basic_usage.py`：演示写入反馈、冲突处理和读取上下文。
- `.github/workflows/test.yml`：GitHub Actions，运行 compileall 和 pytest。
- `.env.example`：环境变量示例，不包含真实 key。
- `docs/REQUIREMENTS_TEST_MATRIX.md`：将 `Problem.md` 的要求映射到现有测试、对话场景 ID 和后续测试工作。
- `README.md`：项目目标、设计选择、运行方式、测试方式、未来工作。
- `requirements.txt`：最小依赖，优先只放测试依赖，例如 `pytest`。
- `pyproject.toml`：项目元信息和 pytest 配置。

## 当前测试覆盖

当前测试总数：`38`。

测试文件：

- `tests/test_memory_manager.py`：MemoryManager 核心行为，共覆盖写入、读取、去重、冲突、生命周期、输入校验和持久化。
- `tests/test_examples.py`：`examples/basic_usage.py` 和 `python -m memory_manager.demo` smoke test。
- `tests/test_embeddings.py`：mock embedding deterministic 行为、相关性倾向和错误输入。
- `tests/test_evaluation.py`：基于 `tests/fixtures/evaluation_cases.json` 的离线检索质量回归，支持可选检索 `mode`。

覆盖范围：

- profile 隔离和同文本不同 profile 不合并。
- 长期偏好、项目负反馈、项目推进三类核心 memory。
- content 归一化、关键词 alias、多片段反馈抽取。
- 重复反馈 merge 和 `hit_count` 更新。
- 空 query、无关 query、`limit <= 0`。
- `recommendation` / `evaluation` 检索模式。
- 未分类反馈只保存 raw feedback。
- 简单冲突偏好 supersede。
- `project_action` TTL、`expires_at` 和 `expired` 状态。
- 输入校验：非 mapping、缺失字段、非法 timestamp、非法 profile/session id、非字符串字段、超长 message。
- SQLite 持久化重开、context manager、写入失败事务回滚。
- 损坏 JSON memory 字段和非法历史 timestamp 容错。
- MockLLMExtractor、mock embedding、CLI demo、basic example、离线 evaluation set。

## 结构设计理由

这个拆分保持了笔试题需要的工程感，但没有过度抽象：

- `manager.py` 对外稳定，符合题目要求。
- `storage.py` 单独负责持久化，方便以后从 SQLite 换成 MongoDB 或 Postgres。
- `extractor.py` 单独负责规则抽取，方便以后替换为 LLM extractor。
- `retrieval.py` 单独负责检索评分，方便以后替换为 embedding retrieval。
- `models.py` 保留类型和字段约束，避免 magic string 分散在多个文件里。

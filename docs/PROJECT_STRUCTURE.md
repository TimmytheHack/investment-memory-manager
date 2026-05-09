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
│   │   └── evaluation_cases.json
│   ├── test_embeddings.py
│   ├── test_evaluation.py
│   ├── test_examples.py
│   └── test_memory_manager.py
├── examples/
│   └── basic_usage.py
├── docs/
│   ├── PROJECT_STRUCTURE.md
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
│   └── retrieval.py
├── tests/
│   └── test_memory_manager.py
├── examples/
│   └── basic_usage.py
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   └── WORKFLOW.md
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
- `examples/basic_usage.py`：演示写入反馈、冲突处理和读取上下文。
- `README.md`：项目目标、设计选择、运行方式、测试方式、未来工作。
- `requirements.txt`：最小依赖，优先只放测试依赖，例如 `pytest`。
- `pyproject.toml`：项目元信息和 pytest 配置。

## 当前测试覆盖

- `test_profile_isolation`：不同 `profile_id` 的 memory 隔离。
- `test_long_term_preference_retrieval`：长期偏好能被相关 query 取出。
- `test_project_negative_feedback_retrieval`：项目负反馈能被相关 query 取出。
- `test_duplicate_feedback_merge`：重复反馈合并到同一条 memory，并更新 `hit_count`。
- `test_limit_context`：读取结果遵守 `limit`。

## 结构设计理由

这个拆分保持了笔试题需要的工程感，但没有过度抽象：

- `manager.py` 对外稳定，符合题目要求。
- `storage.py` 单独负责持久化，方便以后从 SQLite 换成 MongoDB 或 Postgres。
- `extractor.py` 单独负责规则抽取，方便以后替换为 LLM extractor。
- `retrieval.py` 单独负责检索评分，方便以后替换为 embedding retrieval。
- `models.py` 保留类型和字段约束，避免 magic string 分散在多个文件里。

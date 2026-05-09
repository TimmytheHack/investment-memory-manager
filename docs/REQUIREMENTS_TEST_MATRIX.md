# 需求到测试矩阵

本文档将 `Problem.md` 中的需求映射到现有自动化测试和后续场景 ID，避免大规模测试变成没有需求来源的用例堆叠。

## 图例

- 现有测试：仓库里已经存在的 pytest 覆盖。
- 场景 ID：指向 `tests/fixtures/dialogue_scenarios.md` 和 `tests/fixtures/dialogue_scenario_cases.json` 中的场景。
- 状态：
  - `covered`：当前测试已经足够覆盖 MVP 需求。
  - `partially covered`：核心行为已测试，但语言变体、边界或真实场景覆盖还可以继续扩展。
  - `future`：超出当前 MVP 的目标能力。

## 矩阵

| 需求 ID | Problem.md 需求 | 现有测试 | 场景 ID | 状态 | 后续测试工作 |
|---|---|---|---|---|---|
| R-API-01 | 提供 `add_feedback(message: dict) -> list[dict]`。 | `test_long_term_preference_retrieval`, `test_project_negative_feedback_retrieval`, `test_mixed_feedback_extracts_multiple_memories`, `test_current_dialogue_scenario_cases` | SCN-002, SCN-003, SCN-010, SCN-060 | covered | 已有批量 fixture runner；后续仅在 API 变更时更新。 |
| R-API-02 | 提供 `get_context(profile_id, query, limit=5) -> list[dict]`。 | `test_long_term_preference_retrieval`, `test_limit_context`, `test_empty_query_returns_empty_context`, `test_unrelated_query_returns_empty_context`, `test_current_dialogue_scenario_cases` | SCN-031, SCN-032, SCN-033, SCN-034, SCN-056 | covered | 已覆盖 count、type、content、mode；后续可补 `matched_keywords` 精确断言。 |
| R-IN-01 | 输入至少包含 `profile_id`、`session_id`、`message`、`created_at`。 | `test_missing_required_fields`, `test_invalid_created_at`, `test_non_string_field_rejected`, `test_dialogue_validation_scenarios` | SCN-036, SCN-037, SCN-038, SCN-039, SCN-058 | covered | 仅当输入约束变化时增加边界值。 |
| R-CLS-01 | 区分项目推进类反馈。 | `test_mixed_feedback_extracts_multiple_memories`, `test_package_demo_runs`, `test_current_dialogue_scenario_cases`, `test_offline_evaluation_cases` | SCN-002, SCN-014, SCN-025, SCN-040, SCN-052, SCN-054 | covered | `shortlist`、`keep warm` 等弱动作表达仍属于后续质量提升。 |
| R-CLS-02 | 区分长期偏好类反馈。 | `test_long_term_preference_retrieval`, `test_keyword_aliases_support_investment_terms`, `test_current_dialogue_scenario_cases`, `test_offline_evaluation_cases` | SCN-001, SCN-005, SCN-006, SCN-012, SCN-017, SCN-041, SCN-055 | covered for MVP, partially covered for language variance | `别再推`、`长期看`、条件偏好保留在 `aspirational_quality`。 |
| R-CLS-03 | 区分项目负反馈类反馈。 | `test_project_negative_feedback_retrieval`, `test_context_mode_changes_type_priority`, `test_current_dialogue_scenario_cases`, `test_offline_evaluation_cases` | SCN-003, SCN-015, SCN-020, SCN-026, SCN-029, SCN-053 | covered for MVP, partially covered for soft negatives | English `weak/pass`、ROI、buyer persona、pricing、sarcasm 仍是后续质量提升。 |
| R-CLS-04 | 可选扩展市场信息、项目历史、临时状态等 memory type。 | 暂无真实类型；README 和 aspirational fixture 已说明 future work。 | SCN-011, SCN-021, SCN-022, SCN-024, SCN-050 | future | 等 schema 和 memory type 明确后再转入自动化测试。 |
| R-WR-01 | 保存原始反馈。 | `test_unknown_feedback_saved_without_memory`, `test_add_feedback_rolls_back_when_memory_write_fails` | SCN-007, SCN-059, SCN-060 | covered | 可选补充 mixed known/unknown batch 的 raw feedback count。 |
| R-WR-02 | 从反馈中抽取一条或多条 memory。 | `test_mixed_feedback_extracts_multiple_memories`, `test_mock_llm_extractor_is_deterministic_and_local`, `test_current_dialogue_scenario_cases` | SCN-008, SCN-010, SCN-030, SCN-034, SCN-048 | partially covered | 分号、`另外`、批量项目绑定、同项目正负混合仍是后续质量提升。 |
| R-WR-03 | 处理简单去重或合并。 | `test_duplicate_feedback_merge`, `test_same_text_different_profiles_not_merged`, `test_similar_preferences_with_different_regions_do_not_merge` | SCN-006, SCN-023, SCN-042, SCN-043 | covered for exact duplicate and false-positive prevention, partially covered for paraphrase | paraphrase merge 保留在 aspirational set，避免 MVP 过重。 |
| R-WR-04 | 保证不同 `profile_id` 的记忆隔离。 | `test_profile_isolation`, `test_same_text_different_profiles_not_merged`, `test_dialogue_profile_isolation_scenarios` | SCN-005, SCN-018, SCN-056 | covered | 若未来引入多租户存储，再增加跨存储隔离测试。 |
| R-WR-05 | 写入失败时不留下不一致数据。 | `test_add_feedback_rolls_back_when_memory_write_fails`, `test_add_feedback_rolls_back_when_merge_fails`, `test_add_feedback_rolls_back_when_conflict_status_update_fails` | SCN-057, SCN-060 | covered | 并发写或 DB lock 暂不在当前 scope。 |
| R-RD-01 | 按 `profile_id + query` 返回相关 memory。 | `test_long_term_preference_retrieval`, `test_project_negative_feedback_retrieval`, `test_offline_evaluation_cases`, `test_current_dialogue_scenario_cases` | SCN-031, SCN-032, SCN-055, SCN-060 | covered | 新词表或新 memory type 上线时再扩展。 |
| R-RD-02 | 不返回其它 profile 的 memory。 | `test_profile_isolation`, `test_same_text_different_profiles_not_merged`, `test_dialogue_profile_isolation_scenarios` | SCN-005, SCN-018 | covered | 若 storage 分层变化，再补隔离回归。 |
| R-RD-03 | 控制返回数量，避免 prompt 过长。 | `test_limit_context`, `test_limit_zero_returns_empty_context` | SCN-034 | covered | 可选增加超过 5 条 memory 的稳定 top-k fixture。 |
| R-RD-04 | 提供关键词、时间、类型权重等基本排序逻辑。 | `test_context_mode_changes_type_priority`, `test_recency_score_prefers_newer_equivalent_memory`, `test_invalid_memory_timestamp_uses_zero_recency_score` | SCN-031, SCN-032, SCN-040, SCN-041 | covered | scoring formula 变化时再补精确排序测试。 |
| R-RD-05 | 过滤空 query、无关 query、无关键词 query。 | `test_empty_query_returns_empty_context`, `test_unrelated_query_returns_empty_context`, `test_current_dialogue_scenario_cases` | SCN-033, SCN-056 | covered | 当前已纳入对话 fixture。 |
| R-DOC-01 | README 说明存储和检索方案选择。 | README 人工检查。 | Not scenario-based | covered | 可选增加文档标题 smoke test。 |
| R-DOC-02 | README 说明第一版 scope。 | README 人工检查。 | Not scenario-based | covered | 文档变化时人工复核即可。 |
| R-DOC-03 | README 说明 future work。 | README 人工检查。 | SCN-011, SCN-021, SCN-022, SCN-024 | covered | aspirational 场景已和 future work 对齐。 |
| R-TST-01 | 测试覆盖 profile 隔离。 | `test_profile_isolation`, `test_same_text_different_profiles_not_merged`, `test_dialogue_profile_isolation_scenarios` | SCN-005, SCN-018 | covered | 已有 scenario replay。 |
| R-TST-02 | 测试覆盖长期偏好能被后续取出。 | `test_long_term_preference_retrieval`, `test_keyword_aliases_support_investment_terms`, `test_offline_evaluation_cases` | SCN-005, SCN-017, SCN-041, SCN-055 | covered | 已覆盖 alias 和旧 timestamp。 |
| R-TST-03 | 测试覆盖项目负反馈能被相关 query 取出。 | `test_project_negative_feedback_retrieval`, `test_offline_evaluation_cases`, `test_current_dialogue_scenario_cases` | SCN-003, SCN-015, SCN-020, SCN-032 | covered | soft negative 保留为 aspirational。 |
| R-TST-04 | 测试覆盖重复反馈不会无限生成重复 memory。 | `test_duplicate_feedback_merge`, `test_similar_preferences_with_different_regions_do_not_merge` | SCN-006, SCN-023, SCN-042, SCN-043 | covered for MVP | paraphrase dedupe 是后续质量提升。 |
| R-LIM-01 | 可使用本地 JSON/SQLite。 | `test_sqlite_persistence_after_reopen`, `test_context_manager_closes_and_persists`, `test_existing_database_without_expires_at_is_migrated` | SCN-060 | covered | schema 再变化时补迁移测试。 |
| R-LIM-02 | 不需要接真实 IM 或数据库。 | example、demo 和所有测试均使用本地 SQLite/in-memory DB。 | SCN-047, SCN-048 | covered for MVP | 多消息上下文场景仍为 aspirational。 |
| R-LIM-03 | LLM 可以 mock，不提交真实 key。 | `test_mock_llm_extractor_is_deterministic_and_local`；`.env.example` 和 `.gitignore` 已覆盖；`test_sql_like_message_text_is_stored_as_plain_feedback` 覆盖滥用风格文本。 | Not scenario-based | covered | 仓库扩大时可加 secret scan。 |
| R-LIM-04 | 可混合使用规则、关键词、简单 embedding 等轻量方法。 | `test_mock_embedding_is_deterministic`, `test_mock_embedding_similarity_prefers_related_text` | SCN-055, SCN-056 | covered | 真实 hybrid retrieval 上线后再补排名测试。 |
| R-BONUS-01 | 支持记忆过期或降权。 | `test_project_action_expires_after_ttl`, `test_long_term_preference_does_not_hard_expire`, `test_current_dialogue_scenario_cases` | SCN-040, SCN-041 | covered | 已覆盖 TTL 边界和长期偏好不 hard expire。 |
| R-BONUS-02 | 支持简单冲突反馈处理。 | `test_conflict_preference_supersedes_old_memory`, `test_same_direction_preferences_do_not_supersede_each_other`, `test_conflicting_preferences_in_different_profiles_do_not_supersede`, `test_context_mode_changes_type_priority` | SCN-004, SCN-016, SCN-017, SCN-024, SCN-045 | covered for simple conflict and false-positive prevention, partially covered for conditional refinement | 条件化局部覆盖保留到 conditional memory 支持后。 |
| R-BONUS-03 | README 简单说明借鉴的 memory system 思想。 | README strategy notes 人工检查。 | Not scenario-based | covered | 可选加文档 smoke test。 |

## 推荐 Fixture 使用方式

1. `tests/test_dialogue_scenarios.py` 已读取 `tests/fixtures/dialogue_scenario_cases.json`。
2. 默认只参数化 `current_behavior`、`validation_behavior` 和 `profile_isolation_behavior`。
3. `aspirational_quality` 只检查结构完整性，不作为当前必须通过的行为断言。
4. 后续每实现一个新能力，再把对应 aspirational case 转成 current behavior。
5. 行为断言优先保持稳定：memory count/type/content、retrieval top type/content、status counts、validation errors。

## 基于风险的后续优先级

P1:

- Validation edge cases: SCN-036, SCN-037, SCN-038, SCN-039, SCN-058.
- Profile isolation: SCN-005, SCN-018.
- Transaction and persistence: SCN-057, SCN-060.

P2:

- Conflict and dedupe quality: SCN-006, SCN-016, SCN-017, SCN-023, SCN-042, SCN-043.
- Retrieval ranking and query filtering: SCN-031, SCN-032, SCN-033, SCN-034, SCN-055, SCN-056.

P3:

- Future memory types and language quality: SCN-011, SCN-021, SCN-022, SCN-024, SCN-026, SCN-027, SCN-035, SCN-047, SCN-048, SCN-050.

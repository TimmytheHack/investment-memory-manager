# Requirements to Test Matrix

Purpose: map each requirement in `Problem.md` to existing automated tests and future scenario IDs. This keeps large-scale testing tied to the original assignment instead of becoming an unstructured case pile.

Legend:

- Existing tests: pytest coverage already present in the repo.
- Scenario IDs: references into `tests/fixtures/dialogue_scenarios.md` and `tests/fixtures/dialogue_scenario_cases.json`.
- Status:
  - `covered`: existing pytest coverage is enough for the MVP requirement.
  - `partially covered`: core behavior is tested, but large-scale or edge coverage should be expanded.
  - `future`: desirable capability beyond current MVP behavior.

## Matrix

| Req ID | Problem.md Requirement | Existing Tests | Scenario IDs | Status | Next Test Work |
|---|---|---|---|---|---|
| R-API-01 | Provide `add_feedback(message: dict) -> list[dict]`. | `test_long_term_preference_retrieval`, `test_project_negative_feedback_retrieval`, `test_mixed_feedback_extracts_multiple_memories` | SCN-002, SCN-003, SCN-010, SCN-060 | covered | Add parametrized fixture runner for `current_behavior` cases. |
| R-API-02 | Provide `get_context(profile_id, query, limit=5) -> list[dict]`. | `test_long_term_preference_retrieval`, `test_limit_context`, `test_empty_query_returns_empty_context`, `test_unrelated_query_returns_empty_context` | SCN-031, SCN-032, SCN-033, SCN-034, SCN-056 | covered | Add matrix-driven query assertions for expected count, type, content, and matched keywords. |
| R-IN-01 | Input includes at least `profile_id`, `session_id`, `message`, `created_at`. | `test_missing_required_fields`, `test_invalid_created_at`, `test_non_string_field_rejected`, `test_dialogue_validation_scenarios` | SCN-036, SCN-037, SCN-038, SCN-039, SCN-058 | covered | Add more boundary values only if input constraints change. |
| R-CLS-01 | Classify project action feedback. | `test_mixed_feedback_extracts_multiple_memories`, `test_package_demo_runs` | SCN-002, SCN-014, SCN-025, SCN-040, SCN-052, SCN-054 | covered | Expand action patterns for shortlist, keep-warm, and low-confidence action strength. |
| R-CLS-02 | Classify long-term preference feedback. | `test_long_term_preference_retrieval`, `test_keyword_aliases_support_investment_terms` | SCN-001, SCN-005, SCN-006, SCN-012, SCN-017, SCN-041, SCN-055 | covered for MVP, partially covered for language variance | Add current-behavior tests from SCN-005/055 and future tests for `别再推`, `长期看`, and conditional preferences. |
| R-CLS-03 | Classify project negative feedback. | `test_project_negative_feedback_retrieval`, `test_context_mode_changes_type_priority` | SCN-003, SCN-015, SCN-020, SCN-026, SCN-029, SCN-053 | covered for MVP, partially covered for soft negatives | Add negative pattern tests for English `weak/pass`, ROI, buyer persona, pricing, and sarcasm. |
| R-CLS-04 | Optionally support extended memory types such as market information, project history, temporary state. | None for real types; README describes future work. | SCN-011, SCN-021, SCN-022, SCN-024, SCN-050 | future | Keep these in `aspirational_quality` until model and schema support exist. |
| R-WR-01 | Save original feedback. | `test_unknown_feedback_saved_without_memory`, `test_add_feedback_rolls_back_when_memory_write_fails` | SCN-007, SCN-059, SCN-060 | covered | Add test asserting raw feedback count for mixed known/unknown replay batches. |
| R-WR-02 | Extract one or more memories from feedback. | `test_mixed_feedback_extracts_multiple_memories`, `test_mock_llm_extractor_is_deterministic_and_local` | SCN-008, SCN-010, SCN-030, SCN-034, SCN-048 | partially covered | Add clause-splitting tests for semicolon, `另外`, batch project lists, and same-project action-plus-negative. |
| R-WR-03 | Handle simple dedupe or merge. | `test_duplicate_feedback_merge`, `test_same_text_different_profiles_not_merged`, `test_similar_preferences_with_different_regions_do_not_merge` | SCN-006, SCN-023, SCN-042, SCN-043 | covered for exact duplicate and false-positive prevention, partially covered for paraphrase | Keep paraphrase merge in aspirational set until dedupe logic improves. |
| R-WR-04 | Guarantee memory isolation across different `profile_id`. | `test_profile_isolation`, `test_same_text_different_profiles_not_merged`, `test_dialogue_profile_isolation_scenarios` | SCN-005, SCN-018, SCN-056 | covered | Add more profiles only if new namespaces are introduced. |
| R-WR-05 | Writes should be reliable and not leave inconsistent raw feedback when memory write fails. | `test_add_feedback_rolls_back_when_memory_write_fails`, `test_add_feedback_rolls_back_when_merge_fails`, `test_add_feedback_rolls_back_when_conflict_status_update_fails` | SCN-057, SCN-060 | covered | Add DB-locked behavior only if concurrent writes enter scope. |
| R-RD-01 | Return relevant memory by `profile_id + query`. | `test_long_term_preference_retrieval`, `test_project_negative_feedback_retrieval`, `test_offline_evaluation_cases`, `test_current_dialogue_scenario_cases` | SCN-031, SCN-032, SCN-055, SCN-060 | covered | Expand only when new vocabulary or memory types are implemented. |
| R-RD-02 | Do not return other profiles' memories. | `test_profile_isolation`, `test_same_text_different_profiles_not_merged`, `test_dialogue_profile_isolation_scenarios` | SCN-005, SCN-018 | covered | Add cross-storage isolation tests only if storage layer changes. |
| R-RD-03 | Control returned memory count to avoid long prompts. | `test_limit_context`, `test_limit_zero_returns_empty_context` | SCN-034 | covered | Add deterministic top-k ordering fixture with more than 5 memories. |
| R-RD-04 | Provide ranking logic using keyword match, recency, type weight, or similar. | `test_context_mode_changes_type_priority`, `test_recency_score_prefers_newer_equivalent_memory`, `test_invalid_memory_timestamp_uses_zero_recency_score` | SCN-031, SCN-032, SCN-040, SCN-041 | covered | Add more ranking tests only if scoring formula changes. |
| R-RD-05 | Filter empty, unrelated, or non-keyword queries. | `test_empty_query_returns_empty_context`, `test_unrelated_query_returns_empty_context` | SCN-033, SCN-056 | covered | Add no-keyword current-behavior fixture runner. |
| R-DOC-01 | README explains storage/retrieval choice and why. | README checked manually. | Not scenario-based | covered | Optional documentation smoke test can assert key headings exist. |
| R-DOC-02 | README explains first version scope. | README checked manually. | Not scenario-based | covered | Add docs checklist if the project becomes larger. |
| R-DOC-03 | README explains future work. | README checked manually. | SCN-011, SCN-021, SCN-022, SCN-024 | covered | Link aspirational scenario classes to future work sections. |
| R-TST-01 | Tests cover profile isolation. | `test_profile_isolation`, `test_same_text_different_profiles_not_merged` | SCN-005, SCN-018 | covered | Add scenario-fixture replay. |
| R-TST-02 | Tests cover long-term preference retrieval in later round. | `test_long_term_preference_retrieval`, `test_keyword_aliases_support_investment_terms` | SCN-005, SCN-017, SCN-041, SCN-055 | covered | Add alias and old-timestamp scenario tests. |
| R-TST-03 | Tests cover project negative feedback retrieval. | `test_project_negative_feedback_retrieval`, `test_offline_evaluation_cases` | SCN-003, SCN-015, SCN-020, SCN-032 | covered | Add English and soft-negative aspirational cases once vocabulary expands. |
| R-TST-04 | Tests cover duplicate feedback does not create unlimited duplicate memories. | `test_duplicate_feedback_merge` | SCN-006, SCN-023, SCN-042, SCN-043 | partially covered | Add paraphrase dedupe and similar-but-distinct non-merge tests. |
| R-LIM-01 | Implementation may use local JSON/SQLite. | SQLite integration covered by `test_sqlite_persistence_after_reopen`, `test_context_manager_closes_and_persists`, `test_existing_database_without_expires_at_is_migrated` | SCN-060 | covered | Add explicit migration tests only when schema changes again. |
| R-LIM-02 | No need to connect real IM or database. | Example and demo use local in-memory DB. | SCN-047, SCN-048 | covered for MVP | Keep conversation-level cases aspirational until API supports multi-message context. |
| R-LIM-03 | LLM may be mocked; do not submit real keys. | `test_mock_llm_extractor_is_deterministic_and_local`; `.env.example` and `.gitignore` present; `test_sql_like_message_text_is_stored_as_plain_feedback` covers abuse-style plain text handling. | Not scenario-based | covered | Optional secret-scan CI step if repository grows. |
| R-LIM-04 | May use rules, keywords, simple embedding, or lightweight methods. | `test_mock_embedding_is_deterministic`, `test_mock_embedding_similarity_prefers_related_text` | SCN-055, SCN-056 | covered | Add hybrid retrieval tests only after real ranking uses embeddings. |
| R-BONUS-01 | Support memory expiration or decay. | `test_project_action_expires_after_ttl`, `test_long_term_preference_does_not_hard_expire` | SCN-040, SCN-041 | covered | Add boundary checks for just-before, exact, and just-after TTL. |
| R-BONUS-02 | Support simple conflict feedback handling. | `test_conflict_preference_supersedes_old_memory`, `test_same_direction_preferences_do_not_supersede_each_other`, `test_conflicting_preferences_in_different_profiles_do_not_supersede`, `test_context_mode_changes_type_priority` | SCN-004, SCN-016, SCN-017, SCN-024, SCN-045 | covered for simple conflict and false-positive prevention, partially covered for conditional refinement | Keep partial-overlap refinement in aspirational set until conditional memory support exists. |
| R-BONUS-03 | README includes simple research or borrowed memory-system ideas. | README strategy notes checked manually. | Not scenario-based | covered | Optional docs checklist test for strategy note headings. |

## Recommended Fixture Conversion Plan

1. Add `tests/test_dialogue_scenarios.py`.
2. Load `tests/fixtures/dialogue_scenario_cases.json`.
3. Parametrize only `current_behavior` at first.
4. Keep `aspirational_quality` skipped or outside pytest until each missing capability is intentionally implemented.
5. For each converted case, assert only stable behavior: memory count/type/content, retrieval top type/content, status counts, and validation errors.

## Risk-Based Priority

P1:

- Validation edge cases: SCN-036, SCN-037, SCN-038, SCN-039, SCN-058.
- Profile isolation: SCN-005, SCN-018.
- Transaction and persistence: SCN-057, SCN-060.

P2:

- Conflict and dedupe quality: SCN-006, SCN-016, SCN-017, SCN-023, SCN-042, SCN-043.
- Retrieval ranking and query filtering: SCN-031, SCN-032, SCN-033, SCN-034, SCN-055, SCN-056.

P3:

- Future memory types and language quality: SCN-011, SCN-021, SCN-022, SCN-024, SCN-026, SCN-027, SCN-035, SCN-047, SCN-048, SCN-050.

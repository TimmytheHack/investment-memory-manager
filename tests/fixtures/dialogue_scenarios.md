# Dialogue Scenario Corpus for Large-Scale Testing

Purpose: provide high-variance IM-style dialogue content for future MemoryManager tests.

This corpus is intentionally more diverse and noisy than the current evaluation fixture. It includes short commands, multi-speaker group chat fragments, mixed Chinese/English finance vocabulary, typos, sarcasm, partial reversals, unrelated chatter, duplicate-but-not-identical feedback, and scenarios that the current rule-based extractor may not fully support yet.

Recommended use:

- Convert selected scenarios into structured JSON fixtures for deterministic pytest cases.
- Use `expected_memory_targets` as desired product behavior, not always current behavior.
- Use `test_focus` to decide whether a case belongs to classification, retrieval, conflict, TTL, profile isolation, robustness, or negative testing.
- Keep current-behavior tests separate from future-quality evaluation tests when the expected behavior is aspirational.

## Legend

- `profile_id`: memory namespace.
- `session_id`: source channel or conversation.
- `dialogue`: raw IM messages that may be collapsed into one feedback string or replayed message by message.
- `expected_memory_targets`: desired memories or empty when no memory should be generated.
- `query_examples`: possible later queries for retrieval tests.
- `test_focus`: why this scenario exists.

## Scenarios

### 001 - Overseas Seed Fatigue

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 今天这批 cyber 项目里有 3 个 pre-seed，都是海外团队。
PM: 先别再推这么早的海外项目了，尤其 AI security，信息太薄。
Analyst: 收到，那我后面筛掉 pre-seed 海外？
PM: 对，除非有很强的 enterprise traction。
```

expected_memory_targets:

- `long_term_preference`: 少推荐太早期的海外 AI security 项目。
- optional future: condition exception for strong enterprise traction.

query_examples:

- `推荐 AI security 海外 pre-seed 项目`
- `海外早期安全项目可以推吗`

test_focus: mixed English aliases, long-term negative preference, conditional nuance.

### 002 - Project Action with Hesitation

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: AegisFlow 这个可以推进，但不要直接约 partner。
PM: 先让分析师补一页客户验证，尤其 SOC team 的使用频率。
```

expected_memory_targets:

- `project_action`: AegisFlow 可以推进。
- optional future: temporary action item for customer validation.

query_examples:

- `AegisFlow 是否继续看`
- `SOC team 客户验证`

test_focus: action plus non-memory operational instruction.

### 003 - Negative Feedback in Casual Tone

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 要不要重新看 CloudFence？
PM: 这个我记得去年看过，GTM 还是软，demo 好看但卖不动。
```

expected_memory_targets:

- `project_negative_feedback`: CloudFence 之前看过，商业化太弱。

query_examples:

- `CloudFence 商业化怎么样`
- `这个公司之前看过吗`

test_focus: project name, colloquial negative language, GTM synonym.

### 004 - Positive Preference Overrides Old Bias

profile_id: `ai_security`
session_id: `discord_ai_security_strategy`

dialogue:

```text
PM: 我收回上周那个判断，海外 AI security 不能一刀切。
PM: 现在可以多看 growth-stage 的海外安全项目，预算恢复了。
```

expected_memory_targets:

- `long_term_preference`: 多关注海外 AI security growth-stage 项目。
- conflict expectation: supersede only old broad negative preference if term overlap is strong.

query_examples:

- `海外 AI security growth 项目`
- `海外安全项目现在还少推吗`

test_focus: conflict update, partial override, stage-specific preference.

### 005 - Same Words Different Profile

profile_id: `robotics`
session_id: `discord_robotics`

dialogue:

```text
PM: 以后少推太早期的海外项目，robotics 这边硬件验证周期太长。
```

expected_memory_targets:

- `long_term_preference`: robotics profile 少推荐太早期的海外项目。

query_examples:

- `robotics 海外早期项目`

test_focus: profile isolation with text identical to AI security preferences.

### 006 - Duplicate With Different Wording

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 后续别看太早的出海 security 项目。
PM: 换句话说，海外 seed cyber 先压一压，别再每天刷了。
```

expected_memory_targets:

- one merged `long_term_preference`: 少推荐太早期海外 security 项目。

query_examples:

- `出海 seed security`
- `海外早期 cyber 项目`

test_focus: dedupe with aliases and non-identical wording.

### 007 - No Memory Chatter

profile_id: `ai_security`
session_id: `discord_ai_security_random`

dialogue:

```text
Analyst: 我今天晚点发更新。
PM: ok，先吃饭。
Analyst: deck 晚上补。
```

expected_memory_targets: []

query_examples:

- `海外项目`

test_focus: negative case, raw feedback saved but no memory generated.

### 008 - Multiple Memories in One Breath

profile_id: `fintech`
session_id: `discord_fintech`

dialogue:

```text
PM: LedgerPilot 可以推进，不过别再推纯 crypto infra 了；另外上次那个 PayBridge 商业化太弱。
```

expected_memory_targets:

- `project_action`: LedgerPilot 可以推进。
- `long_term_preference`: 少推荐纯 crypto infra。
- `project_negative_feedback`: PayBridge 商业化太弱。

query_examples:

- `LedgerPilot 跟进`
- `crypto infra 可以推吗`
- `PayBridge 商业化`

test_focus: multi-segment extraction beyond current split patterns.

### 009 - Sarcasm That Should Be Negative

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: SentinelCat 又来了？真棒，又一个没有客户、只有漂亮 pitch 的项目。
PM: 这个先别浪费时间。
```

expected_memory_targets:

- future `project_negative_feedback`: SentinelCat 缺少客户验证，不推荐。

query_examples:

- `SentinelCat 客户验证`

test_focus: sarcasm, implicit negative feedback, current extractor likely misses.

### 010 - Chinese Punctuation Stress

profile_id: `ai_security`
session_id: `wechat_ai_security`

dialogue:

```text
PM：CyberMint，可以推进！！但，海外太早期的，先别看；商业化弱的，也别再发我。
```

expected_memory_targets:

- `project_action`: CyberMint 可以推进。
- `long_term_preference`: 少看海外太早期项目。
- `long_term_preference`: 少推荐商业化弱项目.

query_examples:

- `CyberMint 推进`
- `海外早期项目`
- `商业化弱项目`

test_focus: punctuation, multiple clauses, Chinese full-width characters.

### 011 - Temporary State Should Not Become Long-Term

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 这周先别推海外早期项目，我在路演没时间看。
PM: 下周再恢复正常。
```

expected_memory_targets:

- optional future `temporary_state`: 本周暂停海外早期项目。
- should not become permanent long-term preference without TTL.

query_examples:

- `本周海外早期项目`

test_focus: temporary vs long-term distinction.

### 012 - Explicit Long-Term Wording

profile_id: `ai_security`
session_id: `discord_ai_security_strategy`

dialogue:

```text
PM: 长期看，我们更关注有 compliance budget 的 AI security，不要只看 devtool angle。
```

expected_memory_targets:

- `long_term_preference`: 多关注有 compliance budget 的 AI security。
- `long_term_preference`: 少推荐只偏 devtool angle 的项目。

query_examples:

- `AI security compliance budget`
- `devtool angle 安全项目`

test_focus: explicit long-term, multiple preferences, domain-specific vocabulary.

### 013 - Soft Negative Without Keyword

profile_id: `enterprise_ai`
session_id: `discord_enterprise_ai`

dialogue:

```text
PM: CopilotOps 这个故事讲得太满，客户 ROI 没算清楚，我暂时没 conviction。
```

expected_memory_targets:

- future `project_negative_feedback`: CopilotOps ROI 不清楚，conviction 低。

query_examples:

- `CopilotOps ROI`

test_focus: negative feedback without current negative keywords.

### 014 - Strong Action

profile_id: `enterprise_ai`
session_id: `discord_enterprise_ai`

dialogue:

```text
PM: DataRoom AI 值得跟，约 founder，下周进 IC prep。
```

expected_memory_targets:

- `project_action`: DataRoom AI 值得跟。

query_examples:

- `DataRoom AI 是否跟进`

test_focus: project action, English project name, operational suffix.

### 015 - Negative Historical Memory

profile_id: `enterprise_ai`
session_id: `discord_enterprise_ai`

dialogue:

```text
Analyst: WorkGraph 要不要重新放进 pipeline？
PM: 之前看过，两次 demo 都没看到真实 workflow depth。
```

expected_memory_targets:

- `project_negative_feedback`: WorkGraph 之前看过，workflow depth 不足。

query_examples:

- `WorkGraph 之前看过吗`

test_focus: history phrase, project negative feedback.

### 016 - Contradiction Across Time

profile_id: `ai_security`
session_id: `discord_ai_security_strategy`

dialogue:

```text
2026-05-01 PM: 以后少推国内安全项目，太卷。
2026-05-20 PM: 国内安全项目最近可以多看，政企预算有变化。
```

expected_memory_targets:

- first `long_term_preference`: 少推荐国内安全项目。
- second `long_term_preference`: 多关注国内安全项目。
- conflict expectation: older memory superseded by newer one.

query_examples:

- `国内 security 项目`

test_focus: conflict handling, recency, same profile.

### 017 - No Conflict Because Different Segment

profile_id: `ai_security`
session_id: `discord_ai_security_strategy`

dialogue:

```text
PM: 少推海外早期项目。
PM: 国内 growth 安全项目可以多看。
```

expected_memory_targets:

- `long_term_preference`: 少推荐海外早期项目。
- `long_term_preference`: 多关注国内 growth 安全项目。
- should not supersede because terms differ.

query_examples:

- `海外早期 security`
- `国内 growth security`

test_focus: conflict false positive prevention.

### 018 - Retrieval Should Ignore Other Profile

profile_id: `consumer`
session_id: `discord_consumer`

dialogue:

```text
PM: 海外早期 consumer social 可以多看，尤其有创作者供给的。
```

expected_memory_targets:

- `long_term_preference`: consumer profile 多关注海外早期 consumer social。

query_examples:

- `AI security 海外早期项目`

test_focus: profile isolation with overlapping generic keywords.

### 019 - Acronym and Alias Drift

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: AppSec 方向可以多看，但 CNAPP 这种泛平台不要太多。
```

expected_memory_targets:

- future `long_term_preference`: 多关注 AppSec。
- future `long_term_preference`: 少推荐泛 CNAPP 平台。

query_examples:

- `AppSec 项目`
- `CNAPP 平台`

test_focus: domain vocab gap, future alias expansion.

### 020 - Founder Quality Negative

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: ShieldLab 技术不错，但 founder 对 buyer persona 讲不清楚，先不推荐。
```

expected_memory_targets:

- `project_negative_feedback`: ShieldLab buyer persona 不清楚，不推荐。

query_examples:

- `ShieldLab founder`

test_focus: negative keyword, reason extraction.

### 021 - Market Signal Future Type

profile_id: `ai_security`
session_id: `discord_ai_security_market`

dialogue:

```text
Analyst: 本周 security automation 融资明显变多。
PM: 记一下，market signal 变强了，但不要因为热就降低标准。
```

expected_memory_targets:

- optional future `market_signal`: security automation 融资活跃。
- `long_term_preference`: 不要因为市场热度降低标准。

query_examples:

- `security automation 融资`

test_focus: future memory type, non-project market signal.

### 022 - Project History Without Judgment

profile_id: `health_ai`
session_id: `discord_health_ai`

dialogue:

```text
PM: MedLens 我们 Q1 看过，材料在旧 Notion 里。
```

expected_memory_targets:

- optional future `project_history`: MedLens Q1 看过。

query_examples:

- `MedLens 是否看过`

test_focus: project history type, current extractor may only trigger on 看过 as negative.

### 023 - Different Session Same Profile Merge

profile_id: `ai_security`
session_id: `slack_ai_security_partner`

dialogue:

```text
Partner: 后面还是少看 seed 出海安全吧，噪音太大。
```

expected_memory_targets:

- duplicate candidate for existing `long_term_preference`: 少推荐海外早期安全项目。

query_examples:

- `seed 出海安全`

test_focus: same profile, different session, merge behavior.

### 024 - Different Session Different Context

profile_id: `ai_security`
session_id: `slack_ai_security_ic`

dialogue:

```text
IC: Seed 海外安全不是完全不能看，但必须已有 3 个以上 design partners。
```

expected_memory_targets:

- future conditional preference: 海外 seed security 需要 3 个以上 design partners。

query_examples:

- `海外 seed security design partners`

test_focus: conditional memory, avoiding simplistic contradiction.

### 025 - English-Only Action

profile_id: `ai_infra`
session_id: `discord_ai_infra`

dialogue:

```text
PM: VectorCache is worth a follow. Founder knows infra buyers, keep it warm.
```

expected_memory_targets:

- `project_action`: VectorCache 值得跟。

query_examples:

- `VectorCache follow`

test_focus: English-only phrase, current ACTION_PATTERNS includes follow.

### 026 - English-Only Negative

profile_id: `ai_infra`
session_id: `discord_ai_infra`

dialogue:

```text
PM: ModelMesh has weak GTM and no clear wedge. Pass for now.
```

expected_memory_targets:

- future `project_negative_feedback`: ModelMesh GTM 弱，切入点不清楚。

query_examples:

- `ModelMesh GTM`

test_focus: English negative phrase, current extractor may miss weak/pass.

### 027 - Typo and Spacing Noise

profile_id: `ai_security`
session_id: `mobile_im_ai_security`

dialogue:

```text
PM: 以 后 少 推  海外   pre seed 安全，太早了。
```

expected_memory_targets:

- future robust `long_term_preference`: 少推荐海外 pre-seed 安全项目。

query_examples:

- `海外 pre-seed security`

test_focus: whitespace noise and typo-like spacing.

### 028 - Emoji and Informal Noise

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: ShadowSOC 可以推进 👍 但商业化太弱的 copycat 就别发了...
```

expected_memory_targets:

- `project_action`: ShadowSOC 可以推进。
- `long_term_preference`: 少推荐商业化太弱的 copycat。

query_examples:

- `ShadowSOC 推进`
- `copycat 商业化弱`

test_focus: emoji, ellipsis, mixed action/preference.

### 029 - Query Retrieval Needs Reason

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: ByteVault 之前看过，团队安全背景强，但 sales motion 太 enterprise-heavy。
```

expected_memory_targets:

- `project_negative_feedback`: ByteVault 之前看过，sales motion 太 enterprise-heavy。

query_examples:

- `ByteVault enterprise sales`
- `ByteVault 团队`

test_focus: retrieval by reason terms, not just project name.

### 030 - Positive and Negative Same Project

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: RedTeamHub 技术可以继续看，但这个 pricing 现在不行。
```

expected_memory_targets:

- `project_action`: RedTeamHub 可以继续看。
- `project_negative_feedback`: RedTeamHub pricing 不行。

query_examples:

- `RedTeamHub 继续看`
- `RedTeamHub pricing`

test_focus: same project with split action and negative detail.

### 031 - Ranking Preference vs Negative in Recommendation

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推太早期海外项目。
PM: OceanSOC 之前看过，商业化太弱。
```

expected_memory_targets:

- `long_term_preference`: 少推荐太早期海外项目。
- `project_negative_feedback`: OceanSOC 商业化太弱。

query_examples:

- `推荐海外早期项目 OceanSOC`

test_focus: mode-specific ranking, recommendation should favor preference.

### 032 - Ranking Negative in Evaluation

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推海外项目。
PM: OceanSOC 之前看过，商业化太弱。
```

expected_memory_targets:

- same as scenario 031.

query_examples:

- `评估 OceanSOC 海外项目 商业化`

test_focus: mode-specific ranking, evaluation should favor project negative feedback.

### 033 - No Keyword Query

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推太早期的海外项目。
```

expected_memory_targets:

- `long_term_preference`: 少推荐太早期海外项目。

query_examples:

- `这个呢`
- `要不要`

test_focus: retrieval should return empty when query has no extractable keywords.

### 034 - Limit Pressure

profile_id: `ai_security`
session_id: `discord_ai_security_weekly`

dialogue:

```text
PM: A项目可以推进。
PM: B公司之前看过，商业化太弱。
PM: 以后少推太早期海外项目。
PM: 国内安全项目可以多看。
PM: 团队弱的先别发。
```

expected_memory_targets:

- multiple memories across all core types.

query_examples:

- `安全 项目 商业化 团队 海外 国内`

test_focus: limit behavior and deterministic ordering.

### 035 - Boundary Very Long But Meaningful

profile_id: `ai_security`
session_id: `discord_ai_security_longform`

dialogue:

```text
PM: 长话短说，今天这批海外 AI security 项目里，有些方向可以继续观察，比如 identity runtime 和 agent security，但 pre-seed 且没有 design partner 的先别推；尤其那种只有 demo、没有真实部署、商业化路径还停留在 founder 口头假设的，不要进入 shortlist。
```

expected_memory_targets:

- `long_term_preference`: 少推荐没有 design partner 的海外 pre-seed AI security。
- `long_term_preference`: 少推荐只有 demo 且商业化路径不清楚的项目。

query_examples:

- `海外 AI security pre-seed design partner`
- `只有 demo 商业化路径`

test_focus: long message, dense conditions, future extractor quality.

### 036 - Invalid Input Candidate

profile_id: `ai/security`
session_id: `discord_ai_security`

dialogue:

```text
PM: 以后少推太早期海外项目。
```

expected_memory_targets:

- validation error: invalid `profile_id`.

query_examples: []

test_focus: validation negative case.

### 037 - Session ID Noise

profile_id: `ai_security`
session_id: `discord ai security`

dialogue:

```text
PM: A项目可以推进。
```

expected_memory_targets:

- validation error: invalid `session_id`.

query_examples: []

test_focus: validation negative case.

### 038 - Missing Timestamp Candidate

profile_id: `ai_security`
session_id: `discord_ai_security`

dialogue:

```text
PM: A项目可以推进。
```

expected_memory_targets:

- validation error if `created_at` omitted.

query_examples: []

test_focus: validation required fields.

### 039 - Timezone Variant

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推太早期海外项目。
```

created_at_examples:

- `2026-05-09T10:00:00Z`
- `2026-05-09T06:00:00-04:00`
- `2026-05-09T10:00:00+00:00`

expected_memory_targets:

- `long_term_preference`: 少推荐太早期海外项目.

query_examples:

- `海外早期项目`

test_focus: timestamp accepted formats and recency equivalence.

### 040 - Expiration Boundary

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: A项目可以推进。
```

created_at: `2026-01-01T00:00:00Z`

expected_memory_targets:

- `project_action`: A项目可以推进, expires at `2026-04-01T00:00:00Z`.

query_examples:

- `A项目推进`

test_focus: project action TTL exactly before, at, and after expiration time.

### 041 - Active Preference With Old Timestamp

profile_id: `ai_security`
session_id: `discord_ai_security_archive`

dialogue:

```text
PM: 以后少推太早期海外项目。
```

created_at: `2025-01-01T00:00:00Z`

expected_memory_targets:

- `long_term_preference`: remains active despite old timestamp.

query_examples:

- `海外早期项目`

test_focus: hard TTL applies only to project action.

### 042 - Importance From Repetition

profile_id: `ai_security`
session_id: `discord_ai_security_weekly`

dialogue:

```text
PM: 少推海外 seed security。
PM: 我再强调一次，海外 pre-seed 安全先不要。
PM: 还是那个原则，出海种子轮 security 噪音太大。
```

expected_memory_targets:

- merged `long_term_preference` with increased `hit_count` and importance.

query_examples:

- `海外 seed security`

test_focus: duplicate merge threshold and importance cap.

### 043 - Similar But Should Not Merge

profile_id: `ai_security`
session_id: `discord_ai_security_weekly`

dialogue:

```text
PM: 少推海外 seed security。
PM: 少推国内 seed security。
```

expected_memory_targets:

- two separate `long_term_preference` memories, unless future logic models broader stage preference.

query_examples:

- `海外 seed security`
- `国内 seed security`

test_focus: dedupe false positive prevention.

### 044 - Non-ASCII Project Name

profile_id: `china_ai`
session_id: `wechat_china_ai`

dialogue:

```text
PM: 星河智算可以推进，但团队商业化还要补验证。
```

expected_memory_targets:

- `project_action`: 星河智算可以推进。
- optional `project_negative_feedback`: 团队商业化需要验证.

query_examples:

- `星河智算 推进`

test_focus: Chinese project names and partial negative detail.

### 045 - Human Correction

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 你之前说不要海外早期？
PM: 不是不要所有海外早期，是不要没有客户验证的海外早期。
```

expected_memory_targets:

- refined `long_term_preference`: 少推荐没有客户验证的海外早期项目。
- optional conflict refinement: avoid superseding broader preference blindly without preserving condition.

query_examples:

- `海外早期 有客户验证`

test_focus: correction/refinement, natural clarification.

### 046 - Approval Without Project Name

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 这个要不要约？
PM: 可以推进。
```

expected_memory_targets:

- `project_action`: 可以推进, but low-quality memory because project name missing.

query_examples:

- `这个项目推进`

test_focus: missing entity, whether to store underspecified memory.

### 047 - Unclear Pronoun Negative

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 那 CloudFence 呢？
PM: 这个不行，之前看过。
```

expected_memory_targets:

- future context-aware `project_negative_feedback`: CloudFence 不行，之前看过。

query_examples:

- `CloudFence 看过`

test_focus: multi-message context resolution, current API only accepts flat message.

### 048 - Batch Recommendations

profile_id: `ai_security`
session_id: `discord_ai_security_batch`

dialogue:

```text
Analyst: 今天候选：AegisFlow、CloudFence、RedTeamHub、OceanSOC。
PM: AegisFlow 继续看，CloudFence 之前看过，RedTeamHub pricing 不行，OceanSOC 可以先放 shortlist。
```

expected_memory_targets:

- `project_action`: AegisFlow 继续看。
- `project_negative_feedback`: CloudFence 之前看过。
- `project_negative_feedback`: RedTeamHub pricing 不行。
- `project_action`: OceanSOC 可以先放 shortlist。

query_examples:

- `CloudFence`
- `OceanSOC shortlist`

test_focus: one message with many project-specific clauses.

### 049 - Regulatory Preference

profile_id: `health_ai`
session_id: `discord_health_ai`

dialogue:

```text
PM: 医疗 AI 以后多看有 FDA path 的，纯 workflow automation 不够。
```

expected_memory_targets:

- `long_term_preference`: health_ai 多关注有 FDA path 的医疗 AI。
- `project_negative_feedback` or preference: 纯 workflow automation 不够。

query_examples:

- `医疗 AI FDA path`

test_focus: vertical-specific vocabulary.

### 050 - Market Cycle Preference

profile_id: `fintech`
session_id: `discord_fintech_strategy`

dialogue:

```text
PM: 今年别推 B2C lending，监管和获客都不舒服；B2B risk infra 可以多看。
```

expected_memory_targets:

- `long_term_preference`: 少推荐 B2C lending。
- `long_term_preference`: 多关注 B2B risk infra。

query_examples:

- `B2C lending`
- `B2B risk infra`

test_focus: two opposed preferences in same sentence, time-bounded "this year".

### 051 - Noise Before Signal

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 我刚下飞机，脑子有点乱，先记一句：以后别再发没有 buyer 的安全工具，真的看不动。
```

expected_memory_targets:

- `long_term_preference`: 少推荐没有 buyer 的安全工具。

query_examples:

- `没有 buyer 安全工具`

test_focus: noisy prefix, signal extraction.

### 052 - Signal After Noise

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
Analyst: 这几个 founder 都挺会讲故事。
PM: 嗯，但回到结论，NovaSOC 可以推进。
```

expected_memory_targets:

- `project_action`: NovaSOC 可以推进。

query_examples:

- `NovaSOC 推进`

test_focus: signal after conversational filler.

### 053 - Strong Rejection

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: ZeroTrustBox 不推荐，团队弱，客户也不像真客户。
```

expected_memory_targets:

- `project_negative_feedback`: ZeroTrustBox 团队弱，不推荐。

query_examples:

- `ZeroTrustBox 团队`

test_focus: negative feedback, multiple reasons.

### 054 - Ambiguous "Can Follow" As Watchlist

profile_id: `ai_infra`
session_id: `discord_ai_infra`

dialogue:

```text
PM: ServeGrid 可以 follow，但不是现在投，等 usage 数据。
```

expected_memory_targets:

- `project_action`: ServeGrid 可以 follow。
- optional future temporary condition: 等 usage 数据。

query_examples:

- `ServeGrid follow`

test_focus: action strength ambiguity.

### 055 - Query Should Match Alias

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推出海种子轮网络安全。
```

expected_memory_targets:

- `long_term_preference`: 少推荐海外早期 security 项目。

query_examples:

- `海外 pre-seed security`
- `出海 seed 网络安全`

test_focus: alias expansion, retrieval recall.

### 056 - Query Should Not Match Unrelated Alias

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 以后少推海外早期 security。
```

expected_memory_targets:

- `long_term_preference`: 少推荐海外早期 security。

query_examples:

- `国内机器人商业化`

test_focus: no false positive retrieval.

### 057 - Corrupt Historical Data Candidate

profile_id: `ai_security`
session_id: `db_backfill`

dialogue:

```text
PM: 以后少推海外早期项目。
```

expected_memory_targets:

- normal memory first, then manually corrupt keywords/entities JSON in DB for robustness test.

query_examples:

- `海外早期项目`

test_focus: corrupted persisted JSON should not crash retrieval.

### 058 - Weird But Valid Identifier

profile_id: `ai-security_2026`
session_id: `discord-ai_security-01`

dialogue:

```text
PM: 以后少推太早期海外项目。
```

expected_memory_targets:

- `long_term_preference`: 少推荐太早期海外项目。

query_examples:

- `海外早期项目`

test_focus: valid identifier boundary, hyphen and underscore.

### 059 - Empty-Looking But Nonempty Message

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: 。；，！！！
```

expected_memory_targets: []

query_examples:

- `海外项目`

test_focus: punctuation-only message should generate no memory.

### 060 - Reopened Database Retrieval

profile_id: `ai_security`
session_id: `discord_ai_security_daily`

dialogue:

```text
PM: A项目可以推进。
PM: 以后少推海外早期项目。
PM: CloudFence 之前看过，商业化太弱。
```

expected_memory_targets:

- `project_action`: A项目可以推进。
- `long_term_preference`: 少推荐海外早期项目。
- `project_negative_feedback`: CloudFence 商业化太弱。

query_examples:

- `A项目 推进`
- `海外早期`
- `CloudFence 商业化`

test_focus: persistence after close/reopen, end-to-end workflow.

## Additional Test Assets Still Needed

- A machine-readable JSON version of selected scenarios for parametrized pytest.
- A requirement-to-test matrix linking `Problem.md` requirements to scenario IDs.
- A small expected-current-behavior set and a separate aspirational-quality set.
- Slow/performance fixture generation for 1k, 10k, and multi-profile write/read workloads.
- A vocabulary gap list derived from failed high-temperature scenarios, especially AppSec, CNAPP, design partner, buyer persona, ROI, pricing, pass, weak, wedge, shortlist, and time-bounded temporary preferences.

# Rewrite Patterns / 改写模式

Use these patterns when editing Chinese, English, or bilingual documents. Do not apply them mechanically; preserve the writer's intent, language, and document job.

Language rule: keep Chinese as Chinese and English as English unless the user asks for translation. For bilingual documents, preserve the bilingual shape and polish each language in place.

## Replace Lecture With Mechanism

| Weak / preachy | Better |
| --- | --- |
| 不要把规则只写在文档里。 | 关键规则要有可检查入口：先写到项目规则，再接 CI，阻断级规则进入发布前置检查。 |
| 必须有人审核 AI 写的代码。 | 回滚成本高的变更设置人工 checkpoint；普通代码走同一套 lint、测试和 review。 |
| 大家要重视质量。 | 质量问题反复出现时，把 review comment 升级成 CI 规则或回归用例。 |
| 不能让 AI 乱改。 | 单次 Agent 任务限制在一个明确目标内，跨模块改动先冻结接口再拆任务。 |
| Teams must stop making careless AI changes. | Agent-led changes are limited to one explicit goal; cross-module work starts with frozen interfaces and separate tasks. |
| You should always add more context. | Add the context that changes the decision: interface contract, failing example, target reader, or acceptance test. |

## Replace Abstraction With Object

| Abstract phrase | Ask for | Example replacement |
| --- | --- | --- |
| 体系化建设 | Which shared asset? | 配置版本仓库、验证集、发布模板 |
| 闭环 | What returns to where? | 评审结果绑定 trace_id 后进入问题台账 |
| 赋能 | What task gets easier? | 评审人可以用模板创建灰度计划 |
| 持续优化 | What metric triggers action? | 接口错误率高于基线时进入修复队列 |
| 提升效率 | Which wait or handoff is removed? | 需求上下文由 `acp context` 自动拉取，减少人工转述 |
| unlock productivity | Which workflow changes? | Pull request templates require the spec link, test command, and rollback note. |
| build a robust system | Which failure does it handle? | Requests time out after 8 seconds and fall back to the previous model route. |

## Make Principles Executable

Turn a principle into five parts:

1. Applicability: when this rule applies.
2. Input: what information is needed.
3. Action: what to change.
4. Verification: how to check it.
5. Fallback: what happens when it fails.

Example:

- Principle-only: "配置要版本化管理。"
- Executable: "凡是影响线上行为的配置都必须有 `config_id`、`version`、`owner`、`validation_suite` 和 `rollback_version`。发布系统检查这些字段；缺失时只能进入草稿态，不能灰度。"

English example:

- Principle-only: "Production configuration should be versioned."
- Executable: "Any configuration that affects production behavior includes `config_id`, `version`, `owner`, `validation_suite`, and `rollback_version`. The release check blocks rollout when those fields are missing."

## Improve Headings

AI-ish headings often overpromise. Make headings carry a claim.

| Template heading | Better heading |
| --- | --- |
| 背景介绍 | 为什么现在要改架构 |
| 解决方案 | 先收外部依赖入口，再补门禁 |
| 核心原则 | 高频配置变化放快车道，工程接口走慢车道 |
| 总结 | 下一版先补操作卡和验收口径 |
| 未来展望 | 仍需人工判断的三类边界 |
| Background | Why the current architecture blocks frequent change |
| Solution | Route external calls through one gateway first |
| Key principles | Fast-changing configuration and stable engineering contracts move separately |
| Conclusion | P0 ships only after gateway logs include route and config versions |

## Fix Bullets

Keep bullets when they support scanning. Convert bullets to prose when they are decorative.

Bad signs:

- Every bullet starts with the same verb.
- Bullets repeat the heading.
- Bullets are slogans without examples.
- More than seven bullets compete at the same level.

Better bullet shape:

- Start with the object, not the slogan.
- Add one concrete qualifier.
- Keep parallelism only when it helps comparison.

Example:

- Before:
  - 提升上下文质量
  - 完善门禁体系
  - 打通数据闭环
- After:
  - 上下文：需求、接口和业务术语进入同一份 Spec。
  - 门禁：绕过模型网关、非兼容 DDL、无回滚方案直接阻断。
  - 回流：人工修改先归因，再进入需求、接口或实现修复队列。

## Rewrite Openings

Open with the reader's problem, not a broad thesis.

| Weak opening | Better opening |
| --- | --- |
| 随着技术的发展，企业需要构建现代化架构。 | 当前问题不是工具不够快，而是工程体系接不住高频变更。 |
| 本文将从多个维度展开分析。 | 这份准则回答一个问题：变更越来越快时，工程怎么保持稳定。 |
| 为了更好地提升效率和质量，我们需要…… | 如果每次换外部依赖都要改业务代码，能力变化越快，工程风险越高。 |
| In today's rapidly evolving technology landscape, teams must transform how they build software. | Dependencies now change faster than most release processes. The architecture has to absorb that speed without forcing business services to change every week. |
| This document explores several dimensions of modern engineering. | This guide answers one question: what has to stay stable when change keeps accelerating? |

## Rewrite Conclusions

Avoid generic endings. End with decision, next step, or risk.

| Weak conclusion | Better conclusion |
| --- | --- |
| 总之，我们要持续推进技术治理建设。 | P0 先做三件事：收外部依赖入口、补配置版本仓库、把高风险规则接进 CI。 |
| 未来还需要不断完善。 | 仍未解决的是多环境灰度成本；这部分要进入发布系统能力，而不是继续压给业务侧。 |
| 以上就是整体方案。 | 这套准则能落地的前提是：每条规则都有 owner、检查入口和失败回退。 |
| In conclusion, teams should continue to improve engineering governance. | Next step: move direct external calls behind the gateway, then block new direct SDK imports in CI. |
| Overall, this creates a comprehensive operating model. | The model only works if each rule has an owner, an automated check, and a rollback path. |

## Preserve Useful Sharpness

Do not over-sanitize. Some direct statements should stay direct when backed by evidence.

Keep:

- Clear risk statements.
- Concrete criticism of a system design.
- Explicit tradeoffs.
- Short "no" decisions.

Change:

- Personal judgment.
- Moralizing.
- Unsupported certainty.
- Inflated claims.

## Chinese Phrase Watchlist

These are not banned words. They are prompts to inspect whether a sentence is empty or preachy:

`赋能`, `抓手`, `闭环`, `体系化`, `全链路`, `持续优化`, `显著提升`, `全面提升`, `最佳实践`, `打造`, `落地`, `沉淀`, `核心`, `关键`, `要重视`, `必须`, `应该`, `不要`, `不能`, `显然`, `只需要`, `说白了`, `总之`, `综上所述`.

Keep them only when the sentence also contains a concrete object, action, threshold, owner, or example.

## English Phrase Watchlist

Inspect phrases like:

`leverage`, `unlock`, `seamless`, `robust`, `comprehensive`, `streamline`, `best-in-class`, `game-changing`, `holistic`, `it is important to`, `in conclusion`, `overall`, `delve`, `tapestry`, `landscape`.

Replace with concrete verbs and nouns.

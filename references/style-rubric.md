# Style Rubric / 风格评分表

Use this rubric to diagnose "dad tone" / 爹味 and generic AI writing / AI模板腔 in Chinese, English, or bilingual documents. Score each category from 0 to 3.

默认语言策略：中文原文用中文改，英文原文用英文改，中英混合原文保留中英混合结构。不要因为本 skill 的说明是英文，就把中文文档改成英文。

| Score | Meaning |
| --- | --- |
| 0 | Clean. No meaningful issue. |
| 1 | Mild. A few phrases or local structure issues. |
| 2 | Noticeable. Reader will feel the voice is generic, preachy, or machine-shaped. |
| 3 | Severe. The writing reads like a template, lecture, or AI-generated management memo. |

中文理解：0 是干净，1 是局部有味，2 是读者会明显感觉模板化或被教育，3 是像 AI 生成的管理汇报或培训训话。

## 1. Reader Fit

High score signals:

- The text speaks to an abstract audience instead of the actual reader.
- It explains obvious ideas the reader already knows.
- It uses slogans instead of decisions, tradeoffs, or operating details.
- It does not answer "what should I do next?" in the reader's context.

Fix by naming the reader's actual situation, removing obvious setup, and moving practical consequences earlier.

中文改法：先写读者处境和实际问题，不要先铺“时代背景”“重要意义”。把影响、决策和下一步提前。

## 2. Paternalistic Tone

High score signals:

- Frequent scolding language: "不要", "必须", "应该", "不能", "务必", "显然", "只需要", "说白了" when used as a lecture.
- Phrases that judge people rather than systems: "能力弱", "不懂", "没有意识", "低级错误".
- Commands without rationale, risk, owner, or fallback.
- "This is for your own good" energy.

Fix by turning commands into engineering constraints:

- State the condition.
- State the risk.
- State the action.
- State who checks it or what automates it.

Example:

- Before: "不要把人工修改直接当最终事实."
- After: "人工修改先进入根因归属；只有标注为需求错误、接口约束缺失或实现缺陷的样本，才能进入对应修复流程。"

English example:

- Before: "You must not let teams call models directly."
- After: "New model calls go through the capability gateway; CI flags direct SDK imports outside the gateway package."

## 3. Generic AI Template Smell

High score signals:

- Symmetric section shapes that add no meaning: "背景/问题/方案/总结" repeated mechanically.
- Overuse of "核心", "关键", "体系化", "闭环", "赋能", "抓手", "落地", "持续优化" without specifics.
- Triplets everywhere: "效率、质量、体验", "规则、工具、流程".
- Polished but hollow claims: "显著提升", "全面优化", "打造一套机制".
- Ending paragraphs that restate the title without adding a decision.

Fix by replacing abstractions with the concrete object: command, owner, threshold, file, metric, user action, failure mode, rollback path, or example.

中文改法：把“体系、闭环、赋能、抓手”替换成能被检查的对象，比如命令、owner、阈值、字段、模板、CI job、回滚路径。

## 4. Structure And Scanability

High score signals:

- Too many bullets with similar length and syntax.
- Every section has the same shape, regardless of content.
- The conclusion repeats earlier points instead of clarifying a decision.
- Important caveats are buried after motivational framing.
- Slide copy reads like a document, or document prose reads like slide bullets.

Fix by choosing the right unit:

- Decision memo: conclusion first, then reasons and tradeoffs.
- Training material: concept, example, exercise/checklist.
- Architecture guide: principle, applicability, contract, verification, failure mode.
- Slide: one claim, one visual or evidence point, one implication.

中文判断：PPT 每页只承载一个判断；方案文档不要把每节都写成“背景-问题-方案-总结”；汇报材料要让第一页就看出结论。

## 5. Human Cadence

High score signals:

- Sentences have the same rhythm and length.
- Transitional phrases sound generic: "与此同时", "值得注意的是", "综上所述", "总的来说".
- The text refuses to use plain words where plain words are enough.
- It sounds polished but not situated.

Fix by mixing sentence length, using ordinary verbs, cutting throat-clearing, and keeping a few natural edges when they help credibility.

中文改法：少用“随着、为了、同时、此外、综上”，多用直接句。保留必要的口语边缘，但不要变成随意聊天。

## 6. Evidence And Specificity

High score signals:

- Claims lack numbers, examples, source, threshold, or observable behavior.
- Recommendations have no owner, sequence, or verification.
- The text says "可执行" but gives no command, artifact, checklist, or acceptance condition.

Fix by adding the smallest useful proof:

- A command or CI check.
- A before/after example.
- A field list or template.
- A measurable threshold.
- A failure fallback.

## Pass Criteria

A rewrite passes when:

- The total score drops by at least 30%, or all severe categories are reduced.
- No factual claim, number, source, or caveat is lost.
- The first screen or first paragraph tells the reader why this matters.
- The ending states a decision, next step, or remaining risk rather than a generic summary.
- The result does not claim or imply AI-detector evasion.

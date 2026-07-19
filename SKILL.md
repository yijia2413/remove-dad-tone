---
name: remove-dad-tone
description: Audit, rewrite, or polish Chinese, English, or bilingual MD, TXT, HTML, DOCX, PPTX, and XLSX content to remove paternalistic 爹味, lecture tone, generic AI-template phrasing, corporate filler, decorative structure, and hollow conclusions while preserving facts, judgment, citations, code, formulas, terminology, document structure, and layout. Use for 去爹味, 去AI味, 去模板味, 说人话, humanize, less preachy, less AI-ish, more natural, or reader-fit document editing.
---

# Remove Dad Tone

把文档改得自然、具体、克制，同时保留作者判断和材料密度，不把文本洗成统一口吻。

不判断作者身份，不输出“AI 概率”，也不承诺绕过检测器；把这类请求改为改善清晰度、自然度和读者体验。

## 先定边界

开始前确认读者、文档任务、作者立场、不可变项和修改强度。只可对读者、体裁和语域做可逆的最小假设；事实、立场、授权或文件保真不清楚时，转 `diagnose`、标待确认或询问用户。

选择模式：

| 模式 | 可做的事 | 输出 |
| --- | --- | --- |
| `diagnose` | 只定位问题，不改文件 | 位置、模式簇、误报提醒 |
| `light` | 保持结构，处理明显训诫、套话和聊天残留 | 小范围改写 |
| `standard` | 调整现有文本节点里的标题、段落和列表表达 | 默认模式 |
| `deep` | 重建叙事或版式 | 先列不可变项和变更方案，得到授权后再改 |

未指定时，短文本用 `light`，普通文档用 `standard`；涉及公式、修订、宏、嵌入对象或版式时先 `diagnose`。

## 保护顺序

编辑前建立不可变项清单。保护优先级高于“更自然”：

1. 精确保留：数字、日期、名字、引文、出处、链接目标、命令、代码、API 字段、公式、文件标识、版权和 AI 使用披露。
2. 语义保留：结论、立场、责任、限定、风险、未知项和有证据的批评。
3. 默认保留：标题层级/锚点、段落和章节顺序、表格结构、样式、页序、工作表顺序、形状和布局。`standard` 只改现有文本节点内的表达；移动段落、章节、DOM、页面、形状或布局只在 `deep` 或明确授权后进行。

不补无来源的数字、经历、案例、观点和确定性；未知内容保留为占位或待确认项。

## 怎么判断

按段落看模式簇，不按禁词表判案。单独出现“必须”、破折号、加粗、三项列表或正式术语，不代表有问题。重点检查：

- 对读者训话，或评价人的能力和态度；
- “不是 A 而是 B”“真正/本质/更重要的是”等揭晓式外壳反复出现；
- 冒号讲义腔、电报式名词堆、连续粗体标签、箭头/括号/破折号一起过载；
- “赋能、闭环、体系化、持续优化”等没有对象、动作、影响或验证；
- 空泛时代背景、自我解说、助手客套、无证据升华和万能总结；
- 为了整齐强凑三段式、等长句和对称大纲；
- 中英术语来回换名，或首次出现的陌生英文没有解释；
- 为了变短而删掉推导、行业做法、限制条件和原始卡点。

引用、代码、公式、历史原话、专名、法律/安全要求、披露与版权文本先视为受保护内容。短文本只报告局部问题，不做整体风格定性。

## 改写动作

1. 删掉不承载信息的开场、转场和收尾。
2. 把训话改为适用条件、风险、动作和检查；有正当权威的“必须/不得”原样保留。
3. 把抽象承诺落到原文已有的对象、动作、负责人、阈值、入口或失败路径，不凭空补全。
4. 标题写内容，不写“核心洞察”“认知升级”一类讲义标签。
5. 推理用段落，真实清单用列表，重复维度用表格，关系和时序才用图。
6. 技术概念使用一个稳定名称；读者可能不熟悉时，在首次出现处给中文或括号说明。
7. 保留自然的句长差异，不靠错别字、随机口语或假经历制造“真人感”。
8. 按体裁组织：邮件、博客、合同、论文、方案、表格和演示稿不套同一个模板。

具体正例、反例和误报边界见 `references/rewrite-patterns.md`；评分见 `references/style-rubric.md`。

## 文件处理

读取 `references/format-invariants.md` 确认该格式的硬不变量，再按 `references/file-playbooks.md` 操作。

- 默认写副本，不覆盖原文件。
- MD/TXT/HTML 保护代码、链接、属性、脚本和结构。
- DOCX/PPTX/XLSX 先清点 OOXML 部件、关系和高风险对象。工具无法保真时只诊断。
- PPTX、DOCX、HTML、XLSX 修改后除结构检查外还要做视觉检查；无法渲染时标记 `validation_incomplete`，不宣称完成。
- `.doc`、`.ppt`、`.xls`、PDF、扫描件和带宏 Office 文件默认只诊断或处理转换后的副本。

## 复核与交付

改完后比较精确不变量、判断和限定、新增事实、结构权限、无理由改写和版式损坏。

需要重复信号时，先把当前 Skill 目录解析成绝对路径，再运行：

```bash
python3 <skill-root>/scripts/audit_tone.py document.md --pretty
python3 <skill-root>/scripts/audit_tone.py revised.md --compare original.md --pretty
```

脚本只提供审稿线索。`diagnose` 交付报告和未改原件；其他模式交付修改稿，并简述改动、保留项、实际验证和残余风险。

## 资源

- 判断和改写：`references/style-rubric.md`、`references/rewrite-patterns.md`。
- 文件处理：`references/format-invariants.md`、`references/file-playbooks.md`。
- 可选声音和来源：`references/style-profile-template.md`、`references/public-sources.md`。声音配置仅在用户明确提供样文时启用。

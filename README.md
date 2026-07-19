# remove-dad-tone

一个面向文档的 Agent Skill：去掉训诫腔、讲义腔、官样话和常见 AI 模板壳，同时保住事实、判断、技术含义、引用和文件结构。

它支持中文、英文和中英混合内容；审计器可只读提取 MD、TXT、HTML、DOCX、PPTX、XLSX 中受支持的文字区域。目标不是“骗过检测器”，也不判断作者身份；目标是让内容更自然、更具体，更适合真正要读它的人。

## 它改什么

- 对读者训话，或用“能力、意识、态度”评价人。
- “不是 A 而是 B”“真正的问题是”“更重要的是”等反复揭晓。
- 冒号讲义腔、电报式名词堆、连续粗体标签和排版符号过载。
- 没有对象、动作、影响或检查方式的“赋能、闭环、体系化、持续优化”。
- 空泛背景、自我解说、助手客套、无证据升华和万能总结。
- 为了整齐硬凑三段式、等长列表和对称大纲。

单个“必须”、破折号、正式术语或三项列表不算问题。安全、法律、协议和生产门禁里的强制语气通常应该保留。

## 它怎么工作

```mermaid
flowchart LR
    A[读取文档和任务] --> B[识别读者、体裁和修改强度]
    B --> C[冻结事实、判断、引用、代码与格式不变量]
    C --> D[屏蔽引用、代码、公式、披露等保护区]
    D --> E[按段落寻找模式簇<br/>不靠单个禁词判定]
    E --> F{模式}
    F -->|diagnose| G[只给位置、原因和误报提醒]
    F -->|light| H[局部去训话、套话和聊天残留]
    F -->|standard| I[调整段落、标题和列表表达]
    F -->|deep| J[先确认结构方案<br/>再重建叙事或版式]
    G --> K[人工判断]
    H --> L[内容与格式对照]
    I --> L
    J --> L
    L --> M[结构检查 + 视觉检查]
    M --> K
    K --> N[交付副本、验证结果和残余风险]
```

这套流程先保护内容，再处理语气。审计脚本只提供线索：同一段里出现多个问题信号时才形成“模式簇”；短文本降为低置信度，不输出伪精确 AI 分数。

## 四种模式

| 模式 | 适合什么 | 会不会改结构 |
| --- | --- | --- |
| `diagnose` | 评审、风险文件、信息不足 | 不改文件 |
| `light` | 邮件、短说明、局部润色 | 不改结构 |
| `standard` | 普通文档，默认模式 | 可改现有文本节点，保留文件结构 |
| `deep` | 叙事或版式本身有问题 | 先给方案，确认后才改章节、页面或布局 |

## 保住什么

- 数字、日期、名字、引用、出处、链接目标、代码、命令、API 字段和公式。
- 作者的结论、立场、责任判断、限定、风险、未知项和必要细节。
- 法律/组织要求的 AI 使用披露、署名、版权、来源和安全语言。
- 未获授权的标题层级、表格、页序、工作表、样式、关系、媒体和布局。

如果原文缺证据，Skill 会保留不确定性或标出 `[待补充]`，不会为了“像人”编数字、经历、案例、观点、错别字或随机口语。

## 文件保真

| 格式 | 默认做法 | 额外验证 |
| --- | --- | --- |
| MD | 保护 frontmatter、代码、链接、图片、脚注和表格 | renderer / 项目现有检查 |
| TXT | 保留编码、BOM、换行和机器可读行 | 编码与换行对照 |
| HTML | 只改可见文本，保护 script/style/属性/模板 | DOM diff + 固定 viewport 渲染 |
| DOCX | 修改副本，保护关系、批注、修订、脚注、字段和样式 | OOXML diff + PDF/图片逐页检查 |
| PPTX | 修改副本，默认保留页序、形状、主题、演讲者备注、媒体和图表 | OOXML diff + 固定画布逐页检查 |
| XLSX | 只改授权的字符串单元格，保护公式、类型、验证、名称、批注和隐藏状态 | 工作簿清单 + 关键区域截图 |

详细边界见 [format-invariants.md](references/format-invariants.md) 和 [file-playbooks.md](references/file-playbooks.md)。仓库里的脚本只做只读文字审计，不负责保存 Office 文件，也不替代 OOXML diff 和视觉检查；保真表是执行 Agent 的门禁清单。工具不能保住宏、修订、复杂图表或嵌入对象时，Skill 只诊断，不冒险保存。

## 安装

这个仓库遵循 `SKILL.md` + `references/` + `scripts/` 的 Agent Skills 目录结构。

| Runtime | 调用示例 |
| --- | --- |
| Codex | `$remove-dad-tone review docs/api.md` |
| Claude Code | `/remove-dad-tone docs/api.md` |

把示例目录换成当前 Agent 运行时文档给出的用户级 skills 目录：

```bash
git clone https://github.com/yijia2413/remove-dad-tone.git /path/to/agent/skills/remove-dad-tone
```

项目级安装可以直接 clone，也可以作为 submodule；目录名同样以当前运行时的约定为准：

```bash
git submodule add https://github.com/yijia2413/remove-dad-tone.git path/to/project-skills/remove-dad-tone
```

## 用法

审阅，不改文件：

```text
用 remove-dad-tone 的 diagnose 模式检查 design.md。列出具体位置和误报边界，不要改文件。
```

普通改写：

```text
用 remove-dad-tone 的 standard 模式改 report.docx。保留数字、表格、批注和标题层级，输出副本。
```

处理演示稿：

```text
用 remove-dad-tone 改 deck.pptx。不要为了排版删论文方法和行业细节；放不下先给拆页方案。
```

处理表格：

```text
只改 workbook.xlsx 中“说明”列的中文，公式、批注、隐藏工作表和列宽都不动。
```

声音校准不是默认行为。只有用户明确提供本人样文时，才使用 [style-profile-template.md](references/style-profile-template.md) 学习句长、段落起法和转折习惯；不复制样文事实。

## 本地审计

`audit_tone.py` 是本地、无网络、无遥测的 lint 工具。它支持六种格式，保护 Markdown 引用/代码、HTML 非可见内容，并给出段落、OOXML part、slide 或单元格位置。

```bash
python3 scripts/audit_tone.py path/to/document.md --pretty
python3 scripts/audit_tone.py revised.md --compare original.md --pretty
```

文本默认接受 UTF-8、带 BOM 的 UTF-8/UTF-16。其他编码显式传入，例如 `--encoding gb18030`；无法可靠解码时返回错误，不会丢字后报告“干净”。

在 CI 中只阻断“相对基线新增模式簇”的回归：

```bash
python3 scripts/audit_tone.py revised.md \
  --compare original.md \
  --fail-on-regression
```

退出码：`0` 正常，`2` 输入或格式错误，`3` 相对基线新增模式簇。更低的 lint 数不代表改写更好，仍要检查事实、判断、结构和视觉结果。

## 验证

```bash
python3 -m unittest discover -s tests -v
python3 path/to/skill-creator/scripts/quick_validate.py .
python3 scripts/audit_tone.py README.md --pretty
```

测试全部使用合成文本，不包含私人日志或真实业务文档。

## 目录

```text
remove-dad-tone/
├── SKILL.md
├── README.md
├── references/
│   ├── file-playbooks.md
│   ├── format-invariants.md
│   ├── public-sources.md
│   ├── rewrite-patterns.md
│   ├── style-profile-template.md
│   └── style-rubric.md
├── scripts/
│   └── audit_tone.py
└── tests/
    └── test_audit_tone.py
```

## 公开来源

本项目参考了以下公开工作，并对共同谱系做了去重：

- [blader/humanizer](https://github.com/blader/humanizer)
- [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill)
- [brandonwise/humanizer](https://github.com/brandonwise/humanizer)
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)
- [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)
- [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)
- [leonxlnx/taste-skill](https://github.com/leonxlnx/taste-skill)
- [Hello-SimpleAI/chatgpt-comparison-detection](https://github.com/Hello-SimpleAI/chatgpt-comparison-detection)

各项目的借鉴点、派生关系、许可边界和明确拒绝项见 [public-sources.md](references/public-sources.md)。

## English summary

`remove-dad-tone` is an Agent Skill for making Chinese, English, and bilingual documents less paternalistic, less lecture-shaped, and less generically AI-templated. It protects facts, judgment, citations, code, formulas, and file structure; supports MD, TXT, HTML, DOCX, PPTX, and XLSX; and never claims to detect authorship or bypass AI detectors.

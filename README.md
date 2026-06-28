# remove-dad-tone

`remove-dad-tone` is an Agent Skill for rewriting Chinese, English, or bilingual documents so they sound less paternalistic, less templated, and less like generic AI output while preserving facts, technical meaning, and format constraints.

它适合处理常见技术文档：接口文档、架构设计文档、PPT 文案、Word/汇报材料、README、方案说明、评审意见和普通 Markdown/HTML 文本。

It does not try to bypass AI detectors, hide provenance, or fake authorship. It focuses on readability, reader fit, and practical editing.

## What It Fixes

- 爹味：训诫腔、居高临下、对人做判断。
- AI 模板腔：空泛总结、对称大纲、万能三段式、过度分点。
- 官样话：没有具体对象、动作、阈值、负责人或失败回退的中英文套话。
- 技术文档失焦：只有原则，没有接口、命令、验收、回滚和边界。

## What It Preserves

- Facts, numbers, dates, API fields, commands, citations, and technical terms.
- The original document language: Chinese stays Chinese, English stays English, bilingual documents stay bilingual unless translation is requested.
- Useful rigor: safety, compliance, protocol, and production requirements can still use strict language when justified.

## Repository Layout

```text
remove-dad-tone/
├── SKILL.md
├── references/
│   ├── file-playbooks.md
│   ├── rewrite-patterns.md
│   └── style-rubric.md
└── scripts/
    └── audit_tone.py
```

## Install For Codex

Codex supports skills as folders with a required `SKILL.md` plus optional `references/`, `scripts/`, and `assets/`. User-scoped skills can live in `~/.codex/skills`; project-scoped skills can live in `.codex/skills`.

User install:

```bash
mkdir -p ~/.codex/skills
git clone git@github.com:yijia2413/remove-dad-tone.git ~/.codex/skills/remove-dad-tone
```

Project install:

```bash
mkdir -p .codex/skills
git submodule add git@github.com:yijia2413/remove-dad-tone.git .codex/skills/remove-dad-tone
```

Invoke it explicitly in Codex with:

```text
$remove-dad-tone review docs/api.md
```

or ask naturally:

```text
Use remove-dad-tone to rewrite this architecture document so it is direct, practical, and less AI-ish.
```

## Install For Claude Code

Claude Code skills use the same `SKILL.md`-based Agent Skills format. User-scoped skills can live in `~/.claude/skills`; project-scoped skills can live in `.claude/skills`.

User install:

```bash
mkdir -p ~/.claude/skills
git clone git@github.com:yijia2413/remove-dad-tone.git ~/.claude/skills/remove-dad-tone
```

Project install:

```bash
mkdir -p .claude/skills
git submodule add git@github.com:yijia2413/remove-dad-tone.git .claude/skills/remove-dad-tone
```

Invoke it explicitly in Claude Code with:

```text
/remove-dad-tone docs/architecture.md
```

or ask naturally:

```text
Use remove-dad-tone on this PPT copy and keep the output in Chinese.
```

## Usage Examples

Rewrite an interface document:

```text
Use remove-dad-tone on api.md. Keep all field names, requiredness, error codes, and examples unchanged.
```

Polish an architecture design:

```text
Use remove-dad-tone on architecture.md. Make it less like a principle memo and more like a concrete design doc with boundaries, checks, and rollback notes.
```

Review slide copy:

```text
Use remove-dad-tone on deck.html. Keep each slide short enough for the current layout.
```

Edit a report-style document:

```text
Use remove-dad-tone on report.docx. Preserve headings and tables; save a revised copy.
```

## Local Tone Audit

The script is a lightweight lint signal for before/after comparison. It is not a quality judge.

```bash
python3 scripts/audit_tone.py path/to/document.md --pretty
```

Supported input:

- `.md`, `.txt`, `.html`
- `.docx` via OOXML text extraction
- `.pptx` via OOXML slide text extraction

## Validate The Skill

If you have Codex's skill creator validation script available:

```bash
python3 /config/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```

You can also do a basic local check:

```bash
python3 scripts/audit_tone.py README.md --pretty
```

## Notes

- The skill intentionally avoids business-specific examples so it can work across general technical writing.
- The watchlists are prompts for inspection, not banned-word lists.
- For PPTX and DOCX edits, always review layout after text replacement.

## References

- Codex Agent Skills: https://developers.openai.com/codex/skills
- Codex skill folder standard and install locations: https://developers.openai.com/codex/changelog
- Claude Code Skills: https://code.claude.com/docs/en/skills
- Claude Code SDK skills filesystem behavior: https://code.claude.com/docs/en/agent-sdk/skills

## English Summary

`remove-dad-tone` helps agents revise documents so they read like practical human writing instead of generic AI output. It works for Chinese, English, and bilingual technical documents. Install it by cloning this repository into the appropriate skills directory:

- Codex user skill: `~/.codex/skills/remove-dad-tone`
- Codex project skill: `.codex/skills/remove-dad-tone`
- Claude Code user skill: `~/.claude/skills/remove-dad-tone`
- Claude Code project skill: `.claude/skills/remove-dad-tone`

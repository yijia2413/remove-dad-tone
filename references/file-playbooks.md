# File Playbooks / 文件处理说明

Default behavior: write a revised copy or a patch preview. Do not overwrite the original unless the user explicitly asks.

Language behavior: preserve the source language. Chinese stays Chinese; English stays English; bilingual documents stay bilingual unless translation is requested.

## Plain Text And Markdown

1. Read the whole file when reasonable; for long files, inspect headings first and rewrite one section at a time.
2. Preserve code blocks, tables, links, frontmatter, citations, image references, and command snippets.
3. Keep heading hierarchy valid. Do not turn every paragraph into bullets.
4. For review-style tasks, produce:
   - brief diagnosis
   - revised text
   - notes on facts preserved or uncertain claims
5. For direct edit tasks, patch the file and summarize the major tone changes.

Checks:

- No code block content changed unless requested.
- Links and tables still render.
- The first paragraph says something specific.
- The ending is not a generic recap.

中文检查：标题是否像人写的判断，而不是“背景介绍/核心方案/总结展望”；第一段是否直接回答读者为什么要看。

## PPTX

Use `python-pptx` when available. If it is unavailable, extract text via OOXML zip only for review, and ask before doing format-sensitive edits.

Editing approach:

1. Extract slide text and speaker notes if relevant.
2. Diagnose slide by slide: one claim per slide, minimum necessary bullets, no document-length prose.
3. Keep existing layout unless the user asks for redesign.
4. Rewrite titles as claims, not labels.
5. Cut bullets that repeat the title; move detail to notes or a companion doc when necessary.
6. Save as a new file such as `original.remove-dad-tone.pptx`.

Checks:

- Slide titles still fit.
- No text box gets obviously longer than before unless slide layout is also adjusted.
- Numbers, names, and source notes are preserved.
- The deck does not end with a hollow motivational summary.

中文检查：每页只留一个判断，不要把讲稿塞进正文；“核心、关键、闭环、赋能”只有在带具体动作时才保留。

## DOCX

Use `python-docx` when available for paragraph-level edits. Preserve headings, lists, tables, footnotes, comments, tracked changes, and styles when possible.

Editing approach:

1. Extract paragraphs and tables separately.
2. Rewrite paragraph text without changing style names.
3. Keep numbered lists as numbered lists and bullets as bullets unless the structure is part of the tone problem.
4. Save as a new file such as `original.remove-dad-tone.docx`.
5. If tracked changes or comments are important and the available tools cannot preserve them, pause and explain the limitation.

Checks:

- Headings and list hierarchy remain intact.
- Tables still contain the same rows, columns, numbers, and labels.
- No factual additions are introduced.

中文检查：不要把 Word 文档改成 PPT 式排比；保留段落里的因果、限定和例外。

## HTML

1. Preserve tags, anchors, image paths, code snippets, and data attributes.
2. Rewrite visible copy only.
3. Avoid changing layout CSS unless the user asks.
4. For Reveal.js slide decks, treat each `<section>` as one slide and keep text short enough for the existing layout.

Checks:

- HTML remains parseable.
- Script and style blocks are unchanged unless requested.
- Slide or page hierarchy still makes sense.

中文检查：Reveal.js 或网页 PPT 的每个 `<section>` 要像一页幻灯片，不要因为去爹味而让文字溢出布局。

## Fact Preservation Checklist

Before finalizing, compare:

- Numbers and percentages.
- Dates.
- Product, team, module, and person names.
- Source attributions.
- Technical terms and API/field names.
- Decisions, caveats, constraints, and risk statements.

If a claim is unsupported, mark it as a gap instead of making it sound more certain.

## Output Shapes

Use the smallest useful output:

- `diagnosis only`: when the user asks for review.
- `rewrite snippet`: when the user provides a section.
- `patch file`: when editing Markdown or text in place is explicitly acceptable.
- `new revised copy`: when editing DOCX/PPTX or when preserving originals matters.
- `before/after table`: when teaching or validating the style shift.

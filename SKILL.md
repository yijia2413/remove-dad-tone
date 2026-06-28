---
name: remove-dad-tone
description: Rewrite, audit, or polish Chinese, English, or bilingual Markdown, PPTX, DOCX, HTML, and plain text to remove paternalistic "dad tone" / 爹味, generic AI-template phrasing / AI模板腔, corporate filler, over-bulleted structure, vague conclusions, and condescending guidance while preserving facts, intent, technical meaning, format constraints, and reader usefulness. Use when asked to make writing sound human, direct, reader-fit, less AI-ish, less preachy, less templated, more natural, 说人话, 去爹味, 去AI味, 去模板味, or more like a practical person wrote it.
---

# Remove Dad Tone

## Purpose

Turn Chinese, English, or bilingual AI-flavored documents into reader-fit writing. Preserve the document's facts, claims, decisions, data, caveats, and professional judgment; change the voice, structure, pacing, and phrasing.

Default language policy:

- If the source is Chinese, revise in Chinese.
- If the source is English, revise in English.
- If the source is bilingual, preserve the bilingual structure and only translate when the user asks.
- Keep product names, API fields, commands, citations, and technical terms in their original language unless clarity requires a local explanation.

Do not promise to bypass AI detectors, hide provenance, fake authorship, or make content "undetectable." If asked for that, reframe the task as improving clarity, naturalness, and reader experience.

## Core Workflow

1. Identify the audience, document type, and job-to-be-done from the user's request and the artifact itself.
2. Preserve facts first: list non-negotiable claims, numbers, names, decisions, caveats, and source references before rewriting high-risk text.
3. Diagnose tone with `references/style-rubric.md`. If useful, run `scripts/audit_tone.py <file>` for a rough before/after signal.
4. Choose a rewrite mode:
   - `light`: keep structure, remove preachy phrases and generic AI filler.
   - `standard`: improve paragraph flow, headings, bullets, and sentence rhythm.
   - `deep`: rebuild the section order and narrative while preserving meaning.
5. Rewrite using `references/rewrite-patterns.md`. Prefer concrete nouns, specific verbs, visible tradeoffs, and reader-relevant details over slogans and symmetrical frameworks.
6. Handle file formats with `references/file-playbooks.md`. By default, create a revised copy or patch text, not an in-place overwrite, unless the user explicitly asks.
7. Verify: compare before/after for facts preserved, tone reduced, easier scanning, less boilerplate, no new claims, and no "undetectable AI" promise.

## Editing Rules

- Keep useful rigor. Remove condescension, not standards.
- Keep the author's real stance. Do not flatten strong opinions into bland corporate neutrality.
- Replace "should/must/avoid" lectures with conditions, consequences, and concrete next steps.
- Match the original language and the reader's working language. Do not drift into English because this skill file is written in English.
- Prefer paragraphs when bullets are only decorative. Use bullets when they help scanning or decision-making.
- Do not end with generic "in conclusion", "overall", "future outlook", "if you want" padding.
- Keep domain terms when they carry meaning. Explain jargon only when the target reader needs it.
- If the text lacks evidence, mark the gap instead of inventing proof.

## Resource Guide

- Read `references/style-rubric.md` when judging whether text feels preachy, AI-generated, over-structured, or hard to read.
- Read `references/rewrite-patterns.md` when rewriting sentences, headings, bullets, transitions, and conclusions.
- Read `references/file-playbooks.md` when working with Markdown, PPTX, DOCX, HTML, or plain text artifacts.
- Run `scripts/audit_tone.py` when a repeatable local before/after signal is useful. Treat it as a lint-style hint, not a quality judge.

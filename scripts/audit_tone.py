#!/usr/bin/env python3
"""Local lint for paternalistic and template-shaped writing.

The audit reports contextual signals and clusters. It does not identify an
author, estimate an "AI probability", or decide whether prose is human.
"""

from __future__ import annotations

import argparse
import html
import json
import posixpath
import re
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET


SUPPORTED_SUFFIXES = {".md", ".txt", ".html", ".htm", ".docx", ".pptx", ".xlsx"}
SHORT_TEXT_CHARS = 80


@dataclass(frozen=True)
class Block:
    location: str
    text: str
    protected_chars: int = 0


@dataclass(frozen=True)
class Pattern:
    rule: str
    category: str
    expression: str
    reason: str


PATTERNS = (
    Pattern(
        "lecture_directive",
        "paternalistic",
        r"(?:大家|各位|你|你们|所有人|每个人).{0,10}(?:必须|应该|务必|不能|不要)|\b(?:you|everyone|all of you)\s+(?:must|should|need to)\b",
        "A directive addresses or judges the reader instead of naming the condition and consequence.",
    ),
    Pattern(
        "person_judgment",
        "paternalistic",
        r"能力(?:弱|差)|没有意识|不懂(?:得)?|低级错误|显而易见|这都不会|\b(?:careless|incompetent|obviously you)\b",
        "The sentence evaluates a person rather than the work or system.",
    ),
    Pattern(
        "manufactured_contrast",
        "template_shell",
        r"不是.{1,40}(?:而是|而在于)|并非.{1,40}(?:而是|而在于)|\bnot\s+.{1,50}\s+but\s+\b",
        "A reveal-style contrast may be replacing a direct claim.",
    ),
    Pattern(
        "generic_opening",
        "template_shell",
        r"(?:随着|在当今|在这个).{0,35}(?:发展|时代|背景|环境)|本文将(?:全面|深入|从.{0,20})|\bin today['’]s rapidly evolving\b|\bthis (?:article|document) (?:will )?(?:explore|delve)\b",
        "The opening delays the actual problem, result, or decision.",
    ),
    Pattern(
        "generic_signpost",
        "template_shell",
        r"值得注意的是|更重要的是|从本质上(?:说)?|真正的(?:问题|关键)是|综上所述|总的来说|总而言之|\bit is (?:important|worth noting) that\b|\bin conclusion\b|\boverall[,，]?\b",
        "A stock transition announces importance or closure without carrying it.",
    ),
    Pattern(
        "assistant_residue",
        "template_shell",
        r"(?:很高兴|希望以上|希望这能|如果你愿意|如有需要).{0,30}|\bgreat question\b|\blet['’]s dive in\b|\bi hope (?:this|that) helps\b|\bif you(?:'d| would) like[,，]? i can\b",
        "Chat-style service language has leaked into a standalone document.",
    ),
    Pattern(
        "corporate_abstraction",
        "vague_abstraction",
        r"赋能|抓手|闭环|体系化|全链路|持续优化|全面提升|显著提升|打造.{0,8}(?:体系|机制|能力)|沉淀.{0,8}(?:能力|方法论|资产)|\b(?:leverage|unlock|streamline|holistic|best-in-class|game-changing)\b",
        "An abstract promise needs a concrete object, action, owner, effect, or check.",
    ),
    Pattern(
        "inflated_significance",
        "vague_abstraction",
        r"(?:里程碑式|历史性|革命性|颠覆性|划时代|至关重要).{0,20}|\b(?:pivotal|transformative|revolutionary|groundbreaking)\b",
        "The significance claim may outrun the supplied evidence.",
    ),
    Pattern(
        "lecture_heading",
        "structure",
        r"^(?:#{1,6}\s*)?(?:核心|关键|本质|重点|启示|方法论|认知升级)[^\n：:]{0,18}[：:]",
        "A label-style heading may announce a lesson instead of naming the content.",
    ),
    Pattern(
        "noun_stack",
        "readability",
        r"(?:[\u4e00-\u9fff]{2,8}(?:化|性|力|感|度|层|链|端)){3,}",
        "A compressed noun stack may hide the actor and action.",
    ),
)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _natural_key(value: str) -> list[object]:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", value)]


def _mask_ranges(text: str, ranges: Iterable[tuple[int, int]]) -> tuple[str, int]:
    chars = list(text)
    protected = 0
    for start, end in ranges:
        for index in range(max(0, start), min(len(chars), end)):
            if chars[index] != "\n" and chars[index] != " ":
                chars[index] = " "
                protected += 1
    return "".join(chars), protected


def mask_text(text: str, markdown: bool = False) -> tuple[str, int]:
    """Mask spans where wording is evidence or syntax rather than editable prose."""

    if markdown:
        return mask_markdown(text)

    ranges: list[tuple[int, int]] = []
    patterns = [
        r"https?://[^\s)>]+",
        r"`[^`\n]+`",
        r"“[^”\n]+”",
        r'"[^"\n]+"',
        r"‘[^’\n]+’",
        r"(?<![\w])'[^'\n]+'(?![\w])",
    ]
    for expression in patterns:
        ranges.extend((hit.start(), hit.end()) for hit in re.finditer(expression, text))
    return _mask_ranges(text, ranges)


def mask_markdown(text: str) -> tuple[str, int]:
    """Mask Markdown syntax/evidence before paragraph splitting."""

    ranges: list[tuple[int, int]] = []
    lines = text.splitlines(keepends=True)
    offset = 0
    fence_char = ""
    fence_len = 0
    frontmatter_end: int | None = None
    if lines and lines[0].strip() == "---":
        candidate = next(
            (index for index, line in enumerate(lines[1:], 1) if line.strip() in {"---", "..."}),
            None,
        )
        if candidate is not None and any(
            re.match(r"^[A-Za-z_][\w.-]*\s*:", line) for line in lines[1:candidate]
        ):
            frontmatter_end = candidate
    in_explicit = False

    for line_no, line in enumerate(lines):
        start, end = offset, offset + len(line)
        stripped = line.strip()
        offset = end

        if in_explicit:
            ranges.append((start, end))
            if "<!-- remove-dad-tone:protect-end -->" in line:
                in_explicit = False
            continue
        if "<!-- remove-dad-tone:protect-start -->" in line:
            ranges.append((start, end))
            in_explicit = "<!-- remove-dad-tone:protect-end -->" not in line
            continue

        if frontmatter_end is not None and line_no <= frontmatter_end:
            ranges.append((start, end))
            continue

        fence = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence_char:
            ranges.append((start, end))
            if re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                fence_char = ""
                fence_len = 0
            continue
        if fence:
            marker = fence.group(1)
            fence_char = marker[0]
            fence_len = len(marker)
            ranges.append((start, end))
            continue

        if re.match(r"^(?: {4}|\t)", line) or re.match(r"^\s*>", line):
            ranges.append((start, end))
            continue
        if re.match(r"^\s*\[[^\]]+\]:\s*\S+", line):
            ranges.append((start, end))

    masked, protected = _mask_ranges(text, ranges)
    masked, inline_protected = mask_text(masked)
    link_ranges = [(hit.start(1), hit.end(1)) for hit in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", masked)]
    masked, link_protected = _mask_ranges(masked, link_ranges)
    return masked, protected + inline_protected + link_protected


def paragraph_blocks(text: str, prefix: str, markdown: bool = False) -> list[Block]:
    document_protected = 0
    if markdown:
        text, document_protected = mask_text(text, markdown=True)
    blocks: list[Block] = []
    start_line = 1
    buffer: list[str] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.strip():
            if not buffer:
                start_line = line_no
            buffer.append(line)
            continue
        if buffer:
            raw = "\n".join(buffer)
            masked, protected = mask_text(raw)
            blocks.append(Block(f"{prefix}:L{start_line}", masked, protected))
            buffer = []
    if buffer:
        raw = "\n".join(buffer)
        masked, protected = mask_text(raw)
        blocks.append(Block(f"{prefix}:L{start_line}", masked, protected))
    if blocks and document_protected:
        first = blocks[0]
        blocks[0] = Block(first.location, first.text, first.protected_chars + document_protected)
    return blocks


class VisibleHTMLParser(HTMLParser):
    BLOCK_TAGS = {
        "address", "article", "aside", "blockquote", "dd", "div", "dl", "dt", "figcaption",
        "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "li", "main",
        "nav", "p", "section", "summary", "table", "td", "th",
    }
    HIDDEN_TAGS = {"script", "style", "code", "pre", "svg", "math", "template", "noscript"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.blocks: list[tuple[str, str]] = []
        self.current_tag: str | None = None
        self.current_location = ""
        self.current_chunks: list[str] = []
        self.tag_counts: Counter[str] = Counter()
        self.orphan_count = 0

    def _flush(self) -> None:
        text = " ".join(self.current_chunks).strip()
        if text:
            self.blocks.append((self.current_location, text))
        self.current_tag = None
        self.current_location = ""
        self.current_chunks = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in self.HIDDEN_TAGS:
            self.skip_depth += 1
            return
        if not self.skip_depth and tag in self.BLOCK_TAGS:
            self._flush()
            self.tag_counts[tag] += 1
            self.current_tag = tag
            self.current_location = f"html:{tag}[{self.tag_counts[tag]}]"

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.HIDDEN_TAGS and self.skip_depth:
            self.skip_depth -= 1
            return
        if not self.skip_depth and tag == self.current_tag:
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self.skip_depth and data.strip():
            if self.current_tag is None:
                self.orphan_count += 1
                self.current_tag = "text"
                self.current_location = f"html:text[{self.orphan_count}]"
            self.current_chunks.append(data.strip())

    def close(self) -> None:
        super().close()
        self._flush()


def read_html(path: Path, encoding: str | None = None) -> list[Block]:
    parser = VisibleHTMLParser()
    source = read_plain_text(path, encoding)
    erb_ranges = [(hit.start(), hit.end()) for hit in re.finditer(r"(?s)<%.*?%>", source)]
    source, source_protected = _mask_ranges(source, erb_ranges)
    parser.feed(source)
    parser.close()
    blocks = []
    for location, chunk in parser.blocks:
        visible = html.unescape(chunk)
        template_ranges: list[tuple[int, int]] = []
        for expression in (r"(?s)\{\{.*?\}\}", r"(?s)\{%.*?%\}", r"(?s)\{#.*?#\}", r"(?s)<%.*?%>"):
            template_ranges.extend((hit.start(), hit.end()) for hit in re.finditer(expression, visible))
        visible, template_protected = _mask_ranges(visible, template_ranges)
        masked, protected = mask_text(visible)
        blocks.append(Block(location, masked, protected + template_protected))
    if source_protected:
        if blocks:
            first = blocks[0]
            blocks[0] = Block(first.location, first.text, first.protected_chars + source_protected)
        else:
            blocks.append(Block("html:protected", "", source_protected))
    return blocks


def _xml_paragraphs(data: bytes) -> list[str]:
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return []
    paragraphs: list[str] = []
    for node in root.iter():
        if _local(node.tag) != "p":
            continue
        text = "".join(child.text or "" for child in node.iter() if _local(child.tag) == "t")
        if text.strip():
            paragraphs.append(text)
    return paragraphs


def _require_ooxml(
    archive: zipfile.ZipFile,
    kind: str,
    required: set[str],
    main_part: str,
    main_root: str,
    namespace_fragment: str,
) -> None:
    names = set(archive.namelist())
    missing = sorted(required - names)
    if missing:
        raise ValueError(f"invalid {kind}: missing package part(s): {', '.join(missing)}")
    roots: dict[str, ET.Element] = {}
    for name in {"[Content_Types].xml", "_rels/.rels"} | {
        part for part in required if part.endswith((".xml", ".rels"))
    }:
        try:
            roots[name] = ET.fromstring(archive.read(name))
        except ET.ParseError as error:
            raise ValueError(f"invalid {kind}: malformed XML in {name}") from error
    if _local(roots["[Content_Types].xml"].tag) != "Types":
        raise ValueError(f"invalid {kind}: [Content_Types].xml has the wrong root element")
    relationships = roots["_rels/.rels"]
    if _local(relationships.tag) != "Relationships":
        raise ValueError(f"invalid {kind}: root relationships have the wrong root element")
    target = main_part
    if not any(
        _local(node.tag) == "Relationship"
        and node.attrib.get("Type", "").endswith("/officeDocument")
        and node.attrib.get("Target", "").lstrip("/") == target
        for node in relationships
    ):
        raise ValueError(f"invalid {kind}: root relationships do not point to {main_part}")
    main = roots[main_part]
    namespace = main.tag.split("}", 1)[0].lstrip("{") if "}" in main.tag else ""
    if _local(main.tag) != main_root or namespace_fragment not in namespace:
        raise ValueError(f"invalid {kind}: {main_part} has the wrong document root")


def read_docx(path: Path) -> list[Block]:
    blocks: list[Block] = []
    with zipfile.ZipFile(path) as archive:
        _require_ooxml(
            archive,
            "DOCX",
            {"[Content_Types].xml", "_rels/.rels", "word/document.xml"},
            "word/document.xml",
            "document",
            "wordprocessingml",
        )
        names = [
            name
            for name in archive.namelist()
            if name == "word/document.xml"
            or re.fullmatch(r"word/(?:header|footer|footnotes|endnotes)\d*\.xml", name)
        ]
        for name in sorted(names, key=_natural_key):
            for index, text in enumerate(_xml_paragraphs(archive.read(name)), 1):
                masked, protected = mask_text(text)
                blocks.append(Block(f"{name}#p{index}", masked, protected))
        for name in sorted((n for n in archive.namelist() if re.fullmatch(r"word/comments\d*\.xml", n)), key=_natural_key):
            for index, text in enumerate(_xml_paragraphs(archive.read(name)), 1):
                blocks.append(Block(f"{name}#p{index}", "", len(text)))
    return blocks


def read_pptx(path: Path) -> list[Block]:
    blocks: list[Block] = []
    with zipfile.ZipFile(path) as archive:
        _require_ooxml(
            archive,
            "PPTX",
            {"[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml", "ppt/_rels/presentation.xml.rels"},
            "ppt/presentation.xml",
            "presentation",
            "presentationml",
        )
        names = sorted(
            (
                name
                for name in archive.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
                or re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name)
            ),
            key=_natural_key,
        )
        for name in names:
            for index, text in enumerate(_xml_paragraphs(archive.read(name)), 1):
                masked, protected = mask_text(text)
                blocks.append(Block(f"{name}#p{index}", masked, protected))
    return blocks


def _shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    try:
        root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    except ET.ParseError as error:
        raise ValueError("invalid XLSX: malformed sharedStrings.xml") from error
    return ["".join(n.text or "" for n in item.iter() if _local(n.tag) == "t") for item in root if _local(item.tag) == "si"]


def _xlsx_sheet_paths(archive: zipfile.ZipFile) -> list[tuple[str, str]]:
    try:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    except (KeyError, ET.ParseError) as error:
        raise ValueError("invalid XLSX: workbook relationships cannot be read") from error
    targets = {node.attrib.get("Id", ""): node.attrib.get("Target", "") for node in rels}
    sheets: list[tuple[str, str]] = []
    for sheet in workbook.iter():
        if _local(sheet.tag) != "sheet":
            continue
        rel_id = next((value for key, value in sheet.attrib.items() if _local(key) == "id"), "")
        target = targets.get(rel_id, "")
        if not target:
            continue
        if target.startswith("/"):
            part = target.lstrip("/")
        else:
            part = posixpath.normpath(posixpath.join("xl", target))
        sheets.append((sheet.attrib.get("name", part), part))
    return sheets


def read_xlsx(path: Path) -> list[Block]:
    blocks: list[Block] = []
    with zipfile.ZipFile(path) as archive:
        _require_ooxml(
            archive,
            "XLSX",
            {"[Content_Types].xml", "_rels/.rels", "xl/workbook.xml", "xl/_rels/workbook.xml.rels"},
            "xl/workbook.xml",
            "workbook",
            "spreadsheetml",
        )
        shared = _shared_strings(archive)
        sheet_paths = _xlsx_sheet_paths(archive)
        if not sheet_paths:
            raise ValueError("invalid XLSX: no worksheets declared")
        for sheet_name, part in sheet_paths:
            try:
                root = ET.fromstring(archive.read(part))
            except (KeyError, ET.ParseError) as error:
                raise ValueError(f"invalid XLSX: cannot read worksheet {part}") from error
            for cell in root.iter():
                if _local(cell.tag) != "c":
                    continue
                ref = cell.attrib.get("r", "?")
                kind = cell.attrib.get("t", "")
                value = ""
                if kind == "s":
                    value_node = next((node for node in cell if _local(node.tag) == "v"), None)
                    if value_node is not None and (value_node.text or "").isdigit():
                        index = int(value_node.text or "0")
                        if index < len(shared):
                            value = shared[index]
                elif kind in {"inlineStr", "str"}:
                    value = "".join(node.text or "" for node in cell.iter() if _local(node.tag) in {"t", "v"})
                if value.strip():
                    masked, protected = mask_text(value)
                    blocks.append(Block(f"sheet:{sheet_name}!{ref}", masked, protected))
        for name in sorted(
            (
                n
                for n in archive.namelist()
                if re.fullmatch(r"xl/(?:comments\d+\.xml|comments/comment\d+\.xml)", n)
            ),
            key=_natural_key,
        ):
            try:
                root = ET.fromstring(archive.read(name))
            except ET.ParseError:
                continue
            for comment in root.iter():
                if _local(comment.tag) != "comment":
                    continue
                value = "".join(node.text or "" for node in comment.iter() if _local(node.tag) == "t")
                if value.strip():
                    blocks.append(Block(f"{name}!{comment.attrib.get('ref', '?')}", "", len(value)))
    return blocks


def read_plain_text(path: Path, encoding: str | None = None) -> str:
    raw = path.read_bytes()
    if encoding:
        return raw.decode(encoding)
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig")
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    return raw.decode("utf-8")


def read_blocks(path: Path, encoding: str | None = None) -> list[Block]:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError(f"unsupported file type: {suffix or '[no suffix]'}")
    if suffix == ".docx":
        return read_docx(path)
    if suffix == ".pptx":
        return read_pptx(path)
    if suffix == ".xlsx":
        return read_xlsx(path)
    if suffix in {".html", ".htm"}:
        return read_html(path, encoding)
    raw = read_plain_text(path, encoding)
    return paragraph_blocks(raw, suffix.lstrip("."), markdown=suffix == ".md")


def _context(text: str, start: int, end: int) -> str:
    return re.sub(r"\s+", " ", text[max(0, start - 28) : min(len(text), end + 28)]).strip()


def _typography_signals(block: Block) -> list[dict[str, str]]:
    text = block.text
    signals: list[dict[str, str]] = []
    label_count = len(re.findall(r"\*\*[^*\n]{1,24}\*\*\s*[：:]", text))
    marker_count = len(re.findall(r"(?:→|⇒|➜|——|—|（[^）\n]{1,30}）|\([^()\n]{1,30}\))", text))
    if label_count >= 3:
        signals.append(
            {
                "rule": "bold_label_chain",
                "category": "structure",
                "match": f"{label_count} bold labels",
                "reason": "Repeated bold-label-colon units can turn prose into a lecture template.",
                "context": _context(text, 0, min(len(text), 120)),
                "location": block.location,
            }
        )
    if marker_count >= 4:
        signals.append(
            {
                "rule": "typography_overload",
                "category": "readability",
                "match": f"{marker_count} arrows/parentheses/dashes",
                "reason": "Several typographic devices compete in one passage.",
                "context": _context(text, 0, min(len(text), 120)),
                "location": block.location,
            }
        )
    return signals


def audit(path: Path, encoding: str | None = None) -> dict[str, object]:
    blocks = read_blocks(path, encoding)
    signals: list[dict[str, str]] = []
    clusters: list[dict[str, object]] = []
    visible_chars = sum(len(re.sub(r"\s+", "", block.text)) for block in blocks)
    protected_chars = sum(block.protected_chars for block in blocks)

    for block in blocks:
        block_signals: list[dict[str, str]] = []
        for pattern in PATTERNS:
            for hit in re.finditer(pattern.expression, block.text, flags=re.IGNORECASE | re.MULTILINE):
                block_signals.append(
                    {
                        "rule": pattern.rule,
                        "category": pattern.category,
                        "match": hit.group(0),
                        "reason": pattern.reason,
                        "context": _context(block.text, hit.start(), hit.end()),
                        "location": block.location,
                    }
                )
        block_signals.extend(_typography_signals(block))
        signals.extend(block_signals)
        counts = Counter(item["rule"] for item in block_signals)
        distinct = sorted(counts)
        if len(distinct) >= 2 or any(count >= 3 for count in counts.values()):
            clusters.append(
                {
                    "location": block.location,
                    "rules": distinct,
                    "signal_count": len(block_signals),
                    "reason": "Multiple contextual signals occur in the same passage; review the passage, not isolated words.",
                }
            )

    rule_counts = Counter(signal["rule"] for signal in signals)
    category_counts = Counter(signal["category"] for signal in signals)
    if visible_chars < SHORT_TEXT_CHARS:
        confidence = "low"
        confidence_note = "The editable sample is too short for a broad style judgment; only local signals are reported."
    elif len(clusters) >= 2:
        confidence = "high"
        confidence_note = "Several passages contain signal clusters. This supports editorial review, not authorship inference."
    elif clusters:
        confidence = "medium"
        confidence_note = "One passage contains a signal cluster. Check the document purpose and false-positive guards."
    else:
        confidence = "low"
        confidence_note = "No signal cluster was found. Isolated matches are weak editing prompts."

    return {
        "file": str(path),
        "supported_format": path.suffix.lower().lstrip("."),
        "editable_chars": visible_chars,
        "protected_chars": protected_chars,
        "block_count": len(blocks),
        "confidence": confidence,
        "confidence_note": confidence_note,
        "signal_count": len(signals),
        "cluster_count": len(clusters),
        "counts_by_category": dict(sorted(category_counts.items())),
        "counts_by_rule": dict(sorted(rule_counts.items())),
        "clusters": clusters,
        "signals": signals,
        "disclaimer": "Lint signal only. It does not estimate AI probability, identify authorship, or replace human review.",
    }


def compare(current: dict[str, object], baseline: dict[str, object]) -> dict[str, object]:
    if current["supported_format"] != baseline["supported_format"]:
        raise ValueError("comparison requires files with the same format")
    current_rules = Counter(current["counts_by_rule"])
    baseline_rules = Counter(baseline["counts_by_rule"])
    current_clusters = Counter("+".join(cluster["rules"]) for cluster in current["clusters"])
    baseline_clusters = Counter("+".join(cluster["rules"]) for cluster in baseline["clusters"])
    new_clusters = current_clusters - baseline_clusters
    resolved_clusters = baseline_clusters - current_clusters
    return {
        "baseline_file": baseline["file"],
        "signal_delta": int(current["signal_count"]) - int(baseline["signal_count"]),
        "cluster_delta": int(current["cluster_count"]) - int(baseline["cluster_count"]),
        "new_or_increased_rules": dict(sorted((current_rules - baseline_rules).items())),
        "resolved_or_reduced_rules": dict(sorted((baseline_rules - current_rules).items())),
        "new_cluster_signatures": dict(sorted(new_clusters.items())),
        "resolved_cluster_signatures": dict(sorted(resolved_clusters.items())),
        "regression": bool(new_clusters),
        "note": "A lower lint count is not enough: verify meaning, protected content, and document structure separately.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit documents for contextual dad-tone and AI-template signals.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--compare", type=Path, metavar="BASELINE", help="Compare one file with an earlier version.")
    parser.add_argument("--encoding", help="Explicit text encoding when input is not UTF-8 or BOM-marked UTF-16.")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output.")
    parser.add_argument("--fail-on-regression", action="store_true", help="Exit 3 when cluster count increases versus --compare.")
    args = parser.parse_args()

    if args.compare and len(args.files) != 1:
        parser.error("--compare accepts exactly one current file")
    if args.fail_on_regression and not args.compare:
        parser.error("--fail-on-regression requires --compare")
    paths = list(args.files)
    if args.compare:
        paths.append(args.compare)
    for path in paths:
        if not path.exists():
            print(f"missing file: {path}", file=sys.stderr)
            return 2

    try:
        results = [audit(path, args.encoding) for path in args.files]
        if args.compare:
            results[0]["comparison"] = compare(results[0], audit(args.compare, args.encoding))
    except (UnicodeError, ValueError, zipfile.BadZipFile, OSError) as error:
        print(str(error), file=sys.stderr)
        return 2

    print(json.dumps(results, ensure_ascii=False, indent=2 if args.pretty else None))
    if args.fail_on_regression and args.compare and results[0]["comparison"]["regression"]:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

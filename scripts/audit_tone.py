#!/usr/bin/env python3
"""Lint-style detector for paternalistic and generic AI writing.

This script is intentionally simple and local-only. It is useful for comparing
before/after drafts with the same heuristic, not for judging final quality.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET


PATTERNS = {
    "paternalistic": [
        r"不要",
        r"不能",
        r"必须",
        r"务必",
        r"应该",
        r"显然",
        r"只需要",
        r"说白了",
        r"能力弱",
        r"低级错误",
        r"要重视",
        r"\bmust\b",
        r"\bshould\b",
        r"\bobviously\b",
        r"\bsimply\b",
    ],
    "generic_ai": [
        r"赋能",
        r"抓手",
        r"闭环",
        r"体系化",
        r"全链路",
        r"持续优化",
        r"显著提升",
        r"全面提升",
        r"最佳实践",
        r"打造",
        r"落地",
        r"沉淀",
        r"综上所述",
        r"总之",
        r"\bleverage\b",
        r"\bunlock\b",
        r"\bseamless\b",
        r"\brobust\b",
        r"\bcomprehensive\b",
        r"\bstreamline\b",
        r"\bholistic\b",
        r"\bin conclusion\b",
        r"\boverall\b",
        r"\bdelve\b",
    ],
    "empty_intensifiers": [
        r"核心",
        r"关键",
        r"重要",
        r"高效",
        r"完善",
        r"优化",
        r"\bcritical\b",
        r"\bimportant\b",
        r"\befficient\b",
    ],
}


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        names = [name for name in archive.namelist() if name.startswith("word/") and name.endswith(".xml")]
        chunks: list[str] = []
        for name in names:
            try:
                root = ET.fromstring(archive.read(name))
            except ET.ParseError:
                continue
            for node in root.iter():
                if node.tag.endswith("}t") and node.text:
                    chunks.append(node.text)
        return "\n".join(chunks)


def read_pptx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        names = sorted(name for name in archive.namelist() if name.startswith("ppt/slides/slide") and name.endswith(".xml"))
        chunks: list[str] = []
        for name in names:
            try:
                root = ET.fromstring(archive.read(name))
            except ET.ParseError:
                continue
            chunks.append(f"\n--- {name} ---")
            for node in root.iter():
                if node.tag.endswith("}t") and node.text:
                    chunks.append(node.text)
        return "\n".join(chunks)


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return read_docx(path)
    if suffix == ".pptx":
        return read_pptx(path)
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if suffix in {".html", ".htm"}:
        raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
        raw = re.sub(r"(?s)<[^>]+>", " ", raw)
        raw = html.unescape(raw)
    return raw


def iter_matches(text: str, patterns: Iterable[str]) -> list[dict[str, object]]:
    matches: list[dict[str, object]] = []
    for pattern in patterns:
        for hit in re.finditer(pattern, text, flags=re.IGNORECASE):
            start = max(0, hit.start() - 30)
            end = min(len(text), hit.end() + 30)
            matches.append(
                {
                    "pattern": pattern,
                    "match": hit.group(0),
                    "context": re.sub(r"\s+", " ", text[start:end]).strip(),
                }
            )
    return matches


def structure_smells(text: str) -> dict[str, object]:
    lines = [line.rstrip() for line in text.splitlines()]
    bullet_lines = [line for line in lines if re.match(r"^\s*([-*+]|\d+[.)])\s+", line)]
    headings = [line for line in lines if re.match(r"^\s{0,3}#{1,6}\s+", line)]
    paragraphs = [line for line in lines if line.strip() and line not in bullet_lines and line not in headings]
    avg_paragraph_len = round(sum(len(line) for line in paragraphs) / max(1, len(paragraphs)), 1)
    return {
        "line_count": len(lines),
        "bullet_count": len(bullet_lines),
        "heading_count": len(headings),
        "paragraph_count": len(paragraphs),
        "avg_paragraph_chars": avg_paragraph_len,
        "bullet_ratio": round(len(bullet_lines) / max(1, len([line for line in lines if line.strip()])), 3),
    }


def audit(path: Path) -> dict[str, object]:
    text = read_text(path)
    categories = {name: iter_matches(text, patterns) for name, patterns in PATTERNS.items()}
    structure = structure_smells(text)
    weighted = (
        len(categories["paternalistic"]) * 3
        + len(categories["generic_ai"]) * 2
        + len(categories["empty_intensifiers"])
        + int(structure["bullet_ratio"] > 0.60) * 5
    )
    return {
        "file": str(path),
        "chars": len(text),
        "score": weighted,
        "structure": structure,
        "counts": {name: len(matches) for name, matches in categories.items()},
        "matches": categories,
        "note": "Heuristic lint signal only; compare before/after and still apply human judgment.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit text for paternalistic and generic AI tone markers.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output.")
    args = parser.parse_args()

    results = []
    for path in args.files:
        if not path.exists():
            print(f"missing file: {path}", file=sys.stderr)
            return 2
        results.append(audit(path))
    print(json.dumps(results, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

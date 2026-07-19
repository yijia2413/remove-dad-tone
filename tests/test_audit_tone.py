from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.audit_tone import audit, compare

try:
    from docx import Document
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from pptx import Presentation

    OFFICE_LIBS = True
except ImportError:
    OFFICE_LIBS = False


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_tone.py"


class AuditToneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def write_zip(self, name: str, parts: dict[str, str]) -> Path:
        path = self.root / name
        with zipfile.ZipFile(path, "w") as archive:
            for part, content in parts.items():
                archive.writestr(part, content)
        return path

    def test_justified_requirement_disclosure_and_criticism_are_clean(self) -> None:
        path = self.write(
            "clean.md",
            "# 超时策略\n\n请求必须在 8 秒内返回；超时后回退到上一版本。\n\n"
            "本文使用 AI 辅助整理，最终判断由作者复核。\n\n这个设计会让回滚失效。",
        )
        result = audit(path)
        self.assertEqual(result["signal_count"], 0)
        self.assertEqual(result["cluster_count"], 0)

    def test_cluster_requires_context_not_one_watched_word(self) -> None:
        noisy = self.write(
            "noisy.txt",
            "随着技术快速发展，本文将全面探讨体系化建设，持续优化全链路闭环。大家必须高度重视。",
        )
        isolated = self.write("isolated.txt", "这项优化把查询时间从 8 秒降到 3 秒。")
        self.assertGreaterEqual(audit(noisy)["cluster_count"], 1)
        self.assertEqual(audit(isolated)["cluster_count"], 0)

    def test_markdown_frontmatter_fences_indented_code_quotes_and_links_are_protected(self) -> None:
        path = self.write(
            "protected.md",
            "---\ntitle: 体系化赋能闭环\nsummary: 大家必须高度重视\n---\n\n"
            "> 大家必须持续优化全链路闭环。\n\n"
            "代码 `you must leverage` 和 [原始政策](https://example.com/必须/闭环) 保持原样。\n\n"
            "```text\n综上所述，大家必须赋能。\n\n持续优化闭环。\n```\n\n"
            "    随着技术发展，本文将全面探讨体系化赋能。\n",
        )
        result = audit(path)
        self.assertEqual(result["signal_count"], 0)
        self.assertGreater(result["protected_chars"], 0)

    def test_explicit_markdown_protection_can_span_paragraphs(self) -> None:
        path = self.write(
            "examples.md",
            "正文说明。\n\n<!-- remove-dad-tone:protect-start -->\n"
            "大家必须高度重视。\n\n随着技术发展，持续优化闭环。\n"
            "<!-- remove-dad-tone:protect-end -->\n\n结束。\n",
        )
        result = audit(path)
        self.assertEqual(result["signal_count"], 0)
        self.assertGreater(result["protected_chars"], 0)

    def test_horizontal_rule_and_unclosed_frontmatter_do_not_hide_body(self) -> None:
        horizontal = self.write(
            "horizontal.md",
            "---\n\n随着技术发展，本文将全面探讨体系化赋能和持续优化。\n",
        )
        unclosed = self.write(
            "unclosed.md",
            "---\ntitle: 测试\n随着技术发展，本文将全面探讨体系化赋能和持续优化。\n",
        )
        self.assertGreater(audit(horizontal)["signal_count"], 0)
        self.assertGreater(audit(unclosed)["signal_count"], 0)

    def test_ascii_contractions_are_not_mistaken_for_quoted_text(self) -> None:
        contraction = self.write(
            "contraction.txt",
            "It's clear that today's plan will leverage, unlock, streamline, and holistically transform the workflow.",
        )
        quoted = self.write(
            "quoted.txt",
            "The source says 'everyone must leverage, unlock, and streamline the holistic framework.'",
        )
        self.assertGreaterEqual(audit(contraction)["signal_count"], 3)
        self.assertEqual(audit(quoted)["signal_count"], 0)

    def test_short_text_reports_low_evidence_without_probability(self) -> None:
        result = audit(self.write("short.txt", "真正的问题是速度。"))
        self.assertEqual(result["confidence"], "low")
        rendered = json.dumps(result, ensure_ascii=False).lower()
        self.assertNotIn("ai_probability", rendered)
        self.assertNotIn("% ai", rendered)

    def test_html_aggregates_inline_text_and_ignores_hidden_content(self) -> None:
        path = self.write(
            "page.html",
            '<p id="大家必须赋能">随着技术<strong>快速发展</strong>，本文将全面探讨体系化赋能和持续优化。</p>'
            '<script>"大家必须持续优化"</script><style>.闭环{display:block}</style>'
            '<template>大家必须赋能闭环</template><code>you must leverage</code>',
        )
        result = audit(path)
        self.assertEqual(result["cluster_count"], 1)
        self.assertTrue(result["clusters"][0]["location"].startswith("html:p["))

        template_expression = self.write(
            "template.html",
            '<p>{{ "随着技术发展，本文将全面探讨体系化赋能和持续优化" }}</p>'
            "<p>{% if 大家必须高度重视 %}ok{% endif %}</p>"
            "<p><% 大家必须体系化赋能并持续优化闭环 %></p>",
        )
        template_result = audit(template_expression)
        self.assertEqual(template_result["signal_count"], 0)
        self.assertGreater(template_result["protected_chars"], 0)

    @unittest.skipUnless(OFFICE_LIBS, "python-docx, python-pptx, and openpyxl are required")
    def test_real_docx_pptx_xlsx_packages_and_protected_comments(self) -> None:
        docx = self.root / "sample.docx"
        document = Document()
        document.add_paragraph("大家必须高度重视，持续优化闭环。")
        document.save(docx)

        pptx = self.root / "sample.pptx"
        presentation = Presentation()
        slide = presentation.slides.add_slide(presentation.slide_layouts[5])
        box = slide.shapes.add_textbox(0, 0, 5000000, 1000000)
        box.text = "随着技术发展，本文将全面探讨体系化赋能。"
        presentation.save(pptx)

        xlsx = self.root / "sample.xlsx"
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "汇报"
        sheet["A1"] = "随着技术发展，本文将全面探讨体系化赋能。"
        sheet["B1"] = "请求 8 秒后回退。"
        sheet["A1"].comment = Comment("大家必须高度重视，持续优化闭环。", "Reviewer")
        workbook.save(xlsx)

        docx_result = audit(docx)
        pptx_result = audit(pptx)
        xlsx_result = audit(xlsx)
        self.assertTrue(any(item["location"].startswith("word/document.xml#p") for item in docx_result["signals"]))
        self.assertTrue(any(item["location"].startswith("ppt/slides/slide") for item in pptx_result["signals"]))
        self.assertTrue(any(item["location"] == "sheet:汇报!A1" for item in xlsx_result["signals"]))
        self.assertFalse(any("comments" in item["location"] for item in xlsx_result["signals"]))
        self.assertGreater(xlsx_result["protected_chars"], 0)

    def test_non_ooxml_zip_is_rejected_for_each_office_suffix(self) -> None:
        for suffix in ("docx", "pptx", "xlsx"):
            with self.subTest(suffix=suffix):
                path = self.root / f"invalid.{suffix}"
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("readme.txt", "not OOXML")
                with self.assertRaisesRegex(ValueError, "invalid"):
                    audit(path)

    def test_parseable_fake_ooxml_roots_are_rejected(self) -> None:
        content_types = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>'
        root_rels = (
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="{target}"/></Relationships>'
        )
        rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'
        packages = {
            "fake.docx": {
                "[Content_Types].xml": content_types,
                "_rels/.rels": root_rels.format(target="word/document.xml"),
                "word/document.xml": "<x/>",
            },
            "fake.pptx": {
                "[Content_Types].xml": content_types,
                "_rels/.rels": root_rels.format(target="ppt/presentation.xml"),
                "ppt/presentation.xml": "<x/>",
                "ppt/_rels/presentation.xml.rels": rels,
            },
            "fake.xlsx": {
                "[Content_Types].xml": content_types,
                "_rels/.rels": root_rels.format(target="xl/workbook.xml"),
                "xl/workbook.xml": "<x/>",
                "xl/_rels/workbook.xml.rels": rels,
            },
        }
        for name, parts in packages.items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "wrong document root"):
                    audit(self.write_zip(name, parts))

    def test_bom_utf16_is_read_and_unknown_encoding_fails_closed(self) -> None:
        text = "随着技术发展，本文将全面探讨体系化赋能和持续优化。"
        utf16 = self.root / "utf16.txt"
        utf16.write_bytes(text.encode("utf-16"))
        self.assertGreater(audit(utf16)["signal_count"], 0)

        gb = self.root / "gb18030.txt"
        gb.write_bytes(text.encode("gb18030"))
        with self.assertRaises(UnicodeError):
            audit(gb)
        self.assertGreater(audit(gb, "gb18030")["signal_count"], 0)

    def test_compare_detects_equal_replacement_and_new_cluster_despite_lower_total(self) -> None:
        baseline = self.write(
            "before.txt",
            "随着技术发展，本文将全面探讨体系化赋能和持续优化。\n\n"
            "随着时代发展，本文将深入探讨全链路闭环和全面提升。",
        )
        current = self.write("after.txt", "大家必须避免低级错误。")
        delta = compare(audit(current), audit(baseline))
        self.assertLess(delta["cluster_delta"], 0)
        self.assertTrue(delta["new_cluster_signatures"])
        self.assertTrue(delta["regression"])

        equal_baseline = self.write(
            "equal-before.txt", "随着技术发展，本文将全面探讨体系化赋能和持续优化。"
        )
        equal_delta = compare(audit(current), audit(equal_baseline))
        self.assertEqual(equal_delta["cluster_delta"], 0)
        self.assertTrue(equal_delta["regression"])

    def test_cli_regression_encoding_and_argument_errors(self) -> None:
        baseline = self.write("before.txt", "请求在 8 秒后回退。")
        current = self.write(
            "after.txt",
            "随着技术发展，本文将全面探讨体系化建设和持续优化。大家必须高度重视。",
        )
        run = subprocess.run(
            [sys.executable, str(SCRIPT), str(current), "--compare", str(baseline), "--fail-on-regression"],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 3)
        self.assertIn("comparison", json.loads(run.stdout)[0])

        missing_compare = subprocess.run(
            [sys.executable, str(SCRIPT), str(current), "--fail-on-regression"],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(missing_compare.returncode, 2)


if __name__ == "__main__":
    unittest.main()

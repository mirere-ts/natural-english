#!/usr/bin/env python3
"""Regression tests for the natural-english check scripts.

Run with:
    python3 -m unittest discover -s dev -p 'test_*.py'
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "natural-english" / "scripts"
FIXTURES = SCRIPTS / "fixtures"
sys.path.insert(0, str(SCRIPTS))

import calques  # noqa: E402
import lint  # noqa: E402
import newfacts  # noqa: E402
import outline  # noqa: E402
import paragraphs  # noqa: E402
import terms  # noqa: E402
from textcore import mask_markdown, parse_blocks, split_sentences  # noqa: E402


class TextCoreTests(unittest.TestCase):
    def test_sentence_split_keeps_abbreviations_and_markdown(self) -> None:
        self.assertEqual(
            split_sentences("Dr. Smith went home. He slept."),
            ["Dr. Smith went home.", "He slept."],
        )
        self.assertEqual(
            split_sentences("This is **bold.** Next one."),
            ["This is **bold.**", "Next one."],
        )
        self.assertEqual(
            split_sentences("We use e.g. this. Next."),
            ["We use e.g. this.", "Next."],
        )
        self.assertEqual(
            split_sentences("It costs 3.5 million. Great."),
            ["It costs 3.5 million.", "Great."],
        )

    def test_masking_keeps_line_numbers(self) -> None:
        source = "Intro line.\n\n```\nleverage robust tools\n```\n\nWe leverage nothing.\n"
        masked = mask_markdown(source)
        self.assertEqual(masked.count("\n"), source.count("\n"))
        self.assertNotIn("leverage robust", masked)
        self.assertIn("leverage", masked)
        self.assertEqual({block.kind for block in parse_blocks(masked)}, {"paragraph"})


class FixtureTests(unittest.TestCase):
    def test_natural_fixture_is_clean(self) -> None:
        text = (FIXTURES / "natural.md").read_text(encoding="utf-8")
        default = lint.analyze(text, None, False)
        self.assertEqual([finding.category for finding in default["findings"]], [])
        experimental = lint.analyze(text, None, True)
        self.assertEqual([finding.category for finding in experimental["findings"]], [])
        self.assertEqual(default["reading_load"], [])

    def test_smelly_fixture_hits_expected_categories(self) -> None:
        text = (FIXTURES / "ai-smelly.md").read_text(encoding="utf-8")
        result = lint.analyze(text, None, False)
        categories = {finding.category for finding in result["findings"]}
        for category in (
            "forbidden_phrase",
            "antithesis_repetition",
            "transition_overuse",
            "template_heading",
            "bold_overuse",
            "emoji",
            "em_dash_overuse",
        ):
            self.assertIn(category, categories)
        self.assertGreater(result["stats"]["total_findings"], 40)
        self.assertEqual([f for f in result["findings"] if f.category == "low_specificity"], [])
        experimental = lint.analyze(text, None, True)
        exp_categories = {finding.category for finding in experimental["findings"]}
        self.assertIn("low_specificity", exp_categories)
        self.assertIn("repeated_sentence_lead", exp_categories)


class DetectorTests(unittest.TestCase):
    def test_low_burstiness_fires_on_uniform_sentences(self) -> None:
        text = " ".join(["The team writes a report every week for the group."] * 10)
        result = lint.analyze(text, None, False)
        self.assertIn("low_burstiness", [finding.category for finding in result["findings"]])

    def test_reading_load_is_separate_from_findings(self) -> None:
        long_sentence = " ".join(["word"] * 40) + "."
        text = (
            "The change is not uncommon. We met (after a long discussion about the launch plan and its many risks) to talk.\n\n"
            + long_sentence
        )
        result = lint.analyze(text, None, False)
        self.assertNotIn("long_sentence", [finding.category for finding in result["findings"]])
        reading_categories = {finding.category for finding in result["reading_load"]}
        self.assertIn("long_sentence", reading_categories)
        self.assertIn("parenthetical", reading_categories)
        self.assertIn("double_negative", reading_categories)

    def test_code_blocks_are_ignored(self) -> None:
        text = "We use the tool daily.\n\n```python\n# leverage robust seamless synergy\n```\n"
        result = lint.analyze(text, None, True)
        self.assertEqual(result["findings"], [])

    def test_quoted_phrase_still_reports_and_can_be_kept(self) -> None:
        text = 'The product is named "Robust Backup". It runs nightly.'
        result = lint.analyze(text, None, False)
        self.assertIn("forbidden_phrase", [finding.category for finding in result["findings"]])


class ScriptTests(unittest.TestCase):
    def test_newfacts_finds_only_new_facts(self) -> None:
        original = "The team cut latency by 1,000 ms in March."
        revised = (
            "The team cut latency by 1000 ms in March. On March 3, Atlas reduced it by 42%.\n\n"
            "```\nnew_function()\n```\n"
        )
        items = newfacts.find_new_items(original, revised)
        displays = {item["value"] for item in items}
        self.assertIn("Atlas", displays)
        self.assertIn("42%", displays)
        self.assertIn("March 3", displays)
        self.assertNotIn("1000", displays)

    def test_newfacts_ignores_sentence_opening_common_nouns(self) -> None:
        original = "The team reviewed the plan."
        revised = "Engineers reviewed the plan."
        self.assertEqual(newfacts.find_new_items(original, revised), [])

    def test_newfacts_ignores_unchanged_names_and_numbers(self) -> None:
        original = "Acme shipped 14 units on Tuesday."
        revised = "Acme shipped 14 units on Tuesday."
        self.assertEqual(newfacts.find_new_items(original, revised), [])

    def test_terms_gloss_hint(self) -> None:
        text = "The service-level agreement (SLA) defines the response time. We monitor the SLA weekly."
        found = terms.find_terms(text)
        sla = next(item for item in found if item["term"].lower() == "sla")
        self.assertTrue(sla["has_gloss_hint"])
        self.assertEqual(sla["count"], 2)

    def test_calques_lists_metaphor_and_nominalization(self) -> None:
        text = "We should move the needle through the implementation of a new process. The system wants to help."
        candidates = calques.find_candidates(text)
        categories = {item["category"] for item in candidates}
        self.assertIn("business metaphor", categories)
        self.assertIn("nominalization", categories)
        self.assertIn("system anthropomorphism", categories)

    def test_outline_skips_tables_and_groups_bullets(self) -> None:
        text = "# Intro\n\nLead sentence here. More.\n\n- one\n- two\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
        entries, stats = outline.build_outline(text)
        kinds = [entry["kind"] for entry in entries]
        self.assertEqual(kinds, ["heading", "paragraph", "bullets"])
        self.assertEqual(entries[2]["count"], 2)
        self.assertEqual(stats["table_row_count"], 2)

    def test_paragraph_inventory_numbers_everything_but_code(self) -> None:
        text = "# H\n\nPara.\n\n- a\n\n```\ncode\n```\n"
        inventory = paragraphs.build_inventory(text)
        self.assertEqual([item["kind"] for item in inventory], ["heading", "paragraph", "bullet"])

    def test_baseline_marks_new_persisting_resolved(self) -> None:
        original = "We leverage robust tools. The system is seamless."
        first = lint.analyze(original, None, False)
        baseline = {"findings": [finding.to_dict() for finding in first["findings"]]}
        revised = "We use robust tools. The system is seamless."
        second = lint.analyze(revised, None, False)
        resolved, summary = lint.compute_baseline_diff(second["findings"], baseline)
        self.assertGreaterEqual(summary["resolved"], 1)
        self.assertEqual(summary["new"], 0)
        self.assertEqual(summary["persisting"], len(second["findings"]))
        self.assertEqual(len(resolved), summary["resolved"])

    def test_cli_json_and_input_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "draft.md"
            path.write_text("In today's fast-paced world, we leverage tools.", encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(SCRIPTS / "lint.py"), str(path), "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(completed.stdout)
            self.assertIn("findings", payload)
            self.assertGreater(payload["stats"]["total_findings"], 0)
            self.assertIn("paragraphs", payload)

            missing = subprocess.run(
                [sys.executable, str(SCRIPTS / "lint.py"), str(Path(directory) / "missing.md")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(missing.returncode, 1)
            self.assertIn("file not found", missing.stderr)


if __name__ == "__main__":
    unittest.main()

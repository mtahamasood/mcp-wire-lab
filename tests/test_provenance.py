"""C8: the provenance linter passes the real specs and fails on each broken record."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from tools import check_provenance

ROOT = Path(__file__).resolve().parent.parent

MISSION = """# Mission

| ID | Date | Ask |
| --- | --- | --- |
| A1 | 2026-10-20 | first |

| Date | Decision | Why |
| --- | --- | --- |
| 2026-10-20 | something | A1 |
"""

GOOD = """### D1 — A thing

Text.

*Source:* stakeholder ask A1, 2026-10-20.
"""


def make_tree(root: Path, requirements: str, validation: str | None = None) -> None:
    phase = root / "specs" / "phases" / "01-test"
    phase.mkdir(parents=True)
    (root / "specs" / "mission.md").write_text(MISSION, encoding="utf-8")
    (phase / "requirements.md").write_text(requirements, encoding="utf-8")
    if validation is not None:
        (phase / "validation.md").write_text(validation, encoding="utf-8")


class ProvenanceTest(unittest.TestCase):
    def run_on(self, requirements: str, validation: str | None = None) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            make_tree(Path(tmp), requirements, validation)
            return check_provenance.check(Path(tmp))

    def test_real_specs_pass(self) -> None:
        self.assertEqual(check_provenance.check(ROOT), [])

    def test_good_record_passes(self) -> None:
        self.assertEqual(self.run_on(GOOD), [])

    def test_missing_source_fails_naming_record(self) -> None:
        errors = self.run_on("### D1 — A thing\n\nText only.\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("D1", errors[0])
        self.assertIn("no *Source:*", errors[0])

    def test_inline_mention_is_not_a_source_line(self) -> None:
        errors = self.run_on("### D1 — A thing\n\nA `*Source:*` line is needed. A1 2026-10-20\n")
        self.assertIn("no *Source:*", errors[0])

    def test_undated_source_fails(self) -> None:
        errors = self.run_on(GOOD.replace(", 2026-10-20", ""))
        self.assertTrue(any("no YYYY-MM-DD" in e for e in errors))

    def test_unknown_ask_fails(self) -> None:
        errors = self.run_on(GOOD.replace("A1", "A9"))
        self.assertTrue(any("unknown ask A9" in e for e in errors))

    def test_unknown_register_date_fails(self) -> None:
        errors = self.run_on(GOOD.replace("2026-10-20", "2026-01-01"))
        self.assertTrue(any("2026-01-01" in e for e in errors))

    def test_source_that_resolves_to_nothing_fails(self) -> None:
        errors = self.run_on("### D1 — A thing\n\n*Source:* the agent, 2026-10-20.\n")
        self.assertTrue(any("names no ask" in e for e in errors))

    def test_second_record_is_checked_too(self) -> None:
        errors = self.run_on(GOOD + "\n### D2 — Another\n\nNo source.\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("D2", errors[0])

    def test_missing_specs_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            errors = check_provenance.check(Path(tmp))
        self.assertEqual(len(errors), 1)
        self.assertIn("missing", errors[0])

    def test_closed_phase_needs_changelog(self) -> None:
        closed = "## Result\n\n- Status: closed\n"
        errors = self.run_on(GOOD, closed)
        self.assertTrue(any("CHANGELOG.md is missing" in e for e in errors))
        with tempfile.TemporaryDirectory() as tmp:
            make_tree(Path(tmp), GOOD, closed)
            (Path(tmp) / "CHANGELOG.md").write_text("## 01-test\n", encoding="utf-8")
            self.assertEqual(check_provenance.check(Path(tmp)), [])

    def test_open_phase_needs_no_changelog(self) -> None:
        self.assertEqual(self.run_on(GOOD, "## Result\n\n- Status: open\n"), [])

    def test_status_may_follow_other_result_lines_and_precede_next_section(self) -> None:
        text = "## Result\n\n- Measurements:\n  - M1: closed\n- Status: closed\n\n## Later\n"
        self.assertTrue(any("CHANGELOG.md is missing" in e for e in self.run_on(GOOD, text)))

    def test_status_outside_result_is_ignored(self) -> None:
        text = "Status: closed\n\n## Result\n\n- Status: open\n"
        self.assertEqual(self.run_on(GOOD, text), [])

    def test_other_status_values_fail(self) -> None:
        for value in ("complete", "closed 2026-10-21", "in progress", ""):
            errors = self.run_on(GOOD, f"## Result\n\n- Status: {value}\n")
            self.assertEqual(len(errors), 1, value)
            self.assertIn("Status", errors[0])

    def test_missing_or_repeated_status_fails(self) -> None:
        texts = (
            "## Result\n\n- phase complete, merged\n",
            "## Result\n- Status: open\n- Status: closed\n",
        )
        for text in texts:
            errors = self.run_on(GOOD, text)
            self.assertEqual(len(errors), 1, text)
            self.assertIn("Status", errors[0])

    def test_unregistered_wording_is_not_a_register_row(self) -> None:
        for source in ("agent idea, not yet registered, 2026-10-20.", "unregistered 2026-10-20."):
            errors = self.run_on(f"### D1 — T\n\n*Source:* {source}\n")
            self.assertTrue(any("names no ask" in e for e in errors), source)

    def test_register_row_phrases_resolve(self) -> None:
        for source in ("the register row 2026-10-20.", "registered in mission.md 2026-10-20."):
            self.assertEqual(self.run_on(f"### D1 — T\n\n*Source:* {source}\n"), [], source)

    def test_register_row_at_sentence_start_resolves(self) -> None:
        self.assertEqual(self.run_on("### D1 — T\n\n*Source:* Register row 2026-10-20.\n"), [])

    def test_register_row_inside_a_longer_word_does_not_resolve(self) -> None:
        errors = self.run_on("### D1 — T\n\n*Source:* a preregister row, 2026-10-20.\n")
        self.assertTrue(any("names no ask" in e for e in errors))

    def test_status_in_a_later_section_is_ignored(self) -> None:
        text = "## Result\n\n- Status: open\n\n## Notes\n\nStatus: closed\n"
        self.assertEqual(self.run_on(GOOD, text), [])

    def test_trailing_whitespace_after_status_value_is_ignored(self) -> None:
        errors = self.run_on(GOOD, "## Result\n\n- Status: closed \t\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("CHANGELOG.md is missing", errors[0])

    def test_status_mentioned_mid_line_is_not_the_field(self) -> None:
        text = "## Result\n\n- Status: open\n- Note: the line Status: closed must stand alone\n"
        self.assertEqual(self.run_on(GOOD, text), [])

    def test_lowercase_status_is_not_the_field(self) -> None:
        errors = self.run_on(GOOD, "## Result\n\n- status: closed\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("'Status: open'", errors[0])

    def test_record_at_any_heading_depth_needs_a_source(self) -> None:
        for hashes in ("##", "####"):
            errors = self.run_on(f"{hashes} D18 — Hidden\n\nNo source.\n")
            self.assertEqual(len(errors), 1, hashes)
            self.assertIn("D18", errors[0])


def _result_section(text: str) -> str:
    head = text.find("## Result")
    if head < 0:
        return ""
    nxt = re.search(r"^## ", text[head + 1 :], re.MULTILINE)
    return text[head : head + 1 + nxt.start()] if nxt else text[head:]


def _closed_phases(root: Path) -> dict[str, str]:
    """Phase directory name -> Result section, for each phase G1's own parser reads as closed."""
    found = {}
    for path in sorted((root / "specs" / "phases").glob("*/validation.md")):
        result = _result_section(path.read_text(encoding="utf-8"))
        if check_provenance.STATUS.findall(result) == ["closed"]:
            found[path.parent.name] = result
    return found


class RecordsSweepTest(unittest.TestCase):
    """C16 (phase 8 D14): the closed records hold no placeholder, and the owner learning
    checks of phases 2-7 say they are superseded by phase 8."""

    def test_closed_results_have_no_placeholders(self) -> None:
        closed = _closed_phases(ROOT)
        for number in range(1, 8):
            self.assertTrue(
                any(name.startswith(f"{number:02d}-") for name in closed),
                f"phase {number:02d} is not read as closed",
            )
        bad = []
        for name, result in closed.items():
            flat = " ".join(result.lower().split())
            for phrase in ("to be filled", "not yet dispositioned"):
                if phrase in flat:
                    bad.append(f"{name}: {phrase}")
        self.assertEqual(bad, [])

    def test_owner_learning_checks_marked_superseded(self) -> None:
        paths = [
            ROOT / "specs" / "phases" / d / "validation.md"
            for d in sorted(p.name for p in (ROOT / "specs" / "phases").iterdir())
            if re.match(r"0[2-7]-", d)
        ]
        self.assertEqual(len(paths), 6)
        bad = []
        for path in paths:
            text = path.read_text(encoding="utf-8")
            sections = re.split(r"^#{2,3} ", text, flags=re.MULTILINE)
            checks = [s for s in sections if s.startswith("Owner learning check")]
            if not checks:
                bad.append(f"{path.parent.name}: no Owner learning check section")
            for section in checks:
                if "superseded by phase 8" not in " ".join(section.lower().split()):
                    bad.append(f"{path.parent.name}: not marked superseded")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()

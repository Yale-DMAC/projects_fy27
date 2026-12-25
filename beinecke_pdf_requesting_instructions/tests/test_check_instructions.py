"""Run with python3 -m unittest discover -s tests from the entry directory."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.parsers.expat import ExpatError

from check_instructions import classify, inspect_file, main


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
URI = "/repositories/11/resources/990001"


class Instructions(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.xml"

    def read(self, ids="<recordid>beinecke.test</recordid>", inventory="<dsc><c/></dsc>"):
        self.path.write_text(
            f'<ead xmlns="http://ead3.archivists.org/schema/"><control>{ids}</control>'
            f'<archdesc altrender="{URI}">{inventory}</archdesc></ead>', encoding="utf-8")
        return inspect_file(self.path)

    def test_fictional_files(self):
        self.assertEqual([inspect_file(p).branch for p in sorted(EXAMPLES.glob("*.xml"))],
                         ["beinecke", "mssa", "beinecke", "generic", "omitted",
                          "omitted", "generic", "generic", "generic"])

    def test_first_identifier_wins(self):
        row = self.read("<recordid>mssa.x</recordid><recordid>beinecke.y</recordid>")
        self.assertEqual(row.branch, "mssa")
        self.assertIn("unexpected-prefix-for-11", row.flags)

    def test_empty_first_identifier_wins(self):
        row = self.read("<recordid/><recordid>beinecke.y</recordid>")
        self.assertEqual(row.branch, "generic")
        self.assertIn("empty-recordid", row.flags)

    def test_missing_id(self):
        self.assertIn("missing-recordid", self.read("").flags)

    def test_first_dot_only(self):
        self.assertEqual(classify("beinecke.a.b", URI, True).branch, "beinecke")

    def test_malformed_suffix_still_selects(self):
        row = classify("beinecke.", URI, True)
        self.assertEqual(row.branch, "beinecke")
        self.assertIn("check-id-format", row.flags)

    def test_missing_period(self):
        row = classify("beinecke", URI, True)
        self.assertEqual(row.branch, "generic")
        self.assertIn("check-id-format", row.flags)

    def test_spaces_and_case_are_significant(self):
        for value in (" beinecke.x", "beinecke .x", "Beinecke.x", "\u200bbeinecke.x"):
            with self.subTest(value=value):
                row = classify(value, URI, True)
                self.assertEqual(row.branch, "generic")
                self.assertIn("unexpected-prefix-for-11", row.flags)
        self.assertIn("check-prefix-case", classify("Beinecke.x", URI, True).flags)
        self.assertIn("space-or-invisible-character", inspect_file(EXAMPLES / "09-garden.xml").flags)

    def test_suppression(self):
        for code in ("oham", "ypm"):
            self.assertEqual(classify(code + ".x", URI, True).reason, "suppressed-prefix")

    def test_membership_does_not_choose_wording(self):
        row = inspect_file(EXAMPLES / "03-workshop.xml")
        self.assertEqual((row.repository, row.branch), ("12", "beinecke"))
        self.assertIn("beinecke-prefix-outside-11", row.flags)

    def test_unknown_membership(self):
        row = classify("beinecke.x", "", True)
        self.assertEqual(row.branch, "beinecke")
        self.assertIn("unknown-repository", row.flags)

    def test_no_direct_inventory_elements(self):
        for content in ("", "<dsc/>", "<dsc>text<!--comment--></dsc>", "<odd><dsc><c/></dsc></odd>"):
            self.assertEqual(self.read(inventory=content).reason, "no-dsc-child")

    def test_any_child_element_counts(self):
        self.assertEqual(self.read(inventory="<dsc><head>List</head></dsc>").branch, "beinecke")

    def test_wrong_root_or_ambiguous_description(self):
        for xml in ("<ead/>", '<ead xmlns="http://ead3.archivists.org/schema/"/>',
                    '<ead xmlns="http://ead3.archivists.org/schema/"><archdesc/><archdesc/></ead>'):
            self.path.write_text(xml)
            with self.assertRaises(ValueError):
                inspect_file(self.path)

    def test_reject_doctype(self):
        self.path.write_text('<!DOCTYPE ead><ead/>')
        with self.assertRaisesRegex(ValueError, "DOCTYPE"):
            inspect_file(self.path)

    def test_truncated_xml_after_selection(self):
        self.read()
        self.path.write_text(self.path.read_text()[:-6])
        with self.assertRaises(ExpatError):
            inspect_file(self.path)

    def test_summary(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["--summary", str(EXAMPLES)]), 0)
        self.assertEqual(out.getvalue().strip(), "Files=9 beinecke=2 mssa=1 generic=4 omitted=2 "
                         "11-without-beinecke=5 beinecke-outside-11=1 errors=0")

    def test_bad_input_keeps_valid_rows(self):
        self.read()
        nested = self.path.parent / "sub"
        nested.mkdir()
        (nested / "bad.XML").write_text("<broken>")
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            self.assertEqual(main([str(self.path.parent)]), 1)
        self.assertIn("test.xml", out.getvalue())
        self.assertIn("errors=1", err.getvalue())
        self.assertIn("bad.XML", err.getvalue())

    def test_no_files(self):
        with self.assertRaises(SystemExit) as stop, redirect_stderr(StringIO()):
            main([str(self.path.parent)])
        self.assertEqual(stop.exception.code, 2)

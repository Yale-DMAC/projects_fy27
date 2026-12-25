"""Compare two fictional snapshots only after each passes verification."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import unittest
from zipfile import ZipFile

from compare_snapshots import compare, main, selected_fields


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.args = [EXAMPLES / name for name in
                     ("request.csv", "manifest.csv", "batch.zip",
                      "later/manifest.csv", "later/batch.zip")]

    def test_two_valid_snapshots(self):
        self.assertEqual(compare(*self.args),
                         ([], [("LB-01.xml", ["title"]), ("LB-02.xml", ["relatedmaterial"])]))
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(list(map(str, self.args))), 0)
            self.assertIn("Files with selected text changes: 2", out.getvalue())
            self.assertNotIn("ferry", out.getvalue())

    def test_unchanged_snapshot(self):
        self.args[3:] = self.args[1:3]
        self.assertEqual(compare(*self.args), ([], []))

    def test_later_xml_matches_examples(self):
        with ZipFile(self.args[-1]) as archive:
            for name in archive.namelist():
                self.assertEqual(archive.read(name), (EXAMPLES / "later" / name).read_bytes())

    def test_invalid_earlier_blocks_comparison(self):
        self.args[1:3] = [EXAMPLES / "wrong-id-manifest.csv", EXAMPLES / "wrong-id.zip"]
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(list(map(str, self.args))), 1)
            self.assertIn("FAIL earlier", out.getvalue())
            self.assertNotIn("CHANGED", out.getvalue())

    def test_mismatched_later_manifest(self):
        self.args[3] = self.args[1]
        problems, changes = compare(*self.args)
        self.assertEqual(len(problems), 2)
        self.assertTrue(all(p.startswith("later") for p in problems))
        self.assertFalse(changes)

    def test_missing_input(self):
        self.args[-1] = EXAMPLES / "absent.zip"
        with redirect_stderr(StringIO()):
            self.assertEqual(main(list(map(str, self.args))), 2)

    def test_component_edits_outside_scope(self):
        old = (EXAMPLES / "xml/LB-02.xml").read_bytes()
        new = old.replace(b"Ice on the pier", b"Component change").replace(
            b"</c>", b"<relatedmaterial><p>Component note</p></relatedmaterial></c>")
        self.assertEqual(selected_fields(old), selected_fields(new))

    def test_inline_markup_and_whitespace(self):
        old = (EXAMPLES / "xml/LB-02.xml").read_bytes()
        new = old.replace(b"Winter crossings", b"<emph>Winter</emph>   crossings")
        self.assertEqual(selected_fields(old), selected_fields(new))

    def test_repeated_notes(self):
        old = (EXAMPLES / "later/LB-02.xml").read_bytes()
        new = old.replace(b"</archdesc>", b"<relatedmaterial><p>Also</p></relatedmaterial></archdesc>")
        self.assertEqual(len(selected_fields(new)["relatedmaterial"]), 2)

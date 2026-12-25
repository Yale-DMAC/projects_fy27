"""Run from the project folder with python3 -m unittest discover -s tests."""

from contextlib import redirect_stdout, redirect_stderr
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import warnings
from zipfile import ZipFile

from verify_ead3 import main


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
REQUEST = EXAMPLES / "request.csv"
MANIFEST = EXAMPLES / "manifest.csv"
BATCH = EXAMPLES / "batch.zip"


class BatchChecks(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.members = {p.name: p.read_bytes() for p in (EXAMPLES / "xml").glob("*.xml")}

    def check(self, code, request=REQUEST, manifest=MANIFEST, archive=BATCH):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = main([str(request), str(manifest), str(archive)])
        report = output.getvalue()
        self.assertEqual(result, code, report)
        self.assertEqual("PASS" in report, code == 0)
        return report

    def make_zip(self, duplicate=False):
        path = self.folder / "test.zip"
        with ZipFile(path, "w") as z:
            for name, data in self.members.items():
                z.writestr(name, data)
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    z.writestr("LB-02.xml", self.members["LB-02.xml"])
        return path

    def change_csv(self, src, edit):
        path = self.folder / src.name
        with src.open(newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        edit(rows)
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        return path

    def set_cell(self, src, row, column, value):
        def replace(rows):
            rows[row][column] = value
        return self.change_csv(src, replace)

    def test_fixture_bytes_and_title_change(self):
        with ZipFile(BATCH) as z:
            self.assertEqual({n: z.read(n) for n in z.namelist()}, self.members)
        output = self.check(0)
        self.assertIn("INFO LB-01.xml", output)
        self.assertIn("Files verified: 3. Title notes: 1.", output)
        self.assertNotIn("ferry", output)

    def test_wrong_resource_with_correct_component_and_matching_digest(self):
        output = self.check(1, manifest=EXAMPLES / "wrong-id-manifest.csv",
                            archive=EXAMPLES / "wrong-id.zip")
        self.assertIn("LB-02.xml expected one resource-level unitid", output)
        self.assertNotIn("SHA-256", output)

    def test_changed_bytes_and_wrong_identity_both_reported(self):
        output = self.check(1, archive=EXAMPLES / "wrong-id.zip")
        self.assertIn("SHA-256", output)
        self.assertIn("resource-level unitid", output)

    def test_byte_change_only(self):
        self.members["LB-01.xml"] += b"\n"
        output = self.check(1, archive=self.make_zip())
        self.assertIn("LB-01.xml SHA-256", output)
        self.assertNotIn("unitid", output)

    def test_repacking_preserves_xml(self):
        self.check(0, archive=self.make_zip())

    def test_same_count_wrong_filename(self):
        self.members["LB-04.xml"] = self.members.pop("LB-02.xml")
        output = self.check(1, archive=self.make_zip())
        self.assertIn("LB-02.xml missing", output)
        self.assertIn("1 unexpected ZIP", output)

    def test_duplicate_member(self):
        self.assertIn("LB-02.xml repeated", self.check(1, archive=self.make_zip(True)))

    def test_nested_path_does_not_match(self):
        self.members["copy/LB-03.xml"] = self.members.pop("LB-03.xml")
        self.assertIn("LB-03.xml missing", self.check(1, archive=self.make_zip()))

    def test_unexpected_extra(self):
        self.members["notes.txt"] = b"extra"
        self.assertIn("unexpected ZIP", self.check(1, archive=self.make_zip()))

    def test_malformed_xml(self):
        self.members["LB-03.xml"] = b"<ead>"
        self.assertIn("unreadable XML", self.check(1, archive=self.make_zip()))

    def test_wrong_namespace(self):
        self.members["LB-01.xml"] = self.members["LB-01.xml"].replace(b"http:", b"https:")
        self.assertIn("namespace", self.check(1, archive=self.make_zip()))

    def test_missing_or_repeated_resource_identifier(self):
        original = self.members["LB-03.xml"]
        tag = b"<unitid>LB-03</unitid>"
        for n in (0, 2):
            with self.subTest(count=n):
                self.members["LB-03.xml"] = original.replace(tag, tag * n)
                self.assertIn("unitid", self.check(1, archive=self.make_zip()))

    def test_call_number_surrounding_space(self):
        data = self.members["LB-03.xml"].replace(b">LB-03<", b"> LB-03  <")
        self.members["LB-03.xml"] = data
        path = self.set_cell(MANIFEST, 3, 3, sha256(data).hexdigest())
        self.check(0, manifest=path, archive=self.make_zip())

    def test_request_duplicates(self):
        for column in (0, 1):
            with self.subTest(column=column):
                def repeat(rows):
                    rows[2][column] = rows[1][column]
                self.assertIn("repeats", self.check(2, request=self.change_csv(REQUEST, repeat)))

    def test_duplicate_manifest_row(self):
        path = self.change_csv(MANIFEST, lambda rows: rows.append(rows[1]))
        self.assertIn("repeats", self.check(2, manifest=path))

    def test_missing_manifest_entry(self):
        path = self.change_csv(MANIFEST, lambda rows: rows.pop())
        self.assertIn("LB-03.xml missing from manifest", self.check(1, manifest=path))

    def test_unrequested_manifest_entry(self):
        path = self.change_csv(REQUEST, lambda rows: rows.pop())
        self.assertIn("LB-03.xml unexpected in manifest", self.check(1, request=path))

    def test_resource_id_mismatch(self):
        path = self.set_cell(MANIFEST, 1, 0, "R99")
        self.assertIn("resource ID differs", self.check(1, manifest=path))

    def test_bad_digest_or_filename(self):
        for column, value in ((2, "LB-09.xml"), (3, "bad")):
            with self.subTest(column=column):
                self.check(2, manifest=self.set_cell(MANIFEST, 1, column, value))

    def test_empty_request(self):
        def keep_header(rows):
            del rows[1:]
        path = self.change_csv(REQUEST, keep_header)
        self.assertIn("no records", self.check(2, request=path))

    def test_bad_header(self):
        path = self.change_csv(REQUEST, lambda rows: rows[0].append("title"))
        self.assertIn("requires columns", self.check(2, request=path))

    def test_broken_zip(self):
        self.check(2, archive=REQUEST)


if __name__ == "__main__":
    unittest.main()

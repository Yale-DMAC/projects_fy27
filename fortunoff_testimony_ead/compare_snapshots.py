"""Verify two EAD3 packages for one request, then compare resource descriptions."""

import argparse
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
import zlib

from verify_ead3 import EAD, MANIFEST, read_table, value, verify


def selected_fields(data):
    """Compare visible text in document order, ignoring whitespace differences."""
    description = ET.fromstring(data).find(EAD + "archdesc")
    paths = {"title": EAD + "did/" + EAD + "unittitle",
             "relatedmaterial": EAD + "relatedmaterial"}
    return {key: tuple(" ".join(value(node).split()) for node in description.findall(path))
            for key, path in paths.items()}


def compare(request, first_manifest, first_zip, second_manifest, second_zip):
    issues = []
    for label, manifest, archive in (("earlier", first_manifest, first_zip),
                                     ("later", second_manifest, second_zip)):
        _, problems, _ = verify(request, manifest, archive)
        issues.extend(f"{label} {problem}" for problem in problems)
    if issues:
        return issues, []
    earlier = read_table(first_manifest, MANIFEST)
    later = read_table(second_manifest, MANIFEST)
    changes = []
    with ZipFile(first_zip) as first, ZipFile(second_zip) as second:
        for call, row in sorted(earlier.items()):
            if row["sha256"].lower() == later[call]["sha256"].lower():
                continue
            name = row["filename"]
            before = selected_fields(first.read(name))
            after = selected_fields(second.read(name))
            fields = [key for key in before if before[key] != after[key]]
            changes.append((name, fields))
    return [], changes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("request", "earlier_manifest", "earlier_zip", "later_manifest", "later_zip"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    try:
        errors, changes = compare(args.request, args.earlier_manifest, args.earlier_zip,
                                  args.later_manifest, args.later_zip)
    except (OSError, ValueError, csv.Error, BadZipFile, RuntimeError, EOFError,
            zlib.error, ET.ParseError) as exc:
        print(f"Cannot compare input: {exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print("FAIL", error)
        return 1
    print("PASS Both packages match the request identifiers and their own manifests.")
    for name, fields in changes:
        print("CHANGED", name, ", ".join(fields) or "bytes only in this comparison")
    print(f"Files with different bytes: {len(changes)}. "
          f"Files with selected text changes: {sum(bool(fields) for _, fields in changes)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Check a flat EAD3 ZIP against a request CSV and a separate retrieval manifest."""

import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
import zlib

EAD = "{http://ead3.archivists.org/schema/}"
REQUEST = ("resource_id", "call_number", "title")
MANIFEST = ("resource_id", "call_number", "filename", "sha256")


def read_table(path, columns):
    """Index by call number, rejecting duplicate keys before building the index."""
    rows = {}
    resources = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or sorted(reader.fieldnames) != sorted(columns):
            raise ValueError(f"{path.name} requires columns {', '.join(columns)}")
        for row in reader:
            where = f"{path.name} line {reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{where} has the wrong number of fields")
            call = row["call_number"]
            resource = row["resource_id"]
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", call):
                raise ValueError(f"{where} needs a filename-safe call number")
            if not resource.strip() or resource != resource.strip():
                raise ValueError(f"{where} has an invalid resource ID")
            if call in rows or resource in resources:
                raise ValueError(f"{where} repeats a call number or resource ID")
            if "sha256" in row:
                if row["filename"] != call + ".xml":
                    raise ValueError(f"{where} filename differs from call number")
                if not re.fullmatch(r"[0-9a-fA-F]{64}", row["sha256"]):
                    raise ValueError(f"{where} has an invalid SHA-256")
            rows[call] = row
            resources.add(resource)
    if not rows:
        raise ValueError(f"{path.name} contains no records")
    return rows


def value(node):
    return "".join(node.itertext()).strip()


def check_document(data, call, title):
    """Check resource-level identity. Component identifiers cannot establish it."""
    try:
        root = ET.fromstring(data)
    except (ET.ParseError, LookupError, ValueError):
        return "unreadable XML", False
    if root.tag != EAD + "ead":
        return "expected an EAD3 root and namespace", False
    descriptions = root.findall(EAD + "archdesc")
    if len(descriptions) != 1:
        return "expected one archdesc", False
    did = descriptions[0].findall(EAD + "did")
    if len(did) != 1:
        return "expected one resource-level did", False
    ids = did[0].findall(EAD + "unitid")
    if len(ids) != 1 or value(ids[0]) != call:
        return "expected one resource-level unitid matching the call number", False
    titles = did[0].findall(EAD + "unittitle")
    differs = bool(title.strip()) and (len(titles) != 1 or value(titles[0]) != title.strip())
    return None, differs


def verify(request_path, manifest_path, archive_path):
    requested = read_table(request_path, REQUEST)
    manifest = read_table(manifest_path, MANIFEST)
    issues = []
    title_notes = []
    for call in sorted(requested.keys() - manifest.keys()):
        issues.append(f"{call}.xml missing from manifest")
    for call in sorted(manifest.keys() - requested.keys()):
        issues.append(f"{call}.xml unexpected in manifest")
    for call in sorted(requested.keys() & manifest.keys()):
        if requested[call]["resource_id"] != manifest[call]["resource_id"]:
            issues.append(f"{call}.xml resource ID differs from the request")

    expected = {call + ".xml" for call in requested}
    with ZipFile(archive_path) as archive:
        entries = {item.orig_filename: item for item in archive.infolist()}
        counts = Counter(item.orig_filename for item in archive.infolist())
        for name in sorted(expected - counts.keys()):
            issues.append(f"{name} missing from ZIP")
        extras = sum(counts[name] for name in counts.keys() - expected)
        if extras:
            issues.append(f"{extras} unexpected ZIP entries")
        for call, row in requested.items():
            name = call + ".xml"
            if not counts[name]:
                continue
            if counts[name] > 1:
                issues.append(f"{name} repeated in ZIP")
                continue
            # Read the archived bytes directly. Never extract or rewrite the XML.
            data = archive.read(entries[name])
            digest = hashlib.sha256(data).hexdigest()
            if call in manifest and digest != manifest[call]["sha256"].lower():
                issues.append(f"{name} SHA-256 differs from retrieval manifest")
            problem, differs = check_document(data, call, row["title"])
            if problem:
                issues.append(f"{name} {problem}")
            if differs:
                title_notes.append(f"{name} title differs or is unavailable")
    return len(requested), issues, title_notes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path, help="CSV with " + ", ".join(REQUEST))
    parser.add_argument("manifest", type=Path, help="CSV with " + ", ".join(MANIFEST))
    parser.add_argument("archive", type=Path, help="ZIP containing one CALL_NUMBER.xml per row")
    args = parser.parse_args(argv)
    try:
        count, issues, notes = verify(args.request, args.manifest, args.archive)
    except (OSError, ValueError, csv.Error, BadZipFile, RuntimeError, EOFError, zlib.error) as exc:
        print(f"Cannot verify input: {exc}", file=sys.stderr)
        return 2
    for note in notes:
        print("INFO", note)
    for issue in issues:
        print("FAIL", issue)
    if issues:
        return 1
    print(f"PASS Files verified: {count:,}. Title notes: {len(notes):,}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Predict requesting instructions for local EAD3 files under Yale's 934e1aa defaults."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from pathlib import Path
import re
import sys
import unicodedata
from xml.parsers import expat


NS = "http://ead3.archivists.org/schema/}"
ROOT = (NS + "ead",)
DESCRIPTION = ROOT + (NS + "archdesc",)
INVENTORY = DESCRIPTION + (NS + "dsc",)
IDENTIFIER = ROOT + (NS + "control", NS + "recordid")
BRANCHES = ("beinecke", "mssa", "generic", "omitted")


@dataclass(frozen=True)
class Result:
    repository: str
    branch: str
    reason: str
    flags: tuple[str, ...]


def classify(identifier, resource_uri, has_children):
    """Keep literal selection separate from advisory checks on the input."""
    value = identifier or ""
    prefix, separator, suffix = value.partition(".")
    code = prefix if separator else ""  # XPath substring-before returns '' without a dot.
    flags = []
    if identifier is None:
        flags.append("missing-recordid")
    elif not value.strip():
        flags.append("empty-recordid")
    elif not prefix or not separator or not suffix:
        flags.append("check-id-format")
    if any(c.isspace() or unicodedata.category(c) == "Cf" for c in value):
        flags.append("space-or-invisible-character")
    if code != code.lower():
        flags.append("check-prefix-case")

    match = re.fullmatch(r"/repositories/([0-9]+)/resources/[0-9]+", resource_uri)
    repository = match.group(1) if match else "unknown"
    if not match:
        flags.append("unknown-repository")
    elif repository == "11" and code != "beinecke":
        flags.append("unexpected-prefix-for-11")
    elif repository != "11" and code == "beinecke":
        flags.append("beinecke-prefix-outside-11")

    if code in ("oham", "ypm"):
        branch, reason = "omitted", "suppressed-prefix"
    elif not has_children:
        branch, reason = "omitted", "no-dsc-child"
    elif code in ("beinecke", "mssa"):
        branch, reason = code, "exact-prefix"
    else:
        branch, reason = "generic", "other-prefix"
    return Result(repository, branch, reason, tuple(flags))


def inspect_file(path):
    """Read the full XML stream without retaining the inventory or fetching schemas."""
    parser = expat.ParserCreate(namespace_separator="}")
    stack = []
    uri = None
    first_id = None
    collecting = False
    has_children = False

    def start(name, attrs):
        nonlocal uri, first_id, collecting, has_children
        stack.append(name)
        if len(stack) > 4:
            return
        current = tuple(stack)
        if len(stack) == 1 and current != ROOT:
            raise ValueError("expected EAD3 root and namespace")
        if current == DESCRIPTION:
            if uri is not None:
                raise ValueError("multiple archdesc elements")
            uri = attrs.get("altrender", "")
        elif current == IDENTIFIER and first_id is None:
            first_id = []
            collecting = True
        elif current[:-1] == INVENTORY:
            has_children = True

    def end(name):
        nonlocal collecting
        if collecting and len(stack) == len(IDENTIFIER):
            collecting = False
        stack.pop()

    def characters(data):
        if collecting:
            first_id.append(data)

    def reject_doctype(*args):
        raise ValueError("DOCTYPE is unsupported")

    parser.StartDoctypeDeclHandler = reject_doctype
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    with path.open("rb") as source:
        parser.ParseFile(source)
    if uri is None:
        raise ValueError("missing archdesc")
    return classify(None if first_id is None else "".join(first_id), uri, has_children)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="one EAD3 file or a directory of XML files")
    parser.add_argument("--summary", action="store_true", help="show aggregate counts only")
    args = parser.parse_args(argv)
    root = args.source
    if root.is_dir():
        files = sorted(p for p in root.rglob("*") if p.suffix.lower() == ".xml" and p.is_file())
    else:
        files = [root] if root.is_file() else []
    if not files:
        parser.error("no input files found")
    counts = Counter()
    out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    if not args.summary:
        out.writerow(["file", "repository", "branch", "reason", "review"])
    for path in files:
        name = path.name if path == root else str(path.relative_to(root))
        try:
            result = inspect_file(path)
        except (expat.ExpatError, OSError, ValueError, LookupError) as exc:
            counts["errors"] += 1
            print(f"ERROR {name}: {exc}", file=sys.stderr)
            continue
        counts[result.branch] += 1
        if result.repository == "11" and result.branch != "beinecke":
            counts["11-without-beinecke"] += 1
        if result.repository not in ("11", "unknown") and result.branch == "beinecke":
            counts["beinecke-outside-11"] += 1
        if not args.summary:
            out.writerow([name, result.repository, result.branch, result.reason,
                          ",".join(result.flags) or "-"])
    keys = (*BRANCHES, "11-without-beinecke", "beinecke-outside-11", "errors")
    print(f"Files={len(files)}", *(f"{k}={counts[k]}" for k in keys),
          file=sys.stdout if args.summary else sys.stderr)
    return int(bool(counts["errors"]))


if __name__ == "__main__":
    sys.exit(main())

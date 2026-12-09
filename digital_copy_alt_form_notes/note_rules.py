"""Ticket-specific rules for changing only Alternate Form Available text."""

from copy import deepcopy
import re


TARGET = "A copy of this material is available in digital form and may be requested from the library."
PREFIX = ("A copy of this material is available in digital form from Manuscripts and Archives. "
          "Contact Manuscripts and Archives at ")
LEGACY = re.compile(re.escape(PREFIX) + r'<ref actuate="onRequest" show="new" href="mailto:[^"]+">'
                    + re.escape("beinecke.library@yale.edu</ref> to request access to the digital copy."))
PARAGRAPH_BREAK = re.compile(r"(\r?\n[ \t]*\r?\n)")


class AmbiguousNote(ValueError):
    """The live object does not have a single safely identifiable text target."""


def _text_node(publish):
    return {"jsonmodel_type": "note_text", "publish": publish, "content": TARGET}


def _new_note():
    return {"jsonmodel_type": "note_multipart", "type": "altformavail",
            "publish": True, "subnotes": [_text_node(True)]}


def _source_paragraph(source):
    # Some workbook cells append a separate microfilm paragraph to this text.
    first = PARAGRAPH_BREAK.split(source, maxsplit=1)[0].strip()
    if not LEGACY.fullmatch(first):
        raise AmbiguousNote("Unrecognized digital-copy text in the intake")
    return first


def _locate(record, source):
    if record.get("jsonmodel_type") != "archival_object":
        raise AmbiguousNote("Expected an archival object")
    legacy = _source_paragraph(source)
    notes = record.get("notes", [])
    if not isinstance(notes, list) or any(not isinstance(n, dict) for n in notes):
        raise AmbiguousNote("Unexpected notes structure")
    alt = [(i, n) for i, n in enumerate(notes) if n.get("type") == "altformavail"]
    if not alt:
        if "notes" not in record:
            return "add", ("notes",), [_new_note()]
        return "add", ("notes", len(notes)), _new_note()

    matches, empties = [], []
    other_content = False
    for i, note in alt:
        if note.get("jsonmodel_type") != "note_multipart":
            raise AmbiguousNote("Unexpected alternate-form note model")
        path = ("notes", i, "subnotes")
        subnotes = note.get("subnotes", [])
        if not isinstance(subnotes, list):
            raise AmbiguousNote("Unexpected alternate-form subnotes")
        if not subnotes:
            if type(note.get("publish")) is not bool:
                raise AmbiguousNote("Unknown publication setting on empty note")
            text = _text_node(note["publish"])
            empties.append(("fill", path + (0,), text) if "subnotes" in note else ("fill", path, [text]))
        for j, sub in enumerate(subnotes):
            if not isinstance(sub, dict):
                raise AmbiguousNote("Unexpected alternate-form subnote")
            if sub.get("jsonmodel_type") != "note_text":
                other_content = True
                continue
            location = path + (j, "content")
            value = sub.get("content")
            if value is None or isinstance(value, str) and not value.strip():
                empties.append(("fill", location, TARGET))
                continue
            if not isinstance(value, str):
                raise AmbiguousNote("Expected string in alternate-form text")
            chunks = PARAGRAPH_BREAK.split(value)
            found = False
            for k in range(0, len(chunks), 2):
                paragraph = chunks[k].strip()
                if paragraph in (legacy, TARGET):
                    found = True
                    if paragraph == TARGET and len(chunks) == 1 and value != TARGET:
                        matches.append(("replace", location, TARGET))
                    elif paragraph == TARGET:
                        matches.append(("already_correct", (), None))
                    else:
                        changed = chunks.copy()
                        changed[k] = TARGET if len(chunks) == 1 else chunks[k].replace(legacy, TARGET, 1)
                        matches.append(("replace", location, "".join(changed)))
                elif PREFIX in paragraph or TARGET in paragraph:
                    raise AmbiguousNote("Digital-copy paragraph differs from the expected text")
            other_content |= not found
    if len(matches) == 1:
        return matches[0]
    if not matches and len(empties) == 1 and not other_content:
        return empties[0]
    raise AmbiguousNote("Alternate-form notes have no unique text target")


def plan(before, source_note_text):
    """Build a copy of the current record with its single intended JSON edit."""
    action, path, value = _locate(before, source_note_text)
    proposed = deepcopy(before)
    if path:
        parent = proposed
        for k in path[:-1]:
            parent = parent[k]
        if isinstance(parent, list):
            parent.append(value)
        else:
            parent[path[-1]] = value
    return action, proposed

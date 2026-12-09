# Digital Copy Alt Form Notes

Last updated December 8, 2026 by Will Nyarko.

| Start date | ArchivesSpace work completed | Contributor | Requester |
| --- | --- | --- | --- |
| December 7, 2026 | December 8, 2026 | Will Nyarko | Mary Caldera |

## Request

The digital-copy instructions and notes on some archival objects (AOs) directed patrons to contact Manuscripts and Archives (MSSA). Mary requested the following wording for the object-level Alternate Form Available note (`altformavail`) on each of the 7,991 archival objects she identified.

> A copy of this material is available in digital form and may be requested from the library.

The spreadsheet listed a distinct ArchivesSpace URI for each AO. The `note_text` column was a starting point for identifying the passage. The live record determined which edit to make.

## How the records were updated

I sampled eight AOs in TEST to see why both the note field and the paragraph mattered. Two objects had the old wording in an access restriction note but lacked an Alternate Form Available note. I needed to add the missing note and preserve the existing access restriction note on each object. Two other objects had a separate paragraph about microfilm **HM 22** within the target note. Only their digital-copy paragraph needed replacement.

The update rule I used matched the original digital-copy paragraph within `altformavail` and replaced it when present. If the note was missing, the rule added it. The Python function I used to prepare each proposed edit takes an archival object and the original spreadsheet text and returns the action and a copy of the object with the proposed change. [Note update rule](note_rules.py)

I did a two-record pilot in TEST to try both edits. I replaced the old wording on one AO and added the missing note on the other. After running smaller batches and verifying all the records in TEST, I ran the same process in PROD. I used the runner to read each saved record back in full and compare it with the intended edit, accounting for system-generated changes such as timestamps. The runner recorded progress by archival-object URI so that an interrupted batch could resume without repeating verified writes.

## Results

| Production outcome | Archival objects |
| --- | ---: |
| Existing Alternate Form Available wording replaced | 7,989 |
| Missing Alternate Form Available note added | 2 |
| Total verified by readback | **7,991** |

The final audit found zero outstanding exceptions. Mary received a workbook with the original and updated note text side by side and links to each record in both the ArchivesSpace staff interface and Archives at Yale. She reported that the update looked good.

## Related

[FY25 Preservica notes ticket](https://github.com/Yale-DMAC/projects_fy25/tree/main/dcs_preservica_notes)

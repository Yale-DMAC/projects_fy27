# YCBA Scope Notes Remeditation
Last updated on 08/06/2026 by Kylene Hutchinson.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| 06/22/2026 | 07/29/2026 | Kylene Hutchinson | Meg Rinn |

# Overview
## Problem Statement
Scope Notes within a specific collection are all identical. The original scope notes are contained in a excel worksheet and need to be matched to the appropriate archival object then updated.
## Goals
- Match Scope Notes in provided Excel to existing archival objects
- Replace existing scope notes with the corrected notes
# Background
Originally this was only an update to the scope notes, but during matching we determined the physical description notes were also wrong.

Some of the titles of the archival objects had changed between the time of the original excel and when we went to match the existing objects. We were able to match most of them via dates, but quite a few had identical titles and dates and thus required manual review of the digital letters to match to the scope notes.


# Process
See [scope.py](scope.py).
- Use SQL report to extract a list of exisiting archival objects in the collection
- Match the titles/dates of the two lists to assign uris to the appropriate scope note and phys description note
- Run python script to update the archival objects via API

# Notes
| Date | Highlight | Notes |
| ---- | --------- | ----- |
| 06/22/2026 | Requested | Request was submitted to ServiceNow. |
| 07/06/2026 | Assigned | Request was assigned. |
| 07/06/2026 | Communication | Requested the mentioned excel sheet and asked for clarification. |
| 07/07/2026 | Review | Spreadsheet provided, did some initial matches and found errors. |
| 07/08/2026 | Update | New spreadsheet was sent with corrected data, did matching but found a little over 20 scope notes did not have unique enough information to match with. |
| 07/09/2026 | Communication | Sent what I had matched and a list of unmatched notes, including a list of which objects they could be matched to. A student worker will manually match these by reviewing the actual letters the scope notes describe. |
| 07/16/2026 | Update | The unmatched notes were manually matched and sent back. |
| 07/20/2026 | Testing | Ran the update in Test with complete success. |
| 07/27/2026 | Approved | Test records were reviewed and approved for Production. Update was applied in Production. |
| 07/29/2026 | Completed | Production Records were reviewed and approved. |

# Review

## Data Details
Approximate 90 records, 20 of which need manual review.
## Communication
| Name | Position | Notes |
| ---- | -------- | ----- |
| Meg Rinn | Archivist, YCBA | Submitted Ticket, Clarified Details, Approved Results. |
## Results
Records were updated without any issues.
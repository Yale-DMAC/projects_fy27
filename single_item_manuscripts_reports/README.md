# Single-Item Manuscripts Report
Last updated on 7/30/2026 by Kylene Hutchinson.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| 07/17/2026 | 07/22/2026 | Kylene Hutchinson | Todd Fell |

# Overview
## Problem Statement
BDU requires two reports on Single-Item Manuscripts. One with 69x fields, the other with 655 Manuscripts field.
## Goals
- Create a report of Single-Item Manuscripts with 69x fields
- Create a report of Single-Item Manuscripts with 655 Manuscript fields
- Include the same information from the previous [Single-Item Manuscript report](https://github.com/Yale-DMAC/projects_fy26/blob/main/single_item_manuscripts/bib_report.py).
# Background
## Report 1:
Library: Beinecke
Type of record: t (Manuscript language material)
Bibliographic Level: m (Monograph)
with the following genre access point:
655:: Manuscripts. $2 lcgft

## Report: 2
Type of Record: t (Manuscript language material)
Bibliographic level: m (Monograph)
with the presence of any 69x (if we could also have the data in the 69x listed out too, both code and data entry, i.e. 692:14: Fell, Todd $x Autograph.)

# Process
See [report.py](report.py)
- Create an alma analytics report of MMS IDs containing a TM in the LDR6-7
- Save report as a csv and use to create an itemized set
- Run Export Bib record job on the set to extract a binary file
- Use [pymarc script](report.py) to create a report of all the relevant fields

# Notes

| Date | Highlight | Notes |
| ---- | --------- | ----- |
| 07/17/2026 | Requested | Report request was submitted to ServiceNow. |
| 07/21/2026 | Assigned | Request was assigned and a preliminary reports were sent. |
| 07/22/2026 | Update | Additions were requested. |
| 07/22/2026 | Completed | Additions were added and full reports were submitted and approved. |

# Review
## Communication
| Name | Position | Notes |
| ---- | -------- | ----- |
| Todd Fell | Associate Director of Bibliographic Description Unit | Requested Project; Reviewed results. |
## Results
Both reports were completed without issue. A follow up request for changes to Single-Item Manuscript records will be incoming.

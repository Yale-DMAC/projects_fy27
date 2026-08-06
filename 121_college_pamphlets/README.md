# 121 College Pamphlets
Last updated on 07/14/2026 by Kylene Hutchinson.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| 07/07/2026 | 07/14/2026 | Kylene Hutchinson | Chris Smith, Todd Fell |

# Overview
## Problem Statement
Approximately 1200 holding records need to be changed from bein>beingen to lsf>lsfbeir without merging holding records.
## Goals
- Change the 852 $b and $c in the holding record to $b lsf $c lsfbeir
- Avoid merging holding records
# Background
A little over 1200 barcodes were hand scanned into a text file. These items needed their holding records updated to reflect their permanent move to the Library Shelving Facility. The default job in Alma can cause holding records to merge if more than one has the same location, so a normalization rule process had to be made.

# Process
See [normrule.drl](normrule.drl)
- Create itemized set from the list of barcodes file.
- Export set using the physical items export to create a csv.
- Copy the holding record PIDs from the csv and save them to a new text file.
- Create itemized set from the list of holdings file.
- Write a normalization rule that updates the $b and $c in the 852. (See [normrule.drl](normrule.drl))
- Enter Configuration > Resources > Metadata Configuration. Select MARC21 Holding, then select the Normalization Process tab.
- Create a Normalization Process using the norm rule.
- Run 'Change Holding Information' Job on your holding records set
- Select 'Correct data using normalization process' option and select your process from the drop down.
- Run.

# Notes

| Date | Highlight | Notes |
| ---- | --------- | ----- |
| 07/13/2026 | Meeting | Met with Chris and Todd to discuss the project. |
| 07/14/2026 | Test | Ran a test of the process in the Sandbox. |
| 07/14/2026 | Results | Ran in production. No issues. |

# Review

## Data Details
- 84 record discrepancy between scanned barcodes and searching. Unsure why there are an extra 84, it will be manually reviewed and corrected if needed.
## Communication
| Name | Position | Notes |
| --- | --- | --- |
| Christopher Smith | Catalog Librarian, Biblographic Description Unit | Requested the job, provided barcodes, and reviewed results. |
| Todd Fell | Associate Director of Bibliographic Description Unit | Advised and helped review results. |
## Results
1,239 holding records were updated without issue.


# Location Change
Last updated on [DATE] by Kylene Hutchinson.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| 05/21/2026 | 07/17/2026 | Kylene Hutchinson | Todd Fell |

# Overview
## Problem Statement
Special Collections Technical Services is retiring 13 location codes (beinycgl, beinycal, beinosb, beinwa, beingen, beintsa, beintso, beintsw, beintsg, lsfbeiar, lsfbeiwr, lsfbeior, lsfbeigr). Holdings records with these locations will need to be updated to either beints, bein121, or lsfbeir.

## Goals
- Change Outdated locations to Approved locations
- Add $x depending on original location

# Background
Some of the bib records these holdings are attached to may have existing holdings records with one of the three approved locations. Alma automatically merges holding records with the same locations during normal location update jobs, which is undesired as each holding can have copy specific notes.

Convert current location codes: 
- beinycal/beinycgl/beinosb/beinwa/beingen	>	bein121 
- beintsa/beintsg/beintso/beintsw/beints    >	lsfbeir*
    *(include BE344SCTS temp location to these.) 
- lsfbeiar/lsfbeigr/lsfbeior/lsfbeiwr	    >	lsfbeir 

Record historical curatorial codes in $x in holdings record: 
- beintsa/beinycal/lsfbeiar	>	beinycal*
    *(beinjwj instead if the call number starts with JWJ.)
- beintsg/beinycgl/lsfbeigr	>	beinycgl 
- beintso/beinosb/lsfbeior	>	beinosb 
- beintsw/beinwa/lsfbeiwr	>	beinwa 

# Process
See [analytics.sql](analytics.sql), [normrule.drl](normrule.drl)

- Run Analytics Report to get all Holdings PIDs with the outdated location codes, and save report.
- Create set from [Analytics Report](analytics.sql).
- Run Combine Sets to exclude Holdings from the list BDU provides.
- Create Set with the beints* locations, and run Combine sets to exclude Holdings from the list BDU provides.
- Run Physical Item Change job on the beints* list to set Temporary Location to BE344SCTS and have temp locations on.
- Create [Normalization Rule](normrule.drl) and turn it into a Holdings Job using Configuration.
- Run Change Holdings Information job on the set, and run the Normalization rule.

# Notes

| Date | Highlight | Notes |
| ---- | --------- | ----- |
| 05/21/2026 | Meeting | Meet to discuss and Assign this project. |
| 05/21/2026 | Email | Contacted Brandon about the Holdings Merge Issues. |
| 06/04/2026 | Testing | Did spot checking of location changes in Sandbox to check for Merging Issues. |
| 06/08/2026 | Meeting | Meet to discuss Testing and go over the process. |
| 06/10/2026 | Testing | Ran process over all locations in Sandbox. |
| 06/11/2026 | Testing | Spot checking updated holdings for any errors. |
| 07/14/2026 | Meeting | Met to discuss changes being made to this process. Including adding temp locations and changing beints locations to lsfbeir location. Also including $x for the JWJs |
| 07/15/2026 | Testing | Ran the updated Process in Sandbox. |
| 07/16/2026 | Production | Ran the process in Production. |
| 07/17/2026 | Completion | Ran the process in Production to include beints after the decision to include those in the update as well. |

# Review

## Data Details
553,947 holdings records with outdated locations.
3,472 bib records have both an outdated location and an existing holding with the new location.

## Communication
| Name | Position | Notes |
| ---- | -------- | ----- |
| Todd Fell | Associate Director of Bibliographic Description Unit | Requested Project; Provided exclusions; Reviewed results; Communicated to Staff. |
| Jasmine Jones | Director of Special Collections Technical Services | Assigned Project; Gave background; Suggested contacts. |
| Brandon Dudley | Library Services Platform Senior Project & Program Director | Reviewed suggested workflow; Offered alternatives. |

## Results
553k+ holding records were updated to reflect the desired changes.

# References

- [Beinecke Location Codes Consolidation](https://yaleedu-my.sharepoint.com/:w:/r/personal/todd_fell_yale_edu/Documents/Beinecke%20Location%20Codes%20Consolidation%20Workplan%20(2025-10-16).docx?d=we18b8a8f09fd4811b171dbbabba82fe6&csf=1&web=1&e=5BtM1Q)
- [Beinecke Codes Consolidation (SCMS)](https://yaleedu-my.sharepoint.com/:w:/r/personal/todd_fell_yale_edu/Documents/Beinecke%20Codes%20Consolidation%20(Kyelene)%20(2026-07-14).docx?d=wcdd1d59367ea432f86b25fcf38846f4c&csf=1&web=1&e=2FBh8s)
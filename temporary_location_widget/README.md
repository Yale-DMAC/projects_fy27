# Temporary Location Widget
Last updated on 08/06/2026 by Kylene Hutchinson.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| 07/28/2026 | 07/30/2026 | Kylene Hutchinson | Todd Fell |

# Overview
## Problem Statement
Create an Alma Analytics widget that can be placed on the user's front page that includes a count of the number of holding records with a temporary location of BE344SCTS.
## Goals
- Create a Report of holding records with the temporary location of BE344SCTS
- Split counts by Material Type or Acquisition Date, and by call number type
- Clicking on counts opens a list of all titles contained in that count

# Process
- Create a Report that pulls Material Types, Acquisition Year (from Holding 541$d), Acquisition Month (from Holding 541$d), Temporary Location, Call number types (case of call numbers that splits them into those with 'In Process' those with none, and all the rest) and Count of Holding Records.
- Create Three Pivot Tables.
    - One with Temporary Location, and Material Type in rows. Call number types in columns. Num of Holding Records in Measures. Acquisition Month, Acquisition Year, and Number of Holding Records in Excluded.
    - Two with Temporary Location, Acquisition Year, and Acquisition Month in rows. Call number types in columns. Num of Holding Records in Measures. Material Type and Number of Holding Records in Excluded.
    - Three with Temporary Location, Material Type, Acquisition Year, and Acquisition Month in rows. Call number types in columns. Number of Holding Records in Measures. Num of Holding Records in Excluded.
- Add a View Selector with all three pivot tables included
- Create two more reports that pulls Library Name, Library Location, Temporary Location, Title, MMS ID, Holdings ID, Barcode, Permanent Call Number, Materials Type, Acquisition Year (from Holding 541$d), Acquisition Month (from Holding 541$d)
    - On one report (Report B) create filters: Temp Location Code is BE344SCTS AND Holdings Lifecycle is Active AND Call number is Prompted, AND (Material Type is in @{var_material} OR (Acquisition Year is in @{var_acq_year} AND Acquistion Month is in @{var_acq_month}))
    - Second Report (Report C) has nearly identical filter except both material type and acquisition date information is required (I was unable to find a way to have all three reports prompted into one other report, it always filtered by just Material Type instead of all three): Temp Location Code is BE344SCTS AND Holdings Lifecycle is Active AND Call number is Prompted, AND Material Type is in @{var_material} AND Acquisition Year is in @{var_acq_year} AND Acquistion Month is in @{var_acq_month}
- In the Count Report, select column properties on Number of Holdings and Num of Holdings. Select Interactions and set value to Action Links
- Add new 'Navigate to BI Content' action, and add Report B to Num of Holdings, and add Report C to Number of Holdings.
- Select the Do not create pop up option.
- Save Reports into the appropriate shared folder.
- In Analytics Objects List, Create a New Alma Analytics Object based on the Counts Report.
- Share with appropriate individuals and select Add as Widget.

# Notes
| Date | Highlight | Notes |
| ---- | --------- | ----- |
| 07/28/2026 | Contact | Todd asked if this project was something SCMS could do. After clarifying a few details I instructed him to submit the request. |
| 07/28/2026 | Requested | Project was requested via ServiceNow. |
| 07/28/2026 | Assigned | Project was assigned and reviewed. |
| 07/21/2026 | Preliminary Report | Created a preliminary report based on the initial request. It was clear during discussions there was some miscommunication so we agreed to meet in person to discuss the exact requirements. |
| 07/28/2026 | Meeting | Met to discuss specification of the request. Sample reports were provided |
| 07/29/2026 | Completed | Report and Widget Approved. |

# Review
## Communication
| Name | Position | Notes |
| ---- | -------- | ----- |
| Todd Fell | Associate Director of Bibliographic Description Unit | Requested Project; Reviewed results. |
## Results
Widget was created without incident.
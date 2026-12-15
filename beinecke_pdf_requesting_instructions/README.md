# Beinecke PDF requesting instructions

Last updated on December 15, 2026 by Will Nyarko.

| Start Date | End Date | Contributors | Informed Stakeholders |
| ---------- | -------- | ------------ | --------------------- |
| August 13, 2026 | | Will Nyarko | Mary Caldera |

# Overview

## Problem Statement

Page 3 of the *Holcomb Family Photographs* PDF (WA Photos 1070) directs readers to Archives at Yale for reading-room requests but tells them to email Beinecke for reproductions. Beinecke no longer takes reproduction orders by email.

## Goals

Direct readers to the online finding aid’s request links for both purposes and keep the instructions accurate when PDFs are regenerated.

# Background

The Holcomb EAD contains the collection link. The Beinecke branch of the shared `aeon-instructions` template adds both paragraphs to the PDF.

# Process

1. Reproduced the obsolete wording locally using the Holcomb EAD.
2. Changed only the Beinecke branch of `aeon-instructions` in [commit `e6646c2`](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/commit/e6646c2873ae88de480b6ba67e2728c1a4319310).
3. Compared both versions using the same two EAD files.

# Notes

| Date | Highlight | Notes |
| ---- | --------- | ----- |
| December 10, 2026 | Local testing | Checked the Holcomb PDF and compared formatting output for both records. |
| December 15, 2026 | Upstream submission | Opened [PR #82](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/pull/82) and marked it ready for review. |

# Review

## Data Details

- Beinecke: [Holcomb Family Photographs, resource 11893](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/660d3bd0507a5ba32f622cd5a07ab599e7a1dfc4/brbl-ead/11893.xml).
- Manuscripts and Archives: [Administrative records, resource 2875](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/40d7ee797190810acdf68f6685875655a8987245/mssa-ead/2875.xml), used as a control.

## Communication

On December 15, I shared the local test results and pull request with Mary Caldera.

## Results

**Verified locally.** The revised Holcomb PDF directs both requests to the online finding aid. The email paragraph and its link are gone. The collection handle, link destination and box/folder key are unchanged. The control’s formatting output was byte-identical.

![Page 3 of the Holcomb finding aid showing one instruction for reading-room requests and reproduction orders above the box and folder key.](assets/requesting-instructions-preview.png)

*Holcomb Family Photographs, page 3 of the PDF generated locally on December 10, 2026. This is not a capture of the public PDF.*

**Pending in production.** PR #82 is open and unmerged. Whether existing PDFs refresh automatically remains unknown. Verify the wording, link and key on page 3 of the public Holcomb PDF and confirm the correction persists after regeneration.

# References

- [Holcomb Family Photographs, Archives at Yale](https://hdl.handle.net/10079/fa/beinecke.holcomb) — select **PDF Finding Aid** and see “Requesting Instructions” on page 3.
- [Yale Library’s digitization guidance](https://library.yale.edu/find-request-and-use/use/using-special-collections/request-digitization)
- [Original Beinecke instructions at `934e1aa`](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/blob/934e1aa2415cd3927b7b3cd256d4bae9f049f7c0/functions-and-named-templates.xsl#L583-L607)

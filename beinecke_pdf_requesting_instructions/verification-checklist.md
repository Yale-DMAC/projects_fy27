# Verifying a change to finding-aid PDF instructions

Use one copy per change. Record a local preview, a deployed stylesheet and a reader’s download separately. Mark each check **pass**, **fail**, **pending** or **not applicable** and give the evidence for that judgment.

| Record before testing | Value |
| --- | --- |
| Collection, call number and public finding-aid URL | |
| Intended outcome and wording to remove | |
| Source EAD identifier, export date and checksum | |
| Original and revised stylesheet revisions, effective parameters | |
| Renderer, version, font files, fallback fonts and page size | |
| Reviewer, environment and date | |

## 1. Select cases that exercise the change

- [ ] Identify the source of the wording. Check the EAD, the transformation and the delivered PDF.
- [ ] Run the [offline checker](check_instructions.py) on a representative input. Record the expected branch, repository and reason. Verify any parameter overrides in the actual transformation.
- [ ] Pick a positive case, an unaffected control and an exception. For the [Beinecke example](README.md), use a literal `beinecke.` prefix with an inventory, a `mssa.` control, and a record with an empty or unexpected prefix.
- [ ] Record the branch actually reached in the formatting output. A suppressed section cannot demonstrate revised wording.

## 2. Compare like with like

- [ ] Transform each unchanged input with both stylesheet versions. Identify the changed XSL-FO blocks. Investigate unexpected differences in controls.
- [ ] Render both versions using the same configuration. Inspect the page visually and examine the PDF’s link annotations.
- [ ] Check that the instructions cover reading-room use and reproduction orders. Follow the collection link and confirm the intended destination without placing a request.
- [ ] Check that the obsolete reproduction paragraph and its `mailto:` target are absent. Preserve unrelated contact details, the collection handle and the container key.
- [ ] Compare the sequence of series, descriptions and container references. Check special characters, clipped lines, bookmarks and table-of-contents destinations against the pages shown.
- [ ] If pagination differs, isolate one variable at a time, including fonts. Record any remaining uncertainty about the rendering environment.

## 3. Trace the published file

| Stage | Evidence to retain | Result and date |
| --- | --- | --- |
| Review and merge | PR and merged revision | |
| Test and deployment | Installed revision or file checksum, effective settings and a positive test | |
| Regeneration | Resource identifier, export date and generation result | |
| Publication | URL, download time and checksum of the replacement PDF | |
| Reader verification | Page, wording, link target, navigation and container checks on the downloaded copy | |
| Subsequent export | Later export date and repeated public checks | |

- [ ] Start at the public finding aid and follow its **PDF Finding Aid** button. If the PDF is unchanged, check the deployed file, generation history and publication destination before requesting another run.
- [ ] Record any failure, the next person who can investigate it and the condition for rechecking. Keep staff-only evidence in the service record.
- [ ] If considering a wider run, separate likely candidates from confirmed outdated publications. Establish the desired coverage, urgency and capacity before scheduling.

**Handoff** — Record what readers can do today, which evidence supports it and which checks are still pending.

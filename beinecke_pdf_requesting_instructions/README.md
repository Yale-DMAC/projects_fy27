# Correcting Requesting Instructions in Generated Finding-Aid PDFs

**Will Nyarko · Special Collections Metadata Services · RITM0441416**

Beinecke Rare Book and Manuscript Library · Last updated 12/25/2026

## Where did the obsolete instructions come from?

Page 3 of the *Holcomb Family Photographs* finding aid (WA Photos 1070) gave readers two routes. It sent them to Archives at Yale to request material for the reading room and told them to email Beinecke for reproductions. Beinecke had stopped taking reproduction orders by email. See [Yale Library’s digitization guidance](https://library.yale.edu/find-request-and-use/use/using-special-collections/request-digitization).

I traced the wording from the PDF back to the transformation that produced it.

The [Holcomb EAD3 record](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/660d3bd0507a5ba32f622cd5a07ab599e7a1dfc4/brbl-ead/11893.xml#L12) supplies the collection link. The [shared stylesheet](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/blob/934e1aa2415cd3927b7b3cd256d4bae9f049f7c0/functions-and-named-templates.xsl#L583-L607) supplies the surrounding paragraphs. Editing the description would leave the obsolete wording in place for future exports.

I tested a [change to the Beinecke branch](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/commit/e6646c2873ae88de480b6ba67e2728c1a4319310) of `aeon-instructions`. One paragraph directs readers to their collection’s online finding aid for both purposes.

![Local Holcomb page 3. Requesting Instructions directs both requests to the online finding aid. The box and folder key follows.](assets/requesting-instructions-preview.png)

*Local preview. The collection handle and its destination stayed the same. The separate reproduction paragraph and its email link are gone.*

## Which finding aids receive the Beinecke wording?

Under the [default settings](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/blob/934e1aa2415cd3927b7b3cd256d4bae9f049f7c0/ead3-to-pdf-ua.xsl#L85), the stylesheet reads the [text before the first period](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/blob/934e1aa2415cd3927b7b3cd256d4bae9f049f7c0/ead3-to-pdf-ua.xsl#L141) in the first `control/recordid`. The comparison is literal. Capitalization and invisible characters matter.

The stylesheet [includes the section](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/blob/934e1aa2415cd3927b7b3cd256d4bae9f049f7c0/archdesc.xsl#L33-L39) when `archdesc/dsc` has a child element, except for the codes `oham` and `ypm`. Within that section, `beinecke` and `mssa` select their respective wording. Other codes receive generic instructions.

I compared the stylesheet’s selection with the repository recorded in each EAD3 file across two snapshots.

| EAD3 files | First snapshot | [Second snapshot](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/tree/97e19fdb6f1783f780510766544fa0032722b938) |
| --- | ---: | ---: |
| Examined | 6,101 | 6,116 |
| From Beinecke (repository 11) | 1,980 | 1,988 |
| From Beinecke and selected for its wording | 1,965 | 1,973 |
| From Beinecke but outside that selection | 15 | 15 |
| From another repository and selected for Beinecke wording | 1 | 1 |
| **Total selected for Beinecke wording** | **1,966** | **1,974** |

A regeneration list based on repository membership alone would have included 15 extra records and missed one in each set. These counts predict which records take the revised branch. Establishing how many published PDFs still contain the obsolete instruction requires checking the publications.

## How did I test the change?

I compared the formatting instructions (XSL-FO) produced from ten finding aids before and after the change. **Three changed and seven were byte-identical.**

| Test case | Result |
| --- | --- |
| Holcomb and the Leonor Fini papers | Both received the revised instructions, each with its own collection link. |
| Greater New Haven Chamber of Commerce Committee Records, Manuscripts and Archives | The `beinecke.` identifier prefix selected the revised wording even though the record belonged to another repository. |
| [Manuscripts and Archives control, resource 2875](https://github.com/YaleArchivesSpace/Archives-at-Yale-EAD3/blob/40d7ee797190810acdf68f6685875655a8987245/mssa-ead/2875.xml) | The original control retained its own instructions. |
| Four additional Beinecke records | Three retained generic wording. One omitted the section. |
| Two Oral History of American Music records | One omitted the section. An empty identifier led to generic instructions in the other. |

All three changed outputs preserved the handle, link destination and box/folder key. Neither oral history example exercised the change. A successful export is useful evidence only for the branch the test actually reaches.

## Why was the local preview three pages shorter?

I held the Holcomb EAD, page dimensions and renderer version constant and varied the body font. I rendered each configuration with both versions of the stylesheet.

| Body font | Original instructions | Revised instructions |
| --- | ---: | ---: |
| Times | 37 pages | 37 pages |
| Noto Sans | 40 pages | 40 pages |

The font change alone reproduced the three-page difference. All 318 file-level container references appeared in the expected order in the four local PDFs and the earlier public copy. In both revised PDFs, all 15 table-of-contents links reached their listed pages. Matching the page count does not establish which fonts or settings produced the public file.

## When will readers see the correction?

I submitted [PR #82](https://github.com/YaleArchivesSpace/EAD3-to-PDF-UA/pull/82) for review. **The pull request remains open.** The [public Holcomb PDF](https://ead-pdfs.library.yale.edu/11893.pdf#page=3) still contains the obsolete paragraph and email link.

```mermaid
flowchart LR
    A[Review and merge] --> B[Test and deploy stylesheet]
    B --> C[Regenerate Holcomb PDF]
    C --> D[Publish replacement]
    D --> E[Check public PDF]
```

The **PDF Finding Aid** button on [Archives at Yale](https://hdl.handle.net/10079/fa/beinecke.holcomb) opens an existing file. Updating the exporter changes future output. Existing PDFs ordinarily regenerate when a resource or component changes. An untouched collection can therefore keep the old wording.

After deployment, check Holcomb through that button and repeat the check after a subsequent export. A wider regeneration is a separate decision.

## Try the selection rules offline

Run the [Python checker](check_instructions.py) from this directory with Python 3.10 or later. It uses the standard library and reads local XML without contacting ArchivesSpace or generating a PDF.

```sh
python3 check_instructions.py examples/03-workshop.xml
python3 check_instructions.py examples
python3 check_instructions.py --summary examples
python3 -m unittest discover -s tests
```

The [nine fictional fragments](examples/) exercise the four outcomes. Compare the [ordinary control](examples/02-ferry.xml) with [another record in the same repository](examples/03-workshop.xml). Then compare the [exact prefix](examples/01-orchard.xml) with a [capital letter](examples/04-theatre.xml), an [empty inventory](examples/05-meadow.xml) and an [invisible character](examples/09-garden.xml).

```text
Files=9 beinecke=2 mssa=1 generic=4 omitted=2 11-without-beinecke=5 beinecke-outside-11=1 errors=0
```

Give the checker a file or a directory to scan recursively. The tab-separated rows show the file, repository number from `archdesc/@altrender`, selected branch, reason and review flags. Totals go to standard error unless you use `--summary`. The two repository comparisons overlap the branch counts. An unrecognized resource URI leaves membership unknown.

Review flags call attention to possible discrepancies. They never alter selection or authorize an identifier edit. The checker models the pinned defaults only. It skips DTD-bearing documents and does not perform schema validation. Exit status **0** means all inputs were read, **1** means at least one failed, and **2** indicates a usage error or no input files.

Use the [verification checklist](verification-checklist.md) to follow a test through publication. The [tests](tests/test_check_instructions.py) cover selection, input handling and summary counts.

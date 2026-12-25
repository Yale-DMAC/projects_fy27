# Verifying a Batch of 4,550 EAD3 Exports from ArchivesSpace

**Will Nyarko · Special Collections Metadata Services · RITM0457418**

Fortunoff Video Archive for Holocaust Testimonies · Last updated 12/25/2026

## How do you know you have the right 4,550 files?

Three titles on the request list differed from the titles in the exported files. All three files had the expected call numbers. A title comparison alone would have put three matching descriptions in doubt.

A researcher needed the archival descriptions of a selected set of Fortunoff testimonies. The request listed individual ArchivesSpace resources. I used that list to decide which records to export, then checked each description inside the finished ZIP. A file count alone would have missed a substituted record.

## From the request list to the ZIP

| Question | Check | Result |
| --- | --- | --- |
| Which records belong in the batch? | Check that each resource identifier and each call number occurs once in the request. | 4,550 distinct pairs |
| What did ArchivesSpace return? | Retrieve the current production export by resource identifier. Parse the XML, check the EAD3 root and namespace, and compare the resource-level call number with the request. | 4,550 matches |
| Did the ZIP contain the entire selection? | Reopen the archive and compare the filenames and their occurrence counts with the requested call numbers. | 4,550 files, no missing, extra or repeated entries |
| Did packaging change any file? | Compute SHA-256 for each XML file inside the ZIP and compare it with the digest recorded at retrieval. | 4,550 matching checksums |

I kept the original XML bytes and recorded the resource identifier, call number, filename, checksum and retrieval result in a separate manifest. That record let me check the final package against what ArchivesSpace returned. I also recorded a checksum for the ZIP as a whole so a later copy could be compared with the verified archive.

The verified package was ready for delivery. It captured the requested descriptions as they appeared at export.

## When does a verified export become outdated?

I compared the original ZIP with EAD3 files exported after two groups of corrections. I matched the resource identifiers and checked the call numbers inside the XML. I then compared the text before and after the corrections.

| Corrections | What the original ZIP contained |
| --- | --- |
| 227 agent merges across five completed batches | All 227 titles matched the earlier wording. Each title changed in the later export. |
| 24 citation corrections in 23 other descriptions | The Related Material text matched the earlier version in all 23 descriptions. The titles stayed the same. |

**At least 250 distinct descriptions changed after export.** The two groups do not overlap. I checked those groups only. This count excludes the three title differences between the request list and the original export.

A matching checksum establishes that a file survived packaging. A matching resource identifier tells us which description the file represents. To check whether the wording is still current, compare the file with a fresh export. Preserve the original snapshot for reproducibility. If the researcher needs current descriptions, verify the new export before sharing it.

## Try two fictional batches

The [offline verifier](verify_ead3.py) uses only the Python standard library. Run the commands from this directory with Python 3.10 or later. The examples use three invented descriptions from *Lantern Bay Oral Histories*.

### A revised title

Compare the [request list](examples/request.csv) with [LB-01.xml](examples/xml/LB-01.xml). The title changed from *Building the ferry landing* to *Building the east ferry landing*. The identifier remained `LB-01`.

```sh
python3 verify_ead3.py examples/request.csv examples/manifest.csv examples/batch.zip
```

```text
INFO LB-01.xml title differs or is unavailable
PASS Files verified: 3. Title notes: 1.
```

### A correct filename on the wrong description

The [second ZIP](examples/wrong-id.zip) also contains three files. Each matches its [own retrieval manifest](examples/wrong-id-manifest.csv). Open `LB-02.xml` in that ZIP and compare it with the [original example](examples/xml/LB-02.xml).

| Where the identifier appears | Original | Second batch |
| --- | --- | --- |
| Filename | `LB-02.xml` | `LB-02.xml` |
| Resource · `archdesc/did/unitid` | `LB-02` | `LB-99` |
| Child component · `archdesc/dsc/c/did/unitid` | `LB-02-A` | `LB-02` |

Searching anywhere in the second document would find `LB-02` on the child component. The request identifies the resource itself, so only the first level answers the question.

```sh
python3 verify_ead3.py examples/request.csv examples/wrong-id-manifest.csv examples/wrong-id.zip
```

```text
INFO LB-01.xml title differs or is unavailable
FAIL LB-02.xml expected one resource-level unitid matching the call number
```

This command intentionally exits with status 1. To see a checksum failure as well, run it again with [the first manifest](examples/manifest.csv) and the second ZIP. A checksum can confirm that the bytes survived packaging even when the wrong record was retrieved.

## Using the verifier with another batch

Supply two UTF-8 CSVs with header rows and one flat ZIP. Keep the retrieval manifest separate from the ZIP under review. Generating a new manifest from that ZIP would remove the independent comparison.

| Input | Required contents |
| --- | --- |
| Request | `resource_id,call_number,title` with a unique resource ID and a unique call number per row. Leave the title blank to omit that comparison. |
| Manifest | `resource_id,call_number,filename,sha256` with one final row per requested resource. Use the 64 hexadecimal digits of the SHA-256 digest of the original XML bytes. |
| ZIP | One `<call_number>.xml` per row at the archive root. Call numbers start with an ASCII letter or digit and may also contain periods, underscores and hyphens. |

The verifier reads the ZIP without extracting it. This example assumes one resource-level `unitid` per EAD3 document. It trims surrounding whitespace on that identifier and compares titles as text. A changed, missing or ambiguous title produces an informational note when the request supplies a title. The report identifies files by call number and omits title text.

Exit status **0** means all required checks passed, **1** flags discrepancies and **2** indicates unusable input. The example XML files are short illustrations of the fields being checked. Full EAD3 schema validation and review of descriptive content are separate tasks.

## Compare two verified snapshots

Use the [snapshot comparison](compare_snapshots.py) with the same request and a separate retrieval manifest for each ZIP. The [later fictional batch](examples/later/) revises [one resource title](examples/later/LB-01.xml), adds a [Related Material note](examples/later/LB-02.xml) and leaves the third file unchanged.

```sh
python3 compare_snapshots.py examples/request.csv examples/manifest.csv examples/batch.zip examples/later/manifest.csv examples/later/batch.zip
```

```text
PASS Both packages match the request identifiers and their own manifests.
CHANGED LB-01.xml title
CHANGED LB-02.xml relatedmaterial
Files with different bytes: 2. Files with selected text changes: 2.
```

Both snapshots must pass verification against the same selection before the tool compares them. Try the earlier manifest with the later ZIP to see verification stop the comparison.

For each changed XML file, the tool checks text in resource-level `did/unittitle` and `relatedmaterial` elements in document order. It collapses whitespace and ignores markup. A file can change elsewhere, including in a component, without changing either selected field. The report lists those files as byte changes only. Use the individual verifier for title comparisons against the original request.

Exit status **0** means the comparison completed, including when wording changed. **1** means a package failed verification. **2** means the input was unusable. Both tools work offline and leave the inputs unchanged.

Run the [verification tests](tests/test_verify_ead3.py) and [comparison tests](tests/test_compare_snapshots.py) together with `python3 -m unittest discover -s tests`.

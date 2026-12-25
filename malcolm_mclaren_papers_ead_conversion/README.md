# Malcolm McLaren papers — Excel-to-EAD conversion in oXygen

**Will Nyarko · Special Collections Metadata Services · RITM0459280**

Yale Custom 1.0 in oXygen · Last updated 12/25/2026

## Request

The archivist working on the Malcolm McLaren papers reported that oXygen stopped during **3 Excel-to-EAD**. Saxon could not convert a title beginning with “Kistefos Museet” to an integer. I found that title in cell D104 of the `ContainerList` worksheet. The hierarchy fields on that row looked correct.

## Investigation

### Why the stylesheet read a title as a number

I exported a fresh XML copy from Excel and ran the conversion. It failed on a different title, “Posthumous files,” in D885. Both the level number in A885 and the level type in B885 were blank.

The Yale Custom 1.0 stylesheet, `Excel-to-DSC.xsl`, reads the first stored cell in each row (`ss:Cell[1]`) as the hierarchy depth. Excel can omit blank cells from SpreadsheetML. In the abbreviated example below, `ss:Index="4"` places the title in column D in both versions of row 885.

```xml
<Table xmlns="urn:schemas-microsoft-com:office:spreadsheet"
       xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">
  <!-- Original export. The title is the first stored cell. -->
  <Row>
    <Cell ss:Index="4"><Data ss:Type="String">Posthumous files</Data></Cell>
  </Row>
  <!-- Corrected export. The first stored cell now supplies the depth. -->
  <Row>
    <Cell><Data ss:Type="Number">2</Data></Cell>
    <Cell><Data ss:Type="String">subseries</Data></Cell>
    <Cell ss:Index="4"><Data ss:Type="String">Posthumous files</Data></Cell>
  </Row>
</Table>
```

A processing note identified “Posthumous files” as a subseries of Series IV, followed by seven files at level 3. I entered `2` and `subseries` in A885 and B885. The fresh export converted successfully.

### Reproducing the reported error

Both Excel exports retained `3` and `file` in A104 and B104. In a separate test, I removed those two cells from a copy of the corrected XML. Saxon then reproduced the “Kistefos Museet” error. This explained how the message could arise. Without the XML from the archivist’s failed run, I couldn’t establish its cause or justify changing row 104 in the workbook.

### A separate validation failure

I checked the EAD generated from the corrected workbook. Of 1,000 folder references, only one lacked a matching box ID. On row 811, “Disc formats,” the count `#1` in X811 generated a folder, but the box number in V811 was blank, so the stylesheet created no parent box.

## Verification

After the hierarchy correction, all 1,111 components retained their order, depth, level type and parent relationships. I then cleared only X811 in a test copy of the XML and reran the conversion. The EAD retained all 1,111 components and passed EAD2002 schema validation. I did not test an ArchivesSpace import.

## Outcome

I sent the archivist the row 885 correction and instructions for exporting fresh XML. She found the guidance helpful and reported that another archivist helped resolve the issue. The exact edit they used is unknown.

## Troubleshooting similar failures

1. Find the title named in the error and inspect the first stored cell in the XML that failed.
2. Check omitted cells and column indexes before changing the workbook. Use the surrounding hierarchy to confirm the intended level.
3. Validate the generated EAD separately. Clear a folder count only for a heading with no folder of its own. For a physical folder, supply its verified box number.

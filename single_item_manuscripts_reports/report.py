import csv, time
from pymarc import MARCReader
from pathlib import Path as Pather

def csv_config(path, type, name = 'results'):
    '''Creates the folder if it doesn't already exist, then creates a csv that can be used as an arg in to_csv.'''
    Pather(f"{path}").mkdir(parents=True, exist_ok=True)
    date_str = date_str = time.strftime("%y%m%d")
    updatefile = open(f'{path}/{date_str}_{name}.csv', 'a', encoding='utf8', newline='')
    if type == '655':
        fieldnames = [
            "mms_id",
            "creation_date",
            "begin_pub_date",
            "end_pub_date",
            "pub_dates_combined",
            "date_type",
            "author",
            "title",
            "bib_format",
            "field006",
            "field008",
            "field040e",
            "field300a",
            "rda_content",
            "rda_media",
            "rda_carrier",
            "call_num",
            "holding_id",
            "location_code",
            "field_655"
        ]
    elif type == '69x':
        fieldnames = [
                "mms_id",
                "creation_date",
                "begin_pub_date",
                "end_pub_date",
                "pub_dates_combined",
                "date_type",
                "author",
                "title",
                "bib_format",
                "field006",
                "field008",
                "field040e",
                "field300a",
                "rda_content",
                "rda_media",
                "rda_carrier",
                "call_num",
                "holding_id",
                "location_code"] + [str(i) for i in range(690, 700)]
    else:
        raise ValueError("Type does not exist")
    writer = csv.DictWriter(updatefile, fieldnames=fieldnames)
    writer.writeheader()
    return writer

def get_subfield(record, tag, code):
    fields = record.get_fields(tag)
    if not fields:
        return None
    values = fields[0].get_subfields(code)
    return values[0] if values else None

def get_holding(holding, code):
    if not holding:
        return None
    values = holding.get_subfields(code)
    return values[0] if values else None

def report_655(record, writer):
    matches = any(
        "Manuscripts." in field.get_subfields("a")
        and "lcgft" in field.get_subfields("2")
        for field in record.get_fields("655")
    )

    if not matches:
        return

    field008 = record.get_fields("008")[0].data if record.get_fields("008") else None
    date1 = field008[7:11] if field008 else None
    date2 = field008[11:15] if field008 else None

    # Shared record-level information
    base_row = {
        "mms_id": record.get_fields("001")[0].data,
        "creation_date": field008[:6] if field008 else None,
        "begin_pub_date": date1,
        "end_pub_date": date2,
        "pub_dates_combined": f"{date1} - {date2}" if date1 and date2 else None,
        "date_type": field008[6] if field008 and len(field008) > 6 else None,
        "author": record.author,
        "title": record.title,
        "bib_format": record.leader[6:8],
        "field006": record.get_fields("006")[0].data[:1] if record.get_fields("006") else None,
        "field008": field008,
        "field040e": get_subfield(record, "040", "e"),
        "field300a": get_subfield(record, "300", "a"),
        "rda_content": get_subfield(record, "336", "a"),
        "rda_media": get_subfield(record, "337", "a"),
        "rda_carrier": get_subfield(record, "338", "a"),
        "field_655": " | ".join(str(f) for f in record.get_fields("655")),
    }

    holdings = record.get_fields("852")
    if holdings:
        for holding in holdings:
            pid = get_holding(holding, "8")
            if pid:
                row = base_row.copy()
                row.update({
                    "call_num": " ".join(filter(None, [
                        get_holding(holding, "h"),
                        get_holding(holding, "i"),
                    ])),
                    "holding_id": pid,
                    "location_code": get_holding(holding, "c"),
                })
                writer.writerow(row)
    else:
        row = base_row.copy()
        row.update({
            "call_num": None,
            "holding_id": None,
            "location_code": None,
        })
        writer.writerow(row)
    return

def report_69x(record, writer):
    if not any(record.get_fields(str(tag)) for tag in range(690, 700)):
        return

    field008 = record.get_fields("008")[0].data
    date1 = field008[7:11] if field008 else None
    date2 = field008[11:15] if field008 else None

    base_row = {
        "mms_id": record.get_fields("001")[0].data,
        "creation_date": field008[:6] if field008 else None,
        "begin_pub_date": date1,
        "end_pub_date": date2,
        "pub_dates_combined": f"{date1} - {date2}" if date1 and date2 else None,
        "date_type": field008[6] if field008 and len(field008) > 6 else None,
        "author": record.author,
        "title": record.title,
        "bib_format": record.leader[6:8],
        "field006": record.get_fields("006")[0].data[:1] if record.get_fields("006") else None,
        "field008": field008,
        "field040e": get_subfield(record, "040", "e"),
        "field300a": get_subfield(record, "300", "a"),
        "rda_content": get_subfield(record, "336", "a"),
        "rda_media": get_subfield(record, "337", "a"),
        "rda_carrier": get_subfield(record, "338", "a"),
    }

    for tag in range(690, 700):
        fields = record.get_fields(str(tag))

        if fields:
            base_row[str(tag)] = " | ".join(str(field) for field in fields)
        else:
            base_row[str(tag)] = ""

    holdings = record.get_fields("852")
    if holdings:
        for holding in holdings:
            pid = get_holding(holding, "8")
            if pid:
                row = base_row.copy()
                row.update({
                    "call_num": " ".join(filter(None, [
                        get_holding(holding, "h"),
                        get_holding(holding, "i"),
                    ])),
                    "holding_id": pid,
                    "location_code": get_holding(holding, "c"),
                })
                writer.writerow(row)
    else:
        row = base_row.copy()
        row.update({
            "call_num": None,
            "holding_id": None,
            "location_code": None,
        })
        writer.writerow(row)
    return 

def main():
    report = "69x"
    path = 'files/sim_report'
    file = 'files/sim_report/sim_whold.mrc'
    with open(file, 'rb') as mfile:
        reader = MARCReader(mfile)
        if report == "655":
            writer = csv_config(path, report, 'sim_655')
            for record in reader:
                report_655(record, writer)
        else:
            writer = csv_config(path, report, 'sim_69x')
            for record in reader:
                report_69x(record, writer)

if __name__ == "__main__":
    main()
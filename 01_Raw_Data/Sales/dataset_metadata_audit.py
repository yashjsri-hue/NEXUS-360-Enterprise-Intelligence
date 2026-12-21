
import os
from openpyxl import load_workbook

folder = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(folder, "online_retail_II.xlsx")

workbook = load_workbook(
    file_path,
    read_only=True,
    data_only=True
)

print("=" * 65)
print("NEXUS 360 - DATASET METADATA AUDIT")
print("=" * 65)

total_records = 0
reference_headers = None

for sheet in workbook.worksheets:

    print("\nWORKSHEET:", sheet.title)

    rows = sheet.iter_rows(values_only=True)

    headers = next(rows)
    print("Columns:", list(headers))

    if reference_headers is None:
        reference_headers = headers
    else:
        print("Column consistency:",
              "PASS" if headers == reference_headers else "FAIL")

    min_date = None
    max_date = None
    record_count = 0

    for row in rows:
        record_count += 1
        date_value = row[4]

        if date_value is not None:
            if min_date is None or date_value < min_date:
                min_date = date_value

            if max_date is None or date_value > max_date:
                max_date = date_value

    total_records += record_count

    print("Record count:", record_count)
    print("Earliest transaction:", min_date)
    print("Latest transaction:", max_date)

print("\n" + "=" * 65)
print("TOTAL RECORDS:", total_records)
print("TOTAL WORKSHEETS:", len(workbook.worksheets))
print("METADATA AUDIT COMPLETED")
print("=" * 65)

workbook.close()

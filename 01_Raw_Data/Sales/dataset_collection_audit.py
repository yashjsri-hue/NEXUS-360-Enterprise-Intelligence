
import os
from openpyxl import load_workbook

file_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "online_retail_II.xlsx"
)

print("=" * 60)
print("NEXUS 360 - DATA COLLECTION AUDIT")
print("=" * 60)

if not os.path.exists(file_path):
    print("ERROR: Dataset not found!")
    raise SystemExit

print("File Name:", os.path.basename(file_path))
print("File Size (MB):", round(os.path.getsize(file_path) / (1024 * 1024), 2))
print("File Status: Available")

workbook = load_workbook(
    file_path,
    read_only=True,
    data_only=True
)

print("\nWORKBOOK SHEETS")
print("-" * 60)

for sheet in workbook.worksheets:
    print("\nSheet Name:", sheet.title)
    print("Reported Rows:", sheet.max_row - 1)
    print("Reported Columns:", sheet.max_column)

    headers = next(sheet.iter_rows(
        min_row=1,
        max_row=1,
        values_only=True
    ))

    print("Column Names:", list(headers))

    print("\nFirst 5 Records:")
    for row in sheet.iter_rows(
        min_row=2,
        max_row=6,
        values_only=True
    ):
        print(row)

workbook.close()

print("\n" + "=" * 60)
print("INITIAL COLLECTION AUDIT COMPLETED")
print("=" * 60)

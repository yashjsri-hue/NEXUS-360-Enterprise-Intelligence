import pandas as pd

file_path = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
    r"\02_Cleaned_Data\Final_Cleaned_Data"
    r"\online_retail_II_final_cleaned.xlsx"
)

print("=" * 80)
print("ONLINE RETAIL II - CLEANED EXCEL WORKBOOK VALIDATION")
print("=" * 80)

excel_file = pd.ExcelFile(file_path)

print("\nWORKSHEETS:")
for sheet in excel_file.sheet_names:
    print("-", sheet)

print("\nWORKSHEET DETAILS:")

for sheet in excel_file.sheet_names:
    df = pd.read_excel(file_path, sheet_name=sheet)

    print("\nSheet:", sheet)
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Column names:")
    print(df.columns.tolist())

print("\nWORKBOOK CHECK COMPLETED")

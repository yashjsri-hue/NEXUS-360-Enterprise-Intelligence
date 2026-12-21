
import os
import pandas as pd

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

missing_file = os.path.join(
    report_folder,
    "dataco_missing_value_profile.csv"
)

column_file = os.path.join(
    report_folder,
    "dataco_column_profile.csv"
)

numeric_file = os.path.join(
    report_folder,
    "dataco_numeric_profile.csv"
)

missing = pd.read_csv(missing_file)
columns = pd.read_csv(column_file)
numeric = pd.read_csv(numeric_file)

print("=" * 70)
print("DATACO PROFILE VERIFICATION")
print("=" * 70)

print("\n[1] ALL MISSING VALUE COLUMNS")
print(
    missing[
        missing["Missing_Count"] > 0
    ].to_string(index=False)
)

print("\n[2] ALL COLUMN DATA TYPES AND MISSING COUNTS")
print(
    columns[
        ["Column", "Data_Type", "Missing", "Unique_Values"]
    ].to_string(index=False)
)

print("\n[3] ALL-NULL NUMERIC COLUMNS")
print(
    numeric[
        numeric["Non_Missing_Count"] == 0
    ].to_string(index=False)
    if "Non_Missing_Count" in numeric.columns
    else "Non_Missing_Count not available in numeric report."
)

print("\n[4] PRODUCT DESCRIPTION PROFILE")
print(
    columns[
        columns["Column"] == "Product Description"
    ].to_string(index=False)
)

print("\n[5] PRODUCT STATUS PROFILE")
print(
    columns[
        columns["Column"] == "Product Status"
    ].to_string(index=False)
)

print("\nVERIFICATION COMPLETED.")

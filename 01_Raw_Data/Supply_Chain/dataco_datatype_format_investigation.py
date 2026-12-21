
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_inconsistency_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

print("=" * 90)
print("DATACO - DATA TYPE AND FORMAT INVESTIGATION")
print("=" * 90)

print("\n[1] DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# --------------------------------------------------
# 2. DATA TYPE INVENTORY
# --------------------------------------------------

print("\n[2] DATA TYPE INVENTORY")

profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Non_Missing": [int(df[col].notna().sum()) for col in df.columns],
    "Missing": [int(df[col].isna().sum()) for col in df.columns],
    "Unique_Values": [int(df[col].nunique(dropna=True)) for col in df.columns]
})

profile["Missing_Percentage"] = (
    profile["Missing"] / len(df) * 100
).round(4)

print("\nData type distribution:")
print(profile["Data_Type"].value_counts().to_string())

profile.to_csv(
    REPORTS / "dataco_datatype_inventory.csv",
    index=False
)

# --------------------------------------------------
# 3. DATE COLUMN INVESTIGATION
# --------------------------------------------------

print("\n[3] DATE COLUMN INVESTIGATION")

date_columns = [
    col for col in df.columns
    if "date" in col.lower()
]

date_results = []

for col in date_columns:

    original = df[col]

    parsed = pd.to_datetime(
        original,
        errors="coerce"
    )

    non_missing = int(original.notna().sum())
    invalid = int(
        (original.notna() & parsed.isna()).sum()
    )

    result = {
        "Column": col,
        "Original_Data_Type": str(original.dtype),
        "Non_Missing_Values": non_missing,
        "Successfully_Parsed": int(parsed.notna().sum()),
        "Invalid_Date_Values": invalid,
        "Minimum_Date": str(parsed.min()),
        "Maximum_Date": str(parsed.max()),
        "Unique_Dates": int(parsed.nunique())
    }

    date_results.append(result)

    print("\nColumn:", col)
    print("Original dtype:", original.dtype)
    print("Non-missing:", non_missing)
    print("Successfully parsed:", int(parsed.notna().sum()))
    print("Invalid dates:", invalid)
    print("Minimum:", parsed.min())
    print("Maximum:", parsed.max())

date_report = pd.DataFrame(date_results)

date_report.to_csv(
    REPORTS / "dataco_datetime_format_audit.csv",
    index=False
)

# --------------------------------------------------
# 4. NUMERIC-LIKE TEXT INVESTIGATION
# --------------------------------------------------

print("\n[4] NUMERIC-LIKE TEXT INVESTIGATION")

numeric_like_results = []

object_columns = df.select_dtypes(
    include=["object"]
).columns

for col in object_columns:

    original = df[col]

    non_missing = int(original.notna().sum())

    if non_missing == 0:
        continue

    converted = pd.to_numeric(
        original,
        errors="coerce"
    )

    convertible = int(converted.notna().sum())

    percentage = (
        convertible / non_missing * 100
    )

    if percentage >= 95:

        numeric_like_results.append({
            "Column": col,
            "Non_Missing": non_missing,
            "Numeric_Convertible": convertible,
            "Convertible_Percentage": round(percentage, 4),
            "Current_Data_Type": str(original.dtype)
        })

numeric_like_report = pd.DataFrame(
    numeric_like_results
)

if not numeric_like_report.empty:
    print(numeric_like_report.to_string(index=False))
else:
    print("No object columns with at least 95% numeric convertibility.")

numeric_like_report.to_csv(
    REPORTS / "dataco_numeric_like_text_columns.csv",
    index=False
)

# --------------------------------------------------
# 5. CONSTANT AND ALL-MISSING COLUMN REVIEW
# --------------------------------------------------

print("\n[5] CONSTANT AND ALL-MISSING COLUMNS")

constant_columns = []
all_missing_columns = []

for col in df.columns:

    unique_count = df[col].nunique(dropna=True)

    if df[col].notna().sum() == 0:
        all_missing_columns.append(col)

    elif unique_count <= 1:
        constant_columns.append(col)

print("All-missing columns:", all_missing_columns)
print("Constant columns:", constant_columns)

# --------------------------------------------------
# 6. REPORT EXPORT
# --------------------------------------------------

print("\n[6] REPORTS EXPORTED")

print(REPORTS / "dataco_datatype_inventory.csv")
print(REPORTS / "dataco_datetime_format_audit.csv")
print(REPORTS / "dataco_numeric_like_text_columns.csv")

print("\nNo source values were modified.")
print("No records were removed.")

print("\n" + "=" * 90)
print("DATATYPE AND FORMAT INVESTIGATION COMPLETED")
print("=" * 90)

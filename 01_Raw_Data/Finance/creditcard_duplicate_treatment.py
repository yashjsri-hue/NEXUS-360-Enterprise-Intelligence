
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_missing_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_duplicate_treated.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - DUPLICATE TREATMENT")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(INPUT, low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] ORIGINAL DATASET")
print("Records:", original_rows)
print("Columns:", original_columns)
print("Exact duplicate excess rows:", int(df.duplicated().sum()))

# --------------------------------------------------
# 2. ORIGINAL CLASS DISTRIBUTION
# --------------------------------------------------

print("\n[2] ORIGINAL FRAUD CLASS DISTRIBUTION")

original_class = (
    df["Class"]
    .value_counts()
    .sort_index()
)

print(original_class.to_string())

# --------------------------------------------------
# 3. IDENTIFY DUPLICATE ROWS
# --------------------------------------------------

print("\n[3] DUPLICATE IDENTIFICATION")

duplicate_mask = df.duplicated(keep="first")

removed_rows = int(duplicate_mask.sum())

removed_records = df.loc[duplicate_mask].copy()

print("Rows identified for removal:", removed_rows)

# --------------------------------------------------
# 4. REMOVE EXACT DUPLICATE COPIES
# --------------------------------------------------

print("\n[4] DUPLICATE TREATMENT")

cleaned_df = df.drop_duplicates(
    keep="first"
).copy()

cleaned_df.reset_index(drop=True, inplace=True)

final_rows = len(cleaned_df)

print("Original records:", original_rows)
print("Final records:", final_rows)
print("Records removed:", original_rows - final_rows)

# --------------------------------------------------
# 5. CLASS DISTRIBUTION AFTER TREATMENT
# --------------------------------------------------

print("\n[5] FRAUD CLASS DISTRIBUTION AFTER TREATMENT")

final_class = (
    cleaned_df["Class"]
    .value_counts()
    .sort_index()
)

class_audit = pd.DataFrame({
    "Class": [0, 1],
    "Original_Records": [
        int(original_class.get(0, 0)),
        int(original_class.get(1, 0))
    ],
    "Removed_Duplicate_Records": [
        int((removed_records["Class"] == 0).sum()),
        int((removed_records["Class"] == 1).sum())
    ],
    "Final_Records": [
        int(final_class.get(0, 0)),
        int(final_class.get(1, 0))
    ]
})

class_audit["Original_Percentage"] = (
    class_audit["Original_Records"]
    / original_rows * 100
).round(6)

class_audit["Final_Percentage"] = (
    class_audit["Final_Records"]
    / final_rows * 100
).round(6)

print(class_audit.to_string(index=False))

# --------------------------------------------------
# 6. FINAL DUPLICATE VALIDATION
# --------------------------------------------------

print("\n[6] FINAL DUPLICATE VALIDATION")

remaining_duplicates = int(
    cleaned_df.duplicated().sum()
)

print("Remaining exact duplicate rows:", remaining_duplicates)

# --------------------------------------------------
# 7. DATA INTEGRITY VALIDATION
# --------------------------------------------------

print("\n[7] DATA INTEGRITY VALIDATION")

missing_cells = int(cleaned_df.isna().sum().sum())

invalid_labels = int(
    (~cleaned_df["Class"].isin([0, 1])).sum()
)

print("Final records:", final_rows)
print("Original columns:", original_columns)
print("Final columns:", len(cleaned_df.columns))
print("Missing cells:", missing_cells)
print("Invalid fraud labels:", invalid_labels)

# --------------------------------------------------
# 8. EXPORT CLEANED DATASET
# --------------------------------------------------

print("\n[8] EXPORT CLEANED DATASET")

cleaned_df.to_csv(
    OUTPUT,
    index=False
)

print("Exported:", OUTPUT)

# --------------------------------------------------
# 9. RE-READ EXPORT VALIDATION
# --------------------------------------------------

print("\n[9] EXPORT RE-READ VALIDATION")

check = pd.read_csv(
    OUTPUT,
    low_memory=False
)

checks = {
    "Expected final record count":
        len(check) == final_rows,

    "Expected column count":
        len(check.columns) == original_columns,

    "No remaining exact duplicates":
        int(check.duplicated().sum()) == 0,

    "No missing cells":
        int(check.isna().sum().sum()) == 0,

    "No invalid fraud labels":
        int((~check["Class"].isin([0, 1])).sum()) == 0,

    "Fraud class count preserved after deduplication":
        int((check["Class"] == 1).sum())
        == int(final_class.get(1, 0)),

    "Legitimate class count preserved after deduplication":
        int((check["Class"] == 0).sum())
        == int(final_class.get(0, 0))
}

for name, passed in checks.items():
    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

# --------------------------------------------------
# 10. EXPORT AUDIT REPORTS
# --------------------------------------------------

print("\n[10] EXPORT AUDIT REPORTS")

class_audit.to_csv(
    REPORTS / "creditcard_duplicate_treatment_class_audit.csv",
    index=False
)

row_audit = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": final_rows,
    "Records_Removed": removed_rows,
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Remaining_Duplicates": int(check.duplicated().sum()),
    "Missing_Cells": int(check.isna().sum().sum()),
    "Invalid_Target_Labels": invalid_labels,
    "Export_Validation": (
        "PASSED" if all(checks.values()) else "FAILED"
    )
}])

row_audit.to_csv(
    REPORTS / "creditcard_duplicate_treatment_summary.csv",
    index=False
)

# --------------------------------------------------
# 11. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - DUPLICATE TREATMENT SUMMARY")
print("=" * 100)

print("Original records:", original_rows)
print("Duplicate rows removed:", removed_rows)
print("Final records:", final_rows)
print("Final fraud records:", int(final_class.get(1, 0)))
print("Final legitimate records:", int(final_class.get(0, 0)))
print("Remaining duplicates:", int(check.duplicated().sum()))

if all(checks.values()):
    print("\nFINAL VALIDATION: ALL CHECKS PASSED")
else:
    print("\nFINAL VALIDATION: REVIEW REQUIRED")

print("\nOriginal raw dataset remains unchanged.")
print("No fraud labels were modified.")

print("\n" + "=" * 100)
print("DUPLICATE TREATMENT COMPLETED")
print("=" * 100)

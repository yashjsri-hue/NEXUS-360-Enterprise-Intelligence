
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_standardized.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
    / "creditcard_final_cleaned.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - FINAL CLEANING AND EXPORT")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD STANDARDIZED DATASET
# --------------------------------------------------

dtype_mapping = {
    "Time": "int64",
    "Amount": "float64",
    "Class": "int8"
}

for i in range(1, 29):
    dtype_mapping[f"V{i}"] = "float64"

df = pd.read_csv(
    INPUT,
    dtype=dtype_mapping,
    low_memory=False
)

original_rows = len(df)
original_columns = len(df.columns)

expected_columns = (
    ["Time"]
    + [f"V{i}" for i in range(1, 29)]
    + ["Amount", "Class"]
)

print("\n[1] INPUT DATASET")
print("Records:", original_rows)
print("Columns:", original_columns)

# --------------------------------------------------
# 2. FINAL SCHEMA VALIDATION
# --------------------------------------------------

print("\n[2] SCHEMA VALIDATION")

schema_checks = {
    "Expected column count":
        original_columns == 31,

    "Expected column names and order":
        list(df.columns) == expected_columns,

    "No duplicate column names":
        not df.columns.duplicated().any(),

    "No blank column names":
        all(str(col).strip() != "" for col in df.columns)
}

for name, passed in schema_checks.items():
    print(("PASS" if passed else "FAIL"), "|", name)

# --------------------------------------------------
# 3. DATA TYPE VALIDATION
# --------------------------------------------------

print("\n[3] DATA TYPE VALIDATION")

dtype_checks = {
    "Time is int64":
        str(df["Time"].dtype) == "int64",

    "PCA features are float64":
        all(
            str(df[f"V{i}"].dtype) == "float64"
            for i in range(1, 29)
        ),

    "Amount is float64":
        str(df["Amount"].dtype) == "float64",

    "Class is int8":
        str(df["Class"].dtype) == "int8"
}

for name, passed in dtype_checks.items():
    print(("PASS" if passed else "FAIL"), "|", name)

# --------------------------------------------------
# 4. MISSING VALUE VALIDATION
# --------------------------------------------------

print("\n[4] MISSING VALUE VALIDATION")

missing_by_column = df.isna().sum()
missing_cells = int(missing_by_column.sum())

print("Total missing cells:", missing_cells)
print("Columns with missing values:",
      int((missing_by_column > 0).sum()))

# --------------------------------------------------
# 5. DUPLICATE VALIDATION
# --------------------------------------------------

print("\n[5] DUPLICATE VALIDATION")

duplicate_count = int(df.duplicated().sum())

print("Exact duplicate rows:", duplicate_count)

# --------------------------------------------------
# 6. FRAUD TARGET VALIDATION
# --------------------------------------------------

print("\n[6] FRAUD TARGET VALIDATION")

class_counts = df["Class"].value_counts().sort_index()

legitimate_count = int(class_counts.get(0, 0))
fraud_count = int(class_counts.get(1, 0))

fraud_percentage = (
    fraud_count / len(df) * 100
    if len(df) > 0 else 0
)

print("Legitimate transactions:", legitimate_count)
print("Fraudulent transactions:", fraud_count)
print("Fraud percentage:", round(fraud_percentage, 6), "%")
print("Target values:", sorted(df["Class"].unique().tolist()))

target_valid = bool(df["Class"].isin([0, 1]).all())

print("Target labels valid:", target_valid)

# --------------------------------------------------
# 7. NUMERICAL DOMAIN VALIDATION
# --------------------------------------------------

print("\n[7] NUMERICAL DOMAIN VALIDATION")

numeric_columns = df.select_dtypes(
    include=[np.number]
).columns

infinite_count = int(
    np.isinf(df[numeric_columns].to_numpy()).sum()
)

negative_time = int((df["Time"] < 0).sum())
negative_amount = int((df["Amount"] < 0).sum())

zero_time = int((df["Time"] == 0).sum())
zero_amount = int((df["Amount"] == 0).sum())

print("Infinite values:", infinite_count)
print("Negative Time:", negative_time)
print("Negative Amount:", negative_amount)
print("Zero Time:", zero_time)
print("Zero Amount:", zero_amount)

# --------------------------------------------------
# 8. PCA FEATURE VALIDATION
# --------------------------------------------------

print("\n[8] PCA FEATURE VALIDATION")

pca_columns = [
    f"V{i}" for i in range(1, 29)
]

pca_negative_counts = {
    col: int((df[col] < 0).sum())
    for col in pca_columns
}

total_pca_negative = sum(
    pca_negative_counts.values()
)

print("PCA feature count:", len(pca_columns))
print("Total negative PCA values:", total_pca_negative)
print("PCA features retained:", len(pca_negative_counts))

# Negative PCA scores are valid transformed values.

# --------------------------------------------------
# 9. FINAL PRE-EXPORT DECISION
# --------------------------------------------------

print("\n[9] FINAL CLEANING DECISION")

pre_export_checks = {
    "Expected schema": all(schema_checks.values()),
    "Expected data types": all(dtype_checks.values()),
    "No missing values": missing_cells == 0,
    "No exact duplicates": duplicate_count == 0,
    "Valid fraud labels": target_valid,
    "No infinite values": infinite_count == 0,
    "No negative Time": negative_time == 0,
    "No negative Amount": negative_amount == 0,
    "Expected record count": original_rows == 283726,
    "Expected legitimate count": legitimate_count == 283253,
    "Expected fraud count": fraud_count == 473
}

for name, passed in pre_export_checks.items():
    print(("PASS" if passed else "FAIL"), "|", name)

if not all(pre_export_checks.values()):
    raise ValueError(
        "Pre-export validation failed. "
        "Review the dataset before final export."
    )

print("\nNo further cleaning required.")
print("No records will be removed.")
print("No values will be modified.")

# --------------------------------------------------
# 10. EXPORT FINAL CLEANED DATASET
# --------------------------------------------------

print("\n[10] FINAL DATASET EXPORT")

df.to_csv(
    OUTPUT,
    index=False
)

print("Output:", OUTPUT)

# --------------------------------------------------
# 11. RE-IMPORT FINAL DATASET
# --------------------------------------------------

print("\n[11] RE-IMPORT FINAL DATASET")

dtype_mapping = {
    "Time": "int64",
    "Amount": "float64",
    "Class": "int8"
}

for col in pca_columns:
    dtype_mapping[col] = "float64"

final_df = pd.read_csv(
    OUTPUT,
    dtype=dtype_mapping,
    low_memory=False,
    float_precision="round_trip"
)

print("Re-imported records:", len(final_df))
print("Re-imported columns:", len(final_df.columns))

# --------------------------------------------------
# 12. POST-EXPORT VALIDATION
# --------------------------------------------------

print("\n[12] POST-EXPORT VALIDATION")

post_checks = {}

post_checks["Same record count"] = (
    len(final_df) == original_rows
)

post_checks["Same column count"] = (
    len(final_df.columns) == original_columns
)

post_checks["Expected column order"] = (
    list(final_df.columns) == expected_columns
)

post_checks["No missing values"] = (
    int(final_df.isna().sum().sum()) == 0
)

post_checks["No exact duplicates"] = (
    int(final_df.duplicated().sum()) == 0
)

post_checks["Valid fraud labels"] = (
    bool(final_df["Class"].isin([0, 1]).all())
)

post_checks["No infinite values"] = (
    int(np.isinf(
        final_df.select_dtypes(
            include=[np.number]
        ).to_numpy()
    ).sum()) == 0
)

post_checks["Time dtype preserved"] = (
    str(final_df["Time"].dtype) == "int64"
)

post_checks["PCA dtypes preserved"] = (
    all(
        str(final_df[col].dtype) == "float64"
        for col in pca_columns
    )
)

post_checks["Amount dtype preserved"] = (
    str(final_df["Amount"].dtype) == "float64"
)

post_checks["Class dtype preserved"] = (
    str(final_df["Class"].dtype) == "int8"
)

post_checks["Time values preserved"] = (
    np.array_equal(
        final_df["Time"].to_numpy(),
        df["Time"].to_numpy()
    )
)

post_checks["Amount values preserved"] = (
    np.array_equal(
        final_df["Amount"].to_numpy(),
        df["Amount"].to_numpy()
    )
)

post_checks["Class labels preserved"] = (
    np.array_equal(
        final_df["Class"].to_numpy(),
        df["Class"].to_numpy()
    )
)

post_checks["PCA values preserved"] = (
    all(
        np.array_equal(
            final_df[col].to_numpy(),
            df[col].to_numpy()
        )
        for col in pca_columns
    )
)

post_checks["Class distribution preserved"] = (
    final_df["Class"].value_counts().sort_index().equals(
        df["Class"].value_counts().sort_index()
    )
)

post_checks["Zero Time count preserved"] = (
    int((final_df["Time"] == 0).sum()) == zero_time
)

post_checks["Zero Amount count preserved"] = (
    int((final_df["Amount"] == 0).sum()) == zero_amount
)

post_checks["PCA negative counts preserved"] = (
    all(
        int((final_df[col] < 0).sum())
        == pca_negative_counts[col]
        for col in pca_columns
    )
)

for name, passed in post_checks.items():
    print(("PASS" if passed else "FAIL"), "|", name)

# --------------------------------------------------
# 13. FINAL CLASS DISTRIBUTION REPORT
# --------------------------------------------------

print("\n[13] FINAL CLASS DISTRIBUTION")

final_class_report = (
    final_df["Class"]
    .value_counts()
    .sort_index()
    .rename_axis("Class")
    .reset_index(name="Transaction_Count")
)

final_class_report["Percentage"] = (
    final_class_report["Transaction_Count"]
    / len(final_df) * 100
)

final_class_report["Class_Description"] = (
    final_class_report["Class"]
    .map({
        0: "Legitimate",
        1: "Fraud"
    })
)

print(final_class_report.to_string(index=False))

# --------------------------------------------------
# 14. SAVE FINAL VALIDATION REPORTS
# --------------------------------------------------

print("\n[14] SAVE FINAL VALIDATION REPORTS")

validation_report = pd.DataFrame([
    {
        "Validation_Check": name,
        "Status": "PASSED" if passed else "FAILED"
    }
    for name, passed in post_checks.items()
])

validation_report.to_csv(
    REPORTS / "creditcard_final_export_validation.csv",
    index=False
)

final_class_report.to_csv(
    REPORTS / "creditcard_final_class_distribution.csv",
    index=False
)

summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(final_df),
    "Original_Columns": original_columns,
    "Final_Columns": len(final_df.columns),
    "Legitimate_Transactions": legitimate_count,
    "Fraud_Transactions": fraud_count,
    "Fraud_Percentage": round(fraud_percentage, 6),
    "Missing_Cells": int(final_df.isna().sum().sum()),
    "Exact_Duplicates": int(final_df.duplicated().sum()),
    "Records_Removed": 0,
    "Values_Modified": 0,
    "Validation_Checks": len(post_checks),
    "Validation_Passed": sum(post_checks.values()),
    "Validation_Failed": len(post_checks) - sum(post_checks.values()),
    "Validation": (
        "PASSED" if all(post_checks.values())
        else "FAILED"
    )
}])

summary.to_csv(
    REPORTS / "creditcard_final_cleaning_summary.csv",
    index=False
)

# --------------------------------------------------
# 15. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - FINAL CLEANING SUMMARY")
print("=" * 100)

print(summary.to_string(index=False))

if all(post_checks.values()):
    print("\nALL FINAL VALIDATION CHECKS PASSED")
    print("Final cleaned dataset successfully exported.")
else:
    print("\nFINAL VALIDATION FAILED")
    print("Review failed checks before accepting the dataset.")

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD FINAL CLEANING AND EXPORT COMPLETED")
print("=" * 100)

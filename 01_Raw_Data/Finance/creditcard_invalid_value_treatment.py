
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_duplicate_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_invalid_treated.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - INVALID VALUE TREATMENT")
print("=" * 100)

# 1. LOAD DATA

df = pd.read_csv(INPUT, low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] INPUT DATASET")
print("Records:", original_rows)
print("Columns:", original_columns)

# 2. DOMAIN VALIDATION

print("\n[2] DOMAIN VALIDATION")

checks = {
    "Negative_Time": int((df["Time"] < 0).sum()),
    "Negative_Amount": int((df["Amount"] < 0).sum()),
    "Invalid_Class": int(
        (~df["Class"].isin([0, 1])).sum()
    ),
    "Missing_Cells": int(df.isna().sum().sum()),
    "Exact_Duplicates": int(df.duplicated().sum()),
    "Infinite_Values": int(
        np.isinf(
            df.select_dtypes(include=["number"]).to_numpy(
                dtype=float
            )
        ).sum()
    )
}

for name, count in checks.items():
    print(name, ":", count)

# 3. TREATMENT DECISION

print("\n[3] TREATMENT DECISION")

confirmed_invalid = sum(checks.values())

if confirmed_invalid == 0:
    print("No confirmed invalid values.")
    print("No values will be modified.")
    print("No records will be removed.")
else:
    raise ValueError(
        "Confirmed invalid values detected. "
        "Review investigation before exporting."
    )

# 4. PRESERVE DATA

treated_df = df.copy()

# PCA values and statistical outliers are retained.
# No capping, clipping, imputation or deletion.

print("\n[4] DATA PRESERVATION")
print("PCA features retained.")
print("IQR outliers retained.")
print("Zero Time values retained.")
print("Zero Amount values retained.")

# 5. EXPORT

print("\n[5] EXPORT")

treated_df.to_csv(OUTPUT, index=False)

print("Output:", OUTPUT)

# 6. RE-READ VALIDATION

print("\n[6] EXPORT VALIDATION")

check_df = pd.read_csv(OUTPUT, low_memory=False)

validation = {
    "Same record count":
        len(check_df) == original_rows,

    "Same column count":
        len(check_df.columns) == original_columns,

    "No missing values":
        int(check_df.isna().sum().sum()) == 0,

    "No exact duplicates":
        int(check_df.duplicated().sum()) == 0,

    "No negative Time":
        int((check_df["Time"] < 0).sum()) == 0,

    "No negative Amount":
        int((check_df["Amount"] < 0).sum()) == 0,

    "Valid fraud labels":
        bool(check_df["Class"].isin([0, 1]).all()),

    "No infinite values":
        int(np.isinf(
            check_df.select_dtypes(include=["number"])
            .to_numpy(dtype=float)
        ).sum()) == 0
}

for name, passed in validation.items():
    print(("PASS" if passed else "FAIL"), "|", name)

# 7. EXPORT AUDIT

audit = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check_df),
    "Original_Columns": original_columns,
    "Final_Columns": len(check_df.columns),
    "Records_Removed": original_rows - len(check_df),
    "Values_Modified": 0,
    "IQR_Outliers_Removed": 0,
    "Validation": (
        "PASSED" if all(validation.values()) else "FAILED"
    )
}])

audit.to_csv(
    REPORTS / "creditcard_invalid_treatment_summary.csv",
    index=False
)

print("\n[7] FINAL SUMMARY")
print(audit.to_string(index=False))

if all(validation.values()):
    print("\nALL VALIDATION CHECKS PASSED")
else:
    print("\nVALIDATION FAILED - REVIEW REQUIRED")

print("\n" + "=" * 100)
print("INVALID VALUE TREATMENT COMPLETED")
print("=" * 100)

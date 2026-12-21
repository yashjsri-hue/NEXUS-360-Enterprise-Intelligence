
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_invalid_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_standardized.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - DATA TYPE AND FORMAT STANDARDIZATION")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(INPUT, low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] DATASET OVERVIEW")
print("Records:", original_rows)
print("Columns:", original_columns)

# --------------------------------------------------
# 2. COLUMN NAME INVESTIGATION
# --------------------------------------------------

print("\n[2] COLUMN NAME INVESTIGATION")

print("Original column names:")
for col in df.columns:
    print(repr(col))

duplicate_column_names = int(
    df.columns.duplicated().sum()
)

blank_column_names = [
    col for col in df.columns
    if str(col).strip() == ""
]

print("Duplicate column names:", duplicate_column_names)
print("Blank column names:", len(blank_column_names))

if duplicate_column_names > 0 or blank_column_names:
    raise ValueError("Column naming issues require investigation.")

# Expected schema
expected_columns = (
    ["Time"]
    + [f"V{i}" for i in range(1, 29)]
    + ["Amount", "Class"]
)

if list(df.columns) != expected_columns:
    raise ValueError(
        "Unexpected column names or order. "
        "Review the source schema before proceeding."
    )

print("Expected column schema: PASSED")

# --------------------------------------------------
# 3. ORIGINAL DATA TYPE INVESTIGATION
# --------------------------------------------------

print("\n[3] ORIGINAL DATA TYPES")

original_dtype_profile = pd.DataFrame({
    "Column": df.columns,
    "Original_Data_Type": [
        str(df[col].dtype) for col in df.columns
    ]
})

print(original_dtype_profile.to_string(index=False))

# --------------------------------------------------
# 4. TIME FORMAT INVESTIGATION
# --------------------------------------------------

print("\n[4] TIME FORMAT INVESTIGATION")

time_values = pd.to_numeric(
    df["Time"], errors="coerce"
)

time_missing = int(time_values.isna().sum())

time_fractional = int(
    (~np.isclose(
        time_values.dropna(),
        np.round(time_values.dropna())
    )).sum()
)

time_negative = int((time_values < 0).sum())

print("Missing Time values:", time_missing)
print("Fractional Time values:", time_fractional)
print("Negative Time values:", time_negative)
print("Minimum Time:", time_values.min())
print("Maximum Time:", time_values.max())

if (
    time_missing > 0
    or time_fractional > 0
    or time_negative > 0
):
    raise ValueError(
        "Time cannot safely be converted to int64."
    )

# --------------------------------------------------
# 5. AMOUNT FORMAT INVESTIGATION
# --------------------------------------------------

print("\n[5] AMOUNT FORMAT INVESTIGATION")

amount_values = pd.to_numeric(
    df["Amount"], errors="coerce"
)

amount_missing = int(amount_values.isna().sum())
amount_negative = int((amount_values < 0).sum())

amount_precision = int(
    (
        ~np.isclose(
            amount_values.dropna() * 100,
            np.round(amount_values.dropna() * 100),
            atol=1e-7
        )
    ).sum()
)

print("Missing Amount values:", amount_missing)
print("Negative Amount values:", amount_negative)
print("Values with more than two decimal places:",
      amount_precision)
print("Minimum Amount:", amount_values.min())
print("Maximum Amount:", amount_values.max())

if amount_missing > 0 or amount_negative > 0:
    raise ValueError("Amount validation failed.")

# Amount is not rounded, even if extra decimal precision exists.

# --------------------------------------------------
# 6. TARGET DATA TYPE INVESTIGATION
# --------------------------------------------------

print("\n[6] FRAUD TARGET DATA TYPE INVESTIGATION")

class_values = set(df["Class"].dropna().unique())

print("Target values:", sorted(class_values))
print("Target dtype:", df["Class"].dtype)

if class_values != {0, 1}:
    raise ValueError("Unexpected fraud target values.")

if df["Class"].isna().any():
    raise ValueError("Missing target values detected.")

# --------------------------------------------------
# 7. PCA FEATURE VALIDATION
# --------------------------------------------------

print("\n[7] PCA FEATURE VALIDATION")

pca_columns = [
    f"V{i}" for i in range(1, 29)
]

pca_numeric_errors = {}

for col in pca_columns:

    converted = pd.to_numeric(
        df[col], errors="coerce"
    )

    pca_numeric_errors[col] = int(
        converted.isna().sum()
    )

print("PCA feature count:", len(pca_columns))
print("PCA non-numeric errors:",
      sum(pca_numeric_errors.values()))

if sum(pca_numeric_errors.values()) > 0:
    raise ValueError("PCA feature type validation failed.")

# --------------------------------------------------
# 8. DATA TYPE STANDARDIZATION
# --------------------------------------------------

print("\n[8] DATA TYPE STANDARDIZATION")

standardized = df.copy()

# Time: whole elapsed seconds
standardized["Time"] = standardized["Time"].astype("int64")

# PCA features: float64
for col in pca_columns:
    standardized[col] = standardized[col].astype("float64")

# Amount: preserve existing numeric precision
standardized["Amount"] = standardized["Amount"].astype("float64")

# Class: binary integer target
standardized["Class"] = standardized["Class"].astype("int8")

print("Time -> int64")
print("V1 to V28 -> float64")
print("Amount -> float64")
print("Class -> int8")

# --------------------------------------------------
# 9. COLUMN ORDER STANDARDIZATION
# --------------------------------------------------

print("\n[9] COLUMN ORDER STANDARDIZATION")

standardized = standardized[expected_columns]

print("Final column count:", len(standardized.columns))
print("Column order verified:",
      list(standardized.columns) == expected_columns)

# --------------------------------------------------
# 10. FINAL DATA TYPE PROFILE
# --------------------------------------------------

print("\n[10] FINAL DATA TYPE PROFILE")

final_dtype_profile = pd.DataFrame({
    "Column": standardized.columns,
    "Original_Data_Type": [
        str(df[col].dtype) for col in standardized.columns
    ],
    "Final_Data_Type": [
        str(standardized[col].dtype)
        for col in standardized.columns
    ],
    "Missing_Count": [
        int(standardized[col].isna().sum())
        for col in standardized.columns
    ]
})

print(final_dtype_profile.to_string(index=False))

# --------------------------------------------------
# 11. VALUE PRESERVATION VALIDATION
# --------------------------------------------------

print("\n[11] VALUE PRESERVATION VALIDATION")

value_checks = {}

value_checks["Same row count"] = (
    len(standardized) == original_rows
)

value_checks["Same column count"] = (
    len(standardized.columns) == original_columns
)

value_checks["Time values preserved"] = (
    np.array_equal(
        standardized["Time"].to_numpy(),
        df["Time"].to_numpy()
    )
)

for col in pca_columns:
    value_checks[f"{col} values preserved"] = (
        np.array_equal(
            standardized[col].to_numpy(),
            df[col].to_numpy()
        )
    )

value_checks["Amount values preserved"] = (
    np.array_equal(
        standardized["Amount"].to_numpy(),
        df["Amount"].to_numpy()
    )
)

value_checks["Class labels preserved"] = (
    np.array_equal(
        standardized["Class"].to_numpy(),
        df["Class"].to_numpy()
    )
)

for name, passed in value_checks.items():
    if name.startswith("V"):
        continue
    print(("PASS" if passed else "FAIL"), "|", name)

# --------------------------------------------------
# 12. EXPORT STANDARDIZED DATASET
# --------------------------------------------------

print("\n[12] EXPORT STANDARDIZED DATASET")

standardized.to_csv(
    OUTPUT,
    index=False
)

print("Output:", OUTPUT)

# --------------------------------------------------
# 13. RE-READ WITH EXPLICIT DATA TYPES
# --------------------------------------------------

print("\n[13] EXPORT RE-READ VALIDATION")

dtype_mapping = {
    "Time": "int64",
    "Amount": "float64",
    "Class": "int8"
}

for col in pca_columns:
    dtype_mapping[col] = "float64"

check = pd.read_csv(
    OUTPUT,
    dtype=dtype_mapping,
    low_memory=False
)

export_checks = {
    "Same row count":
        len(check) == original_rows,

    "Same column count":
        len(check.columns) == original_columns,

    "Expected column order":
        list(check.columns) == expected_columns,

    "Time dtype is int64":
        str(check["Time"].dtype) == "int64",

    "PCA features are float64":
        all(
            str(check[col].dtype) == "float64"
            for col in pca_columns
        ),

    "Amount dtype is float64":
        str(check["Amount"].dtype) == "float64",

    "Class dtype is int8":
        str(check["Class"].dtype) == "int8",

    "No missing values":
        int(check.isna().sum().sum()) == 0,

    "No exact duplicates":
        int(check.duplicated().sum()) == 0,

    "No invalid fraud labels":
        bool(check["Class"].isin([0, 1]).all())
}

for name, passed in export_checks.items():
    print(("PASS" if passed else "FAIL"), "|", name)

# --------------------------------------------------
# 14. EXPORT REPORTS
# --------------------------------------------------

print("\n[14] EXPORT STANDARDIZATION REPORTS")

original_dtype_profile.to_csv(
    REPORTS / "creditcard_original_dtype_profile.csv",
    index=False
)

final_dtype_profile.to_csv(
    REPORTS / "creditcard_final_dtype_profile.csv",
    index=False
)

standardization_summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check),
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Time_Type": str(check["Time"].dtype),
    "PCA_Type": str(check["V1"].dtype),
    "Amount_Type": str(check["Amount"].dtype),
    "Class_Type": str(check["Class"].dtype),
    "Time_Fractional_Values": time_fractional,
    "Amount_Values_Over_2_Decimals": amount_precision,
    "Values_Intentionally_Modified": 0,
    "Validation": (
        "PASSED" if (
            all(value_checks.values())
            and all(export_checks.values())
        ) else "FAILED"
    )
}])

standardization_summary.to_csv(
    REPORTS / "creditcard_standardization_summary.csv",
    index=False
)

# --------------------------------------------------
# 15. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - STANDARDIZATION SUMMARY")
print("=" * 100)

print("Records:", len(check))
print("Columns:", len(check.columns))
print("Time dtype:", check["Time"].dtype)
print("PCA dtype:", check["V1"].dtype)
print("Amount dtype:", check["Amount"].dtype)
print("Class dtype:", check["Class"].dtype)

print("Time fractional values:", time_fractional)
print("Amount values with more than 2 decimals:",
      amount_precision)

if all(value_checks.values()) and all(export_checks.values()):
    print("\nALL STANDARDIZATION CHECKS PASSED")
else:
    print("\nVALIDATION FAILED - REVIEW REQUIRED")

print("\nNo transaction records were removed.")
print("No fraud labels were changed.")
print("No PCA or Amount values were rounded.")

print("\n" + "=" * 100)
print("DATA TYPE AND FORMAT STANDARDIZATION COMPLETED")
print("=" * 100)

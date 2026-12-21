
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

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - INVALID VALUE INVESTIGATION")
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
# 2. DATA TYPE VALIDATION
# --------------------------------------------------

print("\n[2] DATA TYPE VALIDATION")

dtype_profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [
        str(df[col].dtype) for col in df.columns
    ],
    "Non_Numeric_Count": [
        int(pd.to_numeric(df[col], errors="coerce").isna().sum())
        - int(df[col].isna().sum())
        for col in df.columns
    ]
})

print(dtype_profile.to_string(index=False))

# --------------------------------------------------
# 3. NON-FINITE VALUE INVESTIGATION
# --------------------------------------------------

print("\n[3] NON-FINITE VALUE INVESTIGATION")

numeric_df = df.select_dtypes(include=["number"])

nonfinite_audit = []

for col in numeric_df.columns:

    values = numeric_df[col].to_numpy(dtype=float)

    nan_count = int(np.isnan(values).sum())
    positive_inf = int(np.isposinf(values).sum())
    negative_inf = int(np.isneginf(values).sum())

    nonfinite_audit.append({
        "Column": col,
        "NaN_Count": nan_count,
        "Positive_Infinity_Count": positive_inf,
        "Negative_Infinity_Count": negative_inf,
        "Total_Non_Finite": (
            nan_count + positive_inf + negative_inf
        )
    })

nonfinite_df = pd.DataFrame(nonfinite_audit)

print(nonfinite_df.to_string(index=False))

print(
    "Total non-finite values:",
    int(nonfinite_df["Total_Non_Finite"].sum())
)

# --------------------------------------------------
# 4. TIME DOMAIN VALIDATION
# --------------------------------------------------

print("\n[4] TIME DOMAIN VALIDATION")

if "Time" not in df.columns:
    raise ValueError("Time column not found.")

time_negative = int((df["Time"] < 0).sum())
time_zero = int((df["Time"] == 0).sum())

time_profile = {
    "Minimum": float(df["Time"].min()),
    "Maximum": float(df["Time"].max()),
    "Negative_Count": time_negative,
    "Zero_Count": time_zero,
    "Missing_Count": int(df["Time"].isna().sum())
}

print(time_profile)

# --------------------------------------------------
# 5. AMOUNT DOMAIN VALIDATION
# --------------------------------------------------

print("\n[5] AMOUNT DOMAIN VALIDATION")

if "Amount" not in df.columns:
    raise ValueError("Amount column not found.")

amount_negative = int((df["Amount"] < 0).sum())
amount_zero = int((df["Amount"] == 0).sum())

amount_profile = {
    "Minimum": float(df["Amount"].min()),
    "Maximum": float(df["Amount"].max()),
    "Negative_Count": amount_negative,
    "Zero_Count": amount_zero,
    "Missing_Count": int(df["Amount"].isna().sum())
}

print(amount_profile)

# --------------------------------------------------
# 6. FRAUD TARGET VALIDATION
# --------------------------------------------------

print("\n[6] FRAUD TARGET VALIDATION")

if "Class" not in df.columns:
    raise ValueError("Class column not found.")

valid_target_values = [0, 1]

invalid_target_mask = ~df["Class"].isin(
    valid_target_values
)

target_audit = pd.DataFrame({
    "Class_Value": sorted(
        df["Class"].dropna().unique().tolist()
    ),
    "Description": [
        "Legitimate" if value == 0 else "Fraud"
        for value in sorted(df["Class"].dropna().unique())
    ],
    "Record_Count": [
        int((df["Class"] == value).sum())
        for value in sorted(df["Class"].dropna().unique())
    ]
})

print("Invalid target values:", int(invalid_target_mask.sum()))
print(target_audit.to_string(index=False))

# --------------------------------------------------
# 7. PCA FEATURE RANGE INVESTIGATION
# --------------------------------------------------

print("\n[7] PCA FEATURE RANGE INVESTIGATION")

pca_columns = [
    col for col in df.columns
    if col.startswith("V") and col[1:].isdigit()
]

pca_range_audit = []

for col in pca_columns:

    pca_range_audit.append({
        "Column": col,
        "Minimum": float(df[col].min()),
        "Maximum": float(df[col].max()),
        "Negative_Count": int((df[col] < 0).sum()),
        "Zero_Count": int((df[col] == 0).sum()),
        "Positive_Count": int((df[col] > 0).sum()),
        "Missing_Count": int(df[col].isna().sum())
    })

pca_range_df = pd.DataFrame(pca_range_audit)

print(pca_range_df.to_string(index=False))

print(
    "Total PCA negative values:",
    int(pca_range_df["Negative_Count"].sum())
)

print(
    "Decision: Negative PCA scores are not automatically invalid."
)

# --------------------------------------------------
# 8. STATISTICAL OUTLIER SCREENING
# --------------------------------------------------

print("\n[8] STATISTICAL OUTLIER SCREENING")

# IQR is used only to identify observations for review.
# It is NOT used as an automatic deletion rule.

outlier_columns = ["Time", "Amount"] + pca_columns

outlier_audit = []

for col in outlier_columns:

    series = df[col].dropna()

    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))

    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    lower_count = int((series < lower_bound).sum())
    upper_count = int((series > upper_bound).sum())

    outlier_audit.append({
        "Column": col,
        "Q1": q1,
        "Q3": q3,
        "IQR": iqr,
        "Lower_Bound": lower_bound,
        "Upper_Bound": upper_bound,
        "Lower_Outlier_Count": lower_count,
        "Upper_Outlier_Count": upper_count,
        "Total_IQR_Outliers": lower_count + upper_count,
        "Treatment": "Review only - no automatic removal"
    })

outlier_df = pd.DataFrame(outlier_audit)

print(outlier_df.to_string(index=False))

# --------------------------------------------------
# 9. AMOUNT OUTLIER ANALYSIS BY FRAUD CLASS
# --------------------------------------------------

print("\n[9] AMOUNT OUTLIER ANALYSIS BY FRAUD CLASS")

amount_class_audit = []

for class_value in sorted(df["Class"].dropna().unique()):

    subset = df.loc[
        df["Class"] == class_value, "Amount"
    ].dropna()

    q1 = float(subset.quantile(0.25))
    q3 = float(subset.quantile(0.75))

    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    amount_class_audit.append({
        "Class": int(class_value),
        "Records": len(subset),
        "Median_Amount": float(subset.median()),
        "Q1": q1,
        "Q3": q3,
        "Lower_Bound": lower,
        "Upper_Bound": upper,
        "IQR_Outlier_Count": int(
            ((subset < lower) | (subset > upper)).sum()
        )
    })

amount_class_df = pd.DataFrame(amount_class_audit)

print(amount_class_df.to_string(index=False))

# --------------------------------------------------
# 10. DUPLICATE AND STRUCTURAL RECHECK
# --------------------------------------------------

print("\n[10] STRUCTURAL VALIDATION")

remaining_duplicates = int(df.duplicated().sum())

missing_cells = int(df.isna().sum().sum())

print("Remaining exact duplicates:", remaining_duplicates)
print("Missing cells:", missing_cells)
print("Total records:", len(df))
print("Total columns:", len(df.columns))

# --------------------------------------------------
# 11. CONSOLIDATED INVALID VALUE AUDIT
# --------------------------------------------------

print("\n[11] CONSOLIDATED INVALID VALUE AUDIT")

domain_audit = pd.DataFrame([
    {
        "Column": "Time",
        "Rule": "Value must be non-negative",
        "Invalid_Count": time_negative,
        "Decision": "Investigate negative values"
    },
    {
        "Column": "Amount",
        "Rule": "Value must be non-negative",
        "Invalid_Count": amount_negative,
        "Decision": "Investigate negative values"
    },
    {
        "Column": "Class",
        "Rule": "Only 0 or 1 permitted",
        "Invalid_Count": int(invalid_target_mask.sum()),
        "Decision": "Investigate invalid labels"
    },
    {
        "Column": "All numeric columns",
        "Rule": "No infinite values",
        "Invalid_Count": int(
            np.isinf(numeric_df.to_numpy(dtype=float)).sum()
        ),
        "Decision": "Investigate non-finite values"
    }
])

print(domain_audit.to_string(index=False))

# --------------------------------------------------
# 12. EXPORT REPORTS
# --------------------------------------------------

print("\n[12] EXPORT INVESTIGATION REPORTS")

dtype_profile.to_csv(
    REPORTS / "creditcard_invalid_datatype_audit.csv",
    index=False
)

nonfinite_df.to_csv(
    REPORTS / "creditcard_nonfinite_value_audit.csv",
    index=False
)

pca_range_df.to_csv(
    REPORTS / "creditcard_pca_range_audit.csv",
    index=False
)

outlier_df.to_csv(
    REPORTS / "creditcard_iqr_outlier_audit.csv",
    index=False
)

amount_class_df.to_csv(
    REPORTS / "creditcard_amount_outlier_by_class.csv",
    index=False
)

target_audit.to_csv(
    REPORTS / "creditcard_invalid_target_audit.csv",
    index=False
)

domain_audit.to_csv(
    REPORTS / "creditcard_domain_rule_audit.csv",
    index=False
)

summary = pd.DataFrame([{
    "Records": original_rows,
    "Columns": original_columns,
    "Negative_Time": time_negative,
    "Negative_Amount": amount_negative,
    "Invalid_Target_Labels": int(invalid_target_mask.sum()),
    "Non_Finite_Values": int(
        nonfinite_df["Total_Non_Finite"].sum()
    ),
    "Remaining_Duplicates": remaining_duplicates,
    "Missing_Cells": missing_cells,
    "Total_IQR_Outlier_Count_Across_Columns":
        int(outlier_df["Total_IQR_Outliers"].sum())
}])

summary.to_csv(
    REPORTS / "creditcard_invalid_value_summary.csv",
    index=False
)

# --------------------------------------------------
# 13. FINAL INVESTIGATION SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - INVALID VALUE INVESTIGATION SUMMARY")
print("=" * 100)

print("Records:", original_rows)
print("Columns:", original_columns)
print("Negative Time:", time_negative)
print("Negative Amount:", amount_negative)
print("Invalid fraud labels:", int(invalid_target_mask.sum()))
print(
    "Non-finite values:",
    int(nonfinite_df["Total_Non_Finite"].sum())
)
print("Remaining duplicates:", remaining_duplicates)
print("Missing cells:", missing_cells)
print(
    "Total IQR outlier flags across columns:",
    int(outlier_df["Total_IQR_Outliers"].sum())
)

print("\nNo records have been modified or removed.")
print("IQR outliers are review candidates, not confirmed errors.")
print("PCA negative values have not been classified as invalid.")

print("\n" + "=" * 100)
print("INVALID VALUE INVESTIGATION COMPLETED")
print("=" * 100)

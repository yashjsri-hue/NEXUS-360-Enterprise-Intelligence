
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING MISSING VALUE INVESTIGATION
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "01_Raw_Data" / "Marketing"
    / "bank-full.csv"
)

WORKING = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

WORKING.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("BANK MARKETING - MISSING VALUE INVESTIGATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD DATASET
# ------------------------------------------------------------

df = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] INPUT DATASET")
print("Records:", original_rows)
print("Columns:", original_columns)

# ------------------------------------------------------------
# 2. ACTUAL NULL VALUE INVESTIGATION
# ------------------------------------------------------------

print("\n[2] ACTUAL NULL VALUE INVESTIGATION")

null_profile = pd.DataFrame({
    "Column": df.columns,
    "Null_Count": [
        int(df[col].isna().sum())
        for col in df.columns
    ],
    "Non_Null_Count": [
        int(df[col].notna().sum())
        for col in df.columns
    ],
    "Null_Percentage": [
        round(df[col].isna().mean() * 100, 4)
        for col in df.columns
    ]
})

total_nulls = int(df.isna().sum().sum())

print("Total null cells:", total_nulls)
print("Columns containing nulls:",
      int((df.isna().sum() > 0).sum()))

print(null_profile.to_string(index=False))

null_profile.to_csv(
    REPORTS / "bank_marketing_missing_detail_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 3. BLANK AND WHITESPACE INVESTIGATION
# ------------------------------------------------------------

print("\n[3] BLANK AND WHITESPACE INVESTIGATION")

text_columns = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

blank_rows = []

for col in text_columns:

    text_values = df[col].astype("string")

    blank_count = int(
        (text_values.str.len() == 0).sum()
    )

    whitespace_count = int(
        (
            text_values.notna()
            & (text_values.str.strip().str.len() == 0)
            & (text_values.str.len() > 0)
        ).sum()
    )

    blank_rows.append({
        "Column": col,
        "Blank_String_Count": blank_count,
        "Whitespace_Only_Count": whitespace_count
    })

    if blank_count > 0 or whitespace_count > 0:

        print(
            col,
            "| Blank:", blank_count,
            "| Whitespace only:", whitespace_count
        )

blank_profile = pd.DataFrame(blank_rows)

print("Total blank strings:",
      int(blank_profile["Blank_String_Count"].sum()))

print("Total whitespace-only strings:",
      int(blank_profile["Whitespace_Only_Count"].sum()))

blank_profile.to_csv(
    REPORTS / "bank_marketing_blank_string_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 4. UNKNOWN CATEGORY INVESTIGATION
# ------------------------------------------------------------

print("\n[4] UNKNOWN CATEGORY INVESTIGATION")

unknown_rows = []

for col in text_columns:

    normalized = (
        df[col]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    unknown_mask = normalized == "unknown"

    unknown_count = int(unknown_mask.sum())

    if unknown_count > 0:

        print("\nColumn:", col)
        print("Unknown count:", unknown_count)
        print(
            "Unknown percentage:",
            round(unknown_count / len(df) * 100, 4)
        )

        print("Target distribution among unknown values:")

        if "y" in df.columns:

            print(
                df.loc[unknown_mask, "y"]
                .value_counts(dropna=False)
                .to_string()
            )

        unknown_rows.append({
            "Column": col,
            "Unknown_Count": unknown_count,
            "Unknown_Percentage": round(
                unknown_count / len(df) * 100, 4
            )
        })

unknown_profile = pd.DataFrame(
    unknown_rows,
    columns=[
        "Column",
        "Unknown_Count",
        "Unknown_Percentage"
    ]
)

unknown_profile.to_csv(
    REPORTS / "bank_marketing_unknown_detail_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 5. TARGET VARIABLE MISSING AND INVALID AUDIT
# ------------------------------------------------------------

print("\n[5] TARGET VARIABLE AUDIT")

if "y" not in df.columns:
    raise ValueError("Target column y not found.")

target_nulls = int(df["y"].isna().sum())

target_values = (
    df["y"]
    .dropna()
    .astype(str)
    .str.strip()
    .str.lower()
)

valid_target_labels = {"yes", "no"}

invalid_target_mask = ~target_values.isin(
    valid_target_labels
)

invalid_target_count = int(invalid_target_mask.sum())

print("Target nulls:", target_nulls)
print("Target invalid labels:", invalid_target_count)
print("Target distribution:")
print(df["y"].value_counts(dropna=False).to_string())

target_audit = pd.DataFrame([{
    "Target_Column": "y",
    "Missing_Count": target_nulls,
    "Invalid_Label_Count": invalid_target_count,
    "Yes_Count": int((target_values == "yes").sum()),
    "No_Count": int((target_values == "no").sum())
}])

target_audit.to_csv(
    REPORTS / "bank_marketing_target_missing_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 6. SENTINEL AND SPECIAL VALUE INVESTIGATION
# ------------------------------------------------------------

print("\n[6] SENTINEL AND SPECIAL VALUE INVESTIGATION")

special_values = {
    "pdays": [-1],
    "previous": [0],
    "balance": [0],
    "duration": [0]
}

sentinel_rows = []

for col, values in special_values.items():

    if col not in df.columns:
        continue

    for value in values:

        count = int((df[col] == value).sum())

        sentinel_rows.append({
            "Column": col,
            "Candidate_Value": value,
            "Count": count,
            "Percentage": round(
                count / len(df) * 100, 4
            ),
            "Interpretation": (
                "Never previously contacted"
                if col == "pdays" and value == -1
                else "Valid zero or business-specific value; investigate context"
            )
        })

        print(
            col,
            "| Value:", value,
            "| Count:", count,
            "| Percentage:",
            round(count / len(df) * 100, 4), "%"
        )

sentinel_profile = pd.DataFrame(sentinel_rows)

sentinel_profile.to_csv(
    REPORTS / "bank_marketing_sentinel_value_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 7. NEGATIVE BALANCE INVESTIGATION
# ------------------------------------------------------------

print("\n[7] NEGATIVE BALANCE INVESTIGATION")

negative_balance_count = int(
    (df["balance"] < 0).sum()
)

zero_balance_count = int(
    (df["balance"] == 0).sum()
)

print("Negative balance records:", negative_balance_count)
print("Zero balance records:", zero_balance_count)

print("Negative balance range:")

if negative_balance_count > 0:

    print(
        "Minimum:",
        df.loc[df["balance"] < 0, "balance"].min()
    )

    print(
        "Maximum:",
        df.loc[df["balance"] < 0, "balance"].max()
    )

balance_audit = pd.DataFrame([{
    "Negative_Balance_Count": negative_balance_count,
    "Zero_Balance_Count": zero_balance_count,
    "Minimum_Negative_Balance": (
        df.loc[df["balance"] < 0, "balance"].min()
        if negative_balance_count > 0 else np.nan
    ),
    "Maximum_Negative_Balance": (
        df.loc[df["balance"] < 0, "balance"].max()
        if negative_balance_count > 0 else np.nan
    )
}])

balance_audit.to_csv(
    REPORTS / "bank_marketing_balance_missing_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 8. UNKNOWN VALUE RELATIONSHIP WITH TARGET
# ------------------------------------------------------------

print("\n[8] UNKNOWN VALUE AND TARGET RELATIONSHIP")

unknown_target_rows = []

for col in text_columns:

    normalized = (
        df[col]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    unknown_mask = normalized == "unknown"

    if unknown_mask.sum() > 0:

        for target, count in (
            df.loc[unknown_mask, "y"]
            .value_counts(dropna=False)
            .items()
        ):

            unknown_target_rows.append({
                "Column": col,
                "Category": "unknown",
                "Target": target,
                "Count": int(count),
                "Percentage_Within_Unknown": round(
                    count / unknown_mask.sum() * 100, 4
                )
            })

unknown_target_profile = pd.DataFrame(
    unknown_target_rows
)

unknown_target_profile.to_csv(
    REPORTS / "bank_marketing_unknown_target_relationship.csv",
    index=False
)

# ------------------------------------------------------------
# 9. MISSING VALUE TREATMENT DECISION
# ------------------------------------------------------------

print("\n[9] MISSING VALUE TREATMENT DECISION")

blank_total = int(
    blank_profile["Blank_String_Count"].sum()
)

whitespace_total = int(
    blank_profile["Whitespace_Only_Count"].sum()
)

unknown_total = int(
    unknown_profile["Unknown_Count"].sum()
)

if total_nulls == 0 and blank_total == 0 and whitespace_total == 0:

    print("No actual missing, blank or whitespace-only values.")
    print("No imputation required.")
    print("Unknown categories will be preserved.")
    print("Special values will be preserved.")
    print("No records will be removed.")

else:

    print("Potential missing representations detected.")
    print("Treatment requires review before modification.")

# ------------------------------------------------------------
# 10. CREATE MISSING-TREATED WORKING DATASET
# ------------------------------------------------------------

print("\n[10] MISSING VALUE TREATMENT")

treated = df.copy()

# No imputation or deletion is performed at this stage.
# Preserve unknown, pdays = -1, negative balances and zero values.

treated["Missing_Treatment_Status"] = (
    "No_Missing_Treatment_Required"
)

print("Rows retained:", len(treated))
print("Columns after audit flag:", len(treated.columns))
print("Original columns retained:", list(df.columns) == list(treated.columns[:-1]))

# ------------------------------------------------------------
# 11. EXPORT WORKING DATASET
# ------------------------------------------------------------

print("\n[11] EXPORT WORKING DATASET")

OUTPUT = (
    WORKING / "bank_marketing_missing_treated.csv"
)

treated.to_csv(
    OUTPUT,
    sep=";",
    index=False
)

print("Output:", OUTPUT)

# ------------------------------------------------------------
# 12. RE-READ EXPORT VALIDATION
# ------------------------------------------------------------

print("\n[12] EXPORT VALIDATION")

check = pd.read_csv(
    OUTPUT,
    sep=";",
    low_memory=False
)

export_checks = {
    "Same record count":
        len(check) == original_rows,

    "Expected original columns retained":
        list(check.columns[:-1]) == list(df.columns),

    "Treatment status column exists":
        "Missing_Treatment_Status" in check.columns,

    "No missing original values":
        int(check[df.columns].isna().sum().sum()) == 0,

    "No missing treatment flags":
        int(check["Missing_Treatment_Status"].isna().sum()) == 0,

    "Original target distribution preserved":
        check["y"].value_counts().sort_index().equals(
            df["y"].value_counts().sort_index()
        ),

    "Unknown category counts preserved":
        all(
            (
                check[col]
                .astype("string")
                .str.strip()
                .str.lower() == "unknown"
            ).sum()
            ==
            (
                df[col]
                .astype("string")
                .str.strip()
                .str.lower() == "unknown"
            ).sum()
            for col in text_columns
        ),

    "pdays minus one count preserved":
        int((check["pdays"] == -1).sum())
        == int((df["pdays"] == -1).sum()),

    "Negative balance count preserved":
        int((check["balance"] < 0).sum())
        == negative_balance_count
}

for name, passed in export_checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

if not all(export_checks.values()):
    raise ValueError(
        "Export validation failed. Review before proceeding."
    )

# ------------------------------------------------------------
# 13. TREATMENT SUMMARY
# ------------------------------------------------------------

print("\n[13] FINAL TREATMENT SUMMARY")

summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check),
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Actual_Null_Cells": total_nulls,
    "Blank_Strings": blank_total,
    "Whitespace_Only_Values": whitespace_total,
    "Unknown_Category_Values": unknown_total,
    "Negative_Balances_Retained": negative_balance_count,
    "Pdays_Minus_One_Retained": int(
        (check["pdays"] == -1).sum()
    ),
    "Records_Removed": original_rows - len(check),
    "Values_Imputed": 0,
    "Validation": "PASSED"
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_missing_treatment_summary.csv",
    index=False
)

print("\n" + "=" * 100)
print("BANK MARKETING MISSING VALUE INVESTIGATION COMPLETED")
print("=" * 100)

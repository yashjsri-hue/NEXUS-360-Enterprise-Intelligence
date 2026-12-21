
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "01_Raw_Data" / "Finance"
    / "creditcard.csv"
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
print("CREDIT CARD FRAUD - MISSING VALUE INVESTIGATION")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD ORIGINAL DATASET
# --------------------------------------------------

df = pd.read_csv(INPUT, low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] DATASET OVERVIEW")
print("Rows:", original_rows)
print("Columns:", original_columns)

# --------------------------------------------------
# 2. NULL AND NAN INVESTIGATION
# --------------------------------------------------

print("\n[2] NULL AND NAN INVESTIGATION")

missing_profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Null_Count": [
        int(df[col].isna().sum()) for col in df.columns
    ],
    "Missing_Percentage": [
        round(df[col].isna().mean() * 100, 6)
        for col in df.columns
    ]
})

print(
    "Total missing cells:",
    int(df.isna().sum().sum())
)

print(
    "Columns with missing values:",
    int((missing_profile["Null_Count"] > 0).sum())
)

print(missing_profile.to_string(index=False))

# --------------------------------------------------
# 3. BLANK STRING AND WHITESPACE INVESTIGATION
# --------------------------------------------------

print("\n[3] BLANK STRING AND WHITESPACE INVESTIGATION")

text_columns = df.select_dtypes(
    include=["object", "string"]
).columns.tolist()

blank_audit = []

if not text_columns:
    print("No text columns found.")
else:
    for col in text_columns:

        series = df[col].dropna().astype(str)

        blank_count = int(
            series.str.strip().eq("").sum()
        )

        whitespace_count = int(
            series.str.contains(
                r"^\s|\s$|\s{2,}",
                regex=True
            ).sum()
        )

        blank_audit.append({
            "Column": col,
            "Blank_String_Count": blank_count,
            "Whitespace_Affected_Count": whitespace_count
        })

        print(
            col,
            "| Blank strings:", blank_count,
            "| Whitespace issues:", whitespace_count
        )

blank_audit_df = pd.DataFrame(blank_audit)

# --------------------------------------------------
# 4. TARGET COLUMN INVESTIGATION
# --------------------------------------------------

print("\n[4] FRAUD TARGET MISSING VALUE INVESTIGATION")

if "Class" not in df.columns:
    raise ValueError("Class column not found.")

target_missing = int(df["Class"].isna().sum())

target_distribution = (
    df["Class"].value_counts(dropna=False)
    .rename_axis("Class")
    .reset_index(name="Record_Count")
)

invalid_target = int(
    (~df["Class"].isin([0, 1])).sum()
)

print("Missing target values:", target_missing)
print("Invalid target values:", invalid_target)

print("\nTarget distribution:")
print(target_distribution.to_string(index=False))

# --------------------------------------------------
# 5. SENTINEL VALUE INVESTIGATION
# --------------------------------------------------

print("\n[5] POTENTIAL SENTINEL VALUE INVESTIGATION")

# These are screening values only.
# A value is not classified as missing without evidence.

numeric_columns = df.select_dtypes(
    include=["number"]
).columns.tolist()

sentinel_candidates = [-999, -9999, 999, 9999]

sentinel_audit = []

for col in numeric_columns:

    series = df[col]

    for candidate in sentinel_candidates:

        count = int(series.eq(candidate).sum())

        if count > 0:

            sentinel_audit.append({
                "Column": col,
                "Candidate_Value": candidate,
                "Record_Count": count,
                "Decision": "Requires investigation"
            })

if sentinel_audit:
    sentinel_df = pd.DataFrame(sentinel_audit)
    print(sentinel_df.to_string(index=False))
else:
    sentinel_df = pd.DataFrame(columns=[
        "Column",
        "Candidate_Value",
        "Record_Count",
        "Decision"
    ])
    print("No candidate sentinel values detected.")

# --------------------------------------------------
# 6. ZERO VALUE INVESTIGATION
# --------------------------------------------------

print("\n[6] ZERO VALUE INVESTIGATION")

zero_audit = []

for col in ["Time", "Amount"]:

    if col not in df.columns:
        continue

    count = int(df[col].eq(0).sum())

    zero_audit.append({
        "Column": col,
        "Zero_Count": count,
        "Zero_Percentage": round(
            count / len(df) * 100, 6
        ),
        "Decision": "Retain pending business validation"
    })

    print(
        col,
        "| Zero values:", count,
        "| Percentage:",
        round(count / len(df) * 100, 6)
    )

# Class-wise zero amount investigation

if "Amount" in df.columns:

    zero_amount_by_class = (
        df[df["Amount"].eq(0)]
        .groupby("Class")
        .size()
        .reset_index(name="Zero_Amount_Count")
    )

    print("\nZero amount transactions by class:")

    if len(zero_amount_by_class):
        print(zero_amount_by_class.to_string(index=False))
    else:
        print("No zero amount transactions.")

else:
    zero_amount_by_class = pd.DataFrame()

# --------------------------------------------------
# 7. COLUMN COMPLETENESS SUMMARY
# --------------------------------------------------

print("\n[7] COLUMN COMPLETENESS SUMMARY")

completeness = pd.DataFrame({
    "Column": df.columns,
    "Total_Records": len(df),
    "Non_Missing_Records": [
        int(df[col].notna().sum()) for col in df.columns
    ],
    "Missing_Records": [
        int(df[col].isna().sum()) for col in df.columns
    ],
    "Completeness_Percentage": [
        round(df[col].notna().mean() * 100, 6)
        for col in df.columns
    ]
})

print(completeness.to_string(index=False))

# --------------------------------------------------
# 8. MISSING VALUE TREATMENT DECISION
# --------------------------------------------------

print("\n[8] MISSING VALUE TREATMENT DECISION")

total_missing = int(df.isna().sum().sum())
total_blank = (
    int(blank_audit_df["Blank_String_Count"].sum())
    if len(blank_audit_df) else 0
)

treatment_decision = []

for col in df.columns:

    null_count = int(df[col].isna().sum())

    treatment_decision.append({
        "Column": col,
        "Missing_Count": null_count,
        "Treatment_Decision": (
            "No_Treatment_Required"
            if null_count == 0
            else "Requires_Treatment"
        )
    })

treatment_df = pd.DataFrame(treatment_decision)

print("Total null values:", total_missing)
print("Total blank strings:", total_blank)

if total_missing == 0 and total_blank == 0:
    print("Decision: No missing-value treatment required.")
else:
    print("Decision: Further treatment investigation required.")

# --------------------------------------------------
# 9. EXPORT INVESTIGATION REPORTS
# --------------------------------------------------

missing_profile.to_csv(
    REPORTS / "creditcard_missing_detail_audit.csv",
    index=False
)

blank_audit_df.to_csv(
    REPORTS / "creditcard_blank_string_audit.csv",
    index=False
)

target_distribution.to_csv(
    REPORTS / "creditcard_target_missing_audit.csv",
    index=False
)

sentinel_df.to_csv(
    REPORTS / "creditcard_sentinel_value_audit.csv",
    index=False
)

pd.DataFrame(zero_audit).to_csv(
    REPORTS / "creditcard_zero_value_audit.csv",
    index=False
)

completeness.to_csv(
    REPORTS / "creditcard_column_completeness.csv",
    index=False
)

treatment_df.to_csv(
    REPORTS / "creditcard_missing_treatment_decision.csv",
    index=False
)

zero_amount_by_class.to_csv(
    REPORTS / "creditcard_zero_amount_by_class.csv",
    index=False
)

# --------------------------------------------------
# 10. TREATMENT AND WORKING DATASET EXPORT
# --------------------------------------------------

print("\n[10] MISSING VALUE TREATMENT")

# No imputation or row removal unless missing values
# have actually been confirmed and investigated.

treated_df = df.copy()

if total_missing == 0 and total_blank == 0:

    treated_df.to_csv(
        WORKING / "creditcard_missing_treated.csv",
        index=False
    )

    print("No imputation performed.")
    print("No rows removed.")
    print("Original values retained.")

else:
    print(
        "Working dataset not exported automatically. "
        "Review missing-value findings first."
    )

# --------------------------------------------------
# 11. EXPORT RE-READ VALIDATION
# --------------------------------------------------

if total_missing == 0 and total_blank == 0:

    print("\n[11] EXPORT RE-READ VALIDATION")

    check = pd.read_csv(
        WORKING / "creditcard_missing_treated.csv",
        low_memory=False
    )

    print("Original rows:", original_rows)
    print("Exported rows:", len(check))
    print("Original columns:", original_columns)
    print("Exported columns:", len(check.columns))
    print("Exported missing cells:", int(check.isna().sum().sum()))
    print("Exported exact duplicates:", int(check.duplicated().sum()))

    if (
        len(check) == original_rows
        and len(check.columns) == original_columns
        and int(check.isna().sum().sum()) == 0
    ):
        print("Export validation: PASSED")
    else:
        print("Export validation: REVIEW REQUIRED")

# --------------------------------------------------
# 12. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - MISSING VALUE INVESTIGATION SUMMARY")
print("=" * 100)

print("Original records:", original_rows)
print("Original columns:", original_columns)
print("Missing cells:", total_missing)
print("Blank strings:", total_blank)
print("Missing target values:", target_missing)
print("Invalid target values:", invalid_target)
print("Candidate sentinel entries:", len(sentinel_df))

print("No fraud labels were changed.")
print("No records were removed during investigation.")

print("\n" + "=" * 100)
print("MISSING VALUE INVESTIGATION COMPLETED")
print("=" * 100)

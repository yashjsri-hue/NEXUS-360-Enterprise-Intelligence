
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING DATA QUALITY PROFILING
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "01_Raw_Data" / "Marketing"
    / "bank-full.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - BANK MARKETING DATA QUALITY PROFILING")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD DATASET
# ------------------------------------------------------------

df = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

rows, columns = df.shape

print("\n[1] DATASET OVERVIEW")
print("Records:", rows)
print("Columns:", columns)
print("Memory Usage (MB):",
      round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2))

print("\nColumn Names:")
print(df.columns.tolist())

# ------------------------------------------------------------
# 2. SCHEMA AND DATA TYPE PROFILE
# ------------------------------------------------------------

print("\n[2] SCHEMA AND DATA TYPE PROFILE")

schema_profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Unique_Values": [df[col].nunique(dropna=True) for col in df.columns],
    "Missing_Count": [int(df[col].isna().sum()) for col in df.columns],
    "Missing_Percentage": [
        round(df[col].isna().mean() * 100, 4)
        for col in df.columns
    ]
})

print(schema_profile.to_string(index=False))

schema_profile.to_csv(
    REPORTS / "bank_marketing_column_profile.csv",
    index=False
)

print("\nTotal numeric columns:",
      len(df.select_dtypes(include=np.number).columns))

print("Total categorical columns:",
      len(df.select_dtypes(include=["object", "category"]).columns))

# ------------------------------------------------------------
# 3. MISSING VALUE PROFILE
# ------------------------------------------------------------

print("\n[3] MISSING VALUE INVESTIGATION")

missing_profile = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": [int(df[col].isna().sum()) for col in df.columns],
    "Non_Missing_Count": [int(df[col].notna().sum()) for col in df.columns],
    "Missing_Percentage": [
        round(df[col].isna().mean() * 100, 4)
        for col in df.columns
    ]
})

total_missing = int(df.isna().sum().sum())

print("Total Missing Cells:", total_missing)
print("Columns with Missing Values:",
      int((df.isna().sum() > 0).sum()))

print("\nMissing Value Details:")
print(
    missing_profile[
        missing_profile["Missing_Count"] > 0
    ].to_string(index=False)
    if total_missing > 0
    else "No missing values detected."
)

missing_profile.to_csv(
    REPORTS / "bank_marketing_missing_value_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 4. EXACT DUPLICATE INVESTIGATION
# ------------------------------------------------------------

print("\n[4] DUPLICATE INVESTIGATION")

exact_duplicates = int(df.duplicated().sum())

duplicate_group_sizes = (
    df.groupby(list(df.columns), dropna=False)
    .size()
    .reset_index(name="Group_Size")
)

duplicate_groups = duplicate_group_sizes[
    duplicate_group_sizes["Group_Size"] > 1
]

records_in_duplicate_groups = int(
    duplicate_groups["Group_Size"].sum()
)

excess_duplicate_records = int(
    (duplicate_groups["Group_Size"] - 1).sum()
)

print("Exact Duplicate Rows:", exact_duplicates)
print("Duplicate Groups:", len(duplicate_groups))
print("Records in Duplicate Groups:", records_in_duplicate_groups)
print("Excess Duplicate Records:", excess_duplicate_records)

duplicate_summary = pd.DataFrame([{
    "Original_Records": rows,
    "Exact_Duplicate_Rows": exact_duplicates,
    "Duplicate_Groups": len(duplicate_groups),
    "Records_In_Duplicate_Groups": records_in_duplicate_groups,
    "Excess_Duplicate_Records": excess_duplicate_records
}])

duplicate_summary.to_csv(
    REPORTS / "bank_marketing_duplicate_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 5. NUMERICAL COLUMN PROFILE
# ------------------------------------------------------------

print("\n[5] NUMERICAL COLUMN PROFILE")

numeric_columns = df.select_dtypes(
    include=np.number
).columns.tolist()

numeric_profile = df[numeric_columns].describe(
    percentiles=[0.01, 0.25, 0.50, 0.75, 0.99]
).T.reset_index()

numeric_profile.rename(
    columns={"index": "Column"},
    inplace=True
)

numeric_profile["Zero_Count"] = [
    int((df[col] == 0).sum())
    for col in numeric_columns
]

numeric_profile["Negative_Count"] = [
    int((df[col] < 0).sum())
    for col in numeric_columns
]

numeric_profile["Unique_Values"] = [
    int(df[col].nunique())
    for col in numeric_columns
]

print(numeric_profile.to_string(index=False))

numeric_profile.to_csv(
    REPORTS / "bank_marketing_numeric_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 6. CATEGORICAL COLUMN PROFILE
# ------------------------------------------------------------

print("\n[6] CATEGORICAL COLUMN PROFILE")

categorical_columns = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

categorical_rows = []

for col in categorical_columns:

    counts = df[col].value_counts(
        dropna=False
    )

    print(
        "\nColumn:", col,
        "| Unique values:", df[col].nunique(dropna=False)
    )

    print("Top 10 values:")
    print(counts.head(10).to_string())

    for value, count in counts.items():

        categorical_rows.append({
            "Column": col,
            "Category": str(value),
            "Count": int(count),
            "Percentage": round(count / len(df) * 100, 4)
        })

categorical_profile = pd.DataFrame(categorical_rows)

categorical_profile.to_csv(
    REPORTS / "bank_marketing_categorical_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 7. TARGET VARIABLE INVESTIGATION
# ------------------------------------------------------------

print("\n[7] TARGET VARIABLE INVESTIGATION")

if "y" not in df.columns:
    raise ValueError("Target column 'y' not found.")

target_counts = df["y"].value_counts(dropna=False)

target_distribution = pd.DataFrame({
    "Class": target_counts.index.astype(str),
    "Record_Count": target_counts.values,
    "Percentage": (
        target_counts.values / len(df) * 100
    ).round(4)
})

print(target_distribution.to_string(index=False))

print("\nTarget Missing Values:",
      int(df["y"].isna().sum()))

print("Target Unique Values:",
      df["y"].dropna().unique().tolist())

target_distribution.to_csv(
    REPORTS / "bank_marketing_target_distribution.csv",
    index=False
)

# ------------------------------------------------------------
# 8. UNKNOWN CATEGORY INVESTIGATION
# ------------------------------------------------------------

print("\n[8] UNKNOWN CATEGORY INVESTIGATION")

unknown_rows = []

for col in categorical_columns:

    unknown_count = int(
        (df[col].astype(str).str.strip().str.lower() == "unknown").sum()
    )

    unknown_percentage = round(
        unknown_count / len(df) * 100, 4
    )

    if unknown_count > 0:

        unknown_rows.append({
            "Column": col,
            "Unknown_Count": unknown_count,
            "Unknown_Percentage": unknown_percentage
        })

        print(
            col,
            "| Unknown:", unknown_count,
            "| Percentage:", unknown_percentage, "%"
        )

unknown_profile = pd.DataFrame(
    unknown_rows,
    columns=[
        "Column",
        "Unknown_Count",
        "Unknown_Percentage"
    ]
)

unknown_profile.to_csv(
    REPORTS / "bank_marketing_unknown_value_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 9. SPECIAL VALUE INVESTIGATION
# ------------------------------------------------------------

print("\n[9] SPECIAL VALUE INVESTIGATION")

special_rows = []

special_columns = [
    "age",
    "balance",
    "day",
    "duration",
    "campaign",
    "pdays",
    "previous"
]

for col in special_columns:

    if col in df.columns:

        special_rows.append({
            "Column": col,
            "Zero_Count": int((df[col] == 0).sum()),
            "Negative_Count": int((df[col] < 0).sum()),
            "Minimum": df[col].min(),
            "Maximum": df[col].max()
        })

special_profile = pd.DataFrame(special_rows)

print(special_profile.to_string(index=False))

special_profile.to_csv(
    REPORTS / "bank_marketing_special_value_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 10. PREVIOUS CONTACT INVESTIGATION
# ------------------------------------------------------------

print("\n[10] PREVIOUS CONTACT INVESTIGATION")

if "pdays" in df.columns:

    never_contacted = int((df["pdays"] == -1).sum())

    previously_contacted = int((df["pdays"] != -1).sum())

    print("pdays = -1 (Never previously contacted):",
          never_contacted)

    print("pdays != -1 (Previously contacted):",
          previously_contacted)

    print("Negative pdays other than -1:",
          int((df["pdays"] < -1).sum()))

    pdays_profile = pd.DataFrame([{
        "Never_Previously_Contacted": never_contacted,
        "Previously_Contacted": previously_contacted,
        "Negative_Values_Other_Than_Minus_One":
            int((df["pdays"] < -1).sum())
    }])

    pdays_profile.to_csv(
        REPORTS / "bank_marketing_pdays_profile.csv",
        index=False
    )

# ------------------------------------------------------------
# 11. DURATION AND DATA LEAKAGE INVESTIGATION
# ------------------------------------------------------------

print("\n[11] DURATION AND DATA LEAKAGE INVESTIGATION")

if "duration" in df.columns and "y" in df.columns:

    duration_by_target = (
        df.groupby("y")["duration"]
        .agg(["count", "mean", "median", "min", "max"])
        .reset_index()
    )

    print(duration_by_target.to_string(index=False))

    print(
        "\nIMPORTANT: Duration is known only after a call."
    )

    print(
        "It must be excluded from pre-call subscription prediction models."
    )

    duration_by_target.to_csv(
        REPORTS / "bank_marketing_duration_by_target.csv",
        index=False
    )

# ------------------------------------------------------------
# 12. CAMPAIGN CALENDAR PROFILE
# ------------------------------------------------------------

print("\n[12] CAMPAIGN CALENDAR PROFILE")

calendar_columns = [
    col for col in ["month", "day", "contact"]
    if col in df.columns
]

for col in calendar_columns:

    print("\n", col, "distribution:")

    print(
        df[col].value_counts(dropna=False).to_string()
    )

calendar_profile = []

for col in calendar_columns:

    counts = df[col].value_counts(dropna=False)

    for value, count in counts.items():

        calendar_profile.append({
            "Column": col,
            "Value": str(value),
            "Count": int(count),
            "Percentage": round(
                count / len(df) * 100, 4
            )
        })

pd.DataFrame(calendar_profile).to_csv(
    REPORTS / "bank_marketing_calendar_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 13. CORRELATION INVESTIGATION
# ------------------------------------------------------------

print("\n[13] NUMERICAL CORRELATION INVESTIGATION")

correlation = df[numeric_columns].corr(
    method="pearson"
)

correlation.to_csv(
    REPORTS / "bank_marketing_numeric_correlation.csv"
)

if "y" in df.columns:

    target_numeric = df["y"].map({
        "no": 0,
        "yes": 1
    })

    correlation_with_target = (
        df[numeric_columns]
        .corrwith(target_numeric)
        .dropna()
        .sort_values(
            key=lambda x: x.abs(),
            ascending=False
        )
        .reset_index()
    )

    correlation_with_target.columns = [
        "Feature",
        "Correlation_With_Subscription"
    ]

    print(
        correlation_with_target.to_string(index=False)
    )

    correlation_with_target.to_csv(
        REPORTS / "bank_marketing_target_correlation.csv",
        index=False
    )

# ------------------------------------------------------------
# 14. DATA QUALITY SUMMARY
# ------------------------------------------------------------

print("\n[14] DATA QUALITY SUMMARY")

summary = pd.DataFrame([{
    "Records": rows,
    "Columns": columns,
    "Memory_MB": round(
        df.memory_usage(deep=True).sum() / (1024 ** 2), 2
    ),
    "Missing_Cells": total_missing,
    "Columns_With_Missing": int(
        (df.isna().sum() > 0).sum()
    ),
    "Exact_Duplicates": exact_duplicates,
    "Numeric_Columns": len(numeric_columns),
    "Categorical_Columns": len(categorical_columns),
    "Unknown_Category_Columns": len(unknown_profile),
    "Target_Missing": int(df["y"].isna().sum()),
    "Target_Classes": int(df["y"].nunique(dropna=True))
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_quality_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 15. FINAL PROFILING STATUS
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("BANK MARKETING - PROFILING COMPLETED")
print("=" * 100)

print("Original records:", rows)
print("Original columns:", columns)
print("Missing cells:", total_missing)
print("Exact duplicates:", exact_duplicates)
print("Target column: y")
print("No cleaning or treatment was performed.")
print("Original dataset remains unchanged.")

print("\nReports saved in:")
print(REPORTS)

print("\n" + "=" * 100)

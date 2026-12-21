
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

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - CREDIT CARD FRAUD DATA QUALITY PROFILING")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(INPUT, low_memory=False)

print("\n[1] DATASET OVERVIEW")

print("Rows:", len(df))
print("Columns:", len(df.columns))

print(
    "Memory usage (MB):",
    round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2)
)

print("\nColumn names:")
print(df.columns.tolist())

# --------------------------------------------------
# 2. DATA TYPE INVENTORY
# --------------------------------------------------

print("\n[2] DATA TYPE INVENTORY")

dtype_summary = (
    df.dtypes.astype(str)
    .value_counts()
    .rename_axis("Data_Type")
    .reset_index(name="Column_Count")
)

print(dtype_summary.to_string(index=False))

column_profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Non_Missing_Count": [
        int(df[col].notna().sum()) for col in df.columns
    ],
    "Missing_Count": [
        int(df[col].isna().sum()) for col in df.columns
    ],
    "Unique_Count": [
        int(df[col].nunique(dropna=True)) for col in df.columns
    ]
})

# --------------------------------------------------
# 3. MISSING VALUE PROFILING
# --------------------------------------------------

print("\n[3] MISSING VALUE PROFILING")

missing_profile = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": [
        int(df[col].isna().sum()) for col in df.columns
    ],
    "Missing_Percentage": [
        round(df[col].isna().mean() * 100, 6)
        for col in df.columns
    ]
})

missing_profile = missing_profile.sort_values(
    "Missing_Count",
    ascending=False
)

print(
    "Total missing cells:",
    int(df.isna().sum().sum())
)

print(
    "Columns with missing values:",
    int((missing_profile["Missing_Count"] > 0).sum())
)

# --------------------------------------------------
# 4. DUPLICATE PROFILING
# --------------------------------------------------

print("\n[4] DUPLICATE PROFILING")

exact_duplicates = int(df.duplicated().sum())

print("Exact duplicate rows:", exact_duplicates)

duplicate_summary = pd.DataFrame([{
    "Total_Records": len(df),
    "Exact_Duplicate_Rows": exact_duplicates,
    "Unique_Rows": len(df) - exact_duplicates
}])

# --------------------------------------------------
# 5. TARGET VARIABLE PROFILING
# --------------------------------------------------

print("\n[5] FRAUD TARGET DISTRIBUTION")

if "Class" not in df.columns:
    raise ValueError("Target column 'Class' not found.")

class_counts = df["Class"].value_counts(dropna=False).sort_index()

class_distribution = (
    class_counts.rename_axis("Class")
    .reset_index(name="Record_Count")
)

class_distribution["Percentage"] = (
    class_distribution["Record_Count"]
    / len(df) * 100
).round(6)

print(class_distribution.to_string(index=False))

fraud_count = int((df["Class"] == 1).sum())
legitimate_count = int((df["Class"] == 0).sum())

print("\nLegitimate transactions:", legitimate_count)
print("Fraud transactions:", fraud_count)

if fraud_count > 0:
    print(
        "Legitimate-to-fraud ratio:",
        round(legitimate_count / fraud_count, 2),
        ": 1"
    )

# --------------------------------------------------
# 6. NUMERIC COLUMN PROFILING
# --------------------------------------------------

print("\n[6] NUMERIC COLUMN PROFILING")

numeric_columns = df.select_dtypes(
    include=["number"]
).columns.tolist()

numeric_profile = []

for col in numeric_columns:

    series = df[col].dropna()

    numeric_profile.append({
        "Column": col,
        "Minimum": series.min() if len(series) else np.nan,
        "Maximum": series.max() if len(series) else np.nan,
        "Mean": series.mean() if len(series) else np.nan,
        "Median": series.median() if len(series) else np.nan,
        "Standard_Deviation": series.std() if len(series) else np.nan,
        "Zero_Count": int(series.eq(0).sum()),
        "Negative_Count": int(series.lt(0).sum()),
        "Unique_Count": int(series.nunique())
    })

numeric_profile_df = pd.DataFrame(numeric_profile)

print("Numeric columns:", len(numeric_columns))
print(numeric_profile_df.to_string(index=False))

# --------------------------------------------------
# 7. TIME AND AMOUNT INVESTIGATION
# --------------------------------------------------

print("\n[7] TIME AND AMOUNT INVESTIGATION")

for col in ["Time", "Amount"]:

    if col not in df.columns:
        continue

    series = df[col].dropna()

    print("\nColumn:", col)
    print("Minimum:", series.min())
    print("Maximum:", series.max())
    print("Mean:", round(series.mean(), 4))
    print("Median:", round(series.median(), 4))
    print("Zero values:", int(series.eq(0).sum()))
    print("Negative values:", int(series.lt(0).sum()))

if "Time" in df.columns:

    print("\nTime range in hours:")
    print("Start:", round(df["Time"].min() / 3600, 2))
    print("End:", round(df["Time"].max() / 3600, 2))

# --------------------------------------------------
# 8. CLASS-WISE AMOUNT PROFILING
# --------------------------------------------------

print("\n[8] CLASS-WISE TRANSACTION AMOUNT PROFILING")

if "Amount" in df.columns:

    amount_by_class = (
        df.groupby("Class")["Amount"]
        .agg(
            Transaction_Count="count",
            Mean_Amount="mean",
            Median_Amount="median",
            Minimum="min",
            Maximum="max",
            Standard_Deviation="std"
        )
        .reset_index()
    )

    print(amount_by_class.to_string(index=False))

else:
    amount_by_class = pd.DataFrame()

# --------------------------------------------------
# 9. PCA FEATURE PROFILING
# --------------------------------------------------

print("\n[9] PCA FEATURE INVENTORY")

pca_columns = [
    col for col in df.columns
    if col.startswith("V") and col[1:].isdigit()
]

print("PCA feature count:", len(pca_columns))
print("PCA columns:", pca_columns)

pca_profile = []

for col in pca_columns:

    series = df[col].dropna()

    pca_profile.append({
        "Column": col,
        "Minimum": series.min(),
        "Maximum": series.max(),
        "Mean": series.mean(),
        "Standard_Deviation": series.std(),
        "Missing_Count": int(df[col].isna().sum()),
        "Unique_Count": int(series.nunique())
    })

pca_profile_df = pd.DataFrame(pca_profile)

# --------------------------------------------------
# 10. TARGET VALUE VALIDATION
# --------------------------------------------------

print("\n[10] TARGET VALUE VALIDATION")

target_values = sorted(
    df["Class"].dropna().unique().tolist()
)

print("Observed target values:", target_values)

invalid_target_count = int(
    (~df["Class"].isin([0, 1])).sum()
)

print("Invalid target values:", invalid_target_count)

print("Missing target values:", int(df["Class"].isna().sum()))

# --------------------------------------------------
# 11. INFINITE VALUE INVESTIGATION
# --------------------------------------------------

print("\n[11] INFINITE VALUE INVESTIGATION")

infinite_profile = []

for col in numeric_columns:

    count = int(
        np.isinf(df[col].dropna().to_numpy()).sum()
    )

    infinite_profile.append({
        "Column": col,
        "Infinite_Count": count
    })

infinite_profile_df = pd.DataFrame(infinite_profile)

print(
    "Total infinite numeric values:",
    int(infinite_profile_df["Infinite_Count"].sum())
)

# --------------------------------------------------
# 12. CORRELATION WITH TARGET
# --------------------------------------------------

print("\n[12] FEATURE CORRELATION WITH FRAUD TARGET")

correlation = (
    df[numeric_columns]
    .corr(numeric_only=True)["Class"]
    .drop("Class")
    .sort_values(
        key=lambda x: x.abs(),
        ascending=False
    )
)

correlation_df = correlation.reset_index()

correlation_df.columns = [
    "Feature",
    "Correlation_With_Class"
]

print(correlation_df.to_string(index=False))

# Correlation is exploratory, not proof of predictive importance.

# --------------------------------------------------
# 13. SAVE PROFILING REPORTS
# --------------------------------------------------

column_profile.to_csv(
    REPORTS / "creditcard_column_profile.csv",
    index=False
)

missing_profile.to_csv(
    REPORTS / "creditcard_missing_value_profile.csv",
    index=False
)

duplicate_summary.to_csv(
    REPORTS / "creditcard_duplicate_profile.csv",
    index=False
)

class_distribution.to_csv(
    REPORTS / "creditcard_class_distribution.csv",
    index=False
)

numeric_profile_df.to_csv(
    REPORTS / "creditcard_numeric_profile.csv",
    index=False
)

pca_profile_df.to_csv(
    REPORTS / "creditcard_pca_feature_profile.csv",
    index=False
)

infinite_profile_df.to_csv(
    REPORTS / "creditcard_infinite_value_profile.csv",
    index=False
)

correlation_df.to_csv(
    REPORTS / "creditcard_target_correlation.csv",
    index=False
)

amount_by_class.to_csv(
    REPORTS / "creditcard_amount_by_class.csv",
    index=False
)

print("\n[13] PROFILING REPORTS EXPORTED")

print("Report directory:", REPORTS)

# --------------------------------------------------
# 14. FINAL PROFILING SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - PROFILING SUMMARY")
print("=" * 100)

print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Exact duplicates:", exact_duplicates)
print("Missing cells:", int(df.isna().sum().sum()))
print("Numeric columns:", len(numeric_columns))
print("PCA features:", len(pca_columns))
print("Fraud records:", fraud_count)
print("Legitimate records:", legitimate_count)
print("Invalid target values:", invalid_target_count)
print(
    "Infinite numeric values:",
    int(infinite_profile_df["Infinite_Count"].sum())
)

print("\nNo original values were modified.")
print("No records were removed.")
print("No fraud labels were changed.")

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD DATA QUALITY PROFILING COMPLETED")
print("=" * 100)

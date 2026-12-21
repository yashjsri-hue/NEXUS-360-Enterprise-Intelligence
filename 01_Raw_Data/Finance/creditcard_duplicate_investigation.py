
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "creditcard_missing_treated.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

WORKING = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
)

REPORTS.mkdir(parents=True, exist_ok=True)
WORKING.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CREDIT CARD FRAUD - DUPLICATE IDENTIFICATION AND INVESTIGATION")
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
# 2. EXACT DUPLICATE INVESTIGATION
# --------------------------------------------------

print("\n[2] EXACT DUPLICATE INVESTIGATION")

exact_duplicate_mask = df.duplicated(keep=False)

duplicate_records = df.loc[exact_duplicate_mask].copy()

exact_duplicate_rows = int(
    df.duplicated(keep="first").sum()
)

records_in_duplicate_groups = len(duplicate_records)

unique_duplicate_groups = len(
    duplicate_records.drop_duplicates()
)

print("Records involved in duplicate groups:",
      records_in_duplicate_groups)

print("Unique duplicate groups:", unique_duplicate_groups)

print("Excess duplicate rows:", exact_duplicate_rows)

print("Records after hypothetical exact deduplication:",
      original_rows - exact_duplicate_rows)

# --------------------------------------------------
# 3. DUPLICATE GROUP SIZE DISTRIBUTION
# --------------------------------------------------

print("\n[3] DUPLICATE GROUP SIZE DISTRIBUTION")

duplicate_group_sizes = (
    duplicate_records
    .groupby(list(df.columns), dropna=False)
    .size()
    .reset_index(name="Group_Size")
)

group_size_distribution = (
    duplicate_group_sizes["Group_Size"]
    .value_counts()
    .sort_index()
    .reset_index()
)

group_size_distribution.columns = [
    "Duplicate_Group_Size",
    "Number_Of_Groups"
]

print(group_size_distribution.to_string(index=False))

print("Largest duplicate group:",
      int(duplicate_group_sizes["Group_Size"].max())
      if len(duplicate_group_sizes) else 0)

# --------------------------------------------------
# 4. FRAUD CLASS DISTRIBUTION IN DUPLICATE RECORDS
# --------------------------------------------------

print("\n[4] FRAUD CLASS DISTRIBUTION IN DUPLICATE RECORDS")

duplicate_class_distribution = (
    duplicate_records["Class"]
    .value_counts()
    .sort_index()
    .rename_axis("Class")
    .reset_index(name="Records_In_Duplicate_Groups")
)

print(duplicate_class_distribution.to_string(index=False))

duplicate_excess_class_distribution = (
    df.loc[df.duplicated(keep="first"), "Class"]
    .value_counts()
    .sort_index()
    .rename_axis("Class")
    .reset_index(name="Excess_Duplicate_Rows")
)

print("\nFraud labels among excess duplicate rows:")

if len(duplicate_excess_class_distribution):
    print(duplicate_excess_class_distribution.to_string(index=False))
else:
    print("No excess duplicate rows.")

# --------------------------------------------------
# 5. IDENTICAL FEATURES WITH CONFLICTING TARGET LABELS
# --------------------------------------------------

print("\n[5] IDENTICAL FEATURES WITH CONFLICTING TARGET LABELS")

feature_columns = [
    col for col in df.columns if col != "Class"
]

feature_duplicate_mask = df.duplicated(
    subset=feature_columns,
    keep=False
)

repeated_feature_records = df.loc[
    feature_duplicate_mask,
    feature_columns + ["Class"]
].copy()

if len(repeated_feature_records):

    feature_groups = (
        repeated_feature_records
        .groupby(feature_columns, dropna=False)
        .agg(
            Record_Count=("Class", "size"),
            Distinct_Class_Labels=("Class", "nunique"),
            Class_Values=(
                "Class",
                lambda x: ",".join(
                    map(str, sorted(x.unique()))
                )
            )
        )
        .reset_index()
    )

    conflicting_groups = feature_groups[
        feature_groups["Distinct_Class_Labels"] > 1
    ].copy()

    repeated_feature_groups = len(feature_groups)

    conflicting_group_count = len(conflicting_groups)

    conflicting_records = int(
        conflicting_groups["Record_Count"].sum()
    )

    print("Repeated predictor-pattern groups:",
          repeated_feature_groups)

    print("Groups with conflicting Class labels:",
          conflicting_group_count)

    print("Records in conflicting groups:",
          conflicting_records)

    if conflicting_group_count:
        print("\nConflicting target examples:")
        print(
            conflicting_groups[
                ["Record_Count", "Distinct_Class_Labels", "Class_Values"]
            ].head(20).to_string(index=False)
        )
    else:
        print("No conflicting fraud labels detected.")

else:
    feature_groups = pd.DataFrame()
    conflicting_groups = pd.DataFrame()
    repeated_feature_groups = 0
    conflicting_group_count = 0
    conflicting_records = 0

    print("No repeated predictor patterns detected.")

# --------------------------------------------------
# 6. DUPLICATE CLASS COMPOSITION BY GROUP
# --------------------------------------------------

print("\n[6] DUPLICATE GROUP CLASS COMPOSITION")

if len(duplicate_records):

    duplicate_group_class = (
        duplicate_records
        .groupby(list(df.columns), dropna=False)["Class"]
        .agg(
            Group_Size="size",
            Fraud_Label_Count="nunique"
        )
        .reset_index()
    )

    duplicate_group_class["Class"] = duplicate_group_class[
        "Class"
    ].astype(int)

    print("Duplicate groups with one consistent class label:",
          int((duplicate_group_class["Fraud_Label_Count"] == 1).sum()))

else:
    duplicate_group_class = pd.DataFrame()

    print("No duplicate groups.")

# --------------------------------------------------
# 7. DUPLICATE IMPACT SUMMARY
# --------------------------------------------------

print("\n[7] DUPLICATE IMPACT SUMMARY")

fraud_total = int((df["Class"] == 1).sum())
legitimate_total = int((df["Class"] == 0).sum())

fraud_duplicate_records = int(
    (duplicate_records["Class"] == 1).sum()
)

legitimate_duplicate_records = int(
    (duplicate_records["Class"] == 0).sum()
)

print("Total legitimate records:", legitimate_total)
print("Total fraud records:", fraud_total)

print("Legitimate records in duplicate groups:",
      legitimate_duplicate_records)

print("Fraud records in duplicate groups:",
      fraud_duplicate_records)

print(
    "Fraud records involved in duplicate groups (%):",
    round(
        fraud_duplicate_records / fraud_total * 100, 4
    ) if fraud_total else 0
)

# --------------------------------------------------
# 8. TREATMENT DECISION AUDIT
# --------------------------------------------------

print("\n[8] DUPLICATE TREATMENT DECISION")

if conflicting_group_count > 0:

    decision = "MANUAL_REVIEW_REQUIRED"

    explanation = (
        "Identical predictor patterns have conflicting fraud labels. "
        "Do not automatically remove records."
    )

elif exact_duplicate_rows > 0:

    decision = "EXACT_DUPLICATE_CANDIDATES_IDENTIFIED"

    explanation = (
        "Exact duplicates have been identified. "
        "Review class distribution and source context before removal."
    )

else:

    decision = "NO_DUPLICATE_REMOVAL_REQUIRED"

    explanation = "No exact duplicate records detected."

print("Decision:", decision)
print("Explanation:", explanation)

# --------------------------------------------------
# 9. EXPORT REPORTS
# --------------------------------------------------

duplicate_group_sizes.to_csv(
    REPORTS / "creditcard_duplicate_group_sizes.csv",
    index=False
)

group_size_distribution.to_csv(
    REPORTS / "creditcard_duplicate_group_distribution.csv",
    index=False
)

duplicate_class_distribution.to_csv(
    REPORTS / "creditcard_duplicate_class_distribution.csv",
    index=False
)

duplicate_excess_class_distribution.to_csv(
    REPORTS / "creditcard_duplicate_excess_class_distribution.csv",
    index=False
)

if len(feature_groups):
    feature_groups.to_csv(
        REPORTS / "creditcard_repeated_feature_groups.csv",
        index=False
    )

if len(conflicting_groups):
    conflicting_groups.to_csv(
        REPORTS / "creditcard_conflicting_fraud_labels.csv",
        index=False
    )

duplicate_impact = pd.DataFrame([{
    "Original_Records": original_rows,
    "Unique_Duplicate_Groups": unique_duplicate_groups,
    "Records_In_Duplicate_Groups": records_in_duplicate_groups,
    "Excess_Duplicate_Rows": exact_duplicate_rows,
    "Legitimate_Records_In_Duplicate_Groups":
        legitimate_duplicate_records,
    "Fraud_Records_In_Duplicate_Groups":
        fraud_duplicate_records,
    "Repeated_Feature_Groups": repeated_feature_groups,
    "Conflicting_Label_Groups": conflicting_group_count,
    "Treatment_Decision": decision
}])

duplicate_impact.to_csv(
    REPORTS / "creditcard_duplicate_impact_summary.csv",
    index=False
)

# --------------------------------------------------
# 10. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 100)
print("CREDIT CARD FRAUD - DUPLICATE INVESTIGATION SUMMARY")
print("=" * 100)

print("Original records:", original_rows)
print("Unique duplicate groups:", unique_duplicate_groups)
print("Records in duplicate groups:", records_in_duplicate_groups)
print("Excess duplicate rows:", exact_duplicate_rows)
print("Repeated predictor groups:", repeated_feature_groups)
print("Conflicting fraud label groups:", conflicting_group_count)
print("Treatment decision:", decision)

print("\nNo records have been removed.")
print("No fraud labels have been changed.")
print("Investigation reports exported.")

print("\n" + "=" * 100)
print("DUPLICATE INVESTIGATION COMPLETED")
print("=" * 100)

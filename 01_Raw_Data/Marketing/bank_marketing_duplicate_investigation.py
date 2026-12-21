
import pandas as pd
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING DUPLICATE INVESTIGATION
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
print("BANK MARKETING - DUPLICATE IDENTIFICATION AND TREATMENT")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD ORIGINAL DATASET
# ------------------------------------------------------------

df = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] DATASET OVERVIEW")
print("Records:", original_rows)
print("Columns:", original_columns)

# ------------------------------------------------------------
# 2. EXACT DUPLICATE ROW INVESTIGATION
# ------------------------------------------------------------

print("\n[2] EXACT DUPLICATE ROW INVESTIGATION")

duplicate_mask = df.duplicated(keep=False)

duplicate_group_mask = df.duplicated(keep="first")

duplicate_rows = int(duplicate_mask.sum())
excess_duplicate_rows = int(duplicate_group_mask.sum())
duplicate_groups = int(
    df.loc[duplicate_mask].drop_duplicates().shape[0]
)

unique_rows = original_rows - excess_duplicate_rows

print("Total records:", original_rows)
print("Rows belonging to duplicate groups:", duplicate_rows)
print("Unique duplicate groups:", duplicate_groups)
print("Excess duplicate records:", excess_duplicate_rows)
print("Records after exact deduplication:", unique_rows)

exact_duplicate_detail = df.loc[duplicate_mask].copy()

if not exact_duplicate_detail.empty:

    exact_duplicate_detail.to_csv(
        REPORTS / "bank_marketing_exact_duplicate_records.csv",
        sep=";",
        index=False
    )

exact_summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Rows_In_Duplicate_Groups": duplicate_rows,
    "Duplicate_Groups": duplicate_groups,
    "Excess_Duplicate_Records": excess_duplicate_rows,
    "Unique_Records": unique_rows
}])

exact_summary.to_csv(
    REPORTS / "bank_marketing_exact_duplicate_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 3. DUPLICATE FREQUENCY DISTRIBUTION
# ------------------------------------------------------------

print("\n[3] DUPLICATE FREQUENCY DISTRIBUTION")

row_hash = pd.util.hash_pandas_object(
    df,
    index=False
)

frequency = (
    row_hash.value_counts()
    .rename_axis("Row_Hash")
    .reset_index(name="Frequency")
)

duplicate_frequency = frequency[
    frequency["Frequency"] > 1
].copy()

print("Distinct repeated row patterns:",
      len(duplicate_frequency))

if len(duplicate_frequency) > 0:

    print("Highest duplicate frequency:",
          int(duplicate_frequency["Frequency"].max()))

    print("\nDuplicate frequency distribution:")
    print(
        duplicate_frequency["Frequency"]
        .value_counts()
        .sort_index()
        .to_string()
    )

duplicate_frequency.to_csv(
    REPORTS / "bank_marketing_duplicate_frequency.csv",
    index=False
)

# ------------------------------------------------------------
# 4. POTENTIAL BUSINESS-KEY INVESTIGATION
# ------------------------------------------------------------

print("\n[4] POTENTIAL BUSINESS-KEY INVESTIGATION")

candidate_keys = {
    "Customer_Profile": [
        "age", "job", "marital", "education",
        "default", "balance", "housing", "loan"
    ],

    "Customer_Profile_With_Contact": [
        "age", "job", "marital", "education",
        "default", "balance", "housing", "loan",
        "contact"
    ],

    "Customer_Profile_With_Campaign": [
        "age", "job", "marital", "education",
        "default", "balance", "housing", "loan",
        "contact", "day", "month", "campaign"
    ],

    "Campaign_Contact_Attributes": [
        "age", "job", "marital", "education",
        "default", "balance", "housing", "loan",
        "contact", "day", "month", "duration",
        "campaign", "pdays", "previous", "poutcome"
    ]
}

key_results = []

for key_name, columns in candidate_keys.items():

    duplicated = df.duplicated(
        subset=columns,
        keep=False
    )

    excess = df.duplicated(
        subset=columns,
        keep="first"
    )

    groups = int(
        df.loc[duplicated, columns]
        .drop_duplicates()
        .shape[0]
    )

    result = {
        "Candidate_Key": key_name,
        "Columns_Used": len(columns),
        "Rows_In_Repeated_Groups": int(duplicated.sum()),
        "Repeated_Groups": groups,
        "Excess_Records": int(excess.sum()),
        "Unique_Records_By_Key": original_rows - int(excess.sum())
    }

    key_results.append(result)

    print("\nCandidate:", key_name)
    print("Columns:", len(columns))
    print("Rows in repeated groups:", int(duplicated.sum()))
    print("Repeated groups:", groups)
    print("Excess records:", int(excess.sum()))

key_profile = pd.DataFrame(key_results)

key_profile.to_csv(
    REPORTS / "bank_marketing_candidate_key_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 5. CUSTOMER PROFILE REPETITION INVESTIGATION
# ------------------------------------------------------------

print("\n[5] CUSTOMER PROFILE REPETITION INVESTIGATION")

profile_columns = candidate_keys["Customer_Profile"]

profile_group_sizes = (
    df.groupby(
        profile_columns,
        dropna=False
    )
    .size()
    .reset_index(name="Record_Frequency")
)

repeated_profiles = profile_group_sizes[
    profile_group_sizes["Record_Frequency"] > 1
].copy()

print("Distinct demographic profiles:",
      len(profile_group_sizes))

print("Repeated demographic profiles:",
      len(repeated_profiles))

print("Records in repeated demographic profiles:",
      int(repeated_profiles["Record_Frequency"].sum()))

if not repeated_profiles.empty:

    print("Maximum profile repetition:",
          int(repeated_profiles["Record_Frequency"].max()))

repeated_profiles.to_csv(
    REPORTS / "bank_marketing_repeated_customer_profiles.csv",
    index=False
)

# ------------------------------------------------------------
# 6. REPEATED PROFILE AND TARGET INVESTIGATION
# ------------------------------------------------------------

print("\n[6] REPEATED PROFILE AND TARGET INVESTIGATION")

profile_target = (
    df.groupby(
        profile_columns + ["y"],
        dropna=False
    )
    .size()
    .reset_index(name="Record_Count")
)

profile_target.to_csv(
    REPORTS / "bank_marketing_profile_target_distribution.csv",
    index=False
)

# ------------------------------------------------------------
# 7. CAMPAIGN AND CONTACT REPETITION
# ------------------------------------------------------------

print("\n[7] CAMPAIGN AND CONTACT REPETITION")

print("Campaign value distribution:")
print(
    df["campaign"]
    .value_counts()
    .sort_index()
    .head(15)
    .to_string()
)

print("\nPrevious contact distribution:")
print(
    df["previous"]
    .value_counts()
    .sort_index()
    .head(15)
    .to_string()
)

print("\nCampaign records by target:")
print(
    pd.crosstab(
        df["campaign"],
        df["y"]
    ).head(15).to_string()
)

campaign_profile = (
    df.groupby("campaign")
    .agg(
        Record_Count=("campaign", "size"),
        Unique_Age_Count=("age", "nunique"),
        Unique_Balance_Count=("balance", "nunique"),
        Yes_Count=("y", lambda x: (x == "yes").sum()),
        No_Count=("y", lambda x: (x == "no").sum())
    )
    .reset_index()
)

campaign_profile.to_csv(
    REPORTS / "bank_marketing_campaign_repetition_profile.csv",
    index=False
)

# ------------------------------------------------------------
# 8. DUPLICATE TREATMENT DECISION
# ------------------------------------------------------------

print("\n[8] DUPLICATE TREATMENT DECISION")

if excess_duplicate_rows > 0:

    print("Exact duplicate records detected.")
    print("One copy of each exact duplicate row will be retained.")

else:

    print("No exact duplicate records detected.")
    print("No record removal required.")

print(
    "Repeated demographic profiles are not automatically duplicates."
)

print(
    "Candidate business-key repetitions are retained unless "
    "an authoritative unique identifier proves duplication."
)

# Remove only exact duplicates.
treated = df.drop_duplicates(
    keep="first"
).copy()

removed_records = original_rows - len(treated)

print("Records before treatment:", original_rows)
print("Records after treatment:", len(treated))
print("Records removed:", removed_records)

# ------------------------------------------------------------
# 9. EXPORT DUPLICATE-TREATED DATASET
# ------------------------------------------------------------

print("\n[9] EXPORT DUPLICATE-TREATED DATASET")

OUTPUT = (
    WORKING / "bank_marketing_duplicate_treated.csv"
)

treated.to_csv(
    OUTPUT,
    sep=";",
    index=False
)

print("Output:", OUTPUT)

# ------------------------------------------------------------
# 10. RE-IMPORT VALIDATION
# ------------------------------------------------------------

print("\n[10] EXPORT VALIDATION")

check = pd.read_csv(
    OUTPUT,
    sep=";",
    low_memory=False
)

checks = {
    "Expected original column count":
        len(check.columns) == original_columns,

    "Original column names preserved":
        list(check.columns) == list(df.columns),

    "Expected record count":
        len(check) == original_rows - removed_records,

    "No exact duplicate rows":
        not check.duplicated().any(),

    "Target distribution preserved except exact removals":
        check["y"].value_counts().sort_index().equals(
            treated["y"].value_counts().sort_index()
        ),

    "No missing values introduced":
        int(check.isna().sum().sum()) == 0,

    "All original column data types preserved":
        all(
            str(check[col].dtype) == str(treated[col].dtype)
            for col in df.columns
        )
}

for name, passed in checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

if not all(checks.values()):

    raise ValueError(
        "Duplicate treatment validation failed."
    )

# ------------------------------------------------------------
# 11. FINAL DUPLICATE TREATMENT SUMMARY
# ------------------------------------------------------------

print("\n[11] FINAL DUPLICATE TREATMENT SUMMARY")

summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check),
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Rows_In_Exact_Duplicate_Groups": duplicate_rows,
    "Exact_Duplicate_Groups": duplicate_groups,
    "Excess_Duplicate_Records": excess_duplicate_rows,
    "Records_Removed": removed_records,
    "Records_Retained": len(check),
    "Remaining_Exact_Duplicates": int(check.duplicated().sum()),
    "Validation": "PASSED"
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_duplicate_treatment_summary.csv",
    index=False
)

print("\n" + "=" * 100)
print("BANK MARKETING DUPLICATE INVESTIGATION COMPLETED")
print("=" * 100)

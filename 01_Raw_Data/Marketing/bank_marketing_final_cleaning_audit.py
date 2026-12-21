
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.6.1 - FINAL CLEANING DECISION AUDIT
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

RAW = (
    ROOT / "01_Raw_Data" / "Marketing"
    / "bank-full.csv"
)

STANDARDIZED = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "bank_marketing_standardized.csv"
)

MISSING_FILE = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "bank_marketing_missing_treated.csv"
)

DUPLICATE_FILE = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "bank_marketing_duplicate_treated.csv"
)

INVALID_FILE = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "bank_marketing_invalid_treated.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

FINAL_DIR = (
    ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
)

REPORTS.mkdir(parents=True, exist_ok=True)
FINAL_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - BANK MARKETING FINAL CLEANING DECISION AUDIT")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD DATASETS
# ------------------------------------------------------------

raw = pd.read_csv(
    RAW,
    sep=";",
    low_memory=False
)

df = pd.read_csv(
    STANDARDIZED,
    sep=";",
    low_memory=False
)

missing_df = pd.read_csv(
    MISSING_FILE,
    sep=";",
    low_memory=False
)

duplicate_df = pd.read_csv(
    DUPLICATE_FILE,
    sep=";",
    low_memory=False
)

invalid_df = pd.read_csv(
    INVALID_FILE,
    sep=";",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")

print("Original records:", len(raw))
print("Standardized records:", len(df))
print("Missing-treatment records:", len(missing_df))
print("Duplicate-treatment records:", len(duplicate_df))
print("Invalid-treatment records:", len(invalid_df))

print("Original columns:", len(raw.columns))
print("Standardized columns:", len(df.columns))
print("Invalid-treatment columns:", len(invalid_df.columns))

# ------------------------------------------------------------
# 2. RESTORE INTENDED DATA TYPES
# ------------------------------------------------------------

numeric_types = {
    "age": "int64",
    "balance": "int64",
    "day": "int8",
    "duration": "int64",
    "campaign": "int16",
    "pdays": "int16",
    "previous": "int16"
}

string_columns = [
    "job",
    "marital",
    "education"
]

category_columns = [
    "default",
    "housing",
    "loan",
    "contact",
    "poutcome",
    "y"
]

month_order = [
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec"
]

for col, dtype in numeric_types.items():
    df[col] = df[col].astype(dtype)

for col in string_columns:
    df[col] = df[col].astype("string")

for col in category_columns:
    df[col] = df[col].astype("category")

df["month"] = pd.Categorical(
    df["month"],
    categories=month_order,
    ordered=True
)

# ------------------------------------------------------------
# 3. ORIGINAL DATASET RECONCILIATION
# ------------------------------------------------------------

print("\n[2] RECORD RECONCILIATION")

reconciliation = {
    "Original records": len(raw),
    "Missing-treatment records": len(missing_df),
    "Duplicate-treatment records": len(duplicate_df),
    "Invalid-treatment records": len(invalid_df),
    "Standardized records": len(df)
}

for name, count in reconciliation.items():
    print(name, ":", count)

# ------------------------------------------------------------
# 4. MISSING VALUE AUDIT
# ------------------------------------------------------------

print("\n[3] MISSING VALUE AUDIT")

missing_count = int(df.isna().sum().sum())

blank_counts = {}

for col in string_columns:
    blank_counts[col] = int(
        df[col].astype("string").str.strip().eq("").sum()
    )

blank_count = sum(blank_counts.values())

print("Missing cells:", missing_count)
print("Blank string cells:", blank_count)

# Unknown is a valid recorded category, not a null value.

unknown_counts = {
    "job": int((df["job"] == "unknown").sum()),
    "education": int((df["education"] == "unknown").sum()),
    "contact": int((df["contact"] == "unknown").sum()),
    "poutcome": int((df["poutcome"] == "unknown").sum())
}

for col, count in unknown_counts.items():
    print("Unknown", col, ":", count)

# ------------------------------------------------------------
# 5. DUPLICATE AUDIT
# ------------------------------------------------------------

print("\n[4] DUPLICATE AUDIT")

duplicate_count = int(df.duplicated().sum())

print("Exact duplicate rows:", duplicate_count)

# ------------------------------------------------------------
# 6. NUMERIC DOMAIN AUDIT
# ------------------------------------------------------------

print("\n[5] NUMERIC DOMAIN AUDIT")

numeric_invalid = {
    "Age below 18 or above 95":
        int((~df["age"].between(18, 95)).sum()),

    "Day outside 1-31":
        int((~df["day"].between(1, 31)).sum()),

    "Negative duration":
        int((df["duration"] < 0).sum()),

    "Campaign below 1":
        int((df["campaign"] < 1).sum()),

    "Pdays below -1":
        int((df["pdays"] < -1).sum()),

    "Negative previous":
        int((df["previous"] < 0).sum())
}

for name, count in numeric_invalid.items():
    print(name, ":", count)

# Negative balance is not automatically invalid.
negative_balance = int((df["balance"] < 0).sum())

print("Negative balance records retained:", negative_balance)

# ------------------------------------------------------------
# 7. CATEGORICAL DOMAIN AUDIT
# ------------------------------------------------------------

print("\n[6] CATEGORICAL DOMAIN AUDIT")

allowed_categories = {
    "job": [
        "admin.", "blue-collar", "entrepreneur",
        "housemaid", "management", "retired",
        "self-employed", "services", "student",
        "technician", "unemployed", "unknown"
    ],

    "marital": [
        "divorced", "married", "single"
    ],

    "education": [
        "primary", "secondary", "tertiary", "unknown"
    ],

    "default": ["no", "yes"],
    "housing": ["no", "yes"],
    "loan": ["no", "yes"],

    "contact": [
        "cellular", "telephone", "unknown"
    ],

    "poutcome": [
        "failure", "other", "success", "unknown"
    ],

    "y": ["no", "yes"]
}

category_invalid = {}

for col, allowed in allowed_categories.items():

    actual = set(df[col].dropna().unique())

    invalid = actual - set(allowed)

    category_invalid[col] = len(invalid)

    print(
        col,
        "| Invalid categories:",
        len(invalid),
        "| Unexpected:", sorted(invalid)
    )

# ------------------------------------------------------------
# 8. SPECIAL VALUE PRESERVATION
# ------------------------------------------------------------

print("\n[7] SPECIAL VALUE PRESERVATION")

special_values = {
    "pdays=-1": int((df["pdays"] == -1).sum()),
    "previous=0": int((df["previous"] == 0).sum()),
    "balance=0": int((df["balance"] == 0).sum()),
    "duration=0": int((df["duration"] == 0).sum()),
    "negative balance": negative_balance,
    "campaign>10": int((df["campaign"] > 10).sum()),
    "campaign>20": int((df["campaign"] > 20).sum())
}

for name, count in special_values.items():
    print(name, ":", count)

# ------------------------------------------------------------
# 9. TARGET DISTRIBUTION AUDIT
# ------------------------------------------------------------

print("\n[8] TARGET DISTRIBUTION AUDIT")

raw_target = raw["y"].value_counts().sort_index()

final_target = df["y"].value_counts().sort_index()

print("Original target:")
print(raw_target)

print("\nFinal target:")
print(final_target)

target_preserved = raw_target.equals(final_target)

print("Target distribution preserved:", target_preserved)

# ------------------------------------------------------------
# 10. SUSPICIOUS RECORD AUDIT
# ------------------------------------------------------------

print("\n[9] SUSPICIOUS RECORD AUDIT")

suspicious_conditions = (
    (df["age"] > 90)
    | (df["duration"] == 0)
    | (df["campaign"] > 10)
    | (df["balance"] < -5000)
)

suspicious_count = int(suspicious_conditions.sum())

print("Age > 90:", int((df["age"] > 90).sum()))
print("Duration = 0:", int((df["duration"] == 0).sum()))
print("Campaign > 10:", int((df["campaign"] > 10).sum()))
print("Balance < -5000:", int((df["balance"] < -5000).sum()))
print("Unique suspicious records:", suspicious_count)

# ------------------------------------------------------------
# 11. ORIGINAL VALUE COMPARISON
# ------------------------------------------------------------

print("\n[10] ORIGINAL VALUE COMPARISON")

value_checks = {}

for col in raw.columns:

    if col in string_columns + category_columns + ["month"]:

        left = (
            raw[col]
            .astype("string")
            .str.strip()
            .str.lower()
            .reset_index(drop=True)
        )

        right = (
            df[col]
            .astype("string")
            .reset_index(drop=True)
        )

        value_checks[col] = left.equals(right)

    else:

        left = pd.to_numeric(
            raw[col],
            errors="raise"
        ).reset_index(drop=True)

        right = pd.to_numeric(
            df[col],
            errors="raise"
        ).reset_index(drop=True)

        value_checks[col] = np.array_equal(
            left.to_numpy(),
            right.to_numpy()
        )

for col, result in value_checks.items():
    print(("PASS" if result else "FAIL"), "|", col)

# ------------------------------------------------------------
# 12. FINAL CLEANING DECISION CHECKS
# ------------------------------------------------------------

print("\n[11] FINAL CLEANING DECISION CHECKS")

checks = {
    "Original record count preserved":
        len(df) == len(raw),

    "Original column structure preserved":
        list(df.columns) == list(raw.columns),

    "Missing-treatment row count preserved":
        len(missing_df) == len(raw),

    "Duplicate-treatment row count preserved":
        len(duplicate_df) == len(raw),

    "Invalid-treatment row count preserved":
        len(invalid_df) == len(raw),

    "No missing values":
        missing_count == 0,

    "No blank string values":
        blank_count == 0,

    "No exact duplicates":
        duplicate_count == 0,

    "No invalid numeric domain values":
        sum(numeric_invalid.values()) == 0,

    "No invalid categorical values":
        sum(category_invalid.values()) == 0,

    "Target distribution preserved":
        target_preserved,

    "pdays=-1 preserved":
        special_values["pdays=-1"] == 36954,

    "Negative balance preserved":
        negative_balance == 3766,

    "Zero duration preserved":
        special_values["duration=0"] == 3,

    "Suspicious records preserved":
        suspicious_count == 1206,

    "All original column values preserved":
        all(value_checks.values()),

    "Month order preserved":
        df["month"].cat.ordered
        and list(df["month"].cat.categories) == month_order
}

for name, result in checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 13. CLEANING AUDIT REPORT
# ------------------------------------------------------------

print("\n[12] CLEANING AUDIT REPORT")

audit = pd.DataFrame([{
    "Dataset": "Bank Marketing",
    "Original_Rows": len(raw),
    "Final_Rows": len(df),
    "Original_Columns": len(raw.columns),
    "Final_Columns": len(df.columns),
    "Missing_Values": missing_count,
    "Blank_Values": blank_count,
    "Exact_Duplicates": duplicate_count,
    "Negative_Balance_Records": negative_balance,
    "Unknown_Job": unknown_counts["job"],
    "Unknown_Education": unknown_counts["education"],
    "Unknown_Contact": unknown_counts["contact"],
    "Unknown_Poutcome": unknown_counts["poutcome"],
    "Pdays_Minus_One": special_values["pdays=-1"],
    "Suspicious_Records": suspicious_count,
    "Target_No": int((df["y"] == "no").sum()),
    "Target_Yes": int((df["y"] == "yes").sum()),
    "Records_Removed": len(raw) - len(df),
    "Value_Checks_Passed": sum(value_checks.values()),
    "Value_Checks_Total": len(value_checks),
    "Decision_Checks_Passed": sum(checks.values()),
    "Decision_Checks_Total": len(checks),
    "Final_Audit_Status": (
        "PASSED" if all(checks.values()) else "FAILED"
    )
}])

print(audit.to_string(index=False))

audit.to_csv(
    REPORTS / "bank_marketing_final_cleaning_audit.csv",
    index=False
)

# Detailed check report
detail = pd.DataFrame([
    {"Check": name, "Result": result}
    for name, result in checks.items()
])

detail.to_csv(
    REPORTS / "bank_marketing_final_cleaning_decision_checklist.csv",
    index=False
)

# ------------------------------------------------------------
# 14. EXPORT PREPARATION
# ------------------------------------------------------------

if not all(checks.values()):
    raise ValueError(
        "Final cleaning audit failed. Do not export."
    )

print("\n[13] EXPORT PREPARATION")

print("Audit status: PASSED")
print("Dataset is ready for final export.")
print("Rows ready:", len(df))
print("Columns ready:", len(df.columns))

print("Note: Audit flags remain documented in intermediate")
print("investigation datasets and reports. The final analysis")
print("dataset contains the 17 standardized original fields.")

print("\n" + "=" * 100)
print("STEP 2.6.1 FINAL CLEANING DECISION AUDIT COMPLETED")
print("=" * 100)

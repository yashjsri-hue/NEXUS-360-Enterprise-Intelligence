
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING INVALID VALUE INVESTIGATION
# STEP 2.4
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
print("BANK MARKETING - INVALID VALUE AND INCONSISTENCY INVESTIGATION")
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

expected_columns = [
    "age", "job", "marital", "education", "default",
    "balance", "housing", "loan", "contact", "day",
    "month", "duration", "campaign", "pdays",
    "previous", "poutcome", "y"
]

print("\n[1] DATASET OVERVIEW")
print("Records:", original_rows)
print("Columns:", original_columns)

if list(df.columns) != expected_columns:
    raise ValueError("Unexpected dataset columns or column order.")

# ------------------------------------------------------------
# 2. NUMERIC DOMAIN VALIDATION
# ------------------------------------------------------------

print("\n[2] NUMERIC DOMAIN VALIDATION")

numeric_rules = {
    "age": {
        "invalid": lambda s: s <= 0,
        "rule": "Age must be greater than zero."
    },
    "balance": {
        "invalid": lambda s: pd.Series(False, index=s.index),
        "rule": "Negative and zero balances are permitted."
    },
    "day": {
        "invalid": lambda s: (s < 1) | (s > 31),
        "rule": "Day must be between 1 and 31."
    },
    "duration": {
        "invalid": lambda s: s < 0,
        "rule": "Call duration cannot be negative."
    },
    "campaign": {
        "invalid": lambda s: s < 1,
        "rule": "Campaign contact count must be at least 1."
    },
    "pdays": {
        "invalid": lambda s: s < -1,
        "rule": "-1 is permitted; other negative values are invalid."
    },
    "previous": {
        "invalid": lambda s: s < 0,
        "rule": "Previous contact count cannot be negative."
    }
}

numeric_results = []
numeric_flags = {}

for col, rule in numeric_rules.items():

    values = df[col]

    invalid_mask = rule["invalid"](values)

    numeric_flags[col] = invalid_mask

    invalid_count = int(invalid_mask.sum())

    numeric_results.append({
        "Column": col,
        "Minimum": values.min(),
        "Maximum": values.max(),
        "Invalid_Count": invalid_count,
        "Rule": rule["rule"]
    })

    print(
        col,
        "| Minimum:", values.min(),
        "| Maximum:", values.max(),
        "| Invalid:", invalid_count
    )

numeric_profile = pd.DataFrame(numeric_results)

numeric_profile.to_csv(
    REPORTS / "bank_marketing_numeric_invalid_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 3. CATEGORICAL DOMAIN VALIDATION
# ------------------------------------------------------------

print("\n[3] CATEGORICAL DOMAIN VALIDATION")

allowed_categories = {
    "job": {
        "admin.", "blue-collar", "entrepreneur",
        "housemaid", "management", "retired",
        "self-employed", "services", "student",
        "technician", "unemployed", "unknown"
    },

    "marital": {
        "divorced", "married", "single"
    },

    "education": {
        "primary", "secondary", "tertiary", "unknown"
    },

    "default": {
        "yes", "no"
    },

    "housing": {
        "yes", "no"
    },

    "loan": {
        "yes", "no"
    },

    "contact": {
        "cellular", "telephone", "unknown"
    },

    "month": {
        "jan", "feb", "mar", "apr", "may", "jun",
        "jul", "aug", "sep", "oct", "nov", "dec"
    },

    "poutcome": {
        "failure", "other", "success", "unknown"
    },

    "y": {
        "yes", "no"
    }
}

categorical_results = []
categorical_flags = {}

for col, allowed in allowed_categories.items():

    normalized = (
        df[col]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    invalid_mask = ~normalized.isin(allowed)

    categorical_flags[col] = invalid_mask

    invalid_count = int(invalid_mask.sum())

    unexpected_values = (
        normalized[invalid_mask]
        .value_counts(dropna=False)
        .to_dict()
    )

    categorical_results.append({
        "Column": col,
        "Unique_Values": int(normalized.nunique()),
        "Invalid_Count": invalid_count,
        "Unexpected_Values": str(unexpected_values),
        "Allowed_Values": ", ".join(sorted(allowed))
    })

    print("\nColumn:", col)
    print("Unique values:", normalized.nunique())
    print("Invalid records:", invalid_count)

    if invalid_count > 0:
        print("Unexpected values:", unexpected_values)

categorical_profile = pd.DataFrame(categorical_results)

categorical_profile.to_csv(
    REPORTS / "bank_marketing_categorical_invalid_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 4. DATE AND CALENDAR VALIDATION
# ------------------------------------------------------------

print("\n[4] DATE AND CALENDAR VALIDATION")

month_days = {
    "jan": 31,
    "feb": 29,  # Leap-year-safe maximum; year is not supplied
    "mar": 31,
    "apr": 30,
    "may": 31,
    "jun": 30,
    "jul": 31,
    "aug": 31,
    "sep": 30,
    "oct": 31,
    "nov": 30,
    "dec": 31
}

normalized_month = (
    df["month"]
    .astype("string")
    .str.strip()
    .str.lower()
)

max_days = normalized_month.map(month_days)

invalid_calendar_mask = (
    max_days.isna()
    | (df["day"] < 1)
    | (df["day"] > max_days.fillna(0))
)

print("Invalid month/day combinations:",
      int(invalid_calendar_mask.sum()))

print("Calendar validation uses February 29 as the maximum.")
print("The dataset does not provide a year to verify leap-year status.")

calendar_audit = pd.DataFrame({
    "Original_Day": df["day"],
    "Original_Month": df["month"],
    "Maximum_Allowed_Day": max_days,
    "Invalid_Calendar_Date": invalid_calendar_mask
})

calendar_audit.to_csv(
    REPORTS / "bank_marketing_calendar_invalid_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 5. CROSS-COLUMN LOGICAL CONSISTENCY
# ------------------------------------------------------------

print("\n[5] CROSS-COLUMN LOGICAL CONSISTENCY")

pdays_never = df["pdays"] == -1
previous_zero = df["previous"] == 0

# If pdays is -1, previous should be zero.
# If pdays is not -1, previous should indicate at least one
# previous contact in the historical campaign data.

contact_history_mismatch = (
    (pdays_never & ~previous_zero)
    | (~pdays_never & previous_zero)
)

print("pdays = -1 records:", int(pdays_never.sum()))
print("previous = 0 records:", int(previous_zero.sum()))
print("Contact-history mismatches:",
      int(contact_history_mismatch.sum()))

contact_history_audit = pd.DataFrame({
    "pdays": df["pdays"],
    "previous": df["previous"],
    "pdays_minus_one": pdays_never,
    "previous_zero": previous_zero,
    "Contact_History_Mismatch": contact_history_mismatch
})

contact_history_audit.to_csv(
    REPORTS / "bank_marketing_contact_history_consistency.csv",
    index=False
)

# ------------------------------------------------------------
# 6. SUSPICIOUS BUT NOT AUTOMATICALLY INVALID VALUES
# ------------------------------------------------------------

print("\n[6] SUSPICIOUS VALUE INVESTIGATION")

suspicious_rules = {
    "Age_Above_90": df["age"] > 90,
    "Zero_Duration": df["duration"] == 0,
    "Campaign_Above_10": df["campaign"] > 10,
    "Campaign_Above_20": df["campaign"] > 20,
    "Balance_Below_Minus_5000": df["balance"] < -5000
}

suspicious_results = []

for name, mask in suspicious_rules.items():

    count = int(mask.sum())

    suspicious_results.append({
        "Review_Flag": name,
        "Records": count,
        "Percentage": round(
            count / original_rows * 100, 4
        ),
        "Treatment": "Retain; investigate as unusual, not automatically invalid."
    })

    print(
        name,
        "| Records:", count,
        "| Percentage:",
        round(count / original_rows * 100, 4), "%"
    )

suspicious_profile = pd.DataFrame(suspicious_results)

suspicious_profile.to_csv(
    REPORTS / "bank_marketing_suspicious_value_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 7. BUILD INVALID RECORD FLAGS
# ------------------------------------------------------------

print("\n[7] BUILD INVALID RECORD FLAGS")

treated = df.copy()

for col, mask in numeric_flags.items():
    treated[f"Invalid_{col}_Flag"] = mask.astype("int8")

for col, mask in categorical_flags.items():
    treated[f"Invalid_{col}_Category_Flag"] = mask.astype("int8")

treated["Invalid_Calendar_Flag"] = (
    invalid_calendar_mask.astype("int8")
)

treated["Contact_History_Mismatch_Flag"] = (
    contact_history_mismatch.astype("int8")
)

# Suspicious-value flags are separate from confirmed invalid flags.
for name, mask in suspicious_rules.items():
    treated[f"Review_{name}_Flag"] = mask.astype("int8")

invalid_flag_columns = [
    col for col in treated.columns
    if col.startswith("Invalid_")
]

logical_flag_columns = [
    "Invalid_Calendar_Flag",
    "Contact_History_Mismatch_Flag"
]

all_invalid_flags = (
    invalid_flag_columns + logical_flag_columns
)

treated["Confirmed_Invalid_Record_Flag"] = (
    treated[all_invalid_flags].any(axis=1).astype("int8")
)

treated["Suspicious_Record_Flag"] = (
    treated[
        [f"Review_{name}_Flag" for name in suspicious_rules]
    ].any(axis=1).astype("int8")
)

# ------------------------------------------------------------
# 8. INVALID RECORD SUMMARY
# ------------------------------------------------------------

print("\n[8] INVALID RECORD SUMMARY")

confirmed_invalid_count = int(
    treated["Confirmed_Invalid_Record_Flag"].sum()
)

suspicious_record_count = int(
    treated["Suspicious_Record_Flag"].sum()
)

print("Confirmed invalid records:", confirmed_invalid_count)
print("Suspicious records:", suspicious_record_count)

print("\nInvalid flag counts:")

for col in all_invalid_flags:
    print(col, ":", int(treated[col].sum()))

invalid_records = treated[
    treated["Confirmed_Invalid_Record_Flag"] == 1
].copy()

invalid_records.to_csv(
    REPORTS / "bank_marketing_confirmed_invalid_records.csv",
    sep=";",
    index=False
)

# ------------------------------------------------------------
# 9. TREATMENT DECISION
# ------------------------------------------------------------

print("\n[9] INVALID VALUE TREATMENT DECISION")

print("No automatic deletion will be performed.")
print("All original business values will be preserved.")
print("Confirmed invalid records will be flagged.")
print("Suspicious but potentially valid values will be flagged separately.")
print("Negative balances and pdays = -1 will be retained.")
print("Unknown categories will be retained.")

# No original value is changed and no record is deleted.
treated["Invalid_Treatment_Status"] = np.where(
    treated["Confirmed_Invalid_Record_Flag"] == 1,
    "Invalid_Record_Retained_For_Review",
    "No_Confirmed_Invalidity"
)

# ------------------------------------------------------------
# 10. EXPORT WORKING DATASET
# ------------------------------------------------------------

print("\n[10] EXPORT INVALID-TREATED DATASET")

OUTPUT = (
    WORKING / "bank_marketing_invalid_treated.csv"
)

treated.to_csv(
    OUTPUT,
    sep=";",
    index=False
)

print("Output:", OUTPUT)
print("Output records:", len(treated))
print("Output columns:", len(treated.columns))

# ------------------------------------------------------------
# 11. RE-IMPORT VALIDATION
# ------------------------------------------------------------

print("\n[11] EXPORT VALIDATION")

check = pd.read_csv(
    OUTPUT,
    sep=";",
    low_memory=False
)

checks = {
    "Original record count preserved":
        len(check) == original_rows,

    "Original 17 columns preserved":
        list(check.columns[:original_columns]) == list(df.columns),

    "No original business values modified":
        check[df.columns].equals(df),

    "Invalid flags contain only 0 and 1":
        all(
            set(check[col].dropna().unique()).issubset({0, 1})
            for col in check.columns
            if col.endswith("_Flag")
        ),

    "No missing original values introduced":
        int(check[df.columns].isna().sum().sum()) == 0,

    "Invalid record count preserved":
        int(check["Confirmed_Invalid_Record_Flag"].sum())
        == confirmed_invalid_count,

    "Suspicious record count preserved":
        int(check["Suspicious_Record_Flag"].sum())
        == suspicious_record_count,

    "Target distribution preserved":
        check["y"].value_counts().sort_index().equals(
            df["y"].value_counts().sort_index()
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
        "Invalid-value export validation failed."
    )

# ------------------------------------------------------------
# 12. FINAL SUMMARY
# ------------------------------------------------------------

print("\n[12] FINAL INVALID-VALUE TREATMENT SUMMARY")

summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check),
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Confirmed_Invalid_Records": confirmed_invalid_count,
    "Suspicious_Records": suspicious_record_count,
    "Records_Removed": 0,
    "Original_Values_Modified": 0,
    "Negative_Balances_Retained": int((df["balance"] < 0).sum()),
    "Pdays_Minus_One_Retained": int((df["pdays"] == -1).sum()),
    "Validation": "PASSED"
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_invalid_treatment_summary.csv",
    index=False
)

print("\n" + "=" * 100)
print("BANK MARKETING INVALID VALUE INVESTIGATION COMPLETED")
print("=" * 100)

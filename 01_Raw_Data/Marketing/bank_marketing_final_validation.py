
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.6.3 - INDEPENDENT FINAL VALIDATION
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

RAW = (
    ROOT / "01_Raw_Data" / "Marketing"
    / "bank-full.csv"
)

FINAL = (
    ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
    / "bank_marketing_final_cleaned.csv"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - BANK MARKETING INDEPENDENT FINAL VALIDATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD ORIGINAL AND FINAL DATASETS
# ------------------------------------------------------------

raw = pd.read_csv(
    RAW,
    sep=";",
    low_memory=False
)

df = pd.read_csv(
    FINAL,
    sep=";",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")

print("Original rows:", len(raw))
print("Final rows:", len(df))
print("Original columns:", len(raw.columns))
print("Final columns:", len(df.columns))
print("Final file exists:", FINAL.exists())
print("Final file size (MB):",
      round(FINAL.stat().st_size / (1024 * 1024), 3))

# ------------------------------------------------------------
# 2. RESTORE EXPECTED DATA TYPES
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
# 3. STRUCTURAL VALIDATION
# ------------------------------------------------------------

print("\n[2] STRUCTURAL VALIDATION")

expected_columns = list(raw.columns)

structural_checks = {
    "Final file exists":
        FINAL.exists(),

    "Record count preserved":
        len(df) == len(raw),

    "Column count preserved":
        len(df.columns) == 17,

    "Column names and order preserved":
        list(df.columns) == expected_columns,

    "No missing cells":
        int(df.isna().sum().sum()) == 0,

    "No exact duplicate records":
        int(df.duplicated().sum()) == 0
}

for name, result in structural_checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 4. NUMERIC DOMAIN VALIDATION
# ------------------------------------------------------------

print("\n[3] NUMERIC DOMAIN VALIDATION")

numeric_checks = {
    "Age between 18 and 95":
        df["age"].between(18, 95).all(),

    "Day between 1 and 31":
        df["day"].between(1, 31).all(),

    "Duration non-negative":
        (df["duration"] >= 0).all(),

    "Campaign at least 1":
        (df["campaign"] >= 1).all(),

    "Pdays not below -1":
        (df["pdays"] >= -1).all(),

    "Previous non-negative":
        (df["previous"] >= 0).all()
}

for name, result in numeric_checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 5. CATEGORICAL DOMAIN VALIDATION
# ------------------------------------------------------------

print("\n[4] CATEGORICAL DOMAIN VALIDATION")

allowed = {
    "job": [
        "admin.", "blue-collar", "entrepreneur",
        "housemaid", "management", "retired",
        "self-employed", "services", "student",
        "technician", "unemployed", "unknown"
    ],
    "marital": ["divorced", "married", "single"],
    "education": ["primary", "secondary", "tertiary", "unknown"],
    "default": ["no", "yes"],
    "housing": ["no", "yes"],
    "loan": ["no", "yes"],
    "contact": ["cellular", "telephone", "unknown"],
    "poutcome": ["failure", "other", "success", "unknown"],
    "y": ["no", "yes"]
}

categorical_checks = {}

for col, allowed_values in allowed.items():

    actual = set(df[col].dropna().unique())

    categorical_checks[col] = actual.issubset(
        set(allowed_values)
    )

    print(
        ("PASS" if categorical_checks[col] else "FAIL"),
        "|", col
    )

# ------------------------------------------------------------
# 6. MONTH ORDER VALIDATION
# ------------------------------------------------------------

print("\n[5] MONTH ORDER VALIDATION")

month_check = (
    df["month"].cat.ordered
    and list(df["month"].cat.categories) == month_order
    and df["month"].notna().all()
)

print(
    ("PASS" if month_check else "FAIL"),
    "| Month categories restored in calendar order"
)

# ------------------------------------------------------------
# 7. TARGET DISTRIBUTION VALIDATION
# ------------------------------------------------------------

print("\n[6] TARGET DISTRIBUTION")

raw_target = raw["y"].value_counts().sort_index()
final_target = df["y"].value_counts().sort_index()

print("Original target:")
print(raw_target)

print("\nFinal target:")
print(final_target)

target_check = raw_target.equals(final_target)

print(
    ("PASS" if target_check else "FAIL"),
    "| Target distribution preserved"
)

# ------------------------------------------------------------
# 8. SPECIAL VALUE VALIDATION
# ------------------------------------------------------------

print("\n[7] SPECIAL VALUE VALIDATION")

special_checks = {
    "pdays=-1 count":
        int((df["pdays"] == -1).sum()) == 36954,

    "Negative balance count":
        int((df["balance"] < 0).sum()) == 3766,

    "Zero balance count":
        int((df["balance"] == 0).sum()) == 3514,

    "Zero duration count":
        int((df["duration"] == 0).sum()) == 3,

    "Unknown job count":
        int((df["job"] == "unknown").sum()) == 288,

    "Unknown education count":
        int((df["education"] == "unknown").sum()) == 1857,

    "Unknown contact count":
        int((df["contact"] == "unknown").sum()) == 13020,

    "Unknown poutcome count":
        int((df["poutcome"] == "unknown").sum()) == 36959
}

for name, result in special_checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 9. SUSPICIOUS RECORD VALIDATION
# ------------------------------------------------------------

print("\n[8] SUSPICIOUS RECORD VALIDATION")

suspicious = (
    (df["age"] > 90)
    | (df["duration"] == 0)
    | (df["campaign"] > 10)
    | (df["balance"] < -5000)
)

suspicious_count = int(suspicious.sum())

print("Age > 90:", int((df["age"] > 90).sum()))
print("Duration = 0:", int((df["duration"] == 0).sum()))
print("Campaign > 10:", int((df["campaign"] > 10).sum()))
print("Balance < -5000:", int((df["balance"] < -5000).sum()))
print("Unique suspicious records:", suspicious_count)

suspicious_check = suspicious_count == 1206

print(
    ("PASS" if suspicious_check else "FAIL"),
    "| Suspicious records preserved"
)

# ------------------------------------------------------------
# 10. ORIGINAL VS FINAL VALUE COMPARISON
# ------------------------------------------------------------

print("\n[9] ORIGINAL VS FINAL VALUE COMPARISON")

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
# 11. FINAL VALIDATION SUMMARY
# ------------------------------------------------------------

print("\n[10] FINAL VALIDATION SUMMARY")

all_checks = {}

all_checks.update(structural_checks)
all_checks.update(numeric_checks)
all_checks.update(categorical_checks)

all_checks["Month order restored"] = month_check
all_checks["Target distribution preserved"] = target_check
all_checks.update(special_checks)

all_checks["Suspicious records preserved"] = suspicious_check

all_checks.update({
    "Original values preserved - " + col: result
    for col, result in value_checks.items()
})

passed = sum(all_checks.values())
failed = len(all_checks) - passed

for name, result in all_checks.items():
    if not result:
        print("FAILED:", name)

status = "PASSED" if failed == 0 else "FAILED"

print("Total checks:", len(all_checks))
print("Passed:", passed)
print("Failed:", failed)
print("Final status:", status)

# ------------------------------------------------------------
# 12. SAVE FINAL REPORTS
# ------------------------------------------------------------

summary = pd.DataFrame([{
    "Dataset": "Bank Marketing",
    "Final_Rows": len(df),
    "Final_Columns": len(df.columns),
    "Missing_Values": int(df.isna().sum().sum()),
    "Duplicate_Rows": int(df.duplicated().sum()),
    "Suspicious_Records": suspicious_count,
    "Target_No": int((df["y"] == "no").sum()),
    "Target_Yes": int((df["y"] == "yes").sum()),
    "Total_Checks": len(all_checks),
    "Passed_Checks": passed,
    "Failed_Checks": failed,
    "Final_Status": status
}])

detail = pd.DataFrame([
    {"Validation_Check": name, "Result": result}
    for name, result in all_checks.items()
])

summary.to_csv(
    REPORTS / "bank_marketing_final_validation_summary.csv",
    index=False
)

detail.to_csv(
    REPORTS / "bank_marketing_final_validation_checklist.csv",
    index=False
)

print("\nFinal validation summary:")
print(summary.to_string(index=False))

if failed != 0:
    raise ValueError("Independent final validation failed.")

print("\n" + "=" * 100)
print("STEP 2.6.3 INDEPENDENT FINAL VALIDATION COMPLETED")
print("=" * 100)

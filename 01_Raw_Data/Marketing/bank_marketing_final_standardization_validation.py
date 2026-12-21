
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.5.3 - FINAL STANDARDIZATION VALIDATION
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

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("BANK MARKETING - FINAL STANDARDIZATION VALIDATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD DATASETS
# ------------------------------------------------------------

raw = pd.read_csv(RAW, sep=";", low_memory=False)

df = pd.read_csv(
    STANDARDIZED,
    sep=";",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")
print("Original rows:", len(raw))
print("Standardized rows:", len(df))
print("Original columns:", len(raw.columns))
print("Standardized columns:", len(df.columns))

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
# 3. STRUCTURAL VALIDATION
# ------------------------------------------------------------

print("\n[2] STRUCTURAL VALIDATION")

structural_checks = {
    "Record count preserved":
        len(raw) == len(df),

    "Column count preserved":
        len(raw.columns) == len(df.columns),

    "Column names preserved":
        list(raw.columns) == list(df.columns),

    "No missing values":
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
    "Age within 18-95":
        df["age"].between(18, 95).all(),

    "Balance integer-compatible":
        pd.api.types.is_integer_dtype(df["balance"]),

    "Day within 1-31":
        df["day"].between(1, 31).all(),

    "Duration non-negative":
        (df["duration"] >= 0).all(),

    "Campaign minimum at least 1":
        (df["campaign"] >= 1).all(),

    "Pdays no value below -1":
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

allowed_categories = {
    "default": ["no", "yes"],
    "housing": ["no", "yes"],
    "loan": ["no", "yes"],
    "contact": ["cellular", "telephone", "unknown"],
    "poutcome": ["failure", "other", "success", "unknown"],
    "y": ["no", "yes"]
}

categorical_checks = {}

for col, allowed in allowed_categories.items():

    actual = set(df[col].dropna().unique())

    categorical_checks[col] = actual.issubset(set(allowed))

    print(
        ("PASS" if categorical_checks[col] else "FAIL"),
        "|", col,
        "| Actual:", sorted(actual),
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
    "| Ordered month categories"
)

# ------------------------------------------------------------
# 7. TARGET DISTRIBUTION VALIDATION
# ------------------------------------------------------------

print("\n[6] TARGET DISTRIBUTION VALIDATION")

raw_target = raw["y"].value_counts().sort_index()
clean_target = df["y"].value_counts().sort_index()

print("Original target distribution:")
print(raw_target)

print("\nStandardized target distribution:")
print(clean_target)

target_check = raw_target.equals(clean_target)

print(
    ("PASS" if target_check else "FAIL"),
    "| Target distribution preserved"
)

# ------------------------------------------------------------
# 8. SPECIAL VALUE VALIDATION
# ------------------------------------------------------------

print("\n[7] SPECIAL VALUE VALIDATION")

special_checks = {
    "pdays=-1 count preserved":
        int((df["pdays"] == -1).sum()) == 36954,

    "Negative balance count preserved":
        int((df["balance"] < 0).sum()) == 3766,

    "Zero duration count preserved":
        int((df["duration"] == 0).sum()) == 3,

    "Unknown job count preserved":
        int((df["job"] == "unknown").sum()) == 288,

    "Unknown education count preserved":
        int((df["education"] == "unknown").sum()) == 1857,

    "Unknown contact count preserved":
        int((df["contact"] == "unknown").sum()) == 13020,

    "Unknown poutcome count preserved":
        int((df["poutcome"] == "unknown").sum()) == 36959
}

for name, result in special_checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 9. DATA TYPE VALIDATION
# ------------------------------------------------------------

print("\n[8] DATA TYPE VALIDATION")

type_checks = {}

for col, dtype in numeric_types.items():

    type_checks[col] = str(df[col].dtype) == dtype

for col in string_columns:

    type_checks[col] = str(df[col].dtype) == "string"

for col in category_columns:

    type_checks[col] = str(df[col].dtype) == "category"

type_checks["month_ordered"] = (
    str(df["month"].dtype) == "category"
    and df["month"].cat.ordered
)

for name, result in type_checks.items():
    print(("PASS" if result else "FAIL"), "|", name)

# ------------------------------------------------------------
# 10. ORIGINAL VALUE COMPARISON
# ------------------------------------------------------------

print("\n[9] ORIGINAL VALUE COMPARISON")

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

all_checks = {}

all_checks.update(structural_checks)
all_checks.update(numeric_checks)
all_checks.update(categorical_checks)
all_checks["Month order"] = month_check
all_checks["Target distribution"] = target_check
all_checks.update(special_checks)
all_checks.update(type_checks)
all_checks.update({
    f"Value preservation - {k}": v
    for k, v in value_checks.items()
})

passed = sum(all_checks.values())
failed = len(all_checks) - passed

print("\n[10] FINAL VALIDATION SUMMARY")
print("Total checks:", len(all_checks))
print("Passed:", passed)
print("Failed:", failed)

for name, result in all_checks.items():
    if not result:
        print("FAILED CHECK:", name)

final_status = "PASSED" if failed == 0 else "FAILED"

summary = pd.DataFrame([{
    "Dataset": "Bank Marketing",
    "Original_Rows": len(raw),
    "Final_Rows": len(df),
    "Original_Columns": len(raw.columns),
    "Final_Columns": len(df.columns),
    "Total_Validation_Checks": len(all_checks),
    "Passed_Checks": passed,
    "Failed_Checks": failed,
    "Missing_Values": int(df.isna().sum().sum()),
    "Duplicate_Rows": int(df.duplicated().sum()),
    "Final_Status": final_status
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_final_standardization_validation.csv",
    index=False
)

# Detailed check report
detail = pd.DataFrame([
    {"Validation_Check": name, "Result": result}
    for name, result in all_checks.items()
])

detail.to_csv(
    REPORTS / "bank_marketing_final_standardization_checklist.csv",
    index=False
)

if failed != 0:
    raise ValueError(
        "Final standardization validation failed."
    )

print("\n" + "=" * 100)
print("STEP 2.5.3 FINAL STANDARDIZATION VALIDATION COMPLETED")
print("=" * 100)

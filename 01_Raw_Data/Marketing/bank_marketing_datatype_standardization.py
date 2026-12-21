
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.5.2 - DATA TYPE STANDARDIZATION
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
print("BANK MARKETING - DATA TYPE AND FORMAT STANDARDIZATION")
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

original_distribution = (
    df["y"].value_counts().sort_index()
)

print("\n[1] ORIGINAL DATASET")
print("Rows:", original_rows)
print("Columns:", original_columns)

# ------------------------------------------------------------
# 2. STANDARDIZE TEXT FORMATS
# ------------------------------------------------------------

print("\n[2] TEXT FORMAT STANDARDIZATION")

text_columns = [
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "poutcome",
    "y"
]

for col in text_columns:

    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    print(
        col,
        "| Standardized unique values:",
        df[col].nunique()
    )

# ------------------------------------------------------------
# 3. NUMERIC DATA TYPE CONVERSION
# ------------------------------------------------------------

print("\n[3] NUMERIC DATA TYPE CONVERSION")

numeric_types = {
    "age": "int64",
    "balance": "int64",
    "day": "int8",
    "duration": "int64",
    "campaign": "int16",
    "pdays": "int16",
    "previous": "int16"
}

for col, dtype in numeric_types.items():

    df[col] = pd.to_numeric(
        df[col],
        errors="raise"
    ).astype(dtype)

    print(
        col,
        "| New dtype:",
        df[col].dtype,
        "| Minimum:", df[col].min(),
        "| Maximum:", df[col].max()
    )

# ------------------------------------------------------------
# 4. CATEGORICAL TYPE CONVERSION
# ------------------------------------------------------------

print("\n[4] CATEGORICAL TYPE CONVERSION")

category_columns = [
    "default",
    "housing",
    "loan",
    "contact",
    "poutcome",
    "y"
]

for col in category_columns:

    df[col] = df[col].astype("category")

    print(
        col,
        "| New dtype:",
        df[col].dtype,
        "| Categories:",
        list(df[col].cat.categories)
    )

# ------------------------------------------------------------
# 5. MONTH ORDER STANDARDIZATION
# ------------------------------------------------------------

print("\n[5] MONTH ORDER STANDARDIZATION")

month_order = [
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec"
]

unexpected_months = (
    set(df["month"].dropna().unique())
    - set(month_order)
)

if unexpected_months:
    raise ValueError(
        f"Unexpected month labels found: {unexpected_months}"
    )

df["month"] = pd.Categorical(
    df["month"],
    categories=month_order,
    ordered=True
)

print("Month dtype:", df["month"].dtype)
print("Month ordered:", df["month"].cat.ordered)
print("Month categories:", list(df["month"].cat.categories))

# ------------------------------------------------------------
# 6. TEXT COLUMNS AS STRING TYPE
# ------------------------------------------------------------

print("\n[6] STRING TYPE STANDARDIZATION")

string_columns = [
    "job",
    "marital",
    "education"
]

for col in string_columns:

    df[col] = df[col].astype("string")

    print(
        col,
        "| New dtype:",
        df[col].dtype
    )

# ------------------------------------------------------------
# 7. FINAL TYPE INVENTORY
# ------------------------------------------------------------

print("\n[7] FINAL DATA TYPE INVENTORY")

dtype_profile = pd.DataFrame({
    "Column": df.columns,
    "Final_Dtype": [
        str(df[col].dtype)
        for col in df.columns
    ],
    "Unique_Values": [
        int(df[col].nunique())
        for col in df.columns
    ],
    "Missing_Count": [
        int(df[col].isna().sum())
        for col in df.columns
    ]
})

print(dtype_profile.to_string(index=False))

dtype_profile.to_csv(
    REPORTS / "bank_marketing_standardized_dtype_inventory.csv",
    index=False
)


# ------------------------------------------------------------
# 8. VALUE PRESERVATION VALIDATION
# ------------------------------------------------------------

print("\n[8] VALUE PRESERVATION VALIDATION")

original = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

value_checks = {}

for col in original.columns:

    if col in text_columns:

        left = (
            original[col]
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
            original[col],
            errors="raise"
        ).reset_index(drop=True)

        right = pd.to_numeric(
            df[col],
            errors="raise"
        ).reset_index(drop=True)

        # Compare actual values, not storage data types.
        value_checks[col] = np.array_equal(
            left.to_numpy(),
            right.to_numpy()
        )

for col, passed in value_checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "| Original values preserved:",
        col
    )

if not all(value_checks.values()):
    raise ValueError(
        "Original value preservation validation failed."
    )


# ------------------------------------------------------------
# 9. SPECIAL VALUE PRESERVATION
# ------------------------------------------------------------

print("\n[9] SPECIAL VALUE PRESERVATION")

special_checks = {
    "pdays_minus_one":
        int((df["pdays"] == -1).sum()) == 36954,

    "negative_balance":
        int((df["balance"] < 0).sum()) == 3766,

    "zero_duration":
        int((df["duration"] == 0).sum()) == 3,

    "unknown_job":
        int((df["job"] == "unknown").sum()) == 288,

    "unknown_education":
        int((df["education"] == "unknown").sum()) == 1857,

    "unknown_contact":
        int((df["contact"] == "unknown").sum()) == 13020,

    "unknown_poutcome":
        int((df["poutcome"] == "unknown").sum()) == 36959
}

for name, passed in special_checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

if not all(special_checks.values()):
    raise ValueError(
        "Special value preservation validation failed."
    )

# ------------------------------------------------------------
# 10. EXPORT STANDARDIZED WORKING DATASET
# ------------------------------------------------------------

print("\n[10] EXPORT STANDARDIZED DATASET")

OUTPUT = (
    WORKING / "bank_marketing_standardized.csv"
)

# CSV cannot retain pandas-specific category or string dtypes.
# Export the standardized values; the re-import validation
# will explicitly restore the intended types.

df.to_csv(
    OUTPUT,
    sep=";",
    index=False
)

print("Output:", OUTPUT)

# ------------------------------------------------------------
# 11. RE-IMPORT DATASET AND RESTORE TYPES
# ------------------------------------------------------------

print("\n[11] RE-IMPORT AND TYPE RESTORATION")

check = pd.read_csv(
    OUTPUT,
    sep=";",
    low_memory=False
)

for col, dtype in numeric_types.items():
    check[col] = check[col].astype(dtype)

for col in string_columns:
    check[col] = check[col].astype("string")

for col in category_columns:
    check[col] = check[col].astype("category")

check["month"] = pd.Categorical(
    check["month"],
    categories=month_order,
    ordered=True
)

print("Re-imported records:", len(check))
print("Re-imported columns:", len(check.columns))

print("\nRe-imported data types:")

for col in check.columns:
    print(col, "|", check[col].dtype)

# ------------------------------------------------------------
# 12. FINAL STANDARDIZATION VALIDATION
# ------------------------------------------------------------

print("\n[12] FINAL STANDARDIZATION VALIDATION")

checks = {
    "Record count preserved":
        len(check) == original_rows,

    "Column count preserved":
        len(check.columns) == original_columns,

    "Column order preserved":
        list(check.columns) == list(df.columns),

    "No missing values":
        int(check.isna().sum().sum()) == 0,

    "No duplicate records":
        not check.duplicated().any(),

    "Target distribution preserved":
        check["y"].value_counts().sort_index().equals(
            original_distribution
        ),

    "Month category order preserved":
        check["month"].cat.ordered
        and list(check["month"].cat.categories) == month_order,

    "pdays sentinel preserved":
        int((check["pdays"] == -1).sum()) == 36954,

    "Negative balance preserved":
        int((check["balance"] < 0).sum()) == 3766,

    "Original value preservation passed":
        all(value_checks.values()),

    "Special value preservation passed":
        all(special_checks.values())
}

for name, passed in checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

if not all(checks.values()):
    raise ValueError(
        "Standardization validation failed."
    )

# ------------------------------------------------------------
# 13. FINAL SUMMARY
# ------------------------------------------------------------

print("\n[13] STANDARDIZATION SUMMARY")

summary = pd.DataFrame([{
    "Original_Records": original_rows,
    "Final_Records": len(check),
    "Original_Columns": original_columns,
    "Final_Columns": len(check.columns),
    "Numeric_Columns": len(numeric_types),
    "String_Columns": len(string_columns),
    "Categorical_Columns": len(category_columns),
    "Ordered_Month_Category": True,
    "Records_Removed": 0,
    "Original_Values_Modified": 0,
    "Missing_Values": int(check.isna().sum().sum()),
    "Validation": "PASSED"
}])

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_standardization_summary.csv",
    index=False
)

print("\n" + "=" * 100)
print("STEP 2.5.2 DATA TYPE STANDARDIZATION COMPLETED")
print("=" * 100)

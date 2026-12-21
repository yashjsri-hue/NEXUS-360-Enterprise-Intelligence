
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.5.1 - DATA TYPE AND FORMAT INVESTIGATION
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
print("BANK MARKETING - DATA TYPE AND FORMAT INVESTIGATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD ORIGINAL DATASET
# ------------------------------------------------------------

df = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Memory usage (MB):",
      round(df.memory_usage(deep=True).sum() / (1024 ** 2), 3))

# ------------------------------------------------------------
# 2. CURRENT DATA TYPE INVENTORY
# ------------------------------------------------------------

print("\n[2] CURRENT DATA TYPE INVENTORY")

dtype_profile = pd.DataFrame({
    "Column": df.columns,
    "Current_Dtype": [
        str(df[col].dtype) for col in df.columns
    ],
    "Non_Null_Count": [
        int(df[col].notna().sum()) for col in df.columns
    ],
    "Unique_Values": [
        int(df[col].nunique()) for col in df.columns
    ],
    "Memory_Bytes": [
        int(df[col].memory_usage(deep=True))
        for col in df.columns
    ]
})

print(dtype_profile.to_string(index=False))

dtype_profile.to_csv(
    REPORTS / "bank_marketing_datatype_inventory.csv",
    index=False
)

# ------------------------------------------------------------
# 3. NUMERIC COLUMN FORMAT INVESTIGATION
# ------------------------------------------------------------

print("\n[3] NUMERIC COLUMN FORMAT INVESTIGATION")

numeric_columns = df.select_dtypes(
    include=["number"]
).columns.tolist()

numeric_results = []

for col in numeric_columns:

    values = df[col]

    result = {
        "Column": col,
        "Dtype": str(values.dtype),
        "Minimum": values.min(),
        "Maximum": values.max(),
        "Decimal_Value_Count": int(
            ((values % 1) != 0).sum()
        ),
        "Zero_Count": int((values == 0).sum()),
        "Negative_Count": int((values < 0).sum()),
        "Unique_Values": int(values.nunique())
    }

    numeric_results.append(result)

    print(
        col,
        "| Dtype:", values.dtype,
        "| Min:", values.min(),
        "| Max:", values.max(),
        "| Decimal values:", result["Decimal_Value_Count"],
        "| Unique:", values.nunique()
    )

numeric_profile = pd.DataFrame(numeric_results)

numeric_profile.to_csv(
    REPORTS / "bank_marketing_numeric_format_investigation.csv",
    index=False
)

# ------------------------------------------------------------
# 4. CATEGORICAL COLUMN FORMAT INVESTIGATION
# ------------------------------------------------------------

print("\n[4] CATEGORICAL COLUMN FORMAT INVESTIGATION")

text_columns = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

categorical_results = []

for col in text_columns:

    values = df[col].astype("string")

    whitespace_count = int(
        (
            values.notna()
            & (values != values.str.strip())
        ).sum()
    )

    uppercase_count = int(
        values.str.contains(
            r"[A-Z]",
            regex=True,
            na=False
        ).sum()
    )

    blank_count = int(
        (values.str.len() == 0).sum()
    )

    result = {
        "Column": col,
        "Dtype": str(df[col].dtype),
        "Unique_Values": int(values.nunique()),
        "Whitespace_Records": whitespace_count,
        "Uppercase_Records": uppercase_count,
        "Blank_Records": blank_count
    }

    categorical_results.append(result)

    print(
        col,
        "| Unique:", result["Unique_Values"],
        "| Whitespace:", whitespace_count,
        "| Uppercase:", uppercase_count,
        "| Blank:", blank_count
    )

    print("Values:", sorted(values.dropna().unique().tolist()))

categorical_profile = pd.DataFrame(categorical_results)

categorical_profile.to_csv(
    REPORTS / "bank_marketing_categorical_format_investigation.csv",
    index=False
)

# ------------------------------------------------------------
# 5. BOOLEAN-LIKE COLUMN INVESTIGATION
# ------------------------------------------------------------

print("\n[5] BOOLEAN-LIKE COLUMN INVESTIGATION")

boolean_columns = [
    "default", "housing", "loan", "y"
]

boolean_results = []

for col in boolean_columns:

    distribution = (
        df[col]
        .value_counts(dropna=False)
        .to_dict()
    )

    boolean_results.append({
        "Column": col,
        "Current_Dtype": str(df[col].dtype),
        "Unique_Values": int(df[col].nunique()),
        "Value_Distribution": str(distribution)
    })

    print("\n", col)
    print(df[col].value_counts(dropna=False).to_string())

pd.DataFrame(boolean_results).to_csv(
    REPORTS / "bank_marketing_boolean_format_investigation.csv",
    index=False
)

# ------------------------------------------------------------
# 6. MONTH FORMAT INVESTIGATION
# ------------------------------------------------------------

print("\n[6] MONTH FORMAT INVESTIGATION")

month_order = [
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec"
]

month_values = (
    df["month"]
    .astype("string")
    .str.strip()
    .str.lower()
)

unexpected_months = sorted(
    set(month_values.dropna().unique()) - set(month_order)
)

print("Month values:", sorted(month_values.unique().tolist()))
print("Unexpected month labels:", unexpected_months)
print("Month distribution:")
print(month_values.value_counts().reindex(month_order).to_string())

# ------------------------------------------------------------
# 7. INTEGER PRECISION AND RANGE INVESTIGATION
# ------------------------------------------------------------

print("\n[7] INTEGER PRECISION AND RANGE INVESTIGATION")

integer_candidates = [
    "age", "balance", "day", "duration",
    "campaign", "pdays", "previous"
]

precision_results = []

for col in integer_candidates:

    values = df[col]

    decimal_count = int(
        ((values % 1) != 0).sum()
    )

    precision_results.append({
        "Column": col,
        "Current_Dtype": str(values.dtype),
        "Minimum": values.min(),
        "Maximum": values.max(),
        "Decimal_Values": decimal_count,
        "Can_Use_Integer_Type": decimal_count == 0
    })

    print(
        col,
        "| Decimal values:", decimal_count,
        "| Integer compatible:", decimal_count == 0
    )

pd.DataFrame(precision_results).to_csv(
    REPORTS / "bank_marketing_integer_precision_audit.csv",
    index=False
)

# ------------------------------------------------------------
# 8. TARGET VARIABLE FORMAT INVESTIGATION
# ------------------------------------------------------------

print("\n[8] TARGET VARIABLE FORMAT INVESTIGATION")

print("Target dtype:", df["y"].dtype)
print("Target unique values:", df["y"].unique().tolist())
print("Target distribution:")
print(df["y"].value_counts().to_string())

# ------------------------------------------------------------
# 9. DATA-TYPE STANDARDIZATION DECISION
# ------------------------------------------------------------

print("\n[9] PROPOSED DATA-TYPE STANDARDIZATION")

proposed_types = {
    "age": "int64",
    "job": "string",
    "marital": "string",
    "education": "string",
    "default": "category",
    "balance": "int64",
    "housing": "category",
    "loan": "category",
    "contact": "category",
    "day": "int8",
    "month": "ordered category",
    "duration": "int64",
    "campaign": "int16",
    "pdays": "int16",
    "previous": "int16",
    "poutcome": "category",
    "y": "category"
}

for col, proposed in proposed_types.items():

    print(
        col,
        "| Current:", df[col].dtype,
        "| Proposed:", proposed
    )

# ------------------------------------------------------------
# 10. SAVE INVESTIGATION SUMMARY
# ------------------------------------------------------------

summary = pd.DataFrame([{
    "Records": len(df),
    "Columns": len(df.columns),
    "Numeric_Columns": len(numeric_columns),
    "Categorical_Columns": len(text_columns),
    "Boolean_Like_Columns": len(boolean_columns),
    "Numeric_Columns_With_Decimals": int(
        (pd.DataFrame(numeric_results)["Decimal_Value_Count"] > 0).sum()
    ),
    "Categorical_Whitespace_Records": int(
        categorical_profile["Whitespace_Records"].sum()
    ),
    "Unexpected_Month_Labels": len(unexpected_months),
    "Missing_Cells": int(df.isna().sum().sum())
}])

print("\n[10] INVESTIGATION SUMMARY")
print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "bank_marketing_datatype_investigation_summary.csv",
    index=False
)

print("\n" + "=" * 100)
print("STEP 2.5.1 DATA TYPE INVESTIGATION COMPLETED")
print("=" * 100)


import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_text_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - DATACO FINAL DATA TYPE AND FORMAT VALIDATION")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(
    INPUT,
    encoding="utf-8-sig",
    low_memory=False,
    dtype={
        "Customer Id": "string",
        "Order Customer Id": "string",
        "Order Id": "string",
        "Order Item Id": "string",
        "Product Card Id": "string",
        "Product Category Id": "string"
    }
)

print("\n[1] DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Memory usage (MB):",
      round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2))

# --------------------------------------------------
# 2. DATA TYPE INVENTORY
# --------------------------------------------------

print("\n[2] DATA TYPE INVENTORY")

dtype_profile = (
    df.dtypes.astype(str)
    .value_counts()
    .rename_axis("Data_Type")
    .reset_index(name="Column_Count")
)

print(dtype_profile.to_string(index=False))

column_inventory = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Missing_Count": [int(df[col].isna().sum()) for col in df.columns],
    "Unique_Count": [int(df[col].nunique(dropna=True)) for col in df.columns]
})

# --------------------------------------------------
# 3. DATE VALIDATION
# --------------------------------------------------

print("\n[3] DATE FORMAT VALIDATION")

date_columns = [
    "order date (DateOrders)",
    "shipping date (DateOrders)"
]

date_audit = []

for col in date_columns:

    parsed = pd.to_datetime(
        df[col],
        errors="coerce"
    )

    invalid = int(parsed.isna().sum())

    date_audit.append({
        "Column": col,
        "Original_Data_Type": str(df[col].dtype),
        "Total_Records": len(df),
        "Valid_Dates": int(parsed.notna().sum()),
        "Invalid_Dates": invalid,
        "Minimum_Date": parsed.min(),
        "Maximum_Date": parsed.max()
    })

    print("\nColumn:", col)
    print("Valid dates:", int(parsed.notna().sum()))
    print("Invalid dates:", invalid)
    print("Minimum:", parsed.min())
    print("Maximum:", parsed.max())

# --------------------------------------------------
# 4. IDENTIFIER VALIDATION
# --------------------------------------------------

print("\n[4] IDENTIFIER FORMAT VALIDATION")

identifier_columns = [
    "Customer Id",
    "Order Customer Id",
    "Order Id",
    "Order Item Id",
    "Product Card Id",
    "Product Category Id"
]

identifier_audit = []

for col in identifier_columns:

    series = df[col].astype("string")

    missing = int(series.isna().sum())

    whitespace = int(
        series.dropna().str.contains(
            r"^\s|\s$|\s{2,}",
            regex=True
        ).sum()
    )

    numeric_dtype = pd.api.types.is_numeric_dtype(series)

    identifier_audit.append({
        "Column": col,
        "Data_Type": str(df[col].dtype),
        "Missing_Count": missing,
        "Unique_Count": int(series.nunique(dropna=True)),
        "Whitespace_Issues": whitespace,
        "Numeric_Data_Type": numeric_dtype
    })

    print(
        col,
        "| Type:", str(df[col].dtype),
        "| Missing:", missing,
        "| Unique:", int(series.nunique(dropna=True)),
        "| Whitespace:", whitespace
    )

# --------------------------------------------------
# 5. NUMERIC COLUMN VALIDATION
# --------------------------------------------------

print("\n[5] NUMERIC COLUMN VALIDATION")

numeric_audit = []

for col in df.columns:

    if pd.api.types.is_numeric_dtype(df[col]):

        series = df[col]

        numeric_audit.append({
            "Column": col,
            "Data_Type": str(series.dtype),
            "Valid_Numeric_Records": int(series.notna().sum()),
            "Missing_Records": int(series.isna().sum()),
            "Infinite_Values": int(
                np.isinf(series.dropna()).sum()
            ) if len(series.dropna()) else 0,
            "Minimum": series.min(),
            "Maximum": series.max()
        })

numeric_audit_df = pd.DataFrame(numeric_audit)

print("Numeric columns detected:", len(numeric_audit_df))

print(
    numeric_audit_df[
        ["Column", "Data_Type", "Missing_Records", "Infinite_Values"]
    ].to_string(index=False)
)

# --------------------------------------------------
# 6. TEXT FORMAT VALIDATION
# --------------------------------------------------

print("\n[6] TEXT FORMAT VALIDATION")

text_columns = df.select_dtypes(
    include=["object", "string"]
).columns.tolist()

text_audit = []

for col in text_columns:

    series = df[col].dropna().astype(str)

    blank_strings = int(series.str.strip().eq("").sum())

    whitespace_issues = int(
        series.str.contains(
            r"^\s|\s$|\s{2,}",
            regex=True
        ).sum()
    )

    text_audit.append({
        "Column": col,
        "Non_Missing_Records": len(series),
        "Blank_Strings": blank_strings,
        "Whitespace_Issues": whitespace_issues,
        "Unique_Values": int(series.nunique())
    })

text_audit_df = pd.DataFrame(text_audit)

print("Text columns:", len(text_columns))
print("Total blank strings:",
      int(text_audit_df["Blank_Strings"].sum()))
print("Total whitespace issues:",
      int(text_audit_df["Whitespace_Issues"].sum()))

# --------------------------------------------------
# 7. MISSING VALUE VALIDATION
# --------------------------------------------------

print("\n[7] MISSING VALUE VALIDATION")

missing_audit = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": [int(df[col].isna().sum()) for col in df.columns],
    "Missing_Percentage": [
        round(df[col].isna().mean() * 100, 4)
        for col in df.columns
    ]
})

missing_audit = missing_audit[
    missing_audit["Missing_Count"] > 0
].sort_values(
    "Missing_Count",
    ascending=False
)

print("Columns containing missing values:", len(missing_audit))

if len(missing_audit):
    print(missing_audit.to_string(index=False))
else:
    print("No missing values found.")

# --------------------------------------------------
# 8. DUPLICATE VALIDATION
# --------------------------------------------------

print("\n[8] DUPLICATE VALIDATION")

exact_duplicates = int(df.duplicated().sum())

order_item_duplicates = int(
    df["Order Item Id"].duplicated().sum()
)

composite_duplicates = int(
    df.duplicated(
        subset=["Order Id", "Order Item Id"]
    ).sum()
)

print("Exact duplicate rows:", exact_duplicates)
print("Duplicate Order Item Id:", order_item_duplicates)
print("Duplicate Order + Order Item combinations:",
      composite_duplicates)

# --------------------------------------------------
# 9. REVIEW FLAG PRESERVATION
# --------------------------------------------------

print("\n[9] REVIEW FLAG VALIDATION")

review_columns = [
    "Geographic_Review_Status",
    "Discount_Rate_Consistency_Status",
    "Item_Total_Precision_Status",
    "Financial_Consistency_Status",
    "Data_Quality_Review_Status"
]

review_audit = []

for col in review_columns:

    if col in df.columns:

        counts = df[col].value_counts(dropna=False)

        print("\n", col)
        print(counts.to_string())

        review_audit.append({
            "Column": col,
            "Missing_Count": int(df[col].isna().sum()),
            "Unique_Status_Count": int(df[col].nunique(dropna=True)),
            "Total_Records": len(df)
        })

    else:
        print("MISSING REVIEW COLUMN:", col)

# --------------------------------------------------
# 10. KEY DATA QUALITY CHECKS
# --------------------------------------------------

print("\n[10] FINAL VALIDATION CHECKS")

checks = {
    "Expected_Record_Count_180519": len(df) == 180519,
    "Expected_Column_Count_59": len(df.columns) == 59,
    "No_Exact_Duplicates": exact_duplicates == 0,
    "No_Duplicate_Order_Item_ID": order_item_duplicates == 0,
    "No_Duplicate_Composite_Key": composite_duplicates == 0,
    "All_Date_Values_Parse": all(
        item["Invalid_Dates"] == 0
        for item in date_audit
    ),
    "All_Identifiers_Are_String": all(
        str(df[col].dtype) == "string"
        for col in identifier_columns
    ),
    "No_Infinite_Numeric_Values": (
        len(numeric_audit_df) == 0
        or numeric_audit_df["Infinite_Values"].sum() == 0
    ),
    "No_Blank_Text_Strings": (
        len(text_audit_df) == 0
        or text_audit_df["Blank_Strings"].sum() == 0
    ),
    "No_Remaining_Text_Whitespace": (
        len(text_audit_df) == 0
        or text_audit_df["Whitespace_Issues"].sum() == 0
    ),
    "All_Review_Columns_Present": all(
        col in df.columns for col in review_columns
    )
}

for name, passed in checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

# --------------------------------------------------
# 11. EXPORT VALIDATION REPORTS
# --------------------------------------------------

column_inventory.to_csv(
    REPORTS / "dataco_final_column_inventory.csv",
    index=False
)

pd.DataFrame(date_audit).to_csv(
    REPORTS / "dataco_final_date_validation.csv",
    index=False
)

pd.DataFrame(identifier_audit).to_csv(
    REPORTS / "dataco_final_identifier_validation.csv",
    index=False
)

numeric_audit_df.to_csv(
    REPORTS / "dataco_final_numeric_validation.csv",
    index=False
)

text_audit_df.to_csv(
    REPORTS / "dataco_final_text_validation.csv",
    index=False
)

missing_audit.to_csv(
    REPORTS / "dataco_final_missing_value_validation.csv",
    index=False
)

pd.DataFrame(review_audit).to_csv(
    REPORTS / "dataco_final_review_flag_validation.csv",
    index=False
)

pd.DataFrame(
    [
        {"Validation_Check": name, "Result": "PASS" if passed else "FAIL"}
        for name, passed in checks.items()
    ]
).to_csv(
    REPORTS / "dataco_final_validation_checklist.csv",
    index=False
)

# --------------------------------------------------
# 12. FINAL RESULT
# --------------------------------------------------

print("\n" + "=" * 100)

if all(checks.values()):
    print("OVERALL STRUCTURAL VALIDATION: PASSED")
else:
    print("OVERALL STRUCTURAL VALIDATION: REVIEW REQUIRED")

print("Records:", len(df))
print("Columns:", len(df.columns))
print("Reports saved in:", REPORTS)

print("=" * 100)

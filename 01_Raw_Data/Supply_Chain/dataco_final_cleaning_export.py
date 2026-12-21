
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

OUTPUT_DIR = (
    ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
)

REPORT_DIR = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = OUTPUT_DIR / "dataco_final_cleaned.csv"

print("=" * 100)
print("NEXUS 360 - DATACO FINAL CLEANING AND EXPORT")
print("=" * 100)

# --------------------------------------------------
# 1. LOAD VALIDATED WORKING DATASET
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

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] INPUT DATASET")
print("Rows:", original_rows)
print("Columns:", original_columns)

# --------------------------------------------------
# 2. FINAL COLUMN DECISIONS
# --------------------------------------------------

print("\n[2] FINAL COLUMN DECISIONS")

columns_to_remove = [
    "Product Description",
    "Product Status"
]

column_decisions = []

for col in columns_to_remove:

    if col not in df.columns:
        raise ValueError(
            "Expected column not found: " + col
        )

    missing_count = int(df[col].isna().sum())
    unique_count = int(df[col].nunique(dropna=True))

    if col == "Product Description":

        if missing_count != len(df):
            raise ValueError(
                "Product Description is not entirely empty."
            )

        reason = "Entirely missing across all records"

    elif col == "Product Status":

        if unique_count != 1 or df[col].dropna().iloc[0] != 0:
            raise ValueError(
                "Product Status is not the expected constant zero."
            )

        reason = "Constant zero; no analytical variation"

    column_decisions.append({
        "Column": col,
        "Missing_Count": missing_count,
        "Unique_Non_Missing_Values": unique_count,
        "Decision": "Excluded",
        "Reason": reason
    })

    print(
        col,
        "| Missing:", missing_count,
        "| Unique:", unique_count,
        "| Decision: Exclude"
    )

# --------------------------------------------------
# 3. REMOVE NON-INFORMATIVE COLUMNS
# --------------------------------------------------

final_df = df.drop(
    columns=columns_to_remove
).copy()

print("\n[3] FINAL DATASET STRUCTURE")
print("Original rows:", original_rows)
print("Final rows:", len(final_df))
print("Original columns:", original_columns)
print("Final columns:", len(final_df.columns))

# --------------------------------------------------
# 4. FINAL PRE-EXPORT CHECKS
# --------------------------------------------------

print("\n[4] PRE-EXPORT VALIDATION")

identifier_columns = [
    "Customer Id",
    "Order Customer Id",
    "Order Id",
    "Order Item Id",
    "Product Card Id",
    "Product Category Id"
]

review_columns = [
    "Geographic_Review_Status",
    "Discount_Rate_Consistency_Status",
    "Item_Total_Precision_Status",
    "Financial_Consistency_Status",
    "Data_Quality_Review_Status"
]

date_columns = [
    "order date (DateOrders)",
    "shipping date (DateOrders)"
]

checks = {}

checks["Expected_Records"] = len(final_df) == 180519
checks["Expected_Final_Columns"] = len(final_df.columns) == 57

checks["No_Exact_Duplicates"] = (
    final_df.duplicated().sum() == 0
)

checks["No_Duplicate_Order_Item_ID"] = (
    final_df["Order Item Id"].duplicated().sum() == 0
)

checks["No_Duplicate_Composite_Key"] = (
    final_df.duplicated(
        subset=["Order Id", "Order Item Id"]
    ).sum() == 0
)

checks["Sensitive_Columns_Absent"] = not any(
    col in final_df.columns
    for col in ["Customer Email", "Customer Password"]
)

checks["Non_Informative_Columns_Absent"] = not any(
    col in final_df.columns
    for col in columns_to_remove
)

checks["All_Identifiers_Are_String"] = all(
    str(final_df[col].dtype) == "string"
    for col in identifier_columns
)

checks["All_Review_Columns_Present"] = all(
    col in final_df.columns
    for col in review_columns
)

checks["All_Dates_Parse"] = all(
    pd.to_datetime(
        final_df[col],
        errors="coerce"
    ).notna().all()
    for col in date_columns
)

checks["No_Infinite_Numeric_Values"] = all(
    np.isfinite(
        final_df[col].dropna().to_numpy()
    ).all()
    for col in final_df.select_dtypes(
        include=["number"]
    ).columns
)

for name, passed in checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

if not all(checks.values()):
    raise ValueError(
        "Pre-export validation failed. Export stopped."
    )

# --------------------------------------------------
# 5. EXPORT FINAL CLEANED DATASET
# --------------------------------------------------

print("\n[5] EXPORTING FINAL DATASET")

final_df.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

print("Export completed:", OUTPUT)

# --------------------------------------------------
# 6. INDEPENDENT RE-IMPORT VALIDATION
# --------------------------------------------------

print("\n[6] RE-IMPORT VALIDATION")

check_df = pd.read_csv(
    OUTPUT,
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

export_checks = {}

export_checks["Exported_Row_Count"] = (
    len(check_df) == len(final_df)
)

export_checks["Exported_Column_Count"] = (
    len(check_df.columns) == len(final_df.columns)
)

export_checks["Column_Order_Preserved"] = (
    check_df.columns.tolist() == final_df.columns.tolist()
)

export_checks["Order_Item_ID_Uniqueness"] = (
    check_df["Order Item Id"].nunique() == len(check_df)
)

export_checks["No_Exact_Duplicates_After_Export"] = (
    check_df.duplicated().sum() == 0
)

export_checks["All_Dates_Parse_After_Export"] = all(
    pd.to_datetime(
        check_df[col],
        errors="coerce"
    ).notna().all()
    for col in date_columns
)

export_checks["Identifiers_Remain_Strings"] = all(
    str(check_df[col].dtype) == "string"
    for col in identifier_columns
)

export_checks["No_Blank_Text_Strings"] = all(
    not check_df[col].dropna().astype(str).str.strip().eq("").any()
    for col in check_df.select_dtypes(
        include=["object", "string"]
    ).columns
)

export_checks["No_Remaining_Text_Whitespace"] = all(
    not check_df[col].dropna().astype(str).str.contains(
        r"^\s|\s$|\s{2,}",
        regex=True
    ).any()
    for col in check_df.select_dtypes(
        include=["object", "string"]
    ).columns
)

for name, passed in export_checks.items():

    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

# --------------------------------------------------
# 7. REVIEW FLAG COUNTS AFTER EXPORT
# --------------------------------------------------

print("\n[7] REVIEW FLAG COUNTS AFTER EXPORT")

review_summary = []

for col in review_columns:

    counts = check_df[col].value_counts(dropna=False)

    print("\n", col)
    print(counts.to_string())

    for status, count in counts.items():

        review_summary.append({
            "Column": col,
            "Status": status,
            "Record_Count": int(count)
        })

# --------------------------------------------------
# 8. CONSOLIDATED EXPORT REPORTS
# --------------------------------------------------

pd.DataFrame(column_decisions).to_csv(
    REPORT_DIR / "dataco_final_column_decisions.csv",
    index=False
)

pd.DataFrame(
    [
        {
            "Validation_Check": name,
            "Result": "PASS" if passed else "FAIL"
        }
        for name, passed in checks.items()
    ] + [
        {
            "Validation_Check": name,
            "Result": "PASS" if passed else "FAIL"
        }
        for name, passed in export_checks.items()
    ]
).to_csv(
    REPORT_DIR / "dataco_final_export_validation.csv",
    index=False
)

pd.DataFrame(review_summary).to_csv(
    REPORT_DIR / "dataco_final_review_summary.csv",
    index=False
)

cleaning_summary = pd.DataFrame([
    {
        "Metric": "Original_Records",
        "Value": original_rows
    },
    {
        "Metric": "Final_Records",
        "Value": len(check_df)
    },
    {
        "Metric": "Original_Columns",
        "Value": original_columns
    },
    {
        "Metric": "Final_Columns",
        "Value": len(check_df.columns)
    },
    {
        "Metric": "Rows_Removed_During_Final_Export",
        "Value": original_rows - len(check_df)
    },
    {
        "Metric": "Columns_Excluded",
        "Value": len(columns_to_remove)
    },
    {
        "Metric": "Exact_Duplicate_Rows_After_Export",
        "Value": int(check_df.duplicated().sum())
    },
    {
        "Metric": "Unique_Order_Item_IDs",
        "Value": int(check_df["Order Item Id"].nunique())
    },
    {
        "Metric": "Overall_Export_Validation",
        "Value": (
            "PASSED"
            if all(export_checks.values())
            else "REVIEW_REQUIRED"
        )
    }
])

cleaning_summary.to_csv(
    REPORT_DIR / "dataco_final_cleaning_summary.csv",
    index=False
)

# --------------------------------------------------
# 9. FINAL RESULT
# --------------------------------------------------

print("\n" + "=" * 100)

if all(export_checks.values()):
    print("FINAL DATACO EXPORT VALIDATION: PASSED")
else:
    print("FINAL DATACO EXPORT VALIDATION: REVIEW REQUIRED")

print("Final records:", len(check_df))
print("Final columns:", len(check_df.columns))
print("Final file:", OUTPUT)

print("\nReports generated:")
print("1. dataco_final_column_decisions.csv")
print("2. dataco_final_export_validation.csv")
print("3. dataco_final_review_summary.csv")
print("4. dataco_final_cleaning_summary.csv")

print("=" * 100)

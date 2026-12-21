
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_datatype_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_text_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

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

print("=" * 90)
print("DATACO - REMAINING WHITESPACE STANDARDIZATION TREATMENT")
print("=" * 90)

target_columns = [
    "Category Name",
    "Customer Street",
    "Order Region"
]

audit = []

for col in target_columns:

    before = df[col].copy()

    non_missing_before = int(before.notna().sum())

    leading_trailing = int(
        before.dropna().astype(str).ne(
            before.dropna().astype(str).str.strip()
        ).sum()
    )

    repeated_internal = int(
        before.dropna().astype(str).str.contains(
            r"\s{2,}", regex=True
        ).sum()
    )

    unique_before = int(before.nunique(dropna=True))

    # Normalize whitespace only.
    df[col] = before.str.strip().str.replace(
        r"\s+",
        " ",
        regex=True
    )

    unique_after = int(df[col].nunique(dropna=True))

    remaining_whitespace = int(
        df[col].dropna().astype(str).str.contains(
            r"^\s|\s$|\s{2,}",
            regex=True
        ).sum()
    )

    audit.append({
        "Column": col,
        "Original_Leading_Trailing_Records": leading_trailing,
        "Original_Repeated_Internal_Space_Records": repeated_internal,
        "Unique_Values_Before": unique_before,
        "Unique_Values_After": unique_after,
        "Remaining_Whitespace_Issues": remaining_whitespace
    })

    print("\nColumn:", col)
    print("Leading/trailing affected:", leading_trailing)
    print("Repeated internal spaces:", repeated_internal)
    print("Unique before:", unique_before)
    print("Unique after:", unique_after)
    print("Remaining whitespace issues:", remaining_whitespace)


# --------------------------------------------------
# EXPORT
# --------------------------------------------------

df.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

audit_df = pd.DataFrame(audit)

audit_df.to_csv(
    REPORTS / "dataco_remaining_whitespace_treatment_audit.csv",
    index=False
)


# --------------------------------------------------
# RE-READ VALIDATION
# --------------------------------------------------

print("\n[EXPORT VALIDATION]")

check = pd.read_csv(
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

print("Original rows:", original_rows)
print("Final rows:", len(check))
print("Original columns:", original_columns)
print("Final columns:", len(check.columns))

print("Exact duplicate rows:", int(check.duplicated().sum()))

for col in target_columns:

    remaining = int(
        check[col].dropna().astype(str).str.contains(
            r"^\s|\s$|\s{2,}",
            regex=True
        ).sum()
    )

    print(
        col,
        "| Remaining whitespace issues:",
        remaining
    )

print(
    "Geographic review flags:",
    int(
        check["Geographic_Review_Status"]
        .eq("Review_State_City_Zipcode_Combination")
        .sum()
    )
)

print(
    "Discount review flags:",
    int(
        check["Discount_Rate_Consistency_Status"]
        .str.startswith("Review").sum()
    )
)

print(
    "Precision review flags:",
    int(
        check["Item_Total_Precision_Status"]
        .str.startswith("Review").sum()
    )
)

print("\nOutput:")
print(OUTPUT)

print(
    "\nAudit:",
    REPORTS / "dataco_remaining_whitespace_treatment_audit.csv"
)

print("\nNo records were removed.")
print("Only whitespace formatting was standardized.")
print("No financial, geographic or identifier values were modified.")

print("\n" + "=" * 90)
print("WHITESPACE STANDARDIZATION TREATMENT COMPLETED")
print("=" * 90)


import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_inconsistency_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_datatype_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    INPUT,
    encoding="utf-8-sig",
    low_memory=False
)

original_rows = len(df)
original_columns = len(df.columns)

print("=" * 90)
print("DATACO - DATE AND DATA TYPE TREATMENT")
print("=" * 90)

print("\n[1] ORIGINAL DATASET")
print("Rows:", original_rows)
print("Columns:", original_columns)


# --------------------------------------------------
# 2. DATE CONVERSION
# --------------------------------------------------

print("\n[2] DATE CONVERSION")

date_columns = [
    "order date (DateOrders)",
    "shipping date (DateOrders)"
]

date_audit = []

for col in date_columns:

    original = df[col].copy()

    converted = pd.to_datetime(
        original,
        errors="coerce"
    )

    invalid_count = int(
        (original.notna() & converted.isna()).sum()
    )

    df[col] = converted

    date_audit.append({
        "Column": col,
        "Original_Non_Missing": int(original.notna().sum()),
        "Successfully_Converted": int(converted.notna().sum()),
        "Invalid_After_Conversion": invalid_count,
        "Final_Data_Type": str(df[col].dtype)
    })

    print("\nColumn:", col)
    print("Final dtype:", df[col].dtype)
    print("Invalid dates:", invalid_count)


# --------------------------------------------------
# 3. IDENTIFIER STANDARDIZATION
# --------------------------------------------------

print("\n[3] IDENTIFIER STANDARDIZATION")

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

    before = df[col].copy()

    # Convert through nullable string dtype.
    converted = before.astype("string")

    df[col] = converted

    identifier_audit.append({
        "Column": col,
        "Original_Data_Type": str(before.dtype),
        "Final_Data_Type": str(df[col].dtype),
        "Missing_Before": int(before.isna().sum()),
        "Missing_After": int(df[col].isna().sum()),
        "Unique_Before": int(before.nunique(dropna=True)),
        "Unique_After": int(df[col].nunique(dropna=True))
    })

    print(
        col,
        "->",
        df[col].dtype,
        "| Unique values:",
        df[col].nunique(dropna=True)
    )


# --------------------------------------------------
# 4. SENSITIVE FIELD EXCLUSION
# --------------------------------------------------

print("\n[4] SENSITIVE FIELD EXCLUSION")

sensitive_columns = [
    "Customer Email",
    "Customer Password"
]

present_sensitive = [
    col for col in sensitive_columns
    if col in df.columns
]

df = df.drop(columns=present_sensitive)

print("Excluded fields:", present_sensitive)
print("Remaining columns:", len(df.columns))


# --------------------------------------------------
# 5. NUMERIC TYPE VALIDATION
# --------------------------------------------------

print("\n[5] NUMERIC TYPE VALIDATION")

numeric_columns = df.select_dtypes(
    include=["number"]
).columns.tolist()

numeric_audit = []

for col in numeric_columns:

    numeric_audit.append({
        "Column": col,
        "Data_Type": str(df[col].dtype),
        "Non_Missing": int(df[col].notna().sum()),
        "Missing": int(df[col].isna().sum())
    })

print("Numeric columns retained:", len(numeric_columns))


# --------------------------------------------------
# 6. EXPORT
# --------------------------------------------------

print("\n[6] EXPORT CLEANED WORKING DATASET")

df.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 7. RE-READ VALIDATION
# --------------------------------------------------

print("\n[7] EXPORT RE-READ VALIDATION")

check = pd.read_csv(
    OUTPUT,
    encoding="utf-8-sig",
    low_memory=False
)

# Verify date parsing on re-read.
date_validation = {}

for col in date_columns:

    parsed = pd.to_datetime(
        check[col],
        errors="coerce"
    )

    date_validation[col] = int(
        (check[col].notna() & parsed.isna()).sum()
    )

    print(
        col,
        "| Invalid after re-read:",
        date_validation[col]
    )

print("\nOriginal rows:", original_rows)
print("Final rows:", len(check))
print("Original columns:", original_columns)
print("Final columns:", len(check.columns))

print(
    "Exact duplicate rows:",
    int(check.duplicated().sum())
)

print(
    "Sensitive columns remaining:",
    [
        col for col in sensitive_columns
        if col in check.columns
    ]
)

print(
    "All identifier columns retained:",
    all(col in check.columns for col in identifier_columns)
)

# --------------------------------------------------
# 8. AUDIT REPORTS
# --------------------------------------------------

pd.DataFrame(date_audit).to_csv(
    REPORTS / "dataco_datetime_treatment_audit.csv",
    index=False
)

pd.DataFrame(identifier_audit).to_csv(
    REPORTS / "dataco_identifier_treatment_audit.csv",
    index=False
)

pd.DataFrame(numeric_audit).to_csv(
    REPORTS / "dataco_numeric_type_treatment_audit.csv",
    index=False
)

print("\nOutput:")
print(OUTPUT)

print("\nAudit reports:")
print(REPORTS / "dataco_datetime_treatment_audit.csv")
print(REPORTS / "dataco_identifier_treatment_audit.csv")
print(REPORTS / "dataco_numeric_type_treatment_audit.csv")

print("\nNo records were intentionally removed.")
print("Sensitive fields excluded from analytical working copy.")
print("Original financial values were not recalculated.")

print("\n" + "=" * 90)
print("DATE AND DATA TYPE TREATMENT COMPLETED")
print("=" * 90)

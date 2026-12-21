
import pandas as pd
import os

# ============================================================
# NEXUS 360 - DATACO MISSING VALUE TREATMENT AND AUDIT
# STEP 2.2.3
# ============================================================

BASE = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    BASE,
    "01_Raw_Data",
    "Supply_Chain",
    "DataCoSupplyChainDataset.csv"
)

OUTPUT_DIR = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Working_Files"
)

REPORT_DIR = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "dataco_missing_treated.csv"
)

AUDIT_FILE = os.path.join(
    REPORT_DIR,
    "dataco_missing_treatment_audit.csv"
)

# ------------------------------------------------------------
# 1. LOAD ORIGINAL DATA
# ------------------------------------------------------------

print("=" * 75)
print("NEXUS 360 - DATACO MISSING VALUE TREATMENT")
print("=" * 75)

df = pd.read_csv(
    INPUT_FILE,
    encoding="latin1",
    low_memory=False
)

original_rows = len(df)

print("\n[1] ORIGINAL DATA")
print("Records:", original_rows)
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 2. CAPTURE ORIGINAL MISSING COUNTS
# ------------------------------------------------------------

target_columns = [
    "Product Description",
    "Order Zipcode",
    "Customer Zipcode",
    "Customer Lname"
]

before_missing = df[target_columns].isna().sum()

print("\n[2] ORIGINAL MISSING VALUES")
print(before_missing.to_string())

# ------------------------------------------------------------
# 3. APPLY EVIDENCE-BASED TREATMENT FLAGS
# ------------------------------------------------------------

# Product Description is entirely empty.
# Retain original null values.

df["Product_Description_Status"] = "Available"

df.loc[
    df["Product Description"].isna(),
    "Product_Description_Status"
] = "Entirely_Missing"

# Order Zipcode:
# Four identified US regions have complete zipcodes.
# Missing values occur in all other regions.
# Retain nulls and document the observed regional pattern.

us_regions = [
    "East of USA",
    "South of  USA",
    "US Center",
    "West of USA"
]

df["Order_Zipcode_Status"] = "Available"

df.loc[
    df["Order Zipcode"].isna()
    & ~df["Order Region"].isin(us_regions),
    "Order_Zipcode_Status"
] = "Structurally_Unavailable_Regional_Pattern"

# Defensive check: any missing zipcode in the four US
# regions must be separately flagged for investigation.

df.loc[
    df["Order Zipcode"].isna()
    & df["Order Region"].isin(us_regions),
    "Order_Zipcode_Status"
] = "Unexpected_Missing_Requires_Investigation"

# Customer Zipcode and Customer Lname:
# No uniquely recoverable values were identified.
# Retain nulls without imputation.

# ------------------------------------------------------------
# 4. CAPTURE POST-TREATMENT MISSING COUNTS
# ------------------------------------------------------------

after_missing = df[target_columns].isna().sum()

print("\n[3] POST-TREATMENT MISSING VALUES")
print(after_missing.to_string())

# ------------------------------------------------------------
# 5. CREATE AUDIT REPORT
# ------------------------------------------------------------

audit_rows = []

treatment_decisions = {
    "Product Description":
        "Retained nulls - entire column is empty",

    "Order Zipcode":
        "Retained nulls - regional unavailability pattern",

    "Customer Zipcode":
        "Retained nulls - no recoverable customer values",

    "Customer Lname":
        "Retained nulls - no recoverable customer values"
}

for column in target_columns:

    missing_before = int(before_missing[column])
    missing_after = int(after_missing[column])

    audit_rows.append({
        "Column": column,
        "Missing_Before": missing_before,
        "Missing_After": missing_after,
        "Values_Imputed": 0,
        "Missing_Values_Removed": 0,
        "Treatment_Decision": treatment_decisions[column],
        "Treatment_Status": (
            "Passed"
            if missing_before == missing_after
            else "Failed"
        )
    })

audit = pd.DataFrame(audit_rows)

audit.to_csv(AUDIT_FILE, index=False)

# ------------------------------------------------------------
# 6. EXPORT WORKING DATASET
# ------------------------------------------------------------

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 7. RE-READ EXPORTED DATA FOR VALIDATION
# ------------------------------------------------------------

check = pd.read_csv(
    OUTPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

print("\n[4] FINAL VALIDATION")

print("Original records:", original_rows)
print("Exported records:", len(check))

print("Original columns:", len(target_columns) + 53)
print("Exported columns:", len(check.columns))

print(
    "Record count preserved:",
    len(check) == original_rows
)

print(
    "Product Description missing:",
    check["Product Description"].isna().sum()
)

print(
    "Order Zipcode missing:",
    check["Order Zipcode"].isna().sum()
)

print(
    "Customer Zipcode missing:",
    check["Customer Zipcode"].isna().sum()
)

print(
    "Customer Lname missing:",
    check["Customer Lname"].isna().sum()
)

print(
    "\nProduct Description status counts:"
)

print(
    check["Product_Description_Status"]
    .value_counts(dropna=False)
    .to_string()
)

print(
    "\nOrder Zipcode status counts:"
)

print(
    check["Order_Zipcode_Status"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n[5] AUDIT VALIDATION")

print(audit.to_string(index=False))

validation_passed = (
    len(check) == original_rows
    and all(
        check[column].isna().sum() == before_missing[column]
        for column in target_columns
    )
    and (
        check["Order_Zipcode_Status"]
        != "Unexpected_Missing_Requires_Investigation"
    ).all()
)

print("\nOVERALL VALIDATION:", (
    "PASSED" if validation_passed else "FAILED"
))

print("\nWorking dataset:")
print(OUTPUT_FILE)

print("\nAudit report:")
print(AUDIT_FILE)

print("\n" + "=" * 75)

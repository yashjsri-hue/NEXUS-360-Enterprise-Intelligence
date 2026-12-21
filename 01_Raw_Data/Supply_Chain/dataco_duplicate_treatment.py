
import pandas as pd
import os

# ============================================================
# NEXUS 360 - DATACO DUPLICATE TREATMENT AND AUDIT
# STEP 2.3.4
# ============================================================

BASE = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Working_Files",
    "dataco_missing_treated.csv"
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
    "dataco_duplicate_treated.csv"
)

AUDIT_FILE = os.path.join(
    REPORT_DIR,
    "dataco_duplicate_treatment_audit.csv"
)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("=" * 75)
print("NEXUS 360 - DATACO DUPLICATE TREATMENT")
print("=" * 75)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

original_rows = len(df)
original_columns = len(df.columns)

print("\n[1] ORIGINAL DATASET")
print("Records:", original_rows)
print("Columns:", original_columns)

# ------------------------------------------------------------
# 2. DUPLICATE VALIDATION BEFORE TREATMENT
# ------------------------------------------------------------

print("\n[2] DUPLICATE VALIDATION BEFORE TREATMENT")

exact_duplicates = int(
    df.duplicated().sum()
)

order_item_missing = int(
    df["Order Item Id"].isna().sum()
)

order_item_duplicates = int(
    df["Order Item Id"].duplicated().sum()
)

order_id_missing = int(
    df["Order Id"].isna().sum()
)

composite_duplicates = int(
    df.duplicated(
        subset=["Order Id", "Order Item Id"]
    ).sum()
)

print("Exact duplicate rows:", exact_duplicates)
print("Missing Order Item Id:", order_item_missing)
print("Duplicate Order Item Id:", order_item_duplicates)
print("Missing Order Id:", order_id_missing)
print("Duplicate composite keys:", composite_duplicates)

# ------------------------------------------------------------
# 3. DETERMINE TREATMENT DECISION
# ------------------------------------------------------------

print("\n[3] DUPLICATE TREATMENT DECISION")

# Earlier investigation found no duplicates.
# Defensive checks ensure this remains true.

if (
    exact_duplicates == 0
    and order_item_duplicates == 0
    and composite_duplicates == 0
    and order_item_missing == 0
    and order_id_missing == 0
):
    treatment_decision = "No_Removal_Required"
    records_removed = 0

else:
    treatment_decision = "Investigation_Required"
    records_removed = 0

# Do not remove records automatically.
# All original records are preserved.

df["Duplicate_Treatment_Status"] = treatment_decision

print("Treatment decision:", treatment_decision)
print("Records removed:", records_removed)

# ------------------------------------------------------------
# 4. EXPORT TREATED DATASET
# ------------------------------------------------------------

print("\n[4] EXPORTING DATASET")

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("Export completed.")

# ------------------------------------------------------------
# 5. RE-READ EXPORTED DATA
# ------------------------------------------------------------

print("\n[5] EXPORTED DATA VALIDATION")

check = pd.read_csv(
    OUTPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

final_rows = len(check)
final_columns = len(check.columns)

final_exact_duplicates = int(
    check.drop(
        columns=["Duplicate_Treatment_Status"]
    ).duplicated().sum()
)

final_item_duplicates = int(
    check["Order Item Id"].duplicated().sum()
)

final_composite_duplicates = int(
    check.duplicated(
        subset=["Order Id", "Order Item Id"]
    ).sum()
)

final_missing_item_ids = int(
    check["Order Item Id"].isna().sum()
)

print("Final records:", final_rows)
print("Final columns:", final_columns)
print("Final exact duplicate rows:", final_exact_duplicates)
print("Final duplicate Order Item Id:", final_item_duplicates)
print("Final duplicate composite keys:", final_composite_duplicates)
print("Final missing Order Item Id:", final_missing_item_ids)

# ------------------------------------------------------------
# 6. CREATE AUDIT REPORT
# ------------------------------------------------------------

audit = pd.DataFrame([
    {
        "Check": "Exact duplicate rows",
        "Before": exact_duplicates,
        "After": final_exact_duplicates,
        "Records_Removed": 0,
        "Decision": "No duplicates detected"
    },
    {
        "Check": "Duplicate Order Item Id",
        "Before": order_item_duplicates,
        "After": final_item_duplicates,
        "Records_Removed": 0,
        "Decision": "Unique row-level identifier"
    },
    {
        "Check": "Duplicate composite keys",
        "Before": composite_duplicates,
        "After": final_composite_duplicates,
        "Records_Removed": 0,
        "Decision": "Composite key unique"
    },
    {
        "Check": "Missing Order Item Id",
        "Before": order_item_missing,
        "After": final_missing_item_ids,
        "Records_Removed": 0,
        "Decision": "No missing identifiers"
    },
    {
        "Check": "Total records",
        "Before": original_rows,
        "After": final_rows,
        "Records_Removed": original_rows - final_rows,
        "Decision": "All records preserved"
    }
])

audit.to_csv(
    AUDIT_FILE,
    index=False
)

# ------------------------------------------------------------
# 7. FINAL VALIDATION
# ------------------------------------------------------------

validation_checks = {
    "Record count preserved":
        final_rows == original_rows,

    "Two audit columns added correctly":
        final_columns == original_columns + 1,

    "No exact duplicate rows":
        final_exact_duplicates == 0,

    "Order Item Id remains unique":
        final_item_duplicates == 0,

    "Composite key remains unique":
        final_composite_duplicates == 0,

    "No missing Order Item Id":
        final_missing_item_ids == 0,

    "All rows marked":
        check["Duplicate_Treatment_Status"]
        .eq(treatment_decision).all()
}

print("\n[6] FINAL VALIDATION")

for name, result in validation_checks.items():
    print(name + ":", result)

validation_passed = all(validation_checks.values())

print(
    "\nOVERALL VALIDATION:",
    "PASSED" if validation_passed else "FAILED"
)

# ------------------------------------------------------------
# 8. OUTPUT FILES
# ------------------------------------------------------------

print("\n[7] OUTPUT FILES")
print("Treated dataset:")
print(OUTPUT_FILE)

print("\nDuplicate audit report:")
print(AUDIT_FILE)

print("\n" + "=" * 75)

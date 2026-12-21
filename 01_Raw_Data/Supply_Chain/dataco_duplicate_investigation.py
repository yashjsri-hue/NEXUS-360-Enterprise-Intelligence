
import pandas as pd
import os

# ============================================================
# NEXUS 360 - DATACO DUPLICATE INVESTIGATION
# STEP 2.3.1 AND 2.3.2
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

REPORT_DIR = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(REPORT_DIR, exist_ok=True)

EXACT_REPORT = os.path.join(
    REPORT_DIR,
    "dataco_exact_duplicate_summary.csv"
)

KEY_REPORT = os.path.join(
    REPORT_DIR,
    "dataco_business_key_duplicate_summary.csv"
)

CONFLICT_REPORT = os.path.join(
    REPORT_DIR,
    "dataco_order_item_id_conflict_summary.csv"
)

# ------------------------------------------------------------
# 1. LOAD WORKING DATASET
# ------------------------------------------------------------

print("=" * 75)
print("NEXUS 360 - DATACO DUPLICATE INVESTIGATION")
print("=" * 75)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

total_rows = len(df)

print("\n[1] DATASET OVERVIEW")
print("Total records:", total_rows)
print("Total columns:", len(df.columns))

# ------------------------------------------------------------
# 2. EXACT DUPLICATE ROW INVESTIGATION
# ------------------------------------------------------------

print("\n[2] EXACT DUPLICATE ROW INVESTIGATION")

exact_duplicate_mask = df.duplicated(keep=False)
exact_duplicate_excess_mask = df.duplicated(keep="first")

duplicate_group_rows = int(exact_duplicate_mask.sum())
excess_duplicate_rows = int(exact_duplicate_excess_mask.sum())

unique_duplicate_groups = int(
    df.loc[exact_duplicate_mask]
    .drop_duplicates()
    .shape[0]
)

print("Rows belonging to duplicate groups:", duplicate_group_rows)
print("Excess duplicate rows:", excess_duplicate_rows)
print("Unique rows represented in duplicate groups:",
      unique_duplicate_groups)

exact_summary = pd.DataFrame([{
    "Total_Records": total_rows,
    "Rows_In_Duplicate_Groups": duplicate_group_rows,
    "Excess_Duplicate_Rows": excess_duplicate_rows,
    "Unique_Rows_In_Duplicate_Groups": unique_duplicate_groups
}])

exact_summary.to_csv(EXACT_REPORT, index=False)

# ------------------------------------------------------------
# 3. ORDER ITEM ID INVESTIGATION
# ------------------------------------------------------------

print("\n[3] ORDER ITEM ID INVESTIGATION")

key = "Order Item Id"

missing_key_rows = int(df[key].isna().sum())

duplicate_key_mask = df[key].duplicated(keep=False)
duplicate_key_excess_mask = df[key].duplicated(keep="first")

duplicate_key_rows = int(duplicate_key_mask.sum())
duplicate_key_excess = int(duplicate_key_excess_mask.sum())

unique_duplicate_key_count = int(
    df.loc[duplicate_key_mask, key].nunique()
)

print("Missing Order Item Id rows:", missing_key_rows)
print("Rows with duplicated Order Item Id:", duplicate_key_rows)
print("Excess duplicate Order Item Id rows:", duplicate_key_excess)
print("Unique duplicated Order Item Id values:",
      unique_duplicate_key_count)

# ------------------------------------------------------------
# 4. CHECK WHETHER DUPLICATE IDS HAVE CONFLICTING RECORDS
# ------------------------------------------------------------

print("\n[4] ORDER ITEM ID CONFLICT INVESTIGATION")

valid_key_df = df[df[key].notna()].copy()

# Hash the complete row content for efficient comparison.
valid_key_df["_Row_Hash"] = pd.util.hash_pandas_object(
    valid_key_df,
    index=False
)

id_group = valid_key_df.groupby(key)["_Row_Hash"].nunique()

conflicting_id_count = int((id_group > 1).sum())

identical_duplicate_id_count = int(
    ((id_group == 1) & (id_group.index.isin(
        valid_key_df.loc[
            valid_key_df[key].duplicated(keep=False), key
        ].unique()
    ))).sum()
)

print("Duplicated IDs with conflicting records:",
      conflicting_id_count)

print("Duplicated IDs with identical records:",
      identical_duplicate_id_count)

conflict_summary = pd.DataFrame([{
    "Duplicated_Order_Item_ID_Values": unique_duplicate_key_count,
    "Identical_Record_ID_Groups": identical_duplicate_id_count,
    "Conflicting_Record_ID_Groups": conflicting_id_count
}])

conflict_summary.to_csv(CONFLICT_REPORT, index=False)

# ------------------------------------------------------------
# 5. ORDER ID INVESTIGATION
# ------------------------------------------------------------

print("\n[5] ORDER ID INVESTIGATION")

order_id = "Order Id"

missing_order_id = int(df[order_id].isna().sum())

unique_order_ids = int(df[order_id].nunique())

duplicate_order_mask = df[order_id].duplicated(keep=False)

duplicate_order_rows = int(duplicate_order_mask.sum())

duplicate_order_values = int(
    df.loc[duplicate_order_mask, order_id].nunique()
)

print("Missing Order Id rows:", missing_order_id)
print("Unique Order Id values:", unique_order_ids)
print("Rows belonging to repeated Order Id groups:",
      duplicate_order_rows)
print("Number of repeated Order Id values:",
      duplicate_order_values)

print(
    "Note: Repeated Order Id values can be legitimate "
    "when orders contain multiple items."
)

# ------------------------------------------------------------
# 6. COMPOSITE KEY INVESTIGATION
# ------------------------------------------------------------

print("\n[6] COMPOSITE KEY INVESTIGATION")

composite_key = ["Order Id", "Order Item Id"]

missing_composite_rows = int(
    df[composite_key].isna().any(axis=1).sum()
)

composite_duplicate_mask = df.duplicated(
    subset=composite_key,
    keep=False
)

composite_excess_mask = df.duplicated(
    subset=composite_key,
    keep="first"
)

composite_duplicate_rows = int(composite_duplicate_mask.sum())

composite_excess_rows = int(composite_excess_mask.sum())

print("Rows with missing composite-key components:",
      missing_composite_rows)

print("Rows belonging to repeated composite-key groups:",
      composite_duplicate_rows)

print("Excess repeated composite-key rows:",
      composite_excess_rows)

# ------------------------------------------------------------
# 7. BUSINESS KEY SUMMARY REPORT
# ------------------------------------------------------------

key_summary = pd.DataFrame([
    {
        "Identifier": "Order Item Id",
        "Total_Records": total_rows,
        "Missing_Rows": missing_key_rows,
        "Unique_Values": int(df[key].nunique()),
        "Rows_In_Duplicate_Groups": duplicate_key_rows,
        "Excess_Duplicate_Rows": duplicate_key_excess,
        "Interpretation": "Potential row-level identifier"
    },
    {
        "Identifier": "Order Id",
        "Total_Records": total_rows,
        "Missing_Rows": missing_order_id,
        "Unique_Values": unique_order_ids,
        "Rows_In_Duplicate_Groups": duplicate_order_rows,
        "Excess_Duplicate_Rows": int(
            df[order_id].duplicated(keep="first").sum()
        ),
        "Interpretation": "Order identifier; repetition may be valid"
    },
    {
        "Identifier": "Order Id + Order Item Id",
        "Total_Records": total_rows,
        "Missing_Rows": missing_composite_rows,
        "Unique_Values": int(
            df.dropna(subset=composite_key)
            .drop_duplicates(subset=composite_key)
            .shape[0]
        ),
        "Rows_In_Duplicate_Groups": composite_duplicate_rows,
        "Excess_Duplicate_Rows": composite_excess_rows,
        "Interpretation": "Composite business key candidate"
    }
])

key_summary.to_csv(KEY_REPORT, index=False)

# ------------------------------------------------------------
# 8. FINAL INVESTIGATION SUMMARY
# ------------------------------------------------------------

print("\n[7] INVESTIGATION SUMMARY")

print("Total records:", total_rows)
print("Exact duplicate excess rows:", excess_duplicate_rows)
print("Missing Order Item Id:", missing_key_rows)
print("Duplicate Order Item Id values:", unique_duplicate_key_count)
print("Conflicting Order Item Id groups:", conflicting_id_count)
print("Repeated Order Id values:", duplicate_order_values)
print("Repeated composite-key excess rows:", composite_excess_rows)

print("\n[8] OUTPUT REPORTS")

print("Exact duplicate report:")
print(EXACT_REPORT)

print("\nBusiness key report:")
print(KEY_REPORT)

print("\nOrder Item Id conflict report:")
print(CONFLICT_REPORT)

print("\nNo records were removed or modified.")

print("\n" + "=" * 75)

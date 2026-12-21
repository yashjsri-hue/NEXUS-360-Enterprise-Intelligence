
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_categorical_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_inconsistency_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("=" * 90)
print("DATACO - CONSOLIDATED INCONSISTENCY TREATMENT")
print("=" * 90)

# --------------------------------------------------
# 1. DISCOUNT RATE CONSISTENCY
# --------------------------------------------------

price = pd.to_numeric(
    df["Order Item Product Price"], errors="coerce"
)

quantity = pd.to_numeric(
    df["Order Item Quantity"], errors="coerce"
)

stored_rate = pd.to_numeric(
    df["Order Item Discount Rate"], errors="coerce"
)

discount = pd.to_numeric(
    df["Order Item Discount"], errors="coerce"
)

gross = price * quantity

actual_rate = discount.div(
    gross.replace(0, np.nan)
)

valid_rate = (
    stored_rate.notna()
    & actual_rate.notna()
    & gross.gt(0)
)

rate_difference = (
    actual_rate - stored_rate
).abs()

# Specific source inconsistency established by investigation:
# Stored rate approximately 6%, actual rate around 5.5%.
six_percent_group = np.isclose(
    stored_rate.fillna(-999),
    0.06,
    atol=0.00001,
    rtol=0
)

discount_flag = (
    valid_rate
    & six_percent_group
    & (rate_difference > 0.001)
)

df["Discount_Rate_Consistency_Status"] = "Consistent"

df.loc[
    ~valid_rate,
    "Discount_Rate_Consistency_Status"
] = "Not_Comparable"

df.loc[
    discount_flag,
    "Discount_Rate_Consistency_Status"
] = "Review_Stored_6pct_Actual_Approx_5_5pct"

print("\n[1] DISCOUNT RATE TREATMENT")
print("Flagged:", int(discount_flag.sum()))


# --------------------------------------------------
# 2. ITEM TOTAL PRECISION CONSISTENCY
# --------------------------------------------------

item_total = pd.to_numeric(
    df["Order Item Total"], errors="coerce"
)

expected_total = gross - discount

valid_total = (
    item_total.notna()
    & expected_total.notna()
)

total_difference = (
    item_total - expected_total
).abs()

# Threshold based on completed investigation.
# Values exceeding half a cent are flagged for review.
precision_flag = (
    valid_total
    & (total_difference > 0.005)
)

df["Item_Total_Precision_Status"] = "Consistent"

df.loc[
    ~valid_total,
    "Item_Total_Precision_Status"
] = "Not_Comparable"

df.loc[
    precision_flag,
    "Item_Total_Precision_Status"
] = "Review_Precision_Difference_Above_0_005"

print("\n[2] ITEM TOTAL PRECISION TREATMENT")
print("Flagged:", int(precision_flag.sum()))


# --------------------------------------------------
# 3. FINANCIAL CONSISTENCY STATUS
# --------------------------------------------------

financial_flag = discount_flag | precision_flag

df["Financial_Consistency_Status"] = "No_Financial_Review_Flag"

df.loc[
    financial_flag,
    "Financial_Consistency_Status"
] = "Financial_Review_Required"

print("\n[3] FINANCIAL CONSISTENCY SUMMARY")
print("Financial review records:", int(financial_flag.sum()))
print("Discount-only records:", int((discount_flag & ~precision_flag).sum()))
print("Precision-only records:", int((precision_flag & ~discount_flag).sum()))
print("Both flags:", int((discount_flag & precision_flag).sum()))


# --------------------------------------------------
# 4. GEOGRAPHIC REVIEW STATUS
# --------------------------------------------------

if "Geographic_Review_Status" in df.columns:

    geographic_flag = (
        df["Geographic_Review_Status"]
        .eq("Review_State_City_Zipcode_Combination")
    )

else:
    geographic_flag = pd.Series(False, index=df.index)

print("\n[4] GEOGRAPHIC REVIEW")
print("Geographic review records:", int(geographic_flag.sum()))


# --------------------------------------------------
# 5. OVERALL DATA QUALITY REVIEW STATUS
# --------------------------------------------------

overall_flag = financial_flag | geographic_flag

df["Data_Quality_Review_Status"] = "No_Review_Flag"

df.loc[
    financial_flag & ~geographic_flag,
    "Data_Quality_Review_Status"
] = "Financial_Review_Required"

df.loc[
    geographic_flag & ~financial_flag,
    "Data_Quality_Review_Status"
] = "Geographic_Review_Required"

df.loc[
    financial_flag & geographic_flag,
    "Data_Quality_Review_Status"
] = "Financial_And_Geographic_Review_Required"


# --------------------------------------------------
# 6. TREATMENT AUDIT
# --------------------------------------------------

audit = pd.DataFrame([
    {
        "Check": "Discount rate inconsistency",
        "Flagged_Records": int(discount_flag.sum()),
        "Treatment": "Preserved original values; flagged for review"
    },
    {
        "Check": "Item total precision",
        "Flagged_Records": int(precision_flag.sum()),
        "Treatment": "Preserved original values; flagged for review"
    },
    {
        "Check": "Financial review",
        "Flagged_Records": int(financial_flag.sum()),
        "Treatment": "Combined financial review flags"
    },
    {
        "Check": "Geographic review",
        "Flagged_Records": int(geographic_flag.sum()),
        "Treatment": "Preserved original geographic values"
    },
    {
        "Check": "Overall data quality review",
        "Flagged_Records": int(overall_flag.sum()),
        "Treatment": "Combined financial and geographic review flags"
    }
])

audit.to_csv(
    REPORTS / "dataco_consolidated_inconsistency_audit.csv",
    index=False
)


# --------------------------------------------------
# 7. EXPORT
# --------------------------------------------------

df.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

print("\n[5] EXPORT VALIDATION")

check = pd.read_csv(
    OUTPUT,
    encoding="utf-8-sig",
    low_memory=False
)

print("Original rows:", original_rows)
print("Final rows:", len(check))
print("Original columns:", original_columns)
print("Final columns:", len(check.columns))

print("Exact duplicate rows:", int(check.duplicated().sum()))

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

print(
    "Overall review flags:",
    int(
        check["Data_Quality_Review_Status"]
        .ne("No_Review_Flag").sum()
    )
)

print(
    "Missing overall review status:",
    int(check["Data_Quality_Review_Status"].isna().sum())
)

print("\nOutput:")
print(OUTPUT)

print("\nAudit:")
print(REPORTS / "dataco_consolidated_inconsistency_audit.csv")

print("\nOriginal financial and geographic values were preserved.")
print("No records were removed.")

print("\n" + "=" * 90)
print("CONSOLIDATED INCONSISTENCY TREATMENT COMPLETED")
print("=" * 90)

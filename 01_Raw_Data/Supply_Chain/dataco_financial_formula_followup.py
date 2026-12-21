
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

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

print("=" * 90)
print("DATACO - FINANCIAL FORMULA FOLLOW-UP")
print("=" * 90)

price = pd.to_numeric(df["Order Item Product Price"], errors="coerce")
qty = pd.to_numeric(df["Order Item Quantity"], errors="coerce")
rate = pd.to_numeric(df["Order Item Discount Rate"], errors="coerce")
discount = pd.to_numeric(df["Order Item Discount"], errors="coerce")
item_total = pd.to_numeric(df["Order Item Total"], errors="coerce")
benefit = pd.to_numeric(df["Benefit per order"], errors="coerce")
profit_ratio = pd.to_numeric(df["Order Item Profit Ratio"], errors="coerce")

gross = price * qty
expected_discount = gross * rate
discount_difference = (discount - expected_discount).abs()

# ---------------------------------------------------------
# 1. INVESTIGATE THE 6% DISCOUNT GROUP
# ---------------------------------------------------------

print("\n[1] SIX-PERCENT DISCOUNT GROUP")

mask = (
    rate.eq(0.06)
    & discount.notna()
    & expected_discount.notna()
)

group = pd.DataFrame({
    "Quantity": qty[mask],
    "Product_Price": price[mask],
    "Gross_Value": gross[mask],
    "Recorded_Discount": discount[mask],
    "Expected_Discount": expected_discount[mask],
    "Absolute_Difference": discount_difference[mask],
    "Recorded_Discount_Rate": (
        discount[mask] / gross[mask].replace(0, np.nan)
    )
})

print("Records with 6% rate:", len(group))
print("Mismatches above 0.01:", int(
    (group["Absolute_Difference"] > 0.01).sum()
))

print("\nGrouped by quantity:")

quantity_summary = group.groupby("Quantity").agg(
    Records=("Recorded_Discount", "size"),
    Mean_Price=("Product_Price", "mean"),
    Mean_Gross_Value=("Gross_Value", "mean"),
    Mean_Recorded_Discount=("Recorded_Discount", "mean"),
    Mean_Expected_Discount=("Expected_Discount", "mean"),
    Mean_Recorded_Rate=("Recorded_Discount_Rate", "mean"),
    Mean_Absolute_Difference=("Absolute_Difference", "mean"),
    Maximum_Absolute_Difference=("Absolute_Difference", "max")
).reset_index()

print(quantity_summary.to_string(index=False))

quantity_summary.to_csv(
    REPORTS / "dataco_six_percent_discount_by_quantity.csv",
    index=False
)

# Safe sample of mismatching records; no customer details.
sample_columns = [
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount Rate",
    "Order Item Discount",
    "Sales",
    "Order Item Total"
]

sample_mask = mask & (discount_difference > 0.01)

sample = df.loc[sample_mask, sample_columns].head(50).copy()

sample["Expected_Discount"] = expected_discount[sample_mask].head(50)
sample["Discount_Difference"] = discount_difference[sample_mask].head(50)
sample["Actual_Discount_Rate"] = (
    discount[sample_mask].head(50)
    / gross[sample_mask].head(50)
)

sample.to_csv(
    REPORTS / "dataco_six_percent_discount_sample.csv",
    index=False
)

print("\nFirst 20 mismatching records:")
print(sample.head(20).to_string(index=False))


# ---------------------------------------------------------
# 2. INVESTIGATE ITEM TOTAL PRECISION
# ---------------------------------------------------------

print("\n[2] ITEM TOTAL PRECISION INVESTIGATION")

expected_total = gross - discount
total_difference = (item_total - expected_total).abs()

for tolerance in [0.000001, 0.0001, 0.001, 0.01, 0.02, 0.05]:
    print(
        "Differences greater than",
        tolerance,
        ":",
        int((total_difference > tolerance).sum())
    )

total_mismatch_mask = total_difference > 0.01

total_sample = df.loc[
    total_mismatch_mask,
    sample_columns
].head(50).copy()

total_sample["Expected_Item_Total"] = expected_total[
    total_mismatch_mask
].head(50)

total_sample["Absolute_Difference"] = total_difference[
    total_mismatch_mask
].head(50)

total_sample.to_csv(
    REPORTS / "dataco_item_total_precision_sample.csv",
    index=False
)

print("Item total mismatch sample exported:", len(total_sample))


# ---------------------------------------------------------
# 3. PROFIT RATIO ROUNDING TEST
# ---------------------------------------------------------

print("\n[3] PROFIT RATIO ROUNDING TEST")

candidate_ratio = benefit.div(
    item_total.replace(0, np.nan)
)

valid = profit_ratio.notna() & candidate_ratio.notna()

rounding_results = []

for decimals in [0, 1, 2, 3, 4]:

    rounded_candidate = candidate_ratio.round(decimals)

    difference = (
        profit_ratio[valid] - rounded_candidate[valid]
    ).abs()

    matches = difference <= 0.000001

    rounding_results.append({
        "Decimal_Places": decimals,
        "Comparable_Records": int(valid.sum()),
        "Exact_Rounded_Matches": int(matches.sum()),
        "Mismatch_Count": int((~matches).sum()),
        "Match_Percentage": round(
            matches.mean() * 100, 4
        )
    })

rounding_df = pd.DataFrame(rounding_results)

print(rounding_df.to_string(index=False))

rounding_df.to_csv(
    REPORTS / "dataco_profit_ratio_rounding_test.csv",
    index=False
)


# ---------------------------------------------------------
# 4. FINAL SUMMARY
# ---------------------------------------------------------

print("\n[4] FINAL INVESTIGATION SUMMARY")

print("6% discount records:", int(mask.sum()))
print("6% discount mismatches:", int(sample_mask.sum()))
print("Item total mismatches above 0.01:",
      int(total_mismatch_mask.sum()))

print("Profit ratio comparable records:", int(valid.sum()))

print("\nReports exported:")
print("dataco_six_percent_discount_by_quantity.csv")
print("dataco_six_percent_discount_sample.csv")
print("dataco_item_total_precision_sample.csv")
print("dataco_profit_ratio_rounding_test.csv")

print("\nNo source values were modified.")
print("No records were removed.")
print("No customer personal information was exported.")

print("\n" + "=" * 90)
print("FINANCIAL FORMULA FOLLOW-UP COMPLETED")
print("=" * 90)

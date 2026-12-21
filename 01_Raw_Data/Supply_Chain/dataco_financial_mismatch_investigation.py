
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
print("DATACO - FINANCIAL FORMULA MISMATCH INVESTIGATION")
print("=" * 90)

# Numeric fields
price = pd.to_numeric(df["Order Item Product Price"], errors="coerce")
quantity = pd.to_numeric(df["Order Item Quantity"], errors="coerce")
discount = pd.to_numeric(df["Order Item Discount"], errors="coerce")
rate = pd.to_numeric(df["Order Item Discount Rate"], errors="coerce")
sales = pd.to_numeric(df["Sales"], errors="coerce")
item_total = pd.to_numeric(df["Order Item Total"], errors="coerce")
benefit = pd.to_numeric(df["Benefit per order"], errors="coerce")
profit_ratio = pd.to_numeric(df["Order Item Profit Ratio"], errors="coerce")

# Candidate formulas
expected_discount = price * rate * quantity
expected_total = (price * quantity) - discount

discount_diff = (discount - expected_discount).abs()
total_diff = (item_total - expected_total).abs()

discount_mismatch = discount_diff > 0.01
total_mismatch = total_diff > 0.01

print("\n[1] DISCOUNT MISMATCH MAGNITUDE")

print("Total discount mismatches:", int(discount_mismatch.sum()))

for tolerance in [0.01, 0.05, 0.10, 0.50, 1.00, 5.00]:
    count = int((discount_diff > tolerance).sum())
    print(
        f"Difference greater than {tolerance:.2f}:",
        count
    )

print("\nDiscount difference statistics:")
print(discount_diff.describe(percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]))

print("\n[2] ITEM TOTAL MISMATCH MAGNITUDE")

print("Total item-total mismatches:", int(total_mismatch.sum()))

for tolerance in [0.01, 0.05, 0.10, 0.50, 1.00, 5.00]:
    count = int((total_diff > tolerance).sum())
    print(
        f"Difference greater than {tolerance:.2f}:",
        count
    )

print("\nItem-total difference statistics:")
print(total_diff.describe(percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]))

# Relationship between the two mismatch groups
print("\n[3] OVERLAP BETWEEN MISMATCH GROUPS")

print("Both discount and item-total mismatch:",
      int((discount_mismatch & total_mismatch).sum()))

print("Only discount mismatch:",
      int((discount_mismatch & ~total_mismatch).sum()))

print("Only item-total mismatch:",
      int((~discount_mismatch & total_mismatch).sum()))

print("Neither mismatch:",
      int((~discount_mismatch & ~total_mismatch).sum()))

# Aggregate mismatch details without customer information
print("\n[4] DISCOUNT MISMATCH GROUPS")

discount_groups = pd.DataFrame({
    "Discount_Rate": rate,
    "Quantity": quantity,
    "Difference": discount_diff
})

discount_groups["Mismatch"] = discount_mismatch

summary = (
    discount_groups[discount_groups["Mismatch"]]
    .groupby(["Discount_Rate", "Quantity"], dropna=False)
    .agg(
        Records=("Difference", "size"),
        Mean_Difference=("Difference", "mean"),
        Maximum_Difference=("Difference", "max")
    )
    .reset_index()
    .sort_values("Records", ascending=False)
)

print(summary.head(15).to_string(index=False))

summary.to_csv(
    REPORTS / "dataco_discount_mismatch_groups.csv",
    index=False
)

# Save safe sample of mismatches
sample_columns = [
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount Rate",
    "Order Item Discount",
    "Sales",
    "Order Item Total"
]

sample = df.loc[
    discount_mismatch | total_mismatch,
    sample_columns
].copy()

sample["Expected_Discount"] = expected_discount[
    discount_mismatch | total_mismatch
]

sample["Discount_Absolute_Difference"] = discount_diff[
    discount_mismatch | total_mismatch
]

sample["Expected_Item_Total"] = expected_total[
    discount_mismatch | total_mismatch
]

sample["Item_Total_Absolute_Difference"] = total_diff[
    discount_mismatch | total_mismatch
]

sample.head(100).to_csv(
    REPORTS / "dataco_financial_mismatch_sample.csv",
    index=False
)

# ---------------------------------------------------------
# PROFIT RATIO INVESTIGATION
# ---------------------------------------------------------

print("\n[5] PROFIT RATIO DISTRIBUTION")

print("Unique profit ratio values:", profit_ratio.nunique())
print("Minimum:", profit_ratio.min())
print("Maximum:", profit_ratio.max())
print("Mean:", profit_ratio.mean())
print("Median:", profit_ratio.median())

print("\nProfit ratio descriptive statistics:")
print(profit_ratio.describe(
    percentiles=[0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99]
))

# Compare alternative candidate denominators.
print("\n[6] PROFIT RATIO CANDIDATE FORMULAS")

candidates = {
    "Benefit / Sales": sales,
    "Benefit / Item Total": item_total,
    "Benefit / Gross Item Value": price * quantity
}

ratio_results = []

for label, denominator in candidates.items():

    expected = benefit.div(
        denominator.replace(0, np.nan)
    )

    valid = profit_ratio.notna() & expected.notna()

    difference = (
        profit_ratio[valid] - expected[valid]
    ).abs()

    row = {
        "Candidate": label,
        "Comparable_Records": int(valid.sum()),
        "Matches_0.0001": int((difference <= 0.0001).sum()),
        "Matches_0.001": int((difference <= 0.001).sum()),
        "Matches_0.01": int((difference <= 0.01).sum()),
        "Mean_Absolute_Difference": difference.mean(),
        "Median_Absolute_Difference": difference.median()
    }

    ratio_results.append(row)

    print("\n", label)
    print("Comparable:", row["Comparable_Records"])
    print("Matches within 0.0001:", row["Matches_0.0001"])
    print("Matches within 0.001:", row["Matches_0.001"])
    print("Matches within 0.01:", row["Matches_0.01"])

pd.DataFrame(ratio_results).to_csv(
    REPORTS / "dataco_profit_ratio_candidate_analysis.csv",
    index=False
)

# Profit ratio relationship with benefit sign
print("\n[7] PROFIT RATIO AND BENEFIT SIGN")

sign_summary = pd.DataFrame({
    "Benefit_Sign": np.select(
        [benefit < 0, benefit == 0, benefit > 0],
        ["Negative", "Zero", "Positive"],
        default="Missing"
    ),
    "Profit_Ratio": profit_ratio
}).groupby("Benefit_Sign").agg(
    Records=("Profit_Ratio", "size"),
    Mean_Ratio=("Profit_Ratio", "mean"),
    Median_Ratio=("Profit_Ratio", "median"),
    Minimum_Ratio=("Profit_Ratio", "min"),
    Maximum_Ratio=("Profit_Ratio", "max")
).reset_index()

print(sign_summary.to_string(index=False))

sign_summary.to_csv(
    REPORTS / "dataco_profit_ratio_by_benefit_sign.csv",
    index=False
)

print("\n[8] REPORTS EXPORTED")

print("dataco_discount_mismatch_groups.csv")
print("dataco_financial_mismatch_sample.csv")
print("dataco_profit_ratio_candidate_analysis.csv")
print("dataco_profit_ratio_by_benefit_sign.csv")

print("\nNo source values were modified.")
print("No records were removed.")
print("No customer personal information was exported.")

print("\n" + "=" * 90)
print("FINANCIAL MISMATCH INVESTIGATION COMPLETED")
print("=" * 90)

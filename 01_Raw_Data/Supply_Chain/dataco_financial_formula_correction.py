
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

rate = pd.to_numeric(df["Order Item Discount Rate"], errors="coerce")
price = pd.to_numeric(df["Order Item Product Price"], errors="coerce")
qty = pd.to_numeric(df["Order Item Quantity"], errors="coerce")
discount = pd.to_numeric(df["Order Item Discount"], errors="coerce")
item_total = pd.to_numeric(df["Order Item Total"], errors="coerce")

gross = price * qty
expected_discount = gross * rate
discount_diff = (discount - expected_discount).abs()
expected_total = gross - discount
total_diff = (item_total - expected_total).abs()

print("=" * 85)
print("DATACO - CORRECTED FINANCIAL FORMULA INVESTIGATION")
print("=" * 85)

# --------------------------------------------------
# 1. FLOATING-POINT DISCOUNT RATE INVESTIGATION
# --------------------------------------------------

print("\n[1] DISCOUNT RATE VALUE INVESTIGATION")

print("Unique discount rate values:", rate.nunique())
print("Values displayed to 4 decimal places:")
print(rate.round(4).value_counts().sort_index().to_string())

near_six = np.isclose(
    rate,
    0.06,
    atol=0.00001,
    rtol=0
)

print("\nRecords approximately equal to 6%:", int(near_six.sum()))

if near_six.any():
    print(
        "Minimum selected rate:",
        rate[near_six].min()
    )
    print(
        "Maximum selected rate:",
        rate[near_six].max()
    )
    print(
        "Distinct stored values in selected group:",
        rate[near_six].nunique()
    )

# --------------------------------------------------
# 2. DISCOUNT MISMATCHES IN THE 6% GROUP
# --------------------------------------------------

print("\n[2] SIX-PERCENT DISCOUNT MISMATCHES")

six_mismatch = near_six & (discount_diff > 0.01)

print("Selected 6% records:", int(near_six.sum()))
print("Mismatches above 0.01:", int(six_mismatch.sum()))

if six_mismatch.any():

    group = pd.DataFrame({
        "Quantity": qty[six_mismatch],
        "Product_Price": price[six_mismatch],
        "Gross_Value": gross[six_mismatch],
        "Recorded_Discount": discount[six_mismatch],
        "Expected_Discount": expected_discount[six_mismatch],
        "Absolute_Difference": discount_diff[six_mismatch],
        "Actual_Discount_Rate": (
            discount[six_mismatch]
            / gross[six_mismatch].replace(0, np.nan)
        )
    })

    summary = group.groupby("Quantity").agg(
        Records=("Recorded_Discount", "size"),
        Mean_Price=("Product_Price", "mean"),
        Mean_Recorded_Discount=("Recorded_Discount", "mean"),
        Mean_Expected_Discount=("Expected_Discount", "mean"),
        Mean_Actual_Rate=("Actual_Discount_Rate", "mean"),
        Mean_Difference=("Absolute_Difference", "mean"),
        Maximum_Difference=("Absolute_Difference", "max")
    ).reset_index()

    print("\nGrouped by quantity:")
    print(summary.to_string(index=False))

    summary.to_csv(
        REPORTS / "dataco_corrected_six_percent_discount_summary.csv",
        index=False
    )

    sample_columns = [
        "Order Item Id",
        "Order Item Product Price",
        "Order Item Quantity",
        "Order Item Discount Rate",
        "Order Item Discount",
        "Sales",
        "Order Item Total"
    ]

    sample = df.loc[six_mismatch, sample_columns].head(100).copy()

    sample["Expected_Discount"] = expected_discount[six_mismatch].head(100)
    sample["Discount_Difference"] = discount_diff[six_mismatch].head(100)

    sample.to_csv(
        REPORTS / "dataco_corrected_six_percent_discount_sample.csv",
        index=False
    )

    print("\nFirst 10 mismatch examples:")
    print(sample.head(10).to_string(index=False))

# --------------------------------------------------
# 3. ITEM TOTAL DIFFERENCE CLASSIFICATION
# --------------------------------------------------

print("\n[3] ITEM TOTAL PRECISION CLASSIFICATION")

print("Total differences above 0.01:", int((total_diff > 0.01).sum()))
print("Total differences above 0.02:", int((total_diff > 0.02).sum()))

mismatch = total_diff > 0.01

if mismatch.any():

    precision_sample = pd.DataFrame({
        "Order Item Id": df.loc[mismatch, "Order Item Id"],
        "Recorded_Item_Total": item_total[mismatch],
        "Calculated_Item_Total": expected_total[mismatch],
        "Absolute_Difference": total_diff[mismatch]
    })

    precision_sample.head(100).to_csv(
        REPORTS / "dataco_corrected_item_total_precision_sample.csv",
        index=False
    )

    print("\nFirst 10 item-total mismatches:")
    print(precision_sample.head(10).to_string(index=False))

# Compare rounded candidate formula.
rounded_expected = expected_total.round(2)
rounding_difference = (item_total - rounded_expected).abs()

print("\nComparison against 2-decimal calculated item total:")
print("Matches within 0.01:",
      int((rounding_difference <= 0.01).sum()))
print("Mismatches above 0.01:",
      int((rounding_difference > 0.01).sum()))

# --------------------------------------------------
# 4. PROFIT RATIO RESIDUAL INVESTIGATION
# --------------------------------------------------

print("\n[4] PROFIT RATIO RESIDUALS")

benefit = pd.to_numeric(df["Benefit per order"], errors="coerce")
ratio = pd.to_numeric(df["Order Item Profit Ratio"], errors="coerce")

candidate = benefit.div(item_total.replace(0, np.nan))

valid = candidate.notna() & ratio.notna()

residual = (ratio[valid] - candidate[valid]).abs()

print("Comparable records:", len(residual))
print("Residual <= 0.01:", int((residual <= 0.01).sum()))
print("Residual > 0.01:", int((residual > 0.01).sum()))
print("Residual median:", residual.median())
print("Residual 95th percentile:", residual.quantile(0.95))
print("Residual maximum:", residual.max())

print("\nNo source values modified.")
print("No records removed.")
print("No customer personal information exported.")

print("\n" + "=" * 85)
print("CORRECTED INVESTIGATION COMPLETED")
print("=" * 85)

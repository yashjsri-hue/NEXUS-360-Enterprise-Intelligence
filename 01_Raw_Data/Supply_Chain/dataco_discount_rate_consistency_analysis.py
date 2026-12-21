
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

price = pd.to_numeric(df["Order Item Product Price"], errors="coerce")
qty = pd.to_numeric(df["Order Item Quantity"], errors="coerce")
stored_rate = pd.to_numeric(df["Order Item Discount Rate"], errors="coerce")
discount = pd.to_numeric(df["Order Item Discount"], errors="coerce")

gross = price * qty

actual_rate = discount.div(gross.replace(0, np.nan))

valid = (
    stored_rate.notna()
    & actual_rate.notna()
    & gross.gt(0)
)

analysis = pd.DataFrame({
    "Stored_Rate": stored_rate[valid].round(4),
    "Actual_Rate": actual_rate[valid],
    "Rate_Difference": (
        actual_rate[valid] - stored_rate[valid]
    ).abs(),
    "Discount": discount[valid],
    "Gross_Value": gross[valid],
    "Quantity": qty[valid]
})

print("=" * 90)
print("DATACO - DISCOUNT RATE CONSISTENCY ANALYSIS")
print("=" * 90)

print("\n[1] OVERALL DISCOUNT RATE COMPARISON")

print("Comparable records:", len(analysis))
print("Stored rate categories:", analysis["Stored_Rate"].nunique())

print("\n[2] STORED RATE VS ACTUAL RATE")

summary = analysis.groupby("Stored_Rate").agg(
    Records=("Actual_Rate", "size"),
    Mean_Actual_Rate=("Actual_Rate", "mean"),
    Median_Actual_Rate=("Actual_Rate", "median"),
    Minimum_Actual_Rate=("Actual_Rate", "min"),
    Maximum_Actual_Rate=("Actual_Rate", "max"),
    Mean_Absolute_Rate_Difference=("Rate_Difference", "mean"),
    Records_Difference_Above_0_0001=(
        "Rate_Difference",
        lambda x: int((x > 0.0001).sum())
    )
).reset_index()

for col in [
    "Mean_Actual_Rate",
    "Median_Actual_Rate",
    "Minimum_Actual_Rate",
    "Maximum_Actual_Rate",
    "Mean_Absolute_Rate_Difference"
]:
    summary[col] = summary[col].round(6)

print(summary.to_string(index=False))

summary.to_csv(
    REPORTS / "dataco_stored_vs_actual_discount_rate.csv",
    index=False
)

# --------------------------------------------------
# 3. RATE DIFFERENCE DISTRIBUTION
# --------------------------------------------------

print("\n[3] RATE DIFFERENCE DISTRIBUTION")

for threshold in [0.0001, 0.001, 0.0025, 0.005, 0.01]:
    count = int(
        (analysis["Rate_Difference"] > threshold).sum()
    )

    print(
        f"Absolute rate difference > {threshold}: {count}"
    )

# --------------------------------------------------
# 4. INVESTIGATE SIX-PERCENT GROUP
# --------------------------------------------------

print("\n[4] SIX-PERCENT GROUP DETAILS")

six = analysis[
    np.isclose(
        analysis["Stored_Rate"],
        0.06,
        atol=0.00001,
        rtol=0
    )
]

print("Records:", len(six))
print("Mean actual rate:", six["Actual_Rate"].mean())
print("Median actual rate:", six["Actual_Rate"].median())
print("Minimum actual rate:", six["Actual_Rate"].min())
print("Maximum actual rate:", six["Actual_Rate"].max())

# --------------------------------------------------
# 5. ITEM TOTAL ROUNDING FOLLOW-UP
# --------------------------------------------------

print("\n[5] ITEM TOTAL ROUNDING FOLLOW-UP")

item_total = pd.to_numeric(
    df["Order Item Total"], errors="coerce"
)

expected_total = gross - discount

valid_total = item_total.notna() & expected_total.notna()

rounded_total = expected_total.round(2)

rounding_diff = (
    item_total[valid_total] - rounded_total[valid_total]
).abs()

print("Comparable records:", len(rounding_diff))
print("Matches within 0.005:", int((rounding_diff <= 0.005).sum()))
print("Differences above 0.005:", int((rounding_diff > 0.005).sum()))
print("Maximum difference:", rounding_diff.max())

print("\nDifference distribution:")
print(rounding_diff.describe(
    percentiles=[0.50, 0.90, 0.95, 0.99, 0.999]
))

# --------------------------------------------------
# 6. EXPORT
# --------------------------------------------------

print("\n[6] REPORT EXPORT")

print(
    "Discount report:",
    REPORTS / "dataco_stored_vs_actual_discount_rate.csv"
)

print("\nNo source values were modified.")
print("No records were removed.")
print("No customer personal information was exported.")

print("\n" + "=" * 90)
print("DISCOUNT RATE CONSISTENCY ANALYSIS COMPLETED")
print("=" * 90)

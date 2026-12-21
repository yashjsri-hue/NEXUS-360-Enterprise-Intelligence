
import os
import pandas as pd
import numpy as np

print("=" * 105)
print("NEXUS 360 - DATACO PROFIT RATIO ROUNDING VALIDATION")
print("=" * 105)

ROOT = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

INPUT_FILE = os.path.join(
    ROOT, "02_Cleaned_Data", "Final_Cleaned_Data",
    "dataco_final_cleaned.csv"
)

OUTPUT_DIR = os.path.join(
    ROOT, "03_Data_Analysis", "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 1. LOAD DATA
# ============================================================

print("\n[1] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

numeric_cols = [
    "Order Item Id",
    "Order Profit Per Order",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Item Total"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Rows:", len(df))
print("Unique orders:", df["Order Id"].nunique())
print("Unique order item IDs:", df["Order Item Id"].nunique())

# ============================================================
# 2. REVERSE-CALCULATE PROFIT RATIO
# ============================================================

print("\n[2] REVERSE-CALCULATED PROFIT RATIO")

df["Reverse_Calculated_Ratio"] = np.where(
    df["Order Item Total"] != 0,
    df["Benefit per order"] / df["Order Item Total"],
    np.nan
)

df["Rounded_Reverse_Ratio"] = (
    df["Reverse_Calculated_Ratio"].round(2)
)

df["Ratio_Difference"] = (
    df["Order Item Profit Ratio"]
    - df["Rounded_Reverse_Ratio"]
)

df["Ratio_Match"] = (
    df["Ratio_Difference"].abs() < 0.000001
)

print(
    "Rows with reverse-calculated ratio:",
    df["Reverse_Calculated_Ratio"].notna().sum()
)

print(
    "Rows where rounded reverse ratio matches source ratio:",
    df["Ratio_Match"].sum()
)

print(
    "Rows where rounded reverse ratio does not match:",
    (~df["Ratio_Match"]).sum()
)

print(
    "Ratio match percentage:",
    round(df["Ratio_Match"].mean() * 100, 4)
)

# ============================================================
# 3. CHECK ROUNDING PRECISION
# ============================================================

print("\n[3] ROUNDING PRECISION ANALYSIS")

precision_results = []

for decimals in [1, 2, 3, 4]:
    rounded_ratio = (
        df["Reverse_Calculated_Ratio"].round(decimals)
    )

    matches = (
        rounded_ratio.sub(df["Order Item Profit Ratio"]).abs()
        < 0.000001
    )

    precision_results.append({
        "Decimal_Places": decimals,
        "Matching_Rows": int(matches.sum()),
        "Mismatch_Rows": int((~matches).sum()),
        "Match_Percentage": matches.mean() * 100
    })

precision_report = pd.DataFrame(precision_results)

print(precision_report.to_string(index=False))

# ============================================================
# 4. SOURCE PROFIT AND ITEM TOTAL VALIDATION
# ============================================================

print("\n[4] SOURCE PROFIT AND ITEM TOTAL VALIDATION")

df["Reverse_Calculated_Profit"] = (
    df["Order Item Total"] * df["Reverse_Calculated_Ratio"]
)

df["Reverse_Profit_Difference"] = (
    df["Benefit per order"] - df["Reverse_Calculated_Profit"]
)

print(
    "Maximum absolute reverse-profit difference:",
    df["Reverse_Profit_Difference"].abs().max()
)

print(
    "Source profit total:",
    df["Benefit per order"].sum()
)

print(
    "Order Item Total:",
    df["Order Item Total"].sum()
)

print(
    "Reverse-calculated ratio average:",
    df["Reverse_Calculated_Ratio"].mean()
)

# ============================================================
# 5. INSPECT RATIO ROUNDING EXAMPLES
# ============================================================

print("\n[5] RATIO ROUNDING SAMPLE")

sample_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Total",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Reverse_Calculated_Ratio",
    "Rounded_Reverse_Ratio",
    "Ratio_Difference",
    "Ratio_Match"
]

sample = (
    df[df["Ratio_Match"] == False]
    .head(25)[sample_columns]
)

print("Non-matching sample rows:", len(sample))
print(sample.to_string(index=False))

# Also inspect records with the largest difference.
largest_difference = (
    df.assign(
        Absolute_Ratio_Difference=df["Ratio_Difference"].abs()
    )
    .sort_values(
        "Absolute_Ratio_Difference",
        ascending=False
    )
    .head(20)[sample_columns]
)

print("\nLargest ratio differences:")
print(largest_difference.to_string(index=False))

# ============================================================
# 6. ORDER-LEVEL PROFIT AGGREGATION
# ============================================================

print("\n[6] ORDER-LEVEL PROFIT AGGREGATION")

order_summary = (
    df.groupby("Order Id")
    .agg(
        Order_Item_Lines=("Order Item Id", "count"),
        Recorded_Profit_Sum=("Benefit per order", "sum"),
        Recorded_Profit_Mean=("Benefit per order", "mean"),
        Recorded_Profit_Min=("Benefit per order", "min"),
        Recorded_Profit_Max=("Benefit per order", "max"),
        Item_Total_Sum=("Order Item Total", "sum")
    )
    .reset_index()
)

print("Unique orders:", len(order_summary))
print(
    "Sum of all recorded row-level profit values:",
    order_summary["Recorded_Profit_Sum"].sum()
)

print(
    "Orders with more than one item line:",
    (order_summary["Order_Item_Lines"] > 1).sum()
)

print(
    "Orders with varying row-level profit values:",
    (
        order_summary["Recorded_Profit_Min"]
        != order_summary["Recorded_Profit_Max"]
    ).sum()
)

# ============================================================
# 7. VALIDATION SUMMARY
# ============================================================

print("\n[7] VALIDATION SUMMARY")

summary = pd.DataFrame({
    "Metric": [
        "Transaction rows",
        "Unique orders",
        "Unique order item IDs",
        "Rows with matching rounded reverse ratio",
        "Rows with non-matching rounded reverse ratio",
        "Ratio match percentage",
        "Source recorded profit total",
        "Order Item Total sum",
        "Orders with multiple item lines",
        "Orders with varying row-level profit values"
    ],
    "Value": [
        len(df),
        df["Order Id"].nunique(),
        df["Order Item Id"].nunique(),
        int(df["Ratio_Match"].sum()),
        int((~df["Ratio_Match"]).sum()),
        df["Ratio_Match"].mean() * 100,
        df["Benefit per order"].sum(),
        df["Order Item Total"].sum(),
        int((order_summary["Order_Item_Lines"] > 1).sum()),
        int(
            (
                order_summary["Recorded_Profit_Min"]
                != order_summary["Recorded_Profit_Max"]
            ).sum()
        )
    ]
})

print(summary.to_string(index=False))

# ============================================================
# 8. EXPORT REPORTS
# ============================================================

print("\n[8] REPORT EXPORT")

reports = {
    "dataco_profit_ratio_rounding_validation.csv":
        df[sample_columns + ["Reverse_Profit_Difference"]],

    "dataco_profit_ratio_precision_comparison.csv":
        precision_report,

    "dataco_profit_ratio_mismatch_sample.csv":
        sample,

    "dataco_order_level_recorded_profit_summary.csv":
        order_summary,

    "dataco_profit_ratio_rounding_summary.csv":
        summary
}

for filename, report in reports.items():
    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False,
        encoding="utf-8-sig"
    )
    print("Exported:", filename)

print("\n" + "=" * 105)
print("PROFIT RATIO ROUNDING VALIDATION COMPLETED")
print("No source data modified.")
print("No final profit KPI approved.")
print("Reports generated:", len(reports))
print("Output folder:", OUTPUT_DIR)
print("=" * 105)


import os
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - DATACO ROW-LEVEL PROFIT FORMULA VALIDATION")
print("=" * 110)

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

columns = [
    "Order Id",
    "Order Item Id",
    "Order Profit Per Order",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Item Total",
    "Sales",
    "Order Item Quantity",
    "Order Item Product Price"
]

for col in columns:
    if col not in df.columns:
        raise ValueError("Missing column: " + col)

numeric_columns = columns[1:]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Rows:", len(df))
print("Unique orders:", df["Order Id"].nunique())

# ============================================================
# 2. SOURCE PROFIT AND BENEFIT COMPARISON
# ============================================================

print("\n[2] SOURCE PROFIT AND BENEFIT COMPARISON")

df["Profit_Benefit_Difference"] = (
    df["Order Profit Per Order"] - df["Benefit per order"]
)

print(
    "Rows with identical profit and benefit:",
    (df["Profit_Benefit_Difference"].abs() < 0.000001).sum()
)

print(
    "Rows with different profit and benefit:",
    (df["Profit_Benefit_Difference"].abs() >= 0.000001).sum()
)

print(
    "Maximum absolute difference:",
    df["Profit_Benefit_Difference"].abs().max()
)

# ============================================================
# 3. ITEM-LEVEL PROFIT PROXY
# ============================================================

print("\n[3] ITEM-LEVEL PROFIT PROXY")

df["Calculated_Item_Profit"] = (
    df["Order Item Total"] * df["Order Item Profit Ratio"]
)

df["Source_Profit_Difference"] = (
    df["Benefit per order"] - df["Calculated_Item_Profit"]
)

df["Absolute_Profit_Difference"] = (
    df["Source_Profit_Difference"].abs()
)

tolerance = 0.01

print(
    "Rows matching within tolerance:",
    (df["Absolute_Profit_Difference"] <= tolerance).sum()
)

print(
    "Rows not matching within tolerance:",
    (df["Absolute_Profit_Difference"] > tolerance).sum()
)

print(
    "Mean absolute difference:",
    df["Absolute_Profit_Difference"].mean()
)

print(
    "Maximum absolute difference:",
    df["Absolute_Profit_Difference"].max()
)

print(
    "Source benefit total:",
    df["Benefit per order"].sum()
)

print(
    "Calculated item profit total:",
    df["Calculated_Item_Profit"].sum()
)

# ============================================================
# 4. SALES AND ORDER ITEM TOTAL COMPARISON
# ============================================================

print("\n[4] SALES AND ORDER ITEM TOTAL COMPARISON")

df["Sales_ItemTotal_Difference"] = (
    df["Sales"] - df["Order Item Total"]
)

print("Sales total:", df["Sales"].sum())
print("Order Item Total:", df["Order Item Total"].sum())

print(
    "Rows where Sales equals Order Item Total:",
    (
        df["Sales_ItemTotal_Difference"].abs()
        < 0.000001
    ).sum()
)

print(
    "Mean absolute difference:",
    df["Sales_ItemTotal_Difference"].abs().mean()
)

# ============================================================
# 5. PROFIT RATIO DISTRIBUTION
# ============================================================

print("\n[5] PROFIT RATIO DISTRIBUTION")

print(
    df["Order Item Profit Ratio"].describe().to_string()
)

print(
    "\nUnique profit ratio values:",
    df["Order Item Profit Ratio"].nunique()
)

print(
    "Minimum ratio:",
    df["Order Item Profit Ratio"].min()
)

print(
    "Maximum ratio:",
    df["Order Item Profit Ratio"].max()
)

# ============================================================
# 6. SELECT ACTUAL INCONSISTENT ORDER SAMPLES
# ============================================================

print("\n[6] ACTUAL INCONSISTENT ORDER SAMPLES")

order_variation = (
    df.groupby("Order Id")
    .agg(
        Line_Count=("Order Item Id", "count"),
        Unique_Profit_Values=("Order Profit Per Order", "nunique")
    )
    .reset_index()
)

inconsistent_ids = order_variation.loc[
    order_variation["Unique_Profit_Values"] > 1,
    "Order Id"
].head(10)

sample = df[
    df["Order Id"].isin(inconsistent_ids)
][
    [
        "Order Id",
        "Order Item Id",
        "Order Profit Per Order",
        "Benefit per order",
        "Order Item Profit Ratio",
        "Order Item Total",
        "Calculated_Item_Profit",
        "Sales",
        "Order Item Quantity",
        "Order Item Product Price"
    ]
].sort_values(["Order Id", "Order Item Id"])

print("Selected orders:", len(inconsistent_ids))
print("Sample transaction rows:", len(sample))

if len(sample) > 0:
    print(sample.to_string(index=False))
else:
    print("WARNING: No sample rows found. Check Order Id data types.")

# ============================================================
# 7. ORDER-LEVEL ADDITIVITY CHECK
# ============================================================

print("\n[7] ORDER-LEVEL ADDITIVITY CHECK")

order_additivity = (
    df.groupby("Order Id")
    .agg(
        Line_Count=("Order Item Id", "count"),
        Source_Profit_Sum=("Benefit per order", "sum"),
        Source_Profit_Mean=("Benefit per order", "mean"),
        Source_Profit_First=("Benefit per order", "first"),
        Item_Profit_Proxy_Sum=("Calculated_Item_Profit", "sum"),
        Order_Item_Total_Sum=("Order Item Total", "sum"),
        Sales_Sum=("Sales", "sum")
    )
    .reset_index()
)

print(
    "Sum of per-order source profit:",
    order_additivity["Source_Profit_Sum"].sum()
)

print(
    "Sum of per-order calculated item profit:",
    order_additivity["Item_Profit_Proxy_Sum"].sum()
)

print(
    "Unique orders:",
    len(order_additivity)
)

# ============================================================
# 8. SUMMARY REPORT
# ============================================================

print("\n[8] VALIDATION SUMMARY")

summary = pd.DataFrame({
    "Metric": [
        "Total transaction rows",
        "Total unique orders",
        "Rows with profit equal to benefit",
        "Rows matching item profit proxy within tolerance",
        "Rows not matching item profit proxy",
        "Source benefit total",
        "Calculated item profit total",
        "Sales total",
        "Order Item Total",
        "Inconsistent orders",
        "Sample orders selected",
        "Sample rows extracted"
    ],
    "Value": [
        len(df),
        df["Order Id"].nunique(),
        int(
            (df["Profit_Benefit_Difference"].abs() < 0.000001).sum()
        ),
        int(
            (df["Absolute_Profit_Difference"] <= tolerance).sum()
        ),
        int(
            (df["Absolute_Profit_Difference"] > tolerance).sum()
        ),
        df["Benefit per order"].sum(),
        df["Calculated_Item_Profit"].sum(),
        df["Sales"].sum(),
        df["Order Item Total"].sum(),
        int((order_variation["Unique_Profit_Values"] > 1).sum()),
        len(inconsistent_ids),
        len(sample)
    ]
})

print(summary.to_string(index=False))

# ============================================================
# 9. EXPORT REPORTS
# ============================================================

print("\n[9] REPORT EXPORT")

reports = {
    "dataco_row_level_profit_validation.csv": df[
        [
            "Order Id",
            "Order Item Id",
            "Order Profit Per Order",
            "Benefit per order",
            "Order Item Profit Ratio",
            "Order Item Total",
            "Calculated_Item_Profit",
            "Source_Profit_Difference",
            "Sales",
            "Sales_ItemTotal_Difference"
        ]
    ],
    "dataco_profit_formula_sample_records.csv": sample,
    "dataco_order_profit_additivity_analysis.csv": order_additivity,
    "dataco_row_level_profit_validation_summary.csv": summary
}

for filename, report in reports.items():
    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False,
        encoding="utf-8-sig"
    )
    print("Exported:", filename)

print("\n" + "=" * 110)
print("ROW-LEVEL PROFIT FORMULA VALIDATION COMPLETED")
print("No source data modified.")
print("No final profit KPI approved.")
print("Reports generated:", len(reports))
print("Output folder:", OUTPUT_DIR)
print("=" * 110)

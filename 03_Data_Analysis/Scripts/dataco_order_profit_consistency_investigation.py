
import os
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - DATACO ORDER PROFIT CONSISTENCY INVESTIGATION")
print("=" * 110)

# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "dataco_final_cleaned.csv"
)

OUTPUT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 2. LOAD DATA
# ============================================================

print("\n[1] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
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

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        "Missing required columns: " + str(missing_columns)
    )

# ============================================================
# 3. DATA TYPE VALIDATION
# ============================================================

print("\n[2] DATA TYPE VALIDATION")

numeric_columns = [
    "Order Profit Per Order",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Item Total",
    "Sales",
    "Order Item Quantity",
    "Order Item Product Price"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

print("Order ID missing:", df["Order Id"].isna().sum())

for col in numeric_columns:
    print(
        col,
        "| Missing:",
        df[col].isna().sum(),
        "| Unique:",
        df[col].nunique()
    )

# ============================================================
# 4. ORDER-LEVEL CONSISTENCY ANALYSIS
# ============================================================

print("\n[3] ORDER-LEVEL PROFIT CONSISTENCY")

order_profile = (
    df.groupby("Order Id")
    .agg(
        Transaction_Lines=("Order Item Id", "count"),

        Unique_Profit_Values=(
            "Order Profit Per Order",
            "nunique"
        ),

        Profit_Min=(
            "Order Profit Per Order",
            "min"
        ),

        Profit_Max=(
            "Order Profit Per Order",
            "max"
        ),

        Profit_Mean=(
            "Order Profit Per Order",
            "mean"
        ),

        Profit_First=(
            "Order Profit Per Order",
            "first"
        ),

        Unique_Benefit_Values=(
            "Benefit per order",
            "nunique"
        ),

        Benefit_Min=(
            "Benefit per order",
            "min"
        ),

        Benefit_Max=(
            "Benefit per order",
            "max"
        ),

        Unique_Profit_Ratios=(
            "Order Item Profit Ratio",
            "nunique"
        ),

        Total_Order_Item_Value=(
            "Order Item Total",
            "sum"
        ),

        Total_Sales=(
            "Sales",
            "sum"
        ),

        Total_Quantity=(
            "Order Item Quantity",
            "sum"
        )
    )
    .reset_index()
)

order_profile["Profit_Consistent"] = (
    order_profile["Unique_Profit_Values"] <= 1
)

order_profile["Benefit_Consistent"] = (
    order_profile["Unique_Benefit_Values"] <= 1
)

order_profile["Profit_Value_Range"] = (
    order_profile["Profit_Max"]
    - order_profile["Profit_Min"]
)

total_orders = len(order_profile)

inconsistent_profit_orders = (
    ~order_profile["Profit_Consistent"]
).sum()

consistent_profit_orders = (
    order_profile["Profit_Consistent"]
).sum()

print("Unique orders:", total_orders)
print("Consistent profit orders:", consistent_profit_orders)
print("Inconsistent profit orders:", inconsistent_profit_orders)

print(
    "Inconsistent profit order rate:",
    round(
        inconsistent_profit_orders / total_orders * 100,
        4
    )
)

# ============================================================
# 5. INCONSISTENCY COMPARISON
# ============================================================

print("\n[4] PROFIT AND BENEFIT CONSISTENCY COMPARISON")

print(
    "Orders with consistent Benefit per order:",
    order_profile["Benefit_Consistent"].sum()
)

print(
    "Orders with inconsistent Benefit per order:",
    (~order_profile["Benefit_Consistent"]).sum()
)

print(
    "Orders with inconsistent profit but consistent benefit:",
    (
        (~order_profile["Profit_Consistent"])
        & order_profile["Benefit_Consistent"]
    ).sum()
)

print(
    "Orders with consistent profit but inconsistent benefit:",
    (
        order_profile["Profit_Consistent"]
        & (~order_profile["Benefit_Consistent"])
    ).sum()
)

# ============================================================
# 6. PROFIT VARIATION DISTRIBUTION
# ============================================================

print("\n[5] PROFIT VALUE VARIATION DISTRIBUTION")

profit_variation = (
    order_profile.groupby("Unique_Profit_Values")
    .agg(
        Order_Count=("Order Id", "count"),
        Average_Order_Lines=("Transaction_Lines", "mean")
    )
    .reset_index()
    .sort_values("Unique_Profit_Values")
)

print(profit_variation.to_string(index=False))

# ============================================================
# 7. SAMPLE INCONSISTENT ORDERS
# ============================================================

print("\n[6] SAMPLE INCONSISTENT ORDERS")

inconsistent_orders = order_profile[
    ~order_profile["Profit_Consistent"]
].copy()

sample_ids = (
    inconsistent_orders
    .sort_values(
        "Unique_Profit_Values",
        ascending=False
    )
    .head(15)["Order Id"]
    .tolist()
)

sample_records = df[
    df["Order Id"].isin(sample_ids)
][
    [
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
].sort_values(
    ["Order Id", "Order Item Id"]
)

print(sample_records.to_string(index=False))

# ============================================================
# 8. CONSISTENT AND INCONSISTENT PROFIT TOTALS
# ============================================================

print("\n[7] PROFIT TOTAL COMPARISON")

consistent_orders = order_profile[
    order_profile["Profit_Consistent"]
]

# One value per consistent order
consistent_profit_total = (
    consistent_orders["Profit_First"].sum()
)

# First value per all orders, for diagnostic comparison only
first_value_all_orders = (
    order_profile["Profit_First"].sum()
)

# Mean value per all orders, for diagnostic comparison only
mean_value_all_orders = (
    order_profile["Profit_Mean"].sum()
)

# Sum of the source column across transaction lines.
# This is NOT automatically an order-level profit total.
raw_line_profit_sum = (
    df["Order Profit Per Order"].sum()
)

print(
    "Consistent-order profit total:",
    round(consistent_profit_total, 2)
)

print(
    "First-value-per-order diagnostic total:",
    round(first_value_all_orders, 2)
)

print(
    "Mean-value-per-order diagnostic total:",
    round(mean_value_all_orders, 2)
)

print(
    "Raw transaction-line column sum:",
    round(raw_line_profit_sum, 2)
)

print(
    "WARNING: Alternative totals are diagnostic only."
)
print(
    "Do not select a final profit KPI until the column meaning is verified."
)

# ============================================================
# 9. PROFIT RATIO AND ORDER VALUE INVESTIGATION
# ============================================================

print("\n[8] PROFIT RATIO AND ORDER VALUE INVESTIGATION")

df["Calculated_Item_Profit_Proxy"] = (
    df["Order Item Total"]
    * df["Order Item Profit Ratio"]
)

print(
    "Sum of Order Item Total:",
    round(df["Order Item Total"].sum(), 2)
)

print(
    "Sum of Sales:",
    round(df["Sales"].sum(), 2)
)

print(
    "Sum of Benefit per order:",
    round(df["Benefit per order"].sum(), 2)
)

print(
    "Sum of calculated item-profit proxy:",
    round(df["Calculated_Item_Profit_Proxy"].sum(), 2)
)

# ============================================================
# 10. ORDER-LEVEL PROFIT SUMMARY
# ============================================================

print("\n[9] ORDER-LEVEL PROFIT SUMMARY")

profit_summary = pd.DataFrame({
    "Metric": [
        "Total unique orders",
        "Consistent profit orders",
        "Inconsistent profit orders",
        "Consistent profit order rate percent",
        "Inconsistent profit order rate percent",
        "Consistent-order profit total",
        "First-value diagnostic total",
        "Mean-value diagnostic total",
        "Raw transaction-line profit sum",
        "Orders with consistent benefit",
        "Orders with inconsistent benefit"
    ],

    "Value": [
        total_orders,
        consistent_profit_orders,
        inconsistent_profit_orders,
        round(
            consistent_profit_orders / total_orders * 100,
            4
        ),
        round(
            inconsistent_profit_orders / total_orders * 100,
            4
        ),
        round(consistent_profit_total, 2),
        round(first_value_all_orders, 2),
        round(mean_value_all_orders, 2),
        round(raw_line_profit_sum, 2),
        int(order_profile["Benefit_Consistent"].sum()),
        int((~order_profile["Benefit_Consistent"]).sum())
    ]
})

print(profit_summary.to_string(index=False))

# ============================================================
# 11. EXPORT REPORTS
# ============================================================

print("\n[10] REPORT EXPORT")

reports = {
    "dataco_order_profit_consistency_profile.csv":
        order_profile,

    "dataco_order_profit_variation_distribution.csv":
        profit_variation,

    "dataco_inconsistent_order_profit_samples.csv":
        sample_records,

    "dataco_order_profit_investigation_summary.csv":
        profit_summary
}

for filename, report in reports.items():

    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

print("\n" + "=" * 110)
print("DATACO ORDER PROFIT CONSISTENCY INVESTIGATION COMPLETED")
print("Total orders:", total_orders)
print("Inconsistent profit orders:", inconsistent_profit_orders)
print("Reports generated:", len(reports))
print("No final profit formula has been selected.")
print("Output folder:", OUTPUT_DIR)
print("=" * 110)


import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - SHIPPING MODE AND DELIVERY EFFICIENCY ANALYSIS
# STEP 3.3.3.2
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

OUTPUT_FOLDER = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Supply_Chain_Advanced_Analysis"
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("=" * 105)
print("NEXUS 360 - SHIPPING MODE AND DELIVERY EFFICIENCY ANALYSIS")
print("STEP 3.3.3.2")
print("=" * 105)

# ------------------------------------------------------------
# 1. INPUT VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

df = pd.read_csv(INPUT_FILE)

print("Input file:", os.path.basename(INPUT_FILE))
print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Order Id",
    "Order Item Total",
    "Order Item Quantity",
    "Shipping Mode",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing: {missing_columns}"
    )

print("Required columns: PASS")

# ------------------------------------------------------------
# 2. DATA PREPARATION
# ------------------------------------------------------------

print("\n[2] DATA PREPARATION")

df["Order Id"] = (
    df["Order Id"].astype("string").str.strip()
)

df["Shipping Mode"] = (
    df["Shipping Mode"].astype("string").str.strip()
)

df["Delivery Status"] = (
    df["Delivery Status"].astype("string").str.strip()
)

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

if df["Order Id"].isna().any() or df["Order Id"].eq("").any():
    raise ValueError("Missing Order Id values detected.")

if df["Shipping Mode"].isna().any() or df["Shipping Mode"].eq("").any():
    raise ValueError("Missing Shipping Mode values detected.")

if df[numeric_columns].isna().any().any():
    raise ValueError("Missing or invalid numeric values detected.")

print("Missing Order IDs:", df["Order Id"].isna().sum())
print("Missing Shipping Modes:", df["Shipping Mode"].isna().sum())
print("Missing numeric values:", df[numeric_columns].isna().sum().sum())

print("\nShipping modes detected:")
print(df["Shipping Mode"].value_counts().to_string())

# ------------------------------------------------------------
# 3. ORDER-LEVEL SHIPPING MODE CONSISTENCY
# ------------------------------------------------------------

print("\n[3] ORDER-LEVEL CONSISTENCY VALIDATION")

consistency_columns = [
    "Shipping Mode",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

consistency_results = []

for col in consistency_columns:

    unique_counts = (
        df.groupby("Order Id")[col]
        .nunique(dropna=False)
    )

    inconsistent_orders = int(
        (unique_counts > 1).sum()
    )

    consistency_results.append({
        "Field": col,
        "Inconsistent_Orders": inconsistent_orders,
        "Status": (
            "PASS" if inconsistent_orders == 0 else "REVIEW"
        )
    })

consistency_report = pd.DataFrame(
    consistency_results
)

print(consistency_report.to_string(index=False))

if (consistency_report["Inconsistent_Orders"] > 0).any():
    raise ValueError(
        "Order-level inconsistency detected. "
        "Investigate before aggregation."
    )

# ------------------------------------------------------------
# 4. ORDER-LEVEL AGGREGATION
# ------------------------------------------------------------

print("\n[4] ORDER-LEVEL AGGREGATION")

order_level = (
    df.groupby("Order Id", as_index=False)
    .agg(
        Order_Revenue=("Order Item Total", "sum"),
        Total_Units=("Order Item Quantity", "sum"),
        Order_Item_Count=("Order Id", "size"),
        Shipping_Mode=("Shipping Mode", "first"),
        Delivery_Status=("Delivery Status", "first"),
        Actual_Shipping_Days=("Days for shipping (real)", "first"),
        Scheduled_Shipping_Days=("Days for shipment (scheduled)", "first")
    )
)

order_level["Shipping_Delay_Days"] = (
    order_level["Actual_Shipping_Days"]
    - order_level["Scheduled_Shipping_Days"]
)

order_level["Is_Late"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("late delivery")
)

order_level["Is_Advance"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("advance shipping")
)

order_level["Is_On_Time"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("shipping on time")
)

order_level["Is_Canceled"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("shipping canceled")
)

print("Unique orders:", len(order_level))
print("Shipping modes:", order_level["Shipping_Mode"].nunique())

# ------------------------------------------------------------
# 5. SHIPPING MODE PERFORMANCE
# ------------------------------------------------------------

print("\n[5] SHIPPING MODE PERFORMANCE")

shipping_summary = (
    order_level.groupby("Shipping_Mode", as_index=False)
    .agg(
        Total_Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Order_Revenue=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Shipping_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean"),
        Late_Orders=("Is_Late", "sum"),
        Advance_Orders=("Is_Advance", "sum"),
        On_Time_Orders=("Is_On_Time", "sum"),
        Canceled_Orders=("Is_Canceled", "sum")
    )
)

total_orders = len(order_level)
total_revenue = order_level["Order_Revenue"].sum()

shipping_summary["Order_Share_Percent"] = (
    shipping_summary["Total_Orders"] / total_orders * 100
)

shipping_summary["Revenue_Share_Percent"] = (
    shipping_summary["Order_Revenue"] / total_revenue * 100
)

for status, count_col in [
    ("Late", "Late_Orders"),
    ("Advance", "Advance_Orders"),
    ("On_Time", "On_Time_Orders"),
    ("Canceled", "Canceled_Orders")
]:
    shipping_summary[f"{status}_Rate_Percent"] = (
        shipping_summary[count_col]
        / shipping_summary["Total_Orders"] * 100
    )

shipping_summary = shipping_summary.sort_values(
    "Total_Orders", ascending=False
).reset_index(drop=True)

print(shipping_summary.to_string(index=False))

# ------------------------------------------------------------
# 6. DELIVERY STATUS DISTRIBUTION BY SHIPPING MODE
# ------------------------------------------------------------

print("\n[6] DELIVERY STATUS DISTRIBUTION BY SHIPPING MODE")

status_distribution = (
    order_level.groupby(
        ["Shipping_Mode", "Delivery_Status"],
        dropna=False
    )
    .agg(
        Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum")
    )
    .reset_index()
)

status_distribution["Mode_Order_Total"] = (
    status_distribution.groupby("Shipping_Mode")["Orders"]
    .transform("sum")
)

status_distribution["Mode_Order_Share_Percent"] = (
    status_distribution["Orders"]
    / status_distribution["Mode_Order_Total"] * 100
)

print(status_distribution.to_string(index=False))

# ------------------------------------------------------------
# 7. SHIPPING MODE EFFICIENCY RANKING
# ------------------------------------------------------------

print("\n[7] SHIPPING MODE EFFICIENCY RANKING")

efficiency = shipping_summary[
    [
        "Shipping_Mode",
        "Total_Orders",
        "Late_Rate_Percent",
        "On_Time_Rate_Percent",
        "Advance_Rate_Percent",
        "Canceled_Rate_Percent",
        "Average_Shipping_Delay_Days",
        "Average_Actual_Shipping_Days"
    ]
].copy()

# Rank based on late-delivery rate only.
# Lowest late rate receives rank 1.
efficiency["Late_Delivery_Rank"] = (
    efficiency["Late_Rate_Percent"]
    .rank(method="dense", ascending=True)
    .astype(int)
)

efficiency = efficiency.sort_values(
    ["Late_Delivery_Rank", "Shipping_Mode"]
).reset_index(drop=True)

print(efficiency.to_string(index=False))

# ------------------------------------------------------------
# 8. RECONCILIATION VALIDATION
# ------------------------------------------------------------

print("\n[8] RECONCILIATION VALIDATION")

order_count_by_mode = shipping_summary["Total_Orders"].sum()
revenue_by_mode = shipping_summary["Order_Revenue"].sum()

source_revenue = df["Order Item Total"].sum()

print("Unique orders:", total_orders)
print("Orders across shipping modes:", order_count_by_mode)
print("Source order-item revenue:", f"{source_revenue:,.2f}")
print("Revenue across shipping modes:", f"{revenue_by_mode:,.2f}")

if order_count_by_mode != total_orders:
    raise ValueError("Shipping mode order count reconciliation failed.")

if not np.isclose(
    source_revenue,
    revenue_by_mode,
    atol=0.01,
    rtol=0
):
    raise ValueError("Shipping mode revenue reconciliation failed.")

print("Order count reconciliation: PASS")
print("Revenue reconciliation: PASS")

# ------------------------------------------------------------
# 9. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[9] BUSINESS OBSERVATIONS")

observations = []

for _, row in shipping_summary.iterrows():

    mode = row["Shipping_Mode"]

    observations.append({
        "Shipping_Mode": mode,
        "Orders": int(row["Total_Orders"]),
        "Order_Share_Percent": row["Order_Share_Percent"],
        "Late_Delivery_Rate_Percent": row["Late_Rate_Percent"],
        "On_Time_Rate_Percent": row["On_Time_Rate_Percent"],
        "Average_Shipping_Delay_Days": row["Average_Shipping_Delay_Days"],
        "Business_Observation": (
            f"{mode} has {int(row['Total_Orders']):,} orders, "
            f"a late-delivery rate of "
            f"{row['Late_Rate_Percent']:.2f}%, "
            f"and an average shipping delay of "
            f"{row['Average_Shipping_Delay_Days']:.2f} days."
        )
    })

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 10. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[10] REPORT EXPORT")

outputs = {
    "dataco_shipping_mode_performance.csv": shipping_summary,
    "dataco_shipping_mode_delivery_status_distribution.csv": status_distribution,
    "dataco_shipping_mode_efficiency_ranking.csv": efficiency,
    "dataco_shipping_mode_consistency_validation.csv": consistency_report,
    "dataco_shipping_mode_business_observations.csv": observations_df
}

for filename, data in outputs.items():

    output_path = os.path.join(
        OUTPUT_FOLDER, filename
    )

    data.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

# ------------------------------------------------------------
# 11. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[11] FINAL VALIDATION")

for filename, data in outputs.items():

    path = os.path.join(
        OUTPUT_FOLDER, filename
    )

    check = pd.read_csv(path)

    if check.empty:
        raise ValueError(
            f"Empty output report: {filename}"
        )

    print(
        filename,
        "| Rows:", len(check),
        "| Columns:", len(check.columns),
        "| PASS"
    )

if len(order_level) != 65752:
    raise ValueError("Unexpected unique order count.")

if len(shipping_summary) != df["Shipping Mode"].nunique():
    raise ValueError("Shipping mode count mismatch.")

print("\n" + "=" * 105)
print("SHIPPING MODE AND DELIVERY EFFICIENCY ANALYSIS COMPLETED")
print("=" * 105)

print("Source rows:", len(df))
print("Unique orders:", len(order_level))
print("Shipping modes analyzed:", len(shipping_summary))
print("Status combinations:", len(status_distribution))
print("Efficiency ranking records:", len(efficiency))
print("Reports generated:", len(outputs))
print("Order count reconciliation: PASS")
print("Revenue reconciliation: PASS")
print("Source dataset modified: NO")
print("Final validation: PASS")

print("=" * 105)

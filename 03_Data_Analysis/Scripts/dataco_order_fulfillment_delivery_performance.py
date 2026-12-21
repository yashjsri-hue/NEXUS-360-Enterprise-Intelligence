
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ORDER FULFILLMENT AND DELIVERY PERFORMANCE
# STEP 3.3.3.1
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

print("=" * 100)
print("NEXUS 360 - ORDER FULFILLMENT AND DELIVERY PERFORMANCE")
print("STEP 3.3.3.1")
print("=" * 100)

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

df["Order Id"] = df["Order Id"].astype("string").str.strip()

if df["Order Id"].isna().any() or df["Order Id"].eq("").any():
    raise ValueError("Missing or blank Order Id values detected.")

print("Missing Order Id:", df["Order Id"].isna().sum())
print("Missing order-item revenue:", df["Order Item Total"].isna().sum())
print("Missing actual shipping days:", df["Days for shipping (real)"].isna().sum())
print("Missing scheduled shipping days:", df["Days for shipment (scheduled)"].isna().sum())

# ------------------------------------------------------------
# 3. ORDER-LEVEL CONSISTENCY VALIDATION
# ------------------------------------------------------------

print("\n[3] ORDER-LEVEL CONSISTENCY VALIDATION")

consistency_columns = [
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

consistency_report = pd.DataFrame(consistency_results)

print(consistency_report.to_string(index=False))

# Do not calculate order-level delivery metrics using
# inconsistent values.
if (consistency_report["Inconsistent_Orders"] > 0).any():
    raise ValueError(
        "Order-level delivery fields are inconsistent. "
        "Investigate before continuing."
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
        Delivery_Status=("Delivery Status", "first"),
        Actual_Shipping_Days=("Days for shipping (real)", "first"),
        Scheduled_Shipping_Days=("Days for shipment (scheduled)", "first")
    )
)

order_level["Shipping_Delay_Days"] = (
    order_level["Actual_Shipping_Days"]
    - order_level["Scheduled_Shipping_Days"]
)

order_level["Is_Late_Delivery"] = (
    order_level["Delivery_Status"]
    .astype("string")
    .str.strip()
    .str.casefold()
    .eq("late delivery")
)

print("Unique orders:", len(order_level))
print("Total order-item revenue:", f"{order_level['Order_Revenue'].sum():,.2f}")
print("Total units:", f"{order_level['Total_Units'].sum():,.0f}")
print("Average revenue per order:", f"{order_level['Order_Revenue'].mean():,.2f}")
print("Average actual shipping days:", f"{order_level['Actual_Shipping_Days'].mean():,.4f}")
print("Average scheduled shipping days:", f"{order_level['Scheduled_Shipping_Days'].mean():,.4f}")
print("Average shipping delay:", f"{order_level['Shipping_Delay_Days'].mean():,.4f}")

# ------------------------------------------------------------
# 5. OVERALL FULFILLMENT KPI SUMMARY
# ------------------------------------------------------------

print("\n[5] OVERALL FULFILLMENT KPI SUMMARY")

total_orders = len(order_level)

late_orders = int(
    order_level["Is_Late_Delivery"].sum()
)

overall_summary = pd.DataFrame([{
    "Total_Orders": total_orders,
    "Total_Order_Item_Revenue": order_level["Order_Revenue"].sum(),
    "Total_Units": order_level["Total_Units"].sum(),
    "Average_Order_Revenue": order_level["Order_Revenue"].mean(),
    "Average_Actual_Shipping_Days": order_level["Actual_Shipping_Days"].mean(),
    "Average_Scheduled_Shipping_Days": order_level["Scheduled_Shipping_Days"].mean(),
    "Average_Shipping_Delay_Days": order_level["Shipping_Delay_Days"].mean(),
    "Late_Delivery_Orders": late_orders,
    "Late_Delivery_Rate_Percent": (
        late_orders / total_orders * 100
        if total_orders else np.nan
    )
}])

print(overall_summary.to_string(index=False))

# ------------------------------------------------------------
# 6. DELIVERY STATUS PERFORMANCE
# ------------------------------------------------------------

print("\n[6] DELIVERY STATUS PERFORMANCE")

delivery_summary = (
    order_level.groupby("Delivery_Status", dropna=False)
    .agg(
        Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Order_Revenue=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Shipping_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean")
    )
    .reset_index()
)

delivery_summary["Order_Share_Percent"] = (
    delivery_summary["Orders"] / total_orders * 100
)

delivery_summary["Revenue_Share_Percent"] = (
    delivery_summary["Order_Revenue"]
    / order_level["Order_Revenue"].sum() * 100
)

print(delivery_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. DELIVERY OUTCOME VALIDATION
# ------------------------------------------------------------

print("\n[7] DELIVERY OUTCOME VALIDATION")

status_total = delivery_summary["Orders"].sum()

print("Orders in order-level dataset:", total_orders)
print("Orders across delivery statuses:", status_total)

if status_total != total_orders:
    raise ValueError("Delivery status order counts do not reconcile.")

print("Delivery status reconciliation: PASS")

# ------------------------------------------------------------
# 8. ORDER REVENUE RECONCILIATION
# ------------------------------------------------------------

print("\n[8] ORDER REVENUE RECONCILIATION")

source_revenue = df["Order Item Total"].sum()
aggregated_revenue = order_level["Order_Revenue"].sum()

revenue_difference = (
    source_revenue - aggregated_revenue
)

print("Source order-item revenue:", f"{source_revenue:,.2f}")
print("Order-level aggregated revenue:", f"{aggregated_revenue:,.2f}")
print("Difference:", f"{revenue_difference:,.8f}")

if not np.isclose(
    source_revenue,
    aggregated_revenue,
    atol=0.01,
    rtol=0
):
    raise ValueError("Order revenue reconciliation failed.")

print("Revenue reconciliation: PASS")

# ------------------------------------------------------------
# 9. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[9] BUSINESS OBSERVATIONS")

observations = []

observations.append({
    "Observation_ID": "OBS-01",
    "Area": "Order volume",
    "Finding": f"The dataset contains {total_orders:,} unique orders.",
    "Business_Interpretation": "This establishes the order-level fulfillment baseline."
})

observations.append({
    "Observation_ID": "OBS-02",
    "Area": "Delivery performance",
    "Finding": f"{late_orders:,} orders are classified as late deliveries.",
    "Business_Interpretation": "Late delivery volume should be monitored as an operational risk."
})

observations.append({
    "Observation_ID": "OBS-03",
    "Area": "Delivery performance",
    "Finding": (
        f"Late delivery rate is "
        f"{late_orders / total_orders * 100:.2f}%."
    ),
    "Business_Interpretation": "A high rate indicates potential fulfillment and service-level concerns."
})

observations.append({
    "Observation_ID": "OBS-04",
    "Area": "Shipping duration",
    "Finding": (
        f"Average shipping delay is "
        f"{order_level['Shipping_Delay_Days'].mean():.2f} days."
    ),
    "Business_Interpretation": "Positive delay means actual shipping took longer than scheduled."
})

observations.append({
    "Observation_ID": "OBS-05",
    "Area": "Revenue",
    "Finding": (
        f"Total order-item revenue is "
        f"{aggregated_revenue:,.2f} dataset currency units."
    ),
    "Business_Interpretation": "Revenue is aggregated from item-level records to the order level."
})

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 10. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[10] REPORT EXPORT")

outputs = {
    "dataco_order_level_fulfillment_analysis.csv": order_level,
    "dataco_overall_fulfillment_kpi_summary.csv": overall_summary,
    "dataco_delivery_status_performance.csv": delivery_summary,
    "dataco_delivery_field_consistency_validation.csv": consistency_report,
    "dataco_order_fulfillment_business_observations.csv": observations_df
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

for filename in outputs:

    path = os.path.join(OUTPUT_FOLDER, filename)

    check = pd.read_csv(path)

    if check.empty:
        raise ValueError(
            f"Empty report: {filename}"
        )

    print(
        filename,
        "| Rows:", len(check),
        "| Columns:", len(check.columns),
        "| PASS"
    )

if len(order_level) != 65752:
    raise ValueError("Unexpected order count.")

if len(observations_df) != 5:
    raise ValueError("Business observation count mismatch.")

print("\n" + "=" * 100)
print("ORDER FULFILLMENT AND DELIVERY PERFORMANCE COMPLETED")
print("=" * 100)

print("Source transaction rows:", len(df))
print("Unique orders analyzed:", len(order_level))
print("Delivery statuses analyzed:", len(delivery_summary))
print("Business observations:", len(observations_df))
print("Revenue reconciliation: PASS")
print("Order-level consistency: PASS")
print("Source dataset modified: NO")
print("Reports generated:", len(outputs))
print("Final validation: PASS")

print("=" * 100)

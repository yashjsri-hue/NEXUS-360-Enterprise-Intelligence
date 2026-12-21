
# ================================================================
# NEXUS 360 - ORDER PRIORITY AND FULFILLMENT RISK ANALYSIS
# STEP 3.3.3.7
# ================================================================

import os
import numpy as np
import pandas as pd

print("=" * 110)
print("NEXUS 360 - ORDER PRIORITY AND FULFILLMENT RISK ANALYSIS")
print("STEP 3.3.3.7")
print("=" * 110)

# ================================================================
# [1] PATH CONFIGURATION
# ================================================================

ROOT = (
    "D:/Real_Life_Problems/"
    "NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = (
    ROOT
    + "/02_Cleaned_Data/Final_Cleaned_Data/"
    + "dataco_final_cleaned.csv"
)

OUTPUT_DIR = (
    ROOT
    + "/03_Data_Analysis/Planning_Reports/"
    + "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ================================================================
# [2] INPUT FILE VALIDATION
# ================================================================

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file:", INPUT_FILE)

print(
    "File size (MB):",
    round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2)
)

# ================================================================
# [3] DATASET LOADING
# ================================================================

print("\n[2] DATASET LOADING")

data = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(data))
print("Columns:", len(data.columns))

required_columns = [
    "Order Id",
    "Order Item Id",
    "Order Priority",
    "Order Status",
    "Delivery Status",
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    raise ValueError(
        "Required columns missing: "
        + str(missing_columns)
    )

print("Required column validation: PASS")

# ================================================================
# [4] DATA QUALITY VALIDATION
# ================================================================

print("\n[3] DATA QUALITY VALIDATION")

print("\nMissing values in required fields:")

for col in required_columns:
    print(col + ":", data[col].isna().sum())

if data[required_columns].isna().any().any():
    raise ValueError(
        "Missing values detected in required analytical fields."
    )

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    data[col] = pd.to_numeric(
        data[col],
        errors="coerce"
    )

if data[numeric_columns].isna().any().any():
    raise ValueError(
        "Invalid numeric values detected."
    )

print("\nUnique orders:", data["Order Id"].nunique())
print("Unique order items:", data["Order Item Id"].nunique())

print(
    "Unique priority levels:",
    data["Order Priority"].nunique()
)

print(
    "Priority categories:",
    sorted(data["Order Priority"].astype(str).unique())
)

print(
    "Order status categories:",
    sorted(data["Order Status"].astype(str).unique())
)

print(
    "Delivery status categories:",
    sorted(data["Delivery Status"].astype(str).unique())
)

# ================================================================
# [5] ORDER-LEVEL CONSISTENCY VALIDATION
# ================================================================

print("\n[4] ORDER-LEVEL CONSISTENCY VALIDATION")

consistency_columns = [
    "Order Priority",
    "Order Status",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

consistency_records = []

for col in consistency_columns:

    inconsistent = (
        data.groupby("Order Id")[col]
        .nunique(dropna=False)
        .gt(1)
        .sum()
    )

    consistency_records.append({
        "Field": col,
        "Inconsistent_Orders": int(inconsistent),
        "Validation_Status": (
            "PASS" if inconsistent == 0 else "REVIEW"
        )
    })

consistency_report = pd.DataFrame(
    consistency_records
)

print(consistency_report.to_string(index=False))

# ================================================================
# [6] ORDER-LEVEL DATASET
# ================================================================

print("\n[5] ORDER-LEVEL DATASET CREATION")

order_level = (
    data.groupby("Order Id", as_index=False)
    .agg(
        Order_Item_Count=("Order Item Id", "nunique"),
        Order_Quantity=("Order Item Quantity", "sum"),
        Order_Revenue=("Order Item Total", "sum"),
        Recorded_Benefit_Profit=(
            "Benefit per order", "sum"
        ),
        Order_Priority=("Order Priority", "first"),
        Order_Status=("Order Status", "first"),
        Delivery_Status=("Delivery Status", "first"),
        Actual_Shipping_Days=(
            "Days for shipping (real)", "first"
        ),
        Scheduled_Shipping_Days=(
            "Days for shipment (scheduled)", "first"
        )
    )
)

order_level["Shipping_Delay_Days"] = (
    order_level["Actual_Shipping_Days"]
    - order_level["Scheduled_Shipping_Days"]
)

print("Order-level rows:", len(order_level))
print("Unique order IDs:", order_level["Order Id"].nunique())

print(
    "One row per order:",
    "PASS"
    if len(order_level) == order_level["Order Id"].nunique()
    else "FAIL"
)

# Do not proceed with unverified first-value aggregation.
if consistency_report["Inconsistent_Orders"].sum() > 0:
    raise ValueError(
        "Order-level priority/status/shipping consistency "
        "requires investigation before continuing."
    )

# ================================================================
# [7] OVERALL FULFILLMENT KPI BASELINE
# ================================================================

print("\n[6] OVERALL FULFILLMENT KPI BASELINE")

total_orders = len(order_level)

total_revenue = order_level["Order_Revenue"].sum()

total_units = order_level["Order_Quantity"].sum()

late_orders = (
    order_level["Delivery_Status"] == "Late delivery"
).sum()

advance_orders = (
    order_level["Delivery_Status"] == "Advance shipping"
).sum()

on_time_orders = (
    order_level["Delivery_Status"] == "Shipping on time"
).sum()

cancelled_orders = (
    order_level["Delivery_Status"] == "Shipping canceled"
).sum()

overall_late_rate = (
    late_orders / total_orders * 100
)

overall_cancellation_rate = (
    cancelled_orders / total_orders * 100
)

print("Total orders:", total_orders)
print("Total revenue:", round(total_revenue, 2))
print("Total units:", total_units)

print("Late orders:", late_orders)
print("Advance orders:", advance_orders)
print("On-time orders:", on_time_orders)
print("Cancelled orders:", cancelled_orders)

print(
    "Overall late-delivery rate:",
    round(overall_late_rate, 4), "%"
)

print(
    "Overall cancellation rate:",
    round(overall_cancellation_rate, 4), "%"
)

# ================================================================
# [8] PRIORITY-WISE PERFORMANCE
# ================================================================

print("\n[7] PRIORITY-WISE PERFORMANCE")

priority_performance = (
    order_level.groupby("Order_Priority", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Total_Order_Items=("Order_Item_Count", "sum"),
        Total_Units=("Order_Quantity", "sum"),
        Total_Revenue=("Order_Revenue", "sum"),
        Total_Recorded_Benefit_Profit=(
            "Recorded_Benefit_Profit", "sum"
        ),
        Average_Order_Value=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=(
            "Actual_Shipping_Days", "mean"
        ),
        Average_Scheduled_Shipping_Days=(
            "Scheduled_Shipping_Days", "mean"
        ),
        Average_Shipping_Delay_Days=(
            "Shipping_Delay_Days", "mean"
        )
    )
)

priority_performance["Order_Share_Percent"] = (
    priority_performance["Unique_Orders"]
    / total_orders * 100
)

priority_performance["Revenue_Share_Percent"] = (
    priority_performance["Total_Revenue"]
    / total_revenue * 100
)

priority_performance["Late_Orders"] = (
    priority_performance["Order_Priority"]
    .map(
        order_level.groupby("Order_Priority")[
            "Delivery_Status"
        ].apply(lambda x: (x == "Late delivery").sum())
    )
)

priority_performance["Late_Delivery_Rate_Percent"] = (
    priority_performance["Late_Orders"]
    / priority_performance["Unique_Orders"]
    * 100
)

priority_performance["Late_Rate_Difference_From_Overall"] = (
    priority_performance["Late_Delivery_Rate_Percent"]
    - overall_late_rate
)

priority_performance = priority_performance.sort_values(
    "Total_Revenue",
    ascending=False
)

print(
    priority_performance.to_string(index=False)
)

# ================================================================
# [9] PRIORITY AND DELIVERY STATUS DISTRIBUTION
# ================================================================

print("\n[8] PRIORITY-WISE DELIVERY STATUS DISTRIBUTION")

priority_delivery = pd.crosstab(
    order_level["Order_Priority"],
    order_level["Delivery_Status"]
)

priority_delivery = priority_delivery.reset_index()

print(priority_delivery.to_string(index=False))

# ================================================================
# [10] PRIORITY-WISE ORDER STATUS DISTRIBUTION
# ================================================================

print("\n[9] PRIORITY-WISE ORDER STATUS DISTRIBUTION")

priority_order_status = pd.crosstab(
    order_level["Order_Priority"],
    order_level["Order_Status"]
)

priority_order_status = priority_order_status.reset_index()

print(priority_order_status.to_string(index=False))

# ================================================================
# [11] ORDER STATUS PERFORMANCE
# ================================================================

print("\n[10] ORDER STATUS PERFORMANCE")

order_status_performance = (
    order_level.groupby("Order_Status", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Total_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Order_Quantity", "sum"),
        Average_Order_Value=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=(
            "Actual_Shipping_Days", "mean"
        )
    )
)

order_status_performance["Order_Share_Percent"] = (
    order_status_performance["Unique_Orders"]
    / total_orders * 100
)

order_status_performance["Revenue_Share_Percent"] = (
    order_status_performance["Total_Revenue"]
    / total_revenue * 100
)

print(
    order_status_performance.sort_values(
        "Unique_Orders",
        ascending=False
    ).to_string(index=False)
)

# ================================================================
# [12] PRIORITY-WISE CANCELLATION AND LATE DELIVERY RISK
# ================================================================

print("\n[11] PRIORITY-WISE FULFILLMENT RISK")

priority_risk = (
    order_level.groupby("Order_Priority", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Total_Revenue=("Order_Revenue", "sum"),
        Late_Orders=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        ),
        Cancelled_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping canceled").sum()
        ),
        Advance_Orders=(
            "Delivery_Status",
            lambda x: (x == "Advance shipping").sum()
        ),
        On_Time_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping on time").sum()
        )
    )
)

priority_risk["Late_Rate_Percent"] = (
    priority_risk["Late_Orders"]
    / priority_risk["Unique_Orders"] * 100
)

priority_risk["Cancellation_Rate_Percent"] = (
    priority_risk["Cancelled_Orders"]
    / priority_risk["Unique_Orders"] * 100
)

priority_risk["Late_Revenue_Exposure"] = (
    order_level.assign(
        Late_Revenue=np.where(
            order_level["Delivery_Status"] == "Late delivery",
            order_level["Order_Revenue"],
            0
        )
    )
    .groupby("Order_Priority")["Late_Revenue"]
    .sum()
    .reindex(priority_risk["Order_Priority"])
    .to_numpy()
)

priority_risk["Cancelled_Revenue_Exposure"] = (
    order_level.assign(
        Cancelled_Revenue=np.where(
            order_level["Delivery_Status"] == "Shipping canceled",
            order_level["Order_Revenue"],
            0
        )
    )
    .groupby("Order_Priority")["Cancelled_Revenue"]
    .sum()
    .reindex(priority_risk["Order_Priority"])
    .to_numpy()
)

priority_risk["Late_Risk_Classification"] = np.where(
    priority_risk["Late_Rate_Percent"] > overall_late_rate,
    "Above Overall Late-Delivery Benchmark",
    "At or Below Overall Late-Delivery Benchmark"
)

print(
    priority_risk.sort_values(
        "Late_Rate_Percent",
        ascending=False
    ).to_string(index=False)
)

# ================================================================
# [13] HIGH-PRIORITY ORDER INVESTIGATION
# ================================================================

print("\n[12] HIGH-PRIORITY ORDER INVESTIGATION")

high_priority_orders = order_level[
    order_level["Order_Priority"].astype(str).str.strip().str.lower()
    .isin(["critical", "high"])
].copy()

high_priority_summary = pd.DataFrame([{
    "Priority_Group": "Critical and High",
    "Unique_Orders": len(high_priority_orders),
    "Total_Revenue": high_priority_orders["Order_Revenue"].sum(),
    "Late_Orders": (
        high_priority_orders["Delivery_Status"]
        == "Late delivery"
    ).sum(),
    "Cancelled_Orders": (
        high_priority_orders["Delivery_Status"]
        == "Shipping canceled"
    ).sum(),
    "Late_Delivery_Rate_Percent": (
        (
            high_priority_orders["Delivery_Status"]
            == "Late delivery"
        ).sum()
        / len(high_priority_orders) * 100
        if len(high_priority_orders) > 0 else np.nan
    )
}])

print(high_priority_summary.to_string(index=False))

# ================================================================
# [14] REVENUE AND FULFILLMENT EXPOSURE
# ================================================================

print("\n[13] REVENUE AND FULFILLMENT EXPOSURE")

status_revenue = (
    order_level.groupby("Delivery_Status", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Revenue_Exposure=("Order_Revenue", "sum"),
        Units=("Order_Quantity", "sum")
    )
)

status_revenue["Order_Share_Percent"] = (
    status_revenue["Unique_Orders"]
    / total_orders * 100
)

status_revenue["Revenue_Share_Percent"] = (
    status_revenue["Revenue_Exposure"]
    / total_revenue * 100
)

print(status_revenue.to_string(index=False))

# ================================================================
# [15] BUSINESS OBSERVATIONS
# ================================================================

print("\n[14] BUSINESS OBSERVATIONS")

observations = []

top_revenue_priority = (
    priority_performance.sort_values(
        "Total_Revenue",
        ascending=False
    ).iloc[0]
)

top_late_priority = (
    priority_risk.sort_values(
        "Late_Rate_Percent",
        ascending=False
    ).iloc[0]
)

observations.append({
    "Observation_ID": "PRIORITY-01",
    "Area": "Priority Revenue",
    "Entity": top_revenue_priority["Order_Priority"],
    "Metric_Value": top_revenue_priority["Total_Revenue"],
    "Observation": (
        str(top_revenue_priority["Order_Priority"])
        + " priority has the highest recorded revenue."
    ),
    "Business_Interpretation": (
        "Review revenue contribution alongside order volume "
        "and fulfillment performance."
    )
})

observations.append({
    "Observation_ID": "PRIORITY-02",
    "Area": "Priority Delivery Risk",
    "Entity": top_late_priority["Order_Priority"],
    "Metric_Value": top_late_priority["Late_Rate_Percent"],
    "Observation": (
        str(top_late_priority["Order_Priority"])
        + " priority has the highest late-delivery rate."
    ),
    "Business_Interpretation": (
        "Investigate operational performance and sample size "
        "before assigning priority-specific interventions."
    )
})

observations.append({
    "Observation_ID": "PRIORITY-03",
    "Area": "Overall Late Delivery",
    "Entity": "All Orders",
    "Metric_Value": overall_late_rate,
    "Observation": (
        "Overall order-level late-delivery rate is "
        + str(round(overall_late_rate, 2))
        + "%."
    ),
    "Business_Interpretation": (
        "Use this as the descriptive benchmark for priority "
        "group comparisons."
    )
})

observations.append({
    "Observation_ID": "PRIORITY-04",
    "Area": "High Priority",
    "Entity": "Critical and High",
    "Metric_Value": high_priority_summary.iloc[0][
        "Late_Delivery_Rate_Percent"
    ],
    "Observation": (
        "Critical and High priority orders have a combined "
        "late-delivery rate of "
        + str(round(
            high_priority_summary.iloc[0][
                "Late_Delivery_Rate_Percent"
            ], 2
        ))
        + "%."
    ),
    "Business_Interpretation": (
        "Compare this combined rate with other priority groups "
        "before evaluating priority fulfillment performance."
    )
})

observations = pd.DataFrame(observations)

print(observations.to_string(index=False))

# ================================================================
# [16] RECONCILIATION AND VALIDATION
# ================================================================

print("\n[15] RECONCILIATION AND VALIDATION")

validation_records = []

def add_check(name, actual, expected, tolerance=0.01):

    if isinstance(actual, (int, np.integer)) and isinstance(
        expected, (int, np.integer)
    ):
        passed = actual == expected
    else:
        passed = np.isclose(
            float(actual),
            float(expected),
            atol=tolerance,
            rtol=0
        )

    validation_records.append({
        "Validation": name,
        "Actual": actual,
        "Expected": expected,
        "Status": "PASS" if passed else "FAIL"
    })

add_check(
    "Order count reconciliation",
    len(order_level),
    data["Order Id"].nunique()
)

add_check(
    "Revenue reconciliation",
    order_level["Order_Revenue"].sum(),
    data["Order Item Total"].sum()
)

add_check(
    "Units reconciliation",
    order_level["Order_Quantity"].sum(),
    data["Order Item Quantity"].sum()
)

add_check(
    "Order item count reconciliation",
    order_level["Order_Item_Count"].sum(),
    data["Order Item Id"].nunique()
)

add_check(
    "Priority order count reconciliation",
    priority_performance["Unique_Orders"].sum(),
    total_orders
)

add_check(
    "Priority revenue reconciliation",
    priority_performance["Total_Revenue"].sum(),
    total_revenue
)

add_check(
    "Order status count reconciliation",
    order_status_performance["Unique_Orders"].sum(),
    total_orders
)

add_check(
    "Delivery status count reconciliation",
    priority_risk[
        [
            "Late_Orders",
            "Cancelled_Orders",
            "Advance_Orders",
            "On_Time_Orders"
        ]
    ].sum().sum(),
    total_orders
)

add_check(
    "Priority risk order count reconciliation",
    priority_risk["Unique_Orders"].sum(),
    total_orders
)

validation_report = pd.DataFrame(validation_records)

print(validation_report.to_string(index=False))

# ================================================================
# [17] REPORT EXPORT
# ================================================================

print("\n[16] EXPORT REPORTS")

reports = {
    "dataco_order_priority_performance.csv":
        priority_performance,

    "dataco_priority_delivery_distribution.csv":
        priority_delivery,

    "dataco_priority_order_status_distribution.csv":
        priority_order_status,

    "dataco_order_status_performance.csv":
        order_status_performance,

    "dataco_priority_fulfillment_risk.csv":
        priority_risk,

    "dataco_high_priority_order_summary.csv":
        high_priority_summary,

    "dataco_delivery_status_revenue_exposure.csv":
        status_revenue,

    "dataco_order_priority_consistency_validation.csv":
        consistency_report,

    "dataco_order_priority_validation.csv":
        validation_report,

    "dataco_order_priority_business_observations.csv":
        observations
}

for filename, report in reports.items():

    output_path = os.path.join(
        OUTPUT_DIR,
        filename
    )

    report.to_csv(
        output_path,
        index=False
    )

    print(
        "Exported:",
        filename,
        "| Rows:",
        len(report),
        "| Columns:",
        len(report.columns)
    )

# ================================================================
# [18] FINAL SUMMARY
# ================================================================

print("\n[17] FINAL SUMMARY")

print("Source transaction rows:", len(data))
print("Unique orders:", total_orders)
print("Unique order items:", data["Order Item Id"].nunique())
print("Priority levels:", order_level["Order_Priority"].nunique())

print("Total order revenue:", round(total_revenue, 2))
print("Total units:", total_units)

print(
    "Overall late-delivery rate:",
    round(overall_late_rate, 4), "%"
)

print(
    "Overall cancellation rate:",
    round(overall_cancellation_rate, 4), "%"
)

print(
    "Validation checks:",
    len(validation_report)
)

passed_checks = (
    validation_report["Status"] == "PASS"
).sum()

print("Passed checks:", passed_checks)

print("Reports generated:", len(reports))
print("Source dataset modified: NO")

if (
    validation_report["Status"] != "PASS"
).any():

    print("\nFINAL VALIDATION: REVIEW REQUIRED")

    raise ValueError(
        "One or more reconciliation checks failed."
    )

print("\nFINAL VALIDATION: PASS")

print("=" * 110)

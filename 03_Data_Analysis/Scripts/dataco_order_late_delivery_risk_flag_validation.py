import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360
# ORDER-LEVEL LATE DELIVERY RISK FLAG AND FULFILLMENT OUTCOME
# STEP 3.3.3.7
# ============================================================

print("=" * 110)
print("NEXUS 360 - ORDER-LEVEL LATE DELIVERY RISK FLAG VALIDATION")
print("STEP 3.3.3.7")
print("=" * 110)

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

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

# ------------------------------------------------------------
# 2. INPUT FILE VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError("DataCo cleaned dataset not found.")

print("Input file:", INPUT_FILE)
print("File size (MB):", round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2))

# ------------------------------------------------------------
# 3. DATASET LOADING
# ------------------------------------------------------------

print("\n[2] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 4. REQUIRED COLUMN VALIDATION
# ------------------------------------------------------------

print("\n[3] REQUIRED COLUMN VALIDATION")

required_columns = [
    "Order Id",
    "Order Item Id",
    "Late_delivery_risk",
    "Delivery Status",
    "Order Item Total",
    "Order Item Quantity",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Shipping Mode",
    "Market"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        "Required columns missing: " + str(missing_columns)
    )

print("All required columns are available.")

# ------------------------------------------------------------
# 5. DATA QUALITY VALIDATION
# ------------------------------------------------------------

print("\n[4] DATA QUALITY VALIDATION")

quality_results = []

for col in required_columns:
    missing_count = int(df[col].isna().sum())

    quality_results.append({
        "Column": col,
        "Missing_Count": missing_count,
        "Status": "PASS" if missing_count == 0 else "REVIEW"
    })

quality_df = pd.DataFrame(quality_results)

print(quality_df.to_string(index=False))

if quality_df["Missing_Count"].sum() > 0:
    raise ValueError(
        "Missing values found in required analytical columns. "
        "Review the quality report before continuing."
    )

if df["Order Id"].nunique() == 0:
    raise ValueError("No valid Order IDs found.")

if df["Order Item Id"].nunique() != len(df):
    raise ValueError(
        "Order Item Id is not unique. Review item-level grain."
    )

# ------------------------------------------------------------
# 6. RISK FLAG VALIDATION
# ------------------------------------------------------------

print("\n[5] SOURCE LATE DELIVERY RISK FLAG VALIDATION")

df["Late_delivery_risk_numeric"] = pd.to_numeric(
    df["Late_delivery_risk"],
    errors="coerce"
)

if df["Late_delivery_risk_numeric"].isna().any():
    raise ValueError(
        "Late_delivery_risk contains missing or non-numeric values."
    )

risk_values = sorted(
    df["Late_delivery_risk_numeric"].unique().tolist()
)

print("Unique risk flag values:", risk_values)

if not set(risk_values).issubset({0, 1}):
    raise ValueError(
        "Unexpected risk flag values. Expected binary values 0 and 1."
    )

df["Late_delivery_risk_numeric"] = (
    df["Late_delivery_risk_numeric"].astype(int)
)

risk_distribution = (
    df["Late_delivery_risk_numeric"]
    .value_counts()
    .sort_index()
    .rename_axis("Late_delivery_risk")
    .reset_index(name="Transaction_Rows")
)

risk_distribution["Row_Percentage"] = (
    risk_distribution["Transaction_Rows"] / len(df) * 100
)

print(risk_distribution.to_string(index=False))

# ------------------------------------------------------------
# 7. ORDER-LEVEL CONSISTENCY VALIDATION
# ------------------------------------------------------------

print("\n[6] ORDER-LEVEL CONSISTENCY VALIDATION")

consistency_columns = [
    "Late_delivery_risk_numeric",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Shipping Mode",
    "Market"
]

consistency_results = []

for col in consistency_columns:

    unique_counts = (
        df.groupby("Order Id")[col]
        .nunique(dropna=False)
    )

    inconsistent_orders = int((unique_counts > 1).sum())

    consistency_results.append({
        "Column": col,
        "Inconsistent_Orders": inconsistent_orders,
        "Total_Orders": int(df["Order Id"].nunique()),
        "Status": (
            "PASS" if inconsistent_orders == 0 else "REVIEW"
        )
    })

consistency_df = pd.DataFrame(consistency_results)

print(consistency_df.to_string(index=False))

# Export diagnostics even if the order-level assumption fails.
consistency_df.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "dataco_late_delivery_risk_order_consistency.csv"
    ),
    index=False
)

if (consistency_df["Inconsistent_Orders"] > 0).any():
    raise ValueError(
        "At least one selected field varies within an order. "
        "Order-level analysis stopped to avoid incorrect aggregation. "
        "Review dataco_late_delivery_risk_order_consistency.csv."
    )

# ------------------------------------------------------------
# 8. BUILD ONE RECORD PER ORDER
# ------------------------------------------------------------

print("\n[7] ORDER-LEVEL DATASET CREATION")

order_df = (
    df.groupby("Order Id", as_index=False)
    .agg(
        Order_Item_Count=("Order Item Id", "nunique"),
        Order_Revenue=("Order Item Total", "sum"),
        Total_Units=("Order Item Quantity", "sum"),
        Late_delivery_risk=(
            "Late_delivery_risk_numeric", "first"
        ),
        Delivery_Status=("Delivery Status", "first"),
        Actual_Shipping_Days=(
            "Days for shipping (real)", "first"
        ),
        Scheduled_Shipping_Days=(
            "Days for shipment (scheduled)", "first"
        ),
        Shipping_Mode=("Shipping Mode", "first"),
        Market=("Market", "first")
    )
)

order_df["Shipping_Delay_Days"] = (
    order_df["Actual_Shipping_Days"]
    - order_df["Scheduled_Shipping_Days"]
)

order_df["Actual_Late_Outcome"] = (
    order_df["Delivery_Status"] == "Late delivery"
).astype(int)

print("Order-level rows:", len(order_df))
print("Unique Order IDs:", order_df["Order Id"].nunique())
print("Unique order items:", order_df["Order_Item_Count"].sum())

if len(order_df) != order_df["Order Id"].nunique():
    raise ValueError("Order-level dataset contains duplicate Order IDs.")

# ------------------------------------------------------------
# 9. RISK FLAG VS ACTUAL DELIVERY OUTCOME
# ------------------------------------------------------------

print("\n[8] RISK FLAG VS ACTUAL DELIVERY OUTCOME")

outcome_crosstab = pd.crosstab(
    order_df["Late_delivery_risk"],
    order_df["Delivery_Status"],
    margins=True
)

print(outcome_crosstab.to_string())

outcome_crosstab.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "dataco_late_risk_flag_delivery_status_crosstab.csv"
    )
)

# ------------------------------------------------------------
# 10. CONFUSION MATRIX
# ------------------------------------------------------------

print("\n[9] RISK FLAG CONCORDANCE ANALYSIS")

actual = order_df["Actual_Late_Outcome"]
predicted = order_df["Late_delivery_risk"]

TP = int(((predicted == 1) & (actual == 1)).sum())
FP = int(((predicted == 1) & (actual == 0)).sum())
TN = int(((predicted == 0) & (actual == 0)).sum())
FN = int(((predicted == 0) & (actual == 1)).sum())

total = len(order_df)

def safe_divide(numerator, denominator):
    if denominator == 0:
        return np.nan
    return numerator / denominator

accuracy = safe_divide(TP + TN, total)
precision = safe_divide(TP, TP + FP)
recall = safe_divide(TP, TP + FN)
specificity = safe_divide(TN, TN + FP)
f1_score = safe_divide(
    2 * precision * recall,
    precision + recall
) if not pd.isna(precision) and not pd.isna(recall) else np.nan

confusion_df = pd.DataFrame([
    {"Measure": "True Positives", "Value": TP},
    {"Measure": "False Positives", "Value": FP},
    {"Measure": "True Negatives", "Value": TN},
    {"Measure": "False Negatives", "Value": FN},
    {"Measure": "Accuracy", "Value": accuracy},
    {"Measure": "Precision", "Value": precision},
    {"Measure": "Recall / Sensitivity", "Value": recall},
    {"Measure": "Specificity", "Value": specificity},
    {"Measure": "F1 Score", "Value": f1_score}
])

print(confusion_df.to_string(index=False))

# ------------------------------------------------------------
# 11. FLAGGED VS NON-FLAGGED ORDER PERFORMANCE
# ------------------------------------------------------------

print("\n[10] FLAGGED VS NON-FLAGGED ORDER PERFORMANCE")

group_results = []

for flag in [0, 1]:

    group = order_df[
        order_df["Late_delivery_risk"] == flag
    ]

    order_count = len(group)

    late_count = int(
        (group["Delivery_Status"] == "Late delivery").sum()
    )

    cancelled_count = int(
        (group["Delivery_Status"] == "Shipping canceled").sum()
    )

    group_results.append({
        "Risk_Flag": flag,
        "Risk_Group": (
            "Risk Flagged" if flag == 1
            else "Not Risk Flagged"
        ),
        "Orders": order_count,
        "Order_Revenue": group["Order_Revenue"].sum(),
        "Units": group["Total_Units"].sum(),
        "Late_Orders": late_count,
        "Late_Delivery_Rate": safe_divide(
            late_count, order_count
        ) * 100,
        "Cancelled_Orders": cancelled_count,
        "Cancellation_Rate": safe_divide(
            cancelled_count, order_count
        ) * 100,
        "Average_Actual_Shipping_Days": (
            group["Actual_Shipping_Days"].mean()
        ),
        "Average_Scheduled_Shipping_Days": (
            group["Scheduled_Shipping_Days"].mean()
        ),
        "Average_Shipping_Delay_Days": (
            group["Shipping_Delay_Days"].mean()
        )
    })

risk_group_df = pd.DataFrame(group_results)

print(risk_group_df.to_string(index=False))

# ------------------------------------------------------------
# 12. LATE DELIVERY AND REVENUE EXPOSURE
# ------------------------------------------------------------

print("\n[11] LATE DELIVERY AND REVENUE EXPOSURE")

late_orders = order_df[
    order_df["Delivery_Status"] == "Late delivery"
]

not_late_orders = order_df[
    order_df["Delivery_Status"] != "Late delivery"
]

late_revenue = late_orders["Order_Revenue"].sum()
total_revenue = order_df["Order_Revenue"].sum()

flagged_orders = order_df[
    order_df["Late_delivery_risk"] == 1
]

flagged_revenue = flagged_orders["Order_Revenue"].sum()

exposure_df = pd.DataFrame([
    {
        "Exposure_Measure": "Total Orders",
        "Orders": total,
        "Revenue": total_revenue
    },
    {
        "Exposure_Measure": "Actually Late Orders",
        "Orders": len(late_orders),
        "Revenue": late_revenue
    },
    {
        "Exposure_Measure": "Risk-Flagged Orders",
        "Orders": len(flagged_orders),
        "Revenue": flagged_revenue
    },
    {
        "Exposure_Measure": "Not Actually Late Orders",
        "Orders": len(not_late_orders),
        "Revenue": not_late_orders["Order_Revenue"].sum()
    }
])

exposure_df["Order_Percentage"] = (
    exposure_df["Orders"] / total * 100
)

exposure_df["Revenue_Percentage"] = (
    exposure_df["Revenue"] / total_revenue * 100
    if total_revenue != 0 else np.nan
)

print(exposure_df.to_string(index=False))

# ------------------------------------------------------------
# 13. SHIPPING MODE RISK PERFORMANCE
# ------------------------------------------------------------

print("\n[12] SHIPPING MODE RISK PERFORMANCE")

shipping_results = []

for mode, group in order_df.groupby("Shipping_Mode"):

    late_count = int(
        (group["Delivery_Status"] == "Late delivery").sum()
    )

    shipping_results.append({
        "Shipping_Mode": mode,
        "Orders": len(group),
        "Risk_Flagged_Orders": int(
            (group["Late_delivery_risk"] == 1).sum()
        ),
        "Late_Orders": late_count,
        "Late_Delivery_Rate": (
            late_count / len(group) * 100
        ),
        "Revenue": group["Order_Revenue"].sum()
    })

shipping_df = pd.DataFrame(shipping_results)

shipping_df = shipping_df.sort_values(
    "Late_Delivery_Rate",
    ascending=False
)

print(shipping_df.to_string(index=False))

# ------------------------------------------------------------
# 14. MARKET RISK PERFORMANCE
# ------------------------------------------------------------

print("\n[13] MARKET RISK PERFORMANCE")

market_results = []

for market, group in order_df.groupby("Market"):

    late_count = int(
        (group["Delivery_Status"] == "Late delivery").sum()
    )

    market_results.append({
        "Market": market,
        "Orders": len(group),
        "Risk_Flagged_Orders": int(
            (group["Late_delivery_risk"] == 1).sum()
        ),
        "Late_Orders": late_count,
        "Late_Delivery_Rate": (
            late_count / len(group) * 100
        ),
        "Revenue": group["Order_Revenue"].sum()
    })

market_df = pd.DataFrame(market_results)

market_df = market_df.sort_values(
    "Late_Delivery_Rate",
    ascending=False
)

print(market_df.to_string(index=False))

# ------------------------------------------------------------
# 15. RECONCILIATION AND VALIDATION
# ------------------------------------------------------------

print("\n[14] RECONCILIATION AND VALIDATION")

checks = []

def add_check(name, condition, detail):
    checks.append({
        "Validation": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": detail
    })

add_check(
    "Order count reconciliation",
    len(order_df) == df["Order Id"].nunique(),
    f"Order-level rows: {len(order_df)}"
)

add_check(
    "Order item count reconciliation",
    order_df["Order_Item_Count"].sum() == df["Order Item Id"].nunique(),
    f"Order items: {order_df['Order_Item_Count'].sum()}"
)

add_check(
    "Revenue reconciliation",
    abs(
        order_df["Order_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    f"Order revenue: {order_df['Order_Revenue'].sum():.2f}"
)

add_check(
    "Unit reconciliation",
    abs(
        order_df["Total_Units"].sum()
        - df["Order Item Quantity"].sum()
    ) < 0.01,
    f"Units: {order_df['Total_Units'].sum():.2f}"
)

add_check(
    "Risk flag binary validation",
    set(order_df["Late_delivery_risk"].unique()).issubset({0, 1}),
    f"Risk values: {sorted(order_df['Late_delivery_risk'].unique())}"
)

add_check(
    "Delivery status reconciliation",
    order_df["Delivery_Status"].value_counts().sum() == len(order_df),
    "All orders have one delivery status."
)

add_check(
    "Risk group reconciliation",
    risk_group_df["Orders"].sum() == len(order_df),
    f"Risk-group orders: {risk_group_df['Orders'].sum()}"
)

add_check(
    "Confusion matrix reconciliation",
    TP + FP + TN + FN == len(order_df),
    f"Classified orders: {TP + FP + TN + FN}"
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 16. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[15] BUSINESS OBSERVATIONS")

overall_late_rate = (
    len(late_orders) / total * 100
)

flagged_late_rate = risk_group_df.loc[
    risk_group_df["Risk_Flag"] == 1,
    "Late_Delivery_Rate"
].iloc[0]

unflagged_late_rate = risk_group_df.loc[
    risk_group_df["Risk_Flag"] == 0,
    "Late_Delivery_Rate"
].iloc[0]

observations = [
    {
        "Observation_ID": "RISK-01",
        "Observation": "Overall late delivery rate",
        "Finding": f"{overall_late_rate:.2f}%",
        "Business_Interpretation": (
            "Share of orders recorded as Late delivery."
        )
    },
    {
        "Observation_ID": "RISK-02",
        "Observation": "Risk-flagged order late rate",
        "Finding": f"{flagged_late_rate:.2f}%",
        "Business_Interpretation": (
            "Actual late-delivery rate among orders with risk flag 1."
        )
    },
    {
        "Observation_ID": "RISK-03",
        "Observation": "Non-flagged order late rate",
        "Finding": f"{unflagged_late_rate:.2f}%",
        "Business_Interpretation": (
            "Actual late-delivery rate among orders with risk flag 0."
        )
    },
    {
        "Observation_ID": "RISK-04",
        "Observation": "Late-order revenue exposure",
        "Finding": f"{late_revenue:,.2f}",
        "Business_Interpretation": (
            "Revenue associated with orders recorded as late. "
            "This is exposure, not a measured financial loss."
        )
    },
    {
        "Observation_ID": "RISK-05",
        "Observation": "Risk flag concordance",
        "Finding": f"Accuracy: {accuracy * 100:.2f}%",
        "Business_Interpretation": (
            "Descriptive agreement between the source risk flag "
            "and recorded late-delivery outcome. "
            "This does not establish predictive model performance."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 17. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[16] EXPORTING REPORTS")

reports = {
    "dataco_late_delivery_risk_flag_profile.csv": risk_distribution,
    "dataco_order_level_late_delivery_risk_validation.csv": order_df,
    "dataco_late_risk_flag_delivery_status_crosstab.csv": (
        outcome_crosstab.reset_index()
    ),
    "dataco_late_delivery_risk_concordance_metrics.csv": confusion_df,
    "dataco_late_risk_group_performance.csv": risk_group_df,
    "dataco_late_delivery_revenue_exposure.csv": exposure_df,
    "dataco_shipping_mode_late_risk_performance.csv": shipping_df,
    "dataco_market_late_risk_performance.csv": market_df,
    "dataco_late_delivery_risk_validation_checks.csv": validation_df,
    "dataco_late_delivery_risk_business_observations.csv": observations_df
}

for filename, report in reports.items():

    output_path = os.path.join(OUTPUT_DIR, filename)

    report.to_csv(output_path, index=False)

    print(
        filename,
        "| Rows:", len(report),
        "| Columns:", len(report.columns)
    )

# ------------------------------------------------------------
# 18. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[17] FINAL VALIDATION")

failed_checks = validation_df[
    validation_df["Result"] != "PASS"
]

print("Total orders:", len(order_df))
print("Total order items:", order_df["Order_Item_Count"].sum())
print("Total revenue:", round(total_revenue, 2))
print("Actually late orders:", len(late_orders))
print("Overall late delivery rate:", round(overall_late_rate, 2), "%")
print("True positives:", TP)
print("False positives:", FP)
print("True negatives:", TN)
print("False negatives:", FN)
print("Validation checks:", len(validation_df))
print("Failed checks:", len(failed_checks))
print("Reports generated:", len(reports))

if len(failed_checks) == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")
    print(failed_checks.to_string(index=False))

print("\nOriginal cleaned dataset was not modified.")
print("Output folder:", OUTPUT_DIR)

print("\n" + "=" * 110)
print("STEP 3.3.3.7 EXECUTION COMPLETED")
print("=" * 110)

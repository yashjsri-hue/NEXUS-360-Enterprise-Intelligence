
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - PRODUCT-LEVEL SUPPLY CHAIN PERFORMANCE
# STEP 3.3.3.5
# ============================================================

BASE = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = (
    BASE
    / "02_Cleaned_Data"
    / "Final_Cleaned_Data"
    / "dataco_final_cleaned.csv"
)

OUTPUT_DIR = (
    BASE
    / "03_Data_Analysis"
    / "Planning_Reports"
    / "Cross_Dataset_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 110)
print("NEXUS 360 - PRODUCT-LEVEL SUPPLY CHAIN PERFORMANCE AND DELIVERY RISK")
print("STEP 3.3.3.5")
print("=" * 110)


# ============================================================
# [1] INPUT FILE VALIDATION
# ============================================================

print("\n[1] INPUT FILE VALIDATION")

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

print("Input file:", INPUT_FILE)
print("File size (MB):", round(INPUT_FILE.stat().st_size / (1024 * 1024), 2))


# ============================================================
# [2] DATASET LOADING
# ============================================================

print("\n[2] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Order Id",
    "Order Item Id",
    "Product Card Id",
    "Product Name",
    "Category Name",
    "Department Name",
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing: {missing_columns}"
    )

print("Required columns validation: PASS")


# ============================================================
# [3] DATA QUALITY AND PRODUCT IDENTIFIER VALIDATION
# ============================================================

print("\n[3] DATA QUALITY AND PRODUCT IDENTIFIER VALIDATION")

numeric_columns = [
    "Product Card Id",
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\nMissing values in required fields:")

for col in required_columns:
    print(f"{col}: {df[col].isna().sum()}")

if df[required_columns].isna().any().any():
    raise ValueError(
        "Missing values detected in required analytical columns."
    )

if df["Order Item Id"].duplicated().any():
    raise ValueError("Duplicate Order Item Id values detected.")

# Preserve the original source dataset.
data = df.copy()

data["Product Name"] = (
    data["Product Name"].astype(str).str.strip()
)

data["Category Name"] = (
    data["Category Name"].astype(str).str.strip()
)

data["Department Name"] = (
    data["Department Name"].astype(str).str.strip()
)

data["Delivery Status"] = (
    data["Delivery Status"].astype(str).str.strip()
)

print("\nUnique orders:", data["Order Id"].nunique())
print("Unique order items:", data["Order Item Id"].nunique())
print("Unique Product Card IDs:", data["Product Card Id"].nunique())
print("Unique product names:", data["Product Name"].nunique())
print("Unique product-ID and name combinations:",
      data[["Product Card Id", "Product Name"]].drop_duplicates().shape[0])

# Product ID should map consistently to one product name.
product_name_counts = (
    data.groupby("Product Card Id")["Product Name"].nunique()
)

inconsistent_product_ids = int((product_name_counts > 1).sum())

print(
    "Product IDs associated with multiple product names:",
    inconsistent_product_ids
)

if inconsistent_product_ids > 0:
    raise ValueError(
        "Some Product Card IDs map to multiple product names. "
        "Investigate product identity before aggregation."
    )

# Validate delivery status consistency at order level.
order_status_counts = (
    data.groupby("Order Id")["Delivery Status"].nunique()
)

inconsistent_orders = int((order_status_counts > 1).sum())

print("Orders with inconsistent delivery status:", inconsistent_orders)

if inconsistent_orders > 0:
    raise ValueError(
        "Delivery status is inconsistent within one or more orders."
    )


# ============================================================
# [4] PRODUCT-LEVEL SALES AND REVENUE PERFORMANCE
# ============================================================

print("\n[4] PRODUCT-LEVEL SALES AND REVENUE PERFORMANCE")

product_keys = ["Product Card Id", "Product Name"]

total_revenue = data["Order Item Total"].sum()
total_units = data["Order Item Quantity"].sum()
total_recorded_benefit = data["Benefit per order"].sum()

product_performance = (
    data.groupby(
        product_keys,
        dropna=False
    )
    .agg(
        Order_Item_Rows=("Order Item Id", "nunique"),
        Unique_Orders=("Order Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=("Benefit per order", "sum"),
        Average_Item_Revenue=("Order Item Total", "mean"),
        Average_Recorded_Benefit_Per_Item=("Benefit per order", "mean")
    )
    .reset_index()
)

product_performance["Revenue_Share_Percent"] = (
    product_performance["Total_Revenue"] / total_revenue * 100
)

product_performance["Unit_Share_Percent"] = (
    product_performance["Total_Units"] / total_units * 100
)

product_performance["Average_Revenue_Per_Order"] = (
    product_performance["Total_Revenue"]
    / product_performance["Unique_Orders"].replace(0, np.nan)
)

product_performance = product_performance.sort_values(
    "Total_Revenue",
    ascending=False
)

product_performance["Revenue_Rank"] = (
    product_performance["Total_Revenue"]
    .rank(method="min", ascending=False)
    .astype(int)
)

print("Unique products analyzed:", len(product_performance))

print("\nTop 15 products by revenue:")

print(
    product_performance[
        [
            "Product Card Id",
            "Product Name",
            "Order_Item_Rows",
            "Unique_Orders",
            "Total_Units",
            "Total_Revenue",
            "Revenue_Share_Percent",
            "Total_Recorded_Benefit_Profit"
        ]
    ].head(15).to_string(index=False)
)


# ============================================================
# [5] PRODUCT VOLUME AND RECORDED BENEFIT/PROFIT RANKING
# ============================================================

print("\n[5] PRODUCT VOLUME AND RECORDED BENEFIT/PROFIT RANKING")

volume_ranking = product_performance.sort_values(
    "Total_Units",
    ascending=False
).copy()

volume_ranking["Unit_Volume_Rank"] = (
    volume_ranking["Total_Units"]
    .rank(method="min", ascending=False)
    .astype(int)
)

benefit_ranking = product_performance.sort_values(
    "Total_Recorded_Benefit_Profit",
    ascending=False
).copy()

benefit_ranking["Recorded_Benefit_Rank"] = (
    benefit_ranking["Total_Recorded_Benefit_Profit"]
    .rank(method="min", ascending=False)
    .astype(int)
)

print("\nTop 10 products by unit volume:")

print(
    volume_ranking[
        [
            "Product Card Id",
            "Product Name",
            "Total_Units",
            "Unique_Orders",
            "Total_Revenue",
            "Unit_Volume_Rank"
        ]
    ].head(10).to_string(index=False)
)

print("\nTop 10 products by source-recorded benefit/profit:")

print(
    benefit_ranking[
        [
            "Product Card Id",
            "Product Name",
            "Total_Recorded_Benefit_Profit",
            "Total_Revenue",
            "Recorded_Benefit_Rank"
        ]
    ].head(10).to_string(index=False)
)


# ============================================================
# [6] PRODUCT-LEVEL DELIVERY PERFORMANCE
# ============================================================

print("\n[6] PRODUCT-LEVEL DELIVERY PERFORMANCE")

# One record per order-product combination.
# If the same product appears multiple times in one order,
# it contributes only once to delivery counts.

order_product = (
    data[
        product_keys
        + [
            "Order Id",
            "Delivery Status",
            "Days for shipping (real)",
            "Days for shipment (scheduled)"
        ]
    ]
    .drop_duplicates(
        subset=["Order Id", "Product Card Id"]
    )
)

product_delivery = (
    order_product.groupby(
        product_keys,
        dropna=False
    )
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Average_Actual_Shipping_Days=(
            "Days for shipping (real)", "mean"
        ),
        Average_Scheduled_Shipping_Days=(
            "Days for shipment (scheduled)", "mean"
        )
    )
    .reset_index()
)

product_status = pd.crosstab(
    [
        order_product["Product Card Id"],
        order_product["Product Name"]
    ],
    order_product["Delivery Status"]
).reset_index()

product_delivery = product_delivery.merge(
    product_status,
    on=product_keys,
    how="left"
)

status_columns = [
    "Advance shipping",
    "Late delivery",
    "Shipping canceled",
    "Shipping on time"
]

for col in status_columns:
    if col not in product_delivery.columns:
        product_delivery[col] = 0

product_delivery["Late_Orders"] = (
    product_delivery["Late delivery"]
)

product_delivery["Late_Delivery_Rate_Percent"] = (
    product_delivery["Late_Orders"]
    / product_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

product_delivery["Cancellation_Rate_Percent"] = (
    product_delivery["Shipping canceled"]
    / product_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

product_delivery["Delivery_Status_Total"] = (
    product_delivery[status_columns].sum(axis=1)
)

product_delivery["Delivery_Status_Reconciles"] = (
    product_delivery["Delivery_Status_Total"]
    == product_delivery["Unique_Orders"]
)

print("Products with delivery performance:", len(product_delivery))

print("\nTop 15 products by late-delivery rate:")

print(
    product_delivery.sort_values(
        "Late_Delivery_Rate_Percent",
        ascending=False
    )[
        [
            "Product Card Id",
            "Product Name",
            "Unique_Orders",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancellation_Rate_Percent"
        ]
    ].head(15).to_string(index=False)
)


# ============================================================
# [7] PRODUCT REVENUE AND DELIVERY RISK ANALYSIS
# ============================================================

print("\n[7] PRODUCT REVENUE AND DELIVERY RISK ANALYSIS")

product_risk = product_performance[
    [
        "Product Card Id",
        "Product Name",
        "Unique_Orders",
        "Total_Units",
        "Total_Revenue",
        "Revenue_Share_Percent",
        "Total_Recorded_Benefit_Profit"
    ]
].merge(
    product_delivery[
        [
            "Product Card Id",
            "Product Name",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancellation_Rate_Percent"
        ]
    ],
    on=product_keys,
    how="left"
)

# Overall benchmark is calculated from unique orders.
order_level = data.drop_duplicates("Order Id")

overall_late_rate = (
    order_level["Delivery Status"]
    .eq("Late delivery")
    .mean() * 100
)

product_risk["Above_Overall_Late_Rate"] = (
    product_risk["Late_Delivery_Rate_Percent"]
    > overall_late_rate
)

product_risk["Risk_Classification"] = np.where(
    product_risk["Above_Overall_Late_Rate"],
    "Above overall late-delivery rate",
    "At or below overall late-delivery rate"
)

# Use the median product revenue as a descriptive revenue benchmark.
median_product_revenue = product_risk["Total_Revenue"].median()

product_risk["Revenue_Classification"] = np.where(
    product_risk["Total_Revenue"] >= median_product_revenue,
    "At or above median product revenue",
    "Below median product revenue"
)

product_risk["Combined_Risk_Segment"] = np.select(
    [
        (
            (product_risk["Total_Revenue"] >= median_product_revenue)
            & product_risk["Above_Overall_Late_Rate"]
        ),
        (
            (product_risk["Total_Revenue"] >= median_product_revenue)
            & ~product_risk["Above_Overall_Late_Rate"]
        ),
        (
            (product_risk["Total_Revenue"] < median_product_revenue)
            & product_risk["Above_Overall_Late_Rate"]
        )
    ],
    [
        "High Revenue - Above Benchmark Late Rate",
        "High Revenue - At or Below Benchmark",
        "Lower Revenue - Above Benchmark Late Rate"
    ],
    default="Lower Revenue - At or Below Benchmark"
)

product_risk = product_risk.sort_values(
    ["Total_Revenue", "Late_Delivery_Rate_Percent"],
    ascending=[False, False]
)

print("Overall order-level late-delivery benchmark:",
      round(overall_late_rate, 4), "%")

print("Median product revenue:", round(median_product_revenue, 2))

print("\nHigh-revenue products above late-delivery benchmark:")

high_revenue_risk = product_risk[
    (
        product_risk["Total_Revenue"] >= median_product_revenue
    )
    & product_risk["Above_Overall_Late_Rate"]
].sort_values(
    "Total_Revenue",
    ascending=False
)

print(
    high_revenue_risk[
        [
            "Product Card Id",
            "Product Name",
            "Unique_Orders",
            "Total_Revenue",
            "Revenue_Share_Percent",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Combined_Risk_Segment"
        ]
    ].to_string(index=False)
)


# ============================================================
# [8] HIGH-VOLUME AND HIGH-DELIVERY-EXPOSURE PRODUCTS
# ============================================================

print("\n[8] HIGH-VOLUME AND HIGH-DELIVERY-EXPOSURE PRODUCTS")

high_exposure = product_risk.sort_values(
    "Late_Orders",
    ascending=False
)

print("\nTop 15 products by number of late order-product combinations:")

print(
    high_exposure[
        [
            "Product Card Id",
            "Product Name",
            "Unique_Orders",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Total_Revenue",
            "Revenue_Share_Percent"
        ]
    ].head(15).to_string(index=False)
)


# ============================================================
# [9] PRODUCT DELIVERY STATUS RECONCILIATION
# ============================================================

print("\n[9] PRODUCT DELIVERY STATUS RECONCILIATION")

print(
    "Products with reconciled delivery status:",
    product_delivery["Delivery_Status_Reconciles"].sum(),
    "/",
    len(product_delivery)
)

unreconciled_products = product_delivery.loc[
    ~product_delivery["Delivery_Status_Reconciles"],
    [
        "Product Card Id",
        "Product Name",
        "Unique_Orders",
        "Delivery_Status_Total"
    ]
]

print("\nUnreconciled product records:")

if len(unreconciled_products) == 0:
    print("None")
else:
    print(unreconciled_products.to_string(index=False))


# ============================================================
# [10] RECONCILIATION AND VALIDATION
# ============================================================

print("\n[10] RECONCILIATION AND VALIDATION")

product_revenue_total = product_performance["Total_Revenue"].sum()
product_units_total = product_performance["Total_Units"].sum()
product_benefit_total = (
    product_performance["Total_Recorded_Benefit_Profit"].sum()
)

product_order_item_total = (
    product_performance["Order_Item_Rows"].sum()
)

checks = [
    (
        "Product revenue reconciliation",
        abs(product_revenue_total - total_revenue) < 0.01
    ),
    (
        "Product unit reconciliation",
        abs(product_units_total - total_units) < 0.01
    ),
    (
        "Product recorded benefit/profit reconciliation",
        abs(product_benefit_total - total_recorded_benefit) < 0.01
    ),
    (
        "Product order-item count reconciliation",
        product_order_item_total == data["Order Item Id"].nunique()
    ),
    (
        "Product count consistency",
        len(product_performance)
        == data["Product Card Id"].nunique()
    ),
    (
        "Product delivery record count consistency",
        len(product_delivery) == len(product_performance)
    ),
    (
        "All product delivery status counts reconcile",
        product_delivery["Delivery_Status_Reconciles"].all()
    ),
    (
        "No duplicate product IDs",
        product_performance["Product Card Id"].is_unique
    ),
    (
        "Product risk report count consistency",
        len(product_risk) == len(product_performance)
    )
]

validation_rows = []

for name, passed in checks:
    status = "PASS" if passed else "FAIL"

    validation_rows.append({
        "Validation_Check": name,
        "Status": status
    })

    print(f"{name}: {status}")

validation_report = pd.DataFrame(validation_rows)

if (validation_report["Status"] == "FAIL").any():
    raise ValueError(
        "One or more validation checks failed. "
        "Review the validation report."
    )


# ============================================================
# [11] PRODUCT-LEVEL BUSINESS OBSERVATIONS
# ============================================================

print("\n[11] PRODUCT-LEVEL BUSINESS OBSERVATIONS")

top_revenue_product = product_performance.iloc[0]

top_volume_product = volume_ranking.iloc[0]

top_benefit_product = benefit_ranking.iloc[0]

top_late_rate_product = product_delivery.sort_values(
    "Late_Delivery_Rate_Percent",
    ascending=False
).iloc[0]

top_late_volume_product = product_delivery.sort_values(
    "Late_Orders",
    ascending=False
).iloc[0]

observations = [
    {
        "Observation_ID": "PROD-01",
        "Area": "Revenue Performance",
        "Product": top_revenue_product["Product Name"],
        "Metric_Value": top_revenue_product["Total_Revenue"],
        "Observation": (
            f"{top_revenue_product['Product Name']} "
            f"(Product Card ID {top_revenue_product['Product Card Id']}) "
            f"has the highest product revenue."
        ),
        "Business_Interpretation": (
            "This product is the largest individual product revenue contributor."
        )
    },
    {
        "Observation_ID": "PROD-02",
        "Area": "Unit Volume",
        "Product": top_volume_product["Product Name"],
        "Metric_Value": top_volume_product["Total_Units"],
        "Observation": (
            f"{top_volume_product['Product Name']} "
            f"has the highest unit volume."
        ),
        "Business_Interpretation": (
            "Review stock availability and replenishment planning "
            "for this high-volume product."
        )
    },
    {
        "Observation_ID": "PROD-03",
        "Area": "Recorded Benefit/Profit",
        "Product": top_benefit_product["Product Name"],
        "Metric_Value": top_benefit_product[
            "Total_Recorded_Benefit_Profit"
        ],
        "Observation": (
            f"{top_benefit_product['Product Name']} "
            f"has the highest source-recorded benefit/profit total."
        ),
        "Business_Interpretation": (
            "This is a source-recorded row-level measure, "
            "not independently verified accounting profit."
        )
    },
    {
        "Observation_ID": "PROD-04",
        "Area": "Delivery Rate",
        "Product": top_late_rate_product["Product Name"],
        "Metric_Value": top_late_rate_product[
            "Late_Delivery_Rate_Percent"
        ],
        "Observation": (
            f"{top_late_rate_product['Product Name']} "
            f"has the highest late-delivery rate."
        ),
        "Business_Interpretation": (
            f"Interpret with its order volume of "
            f"{top_late_rate_product['Unique_Orders']} "
            f"order-product combinations."
        )
    },
    {
        "Observation_ID": "PROD-05",
        "Area": "Late Order Volume",
        "Product": top_late_volume_product["Product Name"],
        "Metric_Value": top_late_volume_product["Late_Orders"],
        "Observation": (
            f"{top_late_volume_product['Product Name']} "
            f"has the highest number of late order-product combinations."
        ),
        "Business_Interpretation": (
            "This product has the largest observed late-delivery exposure "
            "by count."
        )
    },
    {
        "Observation_ID": "PROD-06",
        "Area": "Overall Delivery",
        "Product": "All Products",
        "Metric_Value": overall_late_rate,
        "Observation": (
            f"Overall unique-order late-delivery rate is "
            f"{overall_late_rate:.2f}%."
        ),
        "Business_Interpretation": (
            "Use as the descriptive benchmark for product comparisons."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))


# ============================================================
# [12] EXPORT REPORTS
# ============================================================

print("\n[12] EXPORT REPORTS")

reports = {
    "dataco_product_level_performance.csv": product_performance,
    "dataco_product_unit_volume_ranking.csv": volume_ranking,
    "dataco_product_recorded_benefit_ranking.csv": benefit_ranking,
    "dataco_product_delivery_performance.csv": product_delivery,
    "dataco_product_revenue_delivery_risk.csv": product_risk,
    "dataco_product_high_revenue_delivery_risk.csv": high_revenue_risk,
    "dataco_product_late_delivery_exposure.csv": high_exposure,
    "dataco_product_level_validation.csv": validation_report,
    "dataco_product_level_business_observations.csv": observations_df
}

for filename, report in reports.items():
    output_path = OUTPUT_DIR / filename
    report.to_csv(output_path, index=False)

    print(
        f"Exported: {filename} | "
        f"Rows: {len(report)} | "
        f"Columns: {len(report.columns)}"
    )


# ============================================================
# [13] FINAL SUMMARY
# ============================================================

print("\n[13] FINAL SUMMARY")

print("Source transaction rows:", len(data))
print("Unique orders:", data["Order Id"].nunique())
print("Unique order items:", data["Order Item Id"].nunique())
print("Unique products:", data["Product Card Id"].nunique())

print("Total order-item revenue:", round(total_revenue, 2))
print("Total units:", round(total_units, 2))

print(
    "Total source-recorded order-item benefit/profit:",
    round(total_recorded_benefit, 2)
)

print(
    "Overall order-level late-delivery rate:",
    round(overall_late_rate, 4), "%"
)

print("Validation checks:", len(validation_report))
print(
    "Passed checks:",
    (validation_report["Status"] == "PASS").sum()
)

print("Reports generated:", len(reports))
print("Source dataset modified: NO")

print("\nIMPORTANT DATA INTERPRETATION:")
print(
    "Product-level order counts are distinct orders containing each product. "
    "The same order may contain multiple products."
)
print(
    "Product delivery counts use distinct Order Id and Product Card Id pairs."
)
print(
    "Product recorded benefit/profit is the sum of source-recorded "
    "row-level Benefit per order values. It is not independently "
    "verified accounting profit."
)
print(
    "High delivery rates should be interpreted alongside order volume."
)

print("\nFINAL VALIDATION: PASS")
print("=" * 110)

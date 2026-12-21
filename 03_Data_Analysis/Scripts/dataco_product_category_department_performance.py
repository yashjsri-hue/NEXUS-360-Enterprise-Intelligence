
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - PRODUCT CATEGORY AND DEPARTMENT PERFORMANCE
# STEP 3.3.3.4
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

print("=" * 105)
print("NEXUS 360 - PRODUCT CATEGORY AND DEPARTMENT SUPPLY CHAIN PERFORMANCE")
print("STEP 3.3.3.4")
print("=" * 105)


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
        f"Required columns missing from dataset: {missing_columns}"
    )

print("Required columns validation: PASS")


# ============================================================
# [3] DATA QUALITY AND FIELD VALIDATION
# ============================================================

print("\n[3] DATA QUALITY AND FIELD VALIDATION")

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\nMissing values in required analytical columns:")

for col in required_columns:
    print(f"{col}: {df[col].isna().sum()}")

if df["Order Id"].isna().any():
    raise ValueError("Missing Order Id values detected.")

if df["Order Item Id"].isna().any():
    raise ValueError("Missing Order Item Id values detected.")

if df["Order Item Id"].duplicated().any():
    raise ValueError("Duplicate Order Item Id values detected.")

if df[numeric_columns].isna().any().any():
    raise ValueError(
        "Missing or non-numeric values detected in required numeric columns."
    )

print("\nUnique orders:", df["Order Id"].nunique())
print("Unique order items:", df["Order Item Id"].nunique())
print("Unique product categories:", df["Category Name"].nunique())
print("Unique departments:", df["Department Name"].nunique())

# Work on analysis copy; preserve the original dataset.
data = df.copy()

data["Category Name"] = (
    data["Category Name"].fillna("Unclassified").astype(str).str.strip()
)

data["Department Name"] = (
    data["Department Name"].fillna("Unclassified").astype(str).str.strip()
)

data["Delivery Status"] = (
    data["Delivery Status"].fillna("Unknown").astype(str).str.strip()
)

# Validate delivery status consistency within each order.
status_counts = (
    data.groupby("Order Id")["Delivery Status"].nunique()
)

inconsistent_status_orders = int((status_counts > 1).sum())

print(
    "Orders with inconsistent delivery status:",
    inconsistent_status_orders
)

if inconsistent_status_orders > 0:
    raise ValueError(
        "Delivery Status is inconsistent within one or more orders. "
        "Investigate before category-level delivery analysis."
    )


# ============================================================
# [4] PRODUCT CATEGORY PERFORMANCE
# ============================================================

print("\n[4] PRODUCT CATEGORY PERFORMANCE")

category_performance = (
    data.groupby("Category Name", dropna=False)
    .agg(
        Order_Item_Rows=("Order Item Id", "nunique"),
        Unique_Orders=("Order Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=("Benefit per order", "sum")
    )
    .reset_index()
)

total_revenue = data["Order Item Total"].sum()
total_units = data["Order Item Quantity"].sum()
total_recorded_benefit = data["Benefit per order"].sum()

category_performance["Revenue_Share_Percent"] = (
    category_performance["Total_Revenue"] / total_revenue * 100
)

category_performance["Unit_Share_Percent"] = (
    category_performance["Total_Units"] / total_units * 100
)

category_performance["Average_Revenue_Per_Order_Item"] = (
    category_performance["Total_Revenue"]
    / category_performance["Order_Item_Rows"].replace(0, np.nan)
)

category_performance["Recorded_Benefit_Profit_Margin_Percent"] = (
    category_performance["Total_Recorded_Benefit_Profit"]
    / category_performance["Total_Revenue"].replace(0, np.nan) * 100
)

category_performance = category_performance.sort_values(
    "Total_Revenue", ascending=False
)

print("Categories analyzed:", len(category_performance))
print("\nTop product categories by revenue:")
print(category_performance.head(10).to_string(index=False))


# ============================================================
# [5] DEPARTMENT PERFORMANCE
# ============================================================

print("\n[5] DEPARTMENT PERFORMANCE")

department_performance = (
    data.groupby("Department Name", dropna=False)
    .agg(
        Order_Item_Rows=("Order Item Id", "nunique"),
        Unique_Orders=("Order Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=("Benefit per order", "sum")
    )
    .reset_index()
)

department_performance["Revenue_Share_Percent"] = (
    department_performance["Total_Revenue"] / total_revenue * 100
)

department_performance["Unit_Share_Percent"] = (
    department_performance["Total_Units"] / total_units * 100
)

department_performance["Average_Revenue_Per_Order_Item"] = (
    department_performance["Total_Revenue"]
    / department_performance["Order_Item_Rows"].replace(0, np.nan)
)

department_performance["Recorded_Benefit_Profit_Margin_Percent"] = (
    department_performance["Total_Recorded_Benefit_Profit"]
    / department_performance["Total_Revenue"].replace(0, np.nan) * 100
)

department_performance = department_performance.sort_values(
    "Total_Revenue", ascending=False
)

print("Departments analyzed:", len(department_performance))
print("\nDepartment performance:")
print(department_performance.to_string(index=False))


# ============================================================
# [6] CATEGORY AND DEPARTMENT COMBINED PERFORMANCE
# ============================================================

print("\n[6] CATEGORY AND DEPARTMENT COMBINED PERFORMANCE")

category_department = (
    data.groupby(
        ["Department Name", "Category Name"],
        dropna=False
    )
    .agg(
        Order_Item_Rows=("Order Item Id", "nunique"),
        Unique_Orders=("Order Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=("Benefit per order", "sum")
    )
    .reset_index()
)

category_department["Revenue_Share_Percent"] = (
    category_department["Total_Revenue"] / total_revenue * 100
)

category_department = category_department.sort_values(
    "Total_Revenue", ascending=False
)

print("Department-category combinations:", len(category_department))
print("\nTop 15 department-category combinations:")
print(category_department.head(15).to_string(index=False))


# ============================================================
# [7] CATEGORY-LEVEL DELIVERY PERFORMANCE
# ============================================================

print("\n[7] CATEGORY-LEVEL DELIVERY PERFORMANCE")

# One row per order and category.
# An order containing multiple categories will appear once in
# each relevant category. Therefore category order counts overlap.

order_category = (
    data[
        [
            "Order Id",
            "Category Name",
            "Delivery Status",
            "Days for shipping (real)",
            "Days for shipment (scheduled)"
        ]
    ]
    .drop_duplicates(
        subset=["Order Id", "Category Name"]
    )
)

category_delivery = (
    order_category.groupby("Category Name", dropna=False)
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

category_status = pd.crosstab(
    order_category["Category Name"],
    order_category["Delivery Status"]
).reset_index()

category_delivery = category_delivery.merge(
    category_status,
    on="Category Name",
    how="left"
)

for status in [
    "Late delivery",
    "Advance shipping",
    "Shipping on time",
    "Shipping canceled"
]:
    if status not in category_delivery.columns:
        category_delivery[status] = 0

category_delivery["Late_Orders"] = (
    category_delivery["Late delivery"]
)

category_delivery["Late_Delivery_Rate_Percent"] = (
    category_delivery["Late_Orders"]
    / category_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

category_delivery["Cancellation_Rate_Percent"] = (
    category_delivery["Shipping canceled"]
    / category_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

category_delivery = category_delivery.sort_values(
    "Late_Delivery_Rate_Percent", ascending=False
)

print("Categories with delivery performance:", len(category_delivery))
print("\nCategory delivery performance:")
print(category_delivery.to_string(index=False))


# ============================================================
# [8] DEPARTMENT-LEVEL DELIVERY PERFORMANCE
# ============================================================

print("\n[8] DEPARTMENT-LEVEL DELIVERY PERFORMANCE")

# One row per order and department.
# Order counts can overlap across departments if an order contains
# items from multiple departments.

order_department = (
    data[
        [
            "Order Id",
            "Department Name",
            "Delivery Status",
            "Days for shipping (real)",
            "Days for shipment (scheduled)"
        ]
    ]
    .drop_duplicates(
        subset=["Order Id", "Department Name"]
    )
)

department_delivery = (
    order_department.groupby("Department Name", dropna=False)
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

department_status = pd.crosstab(
    order_department["Department Name"],
    order_department["Delivery Status"]
).reset_index()

department_delivery = department_delivery.merge(
    department_status,
    on="Department Name",
    how="left"
)

for status in [
    "Late delivery",
    "Advance shipping",
    "Shipping on time",
    "Shipping canceled"
]:
    if status not in department_delivery.columns:
        department_delivery[status] = 0

department_delivery["Late_Orders"] = (
    department_delivery["Late delivery"]
)

department_delivery["Late_Delivery_Rate_Percent"] = (
    department_delivery["Late_Orders"]
    / department_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

department_delivery["Cancellation_Rate_Percent"] = (
    department_delivery["Shipping canceled"]
    / department_delivery["Unique_Orders"].replace(0, np.nan) * 100
)

department_delivery = department_delivery.sort_values(
    "Late_Delivery_Rate_Percent", ascending=False
)

print("Departments with delivery performance:", len(department_delivery))
print("\nDepartment delivery performance:")
print(department_delivery.to_string(index=False))


# ============================================================
# [9] HIGH REVENUE AND DELIVERY RISK ANALYSIS
# ============================================================

print("\n[9] HIGH REVENUE AND DELIVERY RISK ANALYSIS")

category_risk = category_performance[
    [
        "Category Name",
        "Unique_Orders",
        "Total_Revenue",
        "Revenue_Share_Percent"
    ]
].merge(
    category_delivery[
        [
            "Category Name",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancellation_Rate_Percent"
        ]
    ],
    on="Category Name",
    how="left"
)

# Use dataset-wide average late rate as a descriptive benchmark.
overall_late_rate = (
    data.drop_duplicates("Order Id")["Delivery Status"]
    .eq("Late delivery").mean() * 100
)

category_risk["Above_Overall_Late_Rate"] = (
    category_risk["Late_Delivery_Rate_Percent"]
    > overall_late_rate
)

category_risk["Risk_Classification"] = np.where(
    category_risk["Above_Overall_Late_Rate"],
    "Above overall late-delivery rate",
    "At or below overall late-delivery rate"
)

category_risk = category_risk.sort_values(
    ["Total_Revenue", "Late_Delivery_Rate_Percent"],
    ascending=[False, False]
)

print("Overall order-level late-delivery rate:",
      round(overall_late_rate, 4), "%")

print("\nCategory revenue and delivery risk:")
print(category_risk.to_string(index=False))


# ============================================================
# [10] RECONCILIATION AND VALIDATION
# ============================================================

print("\n[10] RECONCILIATION AND VALIDATION")

category_revenue_total = category_performance["Total_Revenue"].sum()
department_revenue_total = department_performance["Total_Revenue"].sum()
combined_revenue_total = category_department["Total_Revenue"].sum()

category_units_total = category_performance["Total_Units"].sum()
department_units_total = department_performance["Total_Units"].sum()

category_benefit_total = (
    category_performance["Total_Recorded_Benefit_Profit"].sum()
)

department_benefit_total = (
    department_performance["Total_Recorded_Benefit_Profit"].sum()
)

checks = [
    (
        "Category revenue reconciliation",
        abs(category_revenue_total - total_revenue) < 0.01
    ),
    (
        "Department revenue reconciliation",
        abs(department_revenue_total - total_revenue) < 0.01
    ),
    (
        "Category-department revenue reconciliation",
        abs(combined_revenue_total - total_revenue) < 0.01
    ),
    (
        "Category unit reconciliation",
        category_units_total == total_units
    ),
    (
        "Department unit reconciliation",
        department_units_total == total_units
    ),
    (
        "Category recorded benefit/profit reconciliation",
        abs(category_benefit_total - total_recorded_benefit) < 0.01
    ),
    (
        "Department recorded benefit/profit reconciliation",
        abs(department_benefit_total - total_recorded_benefit) < 0.01
    ),
    (
        "Unique order-item count reconciliation",
        category_performance["Order_Item_Rows"].sum()
        == data["Order Item Id"].nunique()
    )
]

validation_rows = []

for check_name, passed in checks:
    status = "PASS" if passed else "FAIL"
    validation_rows.append({
        "Validation_Check": check_name,
        "Status": status
    })
    print(f"{check_name}: {status}")

validation_report = pd.DataFrame(validation_rows)

if (validation_report["Status"] == "FAIL").any():
    raise ValueError(
        "One or more reconciliation checks failed. "
        "Review the validation report before accepting results."
    )


# ============================================================
# [11] BUSINESS OBSERVATIONS
# ============================================================

print("\n[11] BUSINESS OBSERVATIONS")

top_category = category_performance.iloc[0]
top_department = department_performance.iloc[0]

highest_late_category = category_delivery.sort_values(
    "Late_Delivery_Rate_Percent", ascending=False
).iloc[0]

highest_late_department = department_delivery.sort_values(
    "Late_Delivery_Rate_Percent", ascending=False
).iloc[0]

observations = [
    {
        "Observation_ID": "PROD-01",
        "Area": "Product Category",
        "Observation": (
            f"{top_category['Category Name']} has the highest "
            f"category revenue: {top_category['Total_Revenue']:,.2f}."
        ),
        "Metric_Value": top_category["Total_Revenue"],
        "Business_Interpretation": (
            "This category is the largest revenue contributor "
            "within the analyzed dataset."
        )
    },
    {
        "Observation_ID": "PROD-02",
        "Area": "Department",
        "Observation": (
            f"{top_department['Department Name']} has the highest "
            f"department revenue: {top_department['Total_Revenue']:,.2f}."
        ),
        "Metric_Value": top_department["Total_Revenue"],
        "Business_Interpretation": (
            "This department is the largest department-level "
            "revenue contributor."
        )
    },
    {
        "Observation_ID": "PROD-03",
        "Area": "Category Delivery",
        "Observation": (
            f"{highest_late_category['Category Name']} has the highest "
            f"category late-delivery rate: "
            f"{highest_late_category['Late_Delivery_Rate_Percent']:.2f}%."
        ),
        "Metric_Value": highest_late_category[
            "Late_Delivery_Rate_Percent"
        ],
        "Business_Interpretation": (
            "Investigate this category's order volume and delivery "
            "process before drawing operational conclusions."
        )
    },
    {
        "Observation_ID": "PROD-04",
        "Area": "Department Delivery",
        "Observation": (
            f"{highest_late_department['Department Name']} has the highest "
            f"department late-delivery rate: "
            f"{highest_late_department['Late_Delivery_Rate_Percent']:.2f}%."
        ),
        "Metric_Value": highest_late_department[
            "Late_Delivery_Rate_Percent"
        ],
        "Business_Interpretation": (
            "Review the department's order mix and delivery performance."
        )
    },
    {
        "Observation_ID": "PROD-05",
        "Area": "Overall Delivery",
        "Observation": (
            f"Overall order-level late-delivery rate is "
            f"{overall_late_rate:.2f}%."
        ),
        "Metric_Value": overall_late_rate,
        "Business_Interpretation": (
            "Use this as a descriptive benchmark for category and "
            "department comparisons."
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
    "dataco_product_category_performance.csv": category_performance,
    "dataco_department_performance.csv": department_performance,
    "dataco_category_department_performance.csv": category_department,
    "dataco_category_delivery_performance.csv": category_delivery,
    "dataco_department_delivery_performance.csv": department_delivery,
    "dataco_category_revenue_delivery_risk.csv": category_risk,
    "dataco_product_department_validation.csv": validation_report,
    "dataco_product_department_business_observations.csv": observations_df
}

for filename, report in reports.items():
    output_path = OUTPUT_DIR / filename
    report.to_csv(output_path, index=False)
    print(
        f"Exported: {filename} | "
        f"Rows: {len(report)} | Columns: {len(report.columns)}"
    )


# ============================================================
# [13] FINAL SUMMARY
# ============================================================

print("\n[13] FINAL SUMMARY")

print("Source rows:", len(df))
print("Unique orders:", data["Order Id"].nunique())
print("Unique order items:", data["Order Item Id"].nunique())
print("Product categories:", data["Category Name"].nunique())
print("Departments:", data["Department Name"].nunique())

print("Total order-item revenue:", round(total_revenue, 2))
print("Total units:", round(total_units, 2))

print(
    "Total recorded order-item benefit/profit:",
    round(total_recorded_benefit, 2)
)

print("Overall late-delivery rate:", round(overall_late_rate, 4), "%")
print("Validation checks:", len(validation_report))
print(
    "Passed checks:",
    (validation_report["Status"] == "PASS").sum()
)

print("Reports generated:", len(reports))
print("Source dataset modified: NO")

print("\nIMPORTANT DATA INTERPRETATION:")
print(
    "Benefit per order is treated as source-recorded row-level "
    "benefit/profit. It is not independently verified accounting profit."
)
print(
    "Category and department order counts can overlap because "
    "one order may contain multiple categories or departments."
)
print(
    "Delivery rates are based on distinct order-category or "
    "order-department combinations, not transaction-row counts."
)

print("\nFINAL VALIDATION: PASS")
print("=" * 105)

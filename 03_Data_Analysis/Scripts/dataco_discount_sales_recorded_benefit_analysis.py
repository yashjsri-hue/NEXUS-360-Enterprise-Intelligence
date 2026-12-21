
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360
# SUPPLY CHAIN DISCOUNT, SALES AND RECORDED BENEFIT ANALYSIS
# STEP 3.3.3.8
# ============================================================

print("=" * 110)
print("NEXUS 360 - DISCOUNT, SALES AND RECORDED BENEFIT ANALYSIS")
print("STEP 3.3.3.8")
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
print(
    "File size (MB):",
    round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2)
)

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
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total",
    "Benefit per order",
    "Order Item Quantity",
    "Order Item Product Price",
    "Order Item Profit Ratio",
    "Category Name",
    "Department Name",
    "Market",
    "Customer Segment"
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
        "Missing values detected in required analytical fields. "
        "Review the source data before continuing."
    )

if df["Order Id"].nunique() == 0:
    raise ValueError("No valid Order IDs found.")

if df["Order Item Id"].nunique() != len(df):
    raise ValueError(
        "Order Item Id is not unique. "
        "Item-level grain validation failed."
    )

# ------------------------------------------------------------
# 6. NUMERIC FIELD VALIDATION
# ------------------------------------------------------------

print("\n[5] NUMERIC FIELD VALIDATION")

numeric_columns = [
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total",
    "Benefit per order",
    "Order Item Quantity",
    "Order Item Product Price",
    "Order Item Profit Ratio"
]

numeric_conversion_results = []

for col in numeric_columns:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

    invalid_count = int(df[col].isna().sum())

    numeric_conversion_results.append({
        "Column": col,
        "Invalid_Numeric_Values": invalid_count,
        "Status": "PASS" if invalid_count == 0 else "FAIL"
    })

numeric_validation_df = pd.DataFrame(
    numeric_conversion_results
)

print(numeric_validation_df.to_string(index=False))

if numeric_validation_df["Invalid_Numeric_Values"].sum() > 0:
    raise ValueError(
        "Numeric conversion failed. Review the numeric validation report."
    )

# ------------------------------------------------------------
# 7. DISCOUNT RATE RANGE VALIDATION
# ------------------------------------------------------------

print("\n[6] DISCOUNT RATE RANGE VALIDATION")

discount_rate = df["Order Item Discount Rate"]

minimum_rate = discount_rate.min()
maximum_rate = discount_rate.max()

negative_rates = int((discount_rate < 0).sum())
rates_above_100 = int((discount_rate > 1).sum())

print("Minimum discount rate:", minimum_rate)
print("Maximum discount rate:", maximum_rate)
print("Negative discount rates:", negative_rates)
print("Rates above 100%:", rates_above_100)

if negative_rates > 0 or rates_above_100 > 0:
    raise ValueError(
        "Discount rate outside the expected 0 to 1 range. "
        "Do not create discount bands until investigated."
    )

# ------------------------------------------------------------
# 8. DISCOUNT AMOUNT AND SOURCE MEASURE PROFILE
# ------------------------------------------------------------

print("\n[7] OVERALL DISCOUNT AND FINANCIAL PROFILE")

overall_profile = pd.DataFrame([
    {
        "Metric": "Transaction Rows",
        "Value": len(df)
    },
    {
        "Metric": "Unique Orders",
        "Value": df["Order Id"].nunique()
    },
    {
        "Metric": "Unique Order Items",
        "Value": df["Order Item Id"].nunique()
    },
    {
        "Metric": "Total Recorded Discount Amount",
        "Value": df["Order Item Discount"].sum()
    },
    {
        "Metric": "Average Discount Amount Per Item",
        "Value": df["Order Item Discount"].mean()
    },
    {
        "Metric": "Average Discount Rate",
        "Value": df["Order Item Discount Rate"].mean()
    },
    {
        "Metric": "Total Sales Source Measure",
        "Value": df["Sales"].sum()
    },
    {
        "Metric": "Total Order Item Total",
        "Value": df["Order Item Total"].sum()
    },
    {
        "Metric": "Total Recorded Benefit Per Order Field",
        "Value": df["Benefit per order"].sum()
    },
    {
        "Metric": "Total Units",
        "Value": df["Order Item Quantity"].sum()
    }
])

print(overall_profile.to_string(index=False))

# ------------------------------------------------------------
# 9. DISCOUNT BAND CREATION
# ------------------------------------------------------------

print("\n[8] DISCOUNT BAND CREATION")

bins = [
    -0.000000001,
    0,
    0.05,
    0.10,
    0.15,
    0.20,
    0.25,
    0.30,
    np.inf
]

labels = [
    "0% - No Discount",
    ">0% to 5%",
    ">5% to 10%",
    ">10% to 15%",
    ">15% to 20%",
    ">20% to 25%",
    ">25% to 30%",
    ">30%"
]

df["Discount_Band"] = pd.cut(
    df["Order Item Discount Rate"],
    bins=bins,
    labels=labels,
    include_lowest=True,
    right=True
)

if df["Discount_Band"].isna().any():
    raise ValueError(
        "Some records could not be assigned to discount bands."
    )

print(
    df["Discount_Band"]
    .value_counts(sort=False)
    .to_string()
)

# ------------------------------------------------------------
# 10. DISCOUNT RATE DISTRIBUTION
# ------------------------------------------------------------

print("\n[9] DISCOUNT RATE DISTRIBUTION")

discount_distribution = (
    df.groupby(
        "Discount_Band",
        observed=False
    )
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Discount_Amount=("Order Item Discount", "sum"),
        Average_Discount_Amount=("Order Item Discount", "mean"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        )
    )
    .reset_index()
)

discount_distribution["Transaction_Row_Share"] = (
    discount_distribution["Transaction_Rows"]
    / len(df) * 100
)

print(discount_distribution.to_string(index=False))

# ------------------------------------------------------------
# 11. DISCOUNT BAND FINANCIAL PERFORMANCE
# ------------------------------------------------------------

print("\n[10] DISCOUNT BAND FINANCIAL PERFORMANCE")

discount_performance = (
    df.groupby(
        "Discount_Band",
        observed=False
    )
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Total_Discount=("Order Item Discount", "sum"),
        Average_Discount=("Order Item Discount", "mean"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        ),
        Total_Sales=("Sales", "sum"),
        Average_Sales=("Sales", "mean"),
        Total_Order_Item_Revenue=("Order Item Total", "sum"),
        Average_Order_Item_Revenue=("Order Item Total", "mean"),
        Total_Recorded_Benefit=("Benefit per order", "sum"),
        Average_Recorded_Benefit=("Benefit per order", "mean"),
        Average_Product_Price=(
            "Order Item Product Price", "mean"
        ),
        Average_Profit_Ratio=(
            "Order Item Profit Ratio", "mean"
        )
    )
    .reset_index()
)

total_order_item_revenue = df["Order Item Total"].sum()
total_sales = df["Sales"].sum()

discount_performance["Order_Item_Revenue_Share"] = (
    discount_performance["Total_Order_Item_Revenue"]
    / total_order_item_revenue * 100
)

discount_performance["Sales_Share"] = (
    discount_performance["Total_Sales"]
    / total_sales * 100
)

discount_performance["Recorded_Benefit_to_Item_Total_Ratio"] = (
    discount_performance["Total_Recorded_Benefit"]
    / discount_performance["Total_Order_Item_Revenue"]
    .replace(0, np.nan)
)

print(discount_performance.to_string(index=False))

# ------------------------------------------------------------
# 12. PRODUCT CATEGORY DISCOUNT PERFORMANCE
# ------------------------------------------------------------

print("\n[11] PRODUCT CATEGORY DISCOUNT PERFORMANCE")

category_discount = (
    df.groupby(
        "Category Name",
        dropna=False
    )
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        ),
        Total_Discount=("Order Item Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Order_Item_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

category_discount["Recorded_Benefit_to_Item_Total_Ratio"] = (
    category_discount["Total_Recorded_Benefit"]
    / category_discount["Total_Order_Item_Revenue"]
    .replace(0, np.nan)
)

category_discount = category_discount.sort_values(
    "Total_Order_Item_Revenue",
    ascending=False
)

print(category_discount.head(15).to_string(index=False))

# ------------------------------------------------------------
# 13. DEPARTMENT DISCOUNT PERFORMANCE
# ------------------------------------------------------------

print("\n[12] DEPARTMENT DISCOUNT PERFORMANCE")

department_discount = (
    df.groupby(
        "Department Name",
        dropna=False
    )
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        ),
        Total_Discount=("Order Item Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Order_Item_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

department_discount["Recorded_Benefit_to_Item_Total_Ratio"] = (
    department_discount["Total_Recorded_Benefit"]
    / department_discount["Total_Order_Item_Revenue"]
    .replace(0, np.nan)
)

department_discount = department_discount.sort_values(
    "Total_Order_Item_Revenue",
    ascending=False
)

print(department_discount.to_string(index=False))

# ------------------------------------------------------------
# 14. MARKET DISCOUNT PERFORMANCE
# ------------------------------------------------------------

print("\n[13] MARKET DISCOUNT PERFORMANCE")

market_discount = (
    df.groupby("Market")
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        ),
        Total_Discount=("Order Item Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Order_Item_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

market_discount["Recorded_Benefit_to_Item_Total_Ratio"] = (
    market_discount["Total_Recorded_Benefit"]
    / market_discount["Total_Order_Item_Revenue"]
    .replace(0, np.nan)
)

print(market_discount.to_string(index=False))

# ------------------------------------------------------------
# 15. CUSTOMER SEGMENT DISCOUNT PERFORMANCE
# ------------------------------------------------------------

print("\n[14] CUSTOMER SEGMENT DISCOUNT PERFORMANCE")

segment_discount = (
    df.groupby("Customer Segment")
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Unique_Orders=("Order Id", "nunique"),
        Unique_Customers=("Customer Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Average_Discount_Rate=(
            "Order Item Discount Rate", "mean"
        ),
        Total_Discount=("Order Item Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Order_Item_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

segment_discount["Recorded_Benefit_to_Item_Total_Ratio"] = (
    segment_discount["Total_Recorded_Benefit"]
    / segment_discount["Total_Order_Item_Revenue"]
    .replace(0, np.nan)
)

print(segment_discount.to_string(index=False))

# ------------------------------------------------------------
# 16. DISCOUNT AMOUNT AND RATE RELATIONSHIP VALIDATION
# ------------------------------------------------------------

print("\n[15] DISCOUNT AMOUNT AND RATE RELATIONSHIP VALIDATION")

# This is a diagnostic only.
# We do not assume that discount amount must equal
# product price multiplied by quantity and discount rate.

df["Calculated_Discount_Reference"] = (
    df["Order Item Product Price"]
    * df["Order Item Quantity"]
    * df["Order Item Discount Rate"]
)

df["Discount_Reference_Difference"] = (
    df["Order Item Discount"]
    - df["Calculated_Discount_Reference"]
)

df["Absolute_Discount_Reference_Difference"] = (
    df["Discount_Reference_Difference"].abs()
)

difference_threshold = 0.01

reference_matches = int(
    (
        df["Absolute_Discount_Reference_Difference"]
        <= difference_threshold
    ).sum()
)

reference_mismatches = len(df) - reference_matches

mean_absolute_difference = (
    df["Absolute_Discount_Reference_Difference"].mean()
)

maximum_absolute_difference = (
    df["Absolute_Discount_Reference_Difference"].max()
)

discount_relationship_df = pd.DataFrame([
    {
        "Diagnostic": "Total Transaction Rows",
        "Value": len(df)
    },
    {
        "Diagnostic": "Matches Within 0.01",
        "Value": reference_matches
    },
    {
        "Diagnostic": "Differences Above 0.01",
        "Value": reference_mismatches
    },
    {
        "Diagnostic": "Mean Absolute Difference",
        "Value": mean_absolute_difference
    },
    {
        "Diagnostic": "Maximum Absolute Difference",
        "Value": maximum_absolute_difference
    }
])

print(discount_relationship_df.to_string(index=False))

# ------------------------------------------------------------
# 17. DISCOUNT RELATIONSHIP SAMPLE RECORDS
# ------------------------------------------------------------

print("\n[16] DISCOUNT RELATIONSHIP SAMPLE RECORDS")

sample_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Calculated_Discount_Reference",
    "Discount_Reference_Difference"
]

discount_mismatch_sample = (
    df.loc[
        df["Absolute_Discount_Reference_Difference"]
        > difference_threshold,
        sample_columns
    ]
    .head(25)
)

print(discount_mismatch_sample.to_string(index=False))

# ------------------------------------------------------------
# 18. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[17] BUSINESS OBSERVATIONS")

highest_revenue_band = (
    discount_performance.loc[
        discount_performance["Total_Order_Item_Revenue"].idxmax()
    ]
)

highest_discount_band = (
    discount_performance.loc[
        discount_performance["Average_Discount_Rate"].idxmax()
    ]
)

highest_benefit_band = (
    discount_performance.loc[
        discount_performance["Total_Recorded_Benefit"].idxmax()
    ]
)

highest_revenue_category = (
    category_discount.loc[
        category_discount["Total_Order_Item_Revenue"].idxmax()
    ]
)

highest_discount_category = (
    category_discount.loc[
        category_discount["Average_Discount_Rate"].idxmax()
    ]
)

highest_revenue_department = (
    department_discount.loc[
        department_discount["Total_Order_Item_Revenue"].idxmax()
    ]
)

highest_revenue_market = (
    market_discount.loc[
        market_discount["Total_Order_Item_Revenue"].idxmax()
    ]
)

observations = [
    {
        "Observation_ID": "DISC-01",
        "Observation": "Discount band with highest order-item revenue",
        "Finding": str(highest_revenue_band["Discount_Band"]),
        "Value": highest_revenue_band["Total_Order_Item_Revenue"],
        "Business_Interpretation": (
            "Discount band contributing the largest recorded "
            "Order Item Total."
        )
    },
    {
        "Observation_ID": "DISC-02",
        "Observation": "Discount band with highest recorded benefit",
        "Finding": str(highest_benefit_band["Discount_Band"]),
        "Value": highest_benefit_band["Total_Recorded_Benefit"],
        "Business_Interpretation": (
            "Highest source-recorded row-level benefit total. "
            "Not independently verified accounting profit."
        )
    },
    {
        "Observation_ID": "DISC-03",
        "Observation": "Highest average discount rate band",
        "Finding": str(highest_discount_band["Discount_Band"]),
        "Value": highest_discount_band["Average_Discount_Rate"],
        "Business_Interpretation": (
            "Identifies the band with the highest average "
            "recorded discount rate."
        )
    },
    {
        "Observation_ID": "DISC-04",
        "Observation": "Highest revenue product category",
        "Finding": str(highest_revenue_category["Category Name"]),
        "Value": highest_revenue_category["Total_Order_Item_Revenue"],
        "Business_Interpretation": (
            "Category with the highest recorded Order Item Total."
        )
    },
    {
        "Observation_ID": "DISC-05",
        "Observation": "Highest average discount category",
        "Finding": str(highest_discount_category["Category Name"]),
        "Value": highest_discount_category["Average_Discount_Rate"],
        "Business_Interpretation": (
            "Category with the highest average recorded discount rate."
        )
    },
    {
        "Observation_ID": "DISC-06",
        "Observation": "Highest revenue department",
        "Finding": str(highest_revenue_department["Department Name"]),
        "Value": highest_revenue_department["Total_Order_Item_Revenue"],
        "Business_Interpretation": (
            "Department with the largest recorded Order Item Total."
        )
    },
    {
        "Observation_ID": "DISC-07",
        "Observation": "Highest revenue market",
        "Finding": str(highest_revenue_market["Market"]),
        "Value": highest_revenue_market["Total_Order_Item_Revenue"],
        "Business_Interpretation": (
            "Market with the largest recorded Order Item Total."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 19. RECONCILIATION AND VALIDATION
# ------------------------------------------------------------

print("\n[18] RECONCILIATION AND VALIDATION")

checks = []

def add_check(name, condition, details):
    checks.append({
        "Validation": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": details
    })

add_check(
    "Transaction row reconciliation",
    len(df) == 180519,
    f"Loaded rows: {len(df)}"
)

add_check(
    "Unique order item validation",
    df["Order Item Id"].nunique() == len(df),
    f"Unique order items: {df['Order Item Id'].nunique()}"
)

add_check(
    "Order count validation",
    df["Order Id"].nunique() == 65752,
    f"Unique orders: {df['Order Id'].nunique()}"
)

add_check(
    "Discount band assignment",
    df["Discount_Band"].notna().all(),
    f"Assigned rows: {df['Discount_Band'].notna().sum()}"
)

add_check(
    "Discount amount reconciliation",
    abs(
        discount_performance["Total_Discount"].sum()
        - df["Order Item Discount"].sum()
    ) < 0.01,
    f"Discount amount: {df['Order Item Discount'].sum():.2f}"
)

add_check(
    "Sales reconciliation",
    abs(
        discount_performance["Total_Sales"].sum()
        - df["Sales"].sum()
    ) < 0.01,
    f"Sales total: {df['Sales'].sum():.2f}"
)

add_check(
    "Order Item Total reconciliation",
    abs(
        discount_performance["Total_Order_Item_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    f"Order Item Total: {df['Order Item Total'].sum():.2f}"
)

add_check(
    "Recorded benefit reconciliation",
    abs(
        discount_performance["Total_Recorded_Benefit"].sum()
        - df["Benefit per order"].sum()
    ) < 0.01,
    f"Recorded benefit: {df['Benefit per order'].sum():.2f}"
)

add_check(
    "Category revenue reconciliation",
    abs(
        category_discount["Total_Order_Item_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    "Category revenue matches source total."
)

add_check(
    "Department revenue reconciliation",
    abs(
        department_discount["Total_Order_Item_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    "Department revenue matches source total."
)

add_check(
    "Market revenue reconciliation",
    abs(
        market_discount["Total_Order_Item_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    "Market revenue matches source total."
)

add_check(
    "Customer segment revenue reconciliation",
    abs(
        segment_discount["Total_Order_Item_Revenue"].sum()
        - df["Order Item Total"].sum()
    ) < 0.01,
    "Segment revenue matches source total."
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 20. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[19] EXPORTING REPORTS")

reports = {
    "dataco_discount_overall_financial_profile.csv": overall_profile,
    "dataco_discount_rate_distribution.csv": discount_distribution,
    "dataco_discount_band_financial_performance.csv": discount_performance,
    "dataco_category_discount_performance.csv": category_discount,
    "dataco_department_discount_performance.csv": department_discount,
    "dataco_market_discount_performance.csv": market_discount,
    "dataco_customer_segment_discount_performance.csv": segment_discount,
    "dataco_discount_amount_rate_relationship_validation.csv": discount_relationship_df,
    "dataco_discount_relationship_mismatch_sample.csv": discount_mismatch_sample,
    "dataco_discount_business_observations.csv": observations_df,
    "dataco_discount_analysis_validation.csv": validation_df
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
# 21. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[20] FINAL VALIDATION")

failed_checks = validation_df[
    validation_df["Result"] != "PASS"
]

print("Transaction rows:", len(df))
print("Unique orders:", df["Order Id"].nunique())
print("Unique order items:", df["Order Item Id"].nunique())
print("Total discount:", round(df["Order Item Discount"].sum(), 2))
print("Average discount rate:", round(
    df["Order Item Discount Rate"].mean() * 100, 2
), "%")
print("Total Sales:", round(df["Sales"].sum(), 2))
print("Total Order Item Total:", round(
    df["Order Item Total"].sum(), 2
))
print("Total recorded benefit:", round(
    df["Benefit per order"].sum(), 2
))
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
print("STEP 3.3.3.8 EXECUTION COMPLETED")
print("=" * 110)

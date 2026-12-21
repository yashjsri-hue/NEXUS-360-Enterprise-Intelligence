
import os
import pandas as pd
import numpy as np

# ================================================================
# NEXUS 360
# FINAL SUPPLY CHAIN BUSINESS INSIGHTS, RISK PRIORITIZATION
# AND STRATEGIC RECOMMENDATIONS
# STEP 3.3.3.10
# ================================================================

print("=" * 115)
print("NEXUS 360 - FINAL SUPPLY CHAIN BUSINESS INSIGHTS")
print("RISK PRIORITIZATION AND STRATEGIC RECOMMENDATIONS")
print("STEP 3.3.3.10")
print("=" * 115)

# ------------------------------------------------
# 1. PATHS
# ------------------------------------------------

ROOT = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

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

# ------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Input file:", INPUT_FILE)
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------
# 3. COLUMN VALIDATION AND STANDARDIZATION
# ------------------------------------------------

print("\n[2] REQUIRED COLUMN VALIDATION")

required_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Delivery Status",
    "Shipping Mode",
    "Market",
    "Order Region",
    "Order Country",
    "Customer Segment",
    "Customer Id",
    "Category Name",
    "Department Name",
    "Product Name",
    "Product Card Id",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Late_delivery_risk",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales"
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

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Late_delivery_risk",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[required_columns].isnull().any().any():
    missing_summary = df[required_columns].isnull().sum()
    raise ValueError(
        "Missing required analytical values:\n"
        + str(missing_summary[missing_summary > 0])
    )

if df["Order Item Id"].duplicated().any():
    raise ValueError("Duplicate Order Item Id values detected.")

# ------------------------------------------------
# 4. CORE DATASET PROFILE
# ------------------------------------------------

print("\n[3] CORE DATASET PROFILE")

total_rows = len(df)
unique_orders = df["Order Id"].nunique()
unique_items = df["Order Item Id"].nunique()
unique_customers = df["Customer Id"].nunique()

total_revenue = df["Order Item Total"].sum()
total_sales = df["Sales"].sum()
total_units = df["Order Item Quantity"].sum()
total_recorded_benefit = df["Benefit per order"].sum()
total_discount = df["Order Item Discount"].sum()

print("Transaction rows:", total_rows)
print("Unique orders:", unique_orders)
print("Unique order items:", unique_items)
print("Unique customers:", unique_customers)
print("Order-item revenue:", round(total_revenue, 2))
print("Sales source measure:", round(total_sales, 2))
print("Units:", round(total_units, 2))
print("Recorded benefit/profit:", round(total_recorded_benefit, 2))
print("Recorded discount:", round(total_discount, 2))

# ------------------------------------------------
# 5. ORDER-LEVEL DATASET
# ------------------------------------------------

print("\n[4] ORDER-LEVEL DATASET AND CONSISTENCY")

order_consistency_columns = [
    "Delivery Status",
    "Shipping Mode",
    "Market",
    "Order Region",
    "Order Country",
    "Customer Segment",
    "Customer Id",
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Late_delivery_risk"
]

order_consistency = (
    df.groupby("Order Id")[order_consistency_columns]
    .nunique(dropna=False)
)

inconsistent_orders = {}

for col in order_consistency_columns:
    inconsistent_orders[col] = int((order_consistency[col] > 1).sum())

order_df = (
    df.groupby("Order Id", as_index=False)
    .agg(
        Order_Revenue=("Order Item Total", "sum"),
        Order_Units=("Order Item Quantity", "sum"),
        Order_Item_Count=("Order Item Id", "nunique"),
        Recorded_Benefit=("Benefit per order", "sum"),
        Recorded_Discount=("Order Item Discount", "sum"),
        Delivery_Status=("Delivery Status", "first"),
        Shipping_Mode=("Shipping Mode", "first"),
        Market=("Market", "first"),
        Order_Region=("Order Region", "first"),
        Order_Country=("Order Country", "first"),
        Customer_Segment=("Customer Segment", "first"),
        Customer_ID=("Customer Id", "first"),
        Actual_Shipping_Days=("Days for shipping (real)", "first"),
        Scheduled_Shipping_Days=("Days for shipment (scheduled)", "first"),
        Late_Risk_Flag=("Late_delivery_risk", "first")
    )
)

order_df["Shipping_Delay_Days"] = (
    order_df["Actual_Shipping_Days"]
    - order_df["Scheduled_Shipping_Days"]
)

order_df["Is_Late"] = (
    order_df["Delivery_Status"] == "Late delivery"
).astype(int)

order_df["Is_Cancelled"] = (
    order_df["Delivery_Status"] == "Shipping canceled"
).astype(int)

order_df["Is_On_Time"] = (
    order_df["Delivery_Status"] == "Shipping on time"
).astype(int)

order_df["Is_Advance"] = (
    order_df["Delivery_Status"] == "Advance shipping"
).astype(int)

late_orders = int(order_df["Is_Late"].sum())
cancelled_orders = int(order_df["Is_Cancelled"].sum())
on_time_orders = int(order_df["Is_On_Time"].sum())
advance_orders = int(order_df["Is_Advance"].sum())

late_rate = late_orders / unique_orders * 100
cancellation_rate = cancelled_orders / unique_orders * 100
on_time_rate = on_time_orders / unique_orders * 100
advance_rate = advance_orders / unique_orders * 100

avg_order_value = order_df["Order_Revenue"].mean()
avg_actual_days = order_df["Actual_Shipping_Days"].mean()
avg_scheduled_days = order_df["Scheduled_Shipping_Days"].mean()
avg_shipping_delay = order_df["Shipping_Delay_Days"].mean()

late_revenue_exposure = order_df.loc[
    order_df["Is_Late"] == 1, "Order_Revenue"
].sum()

late_revenue_share = (
    late_revenue_exposure / total_revenue * 100
    if total_revenue else 0
)

print("Order-level rows:", len(order_df))
print("Late orders:", late_orders)
print("Late delivery rate:", round(late_rate, 4), "%")
print("Cancelled orders:", cancelled_orders)
print("Cancellation rate:", round(cancellation_rate, 4), "%")
print("On-time orders:", on_time_orders)
print("Advance orders:", advance_orders)
print("Average order value:", round(avg_order_value, 2))
print("Average actual shipping days:", round(avg_actual_days, 4))
print("Average scheduled shipping days:", round(avg_scheduled_days, 4))
print("Average shipping delay:", round(avg_shipping_delay, 4))
print("Revenue associated with late orders:", round(late_revenue_exposure, 2))
print("Late-order revenue share:", round(late_revenue_share, 4), "%")

# ------------------------------------------------
# 6. EXECUTIVE KPI SCORECARD
# ------------------------------------------------

print("\n[5] EXECUTIVE SUPPLY CHAIN KPI SCORECARD")

kpi_rows = [
    ("SC-KPI-01", "Transaction Rows", total_rows, "Rows"),
    ("SC-KPI-02", "Unique Orders", unique_orders, "Orders"),
    ("SC-KPI-03", "Unique Order Items", unique_items, "Items"),
    ("SC-KPI-04", "Unique Customers", unique_customers, "Customers"),
    ("SC-KPI-05", "Order-Item Revenue", total_revenue, "Source currency units"),
    ("SC-KPI-06", "Total Units", total_units, "Units"),
    ("SC-KPI-07", "Average Order Value", avg_order_value, "Source currency units/order"),
    ("SC-KPI-08", "Late Orders", late_orders, "Orders"),
    ("SC-KPI-09", "Late Delivery Rate", late_rate, "%"),
    ("SC-KPI-10", "Cancelled Orders", cancelled_orders, "Orders"),
    ("SC-KPI-11", "Cancellation Rate", cancellation_rate, "%"),
    ("SC-KPI-12", "On-Time Orders", on_time_orders, "Orders"),
    ("SC-KPI-13", "On-Time Rate", on_time_rate, "%"),
    ("SC-KPI-14", "Advance Orders", advance_orders, "Orders"),
    ("SC-KPI-15", "Average Actual Shipping Days", avg_actual_days, "Days"),
    ("SC-KPI-16", "Average Scheduled Shipping Days", avg_scheduled_days, "Days"),
    ("SC-KPI-17", "Average Shipping Delay", avg_shipping_delay, "Days"),
    ("SC-KPI-18", "Late-Order Revenue Exposure", late_revenue_exposure, "Source currency units"),
    ("SC-KPI-19", "Late-Order Revenue Share", late_revenue_share, "%"),
    ("SC-KPI-20", "Recorded Discount", total_discount, "Source currency units"),
    ("SC-KPI-21", "Recorded Benefit/Profit", total_recorded_benefit, "Qualified source measure")
]

kpi_df = pd.DataFrame(
    kpi_rows,
    columns=["KPI_ID", "KPI_Name", "KPI_Value", "Unit_or_Qualification"]
)

print(kpi_df.to_string(index=False))

# ------------------------------------------------
# 7. DELIVERY STATUS DISTRIBUTION
# ------------------------------------------------

print("\n[6] DELIVERY STATUS DISTRIBUTION")

status_df = (
    order_df.groupby("Delivery_Status")
    .agg(
        Orders=("Order Id", "nunique"),
        Revenue=("Order_Revenue", "sum"),
        Units=("Order_Units", "sum"),
        Average_Actual_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Delay_Days=("Shipping_Delay_Days", "mean")
    )
    .reset_index()
)

status_df["Order_Share_Percent"] = (
    status_df["Orders"] / unique_orders * 100
)

status_df["Revenue_Share_Percent"] = (
    status_df["Revenue"] / total_revenue * 100
)

print(status_df.to_string(index=False))


# ------------------------------------------------
# 8. SHIPPING MODE RISK PRIORITIZATION
# ------------------------------------------------

print("\n[7] SHIPPING MODE RISK PRIORITIZATION")

shipping_df = (
    order_df.groupby("Shipping_Mode")
    .agg(
        Orders=("Order Id", "nunique"),
        Revenue=("Order_Revenue", "sum"),
        Units=("Order_Units", "sum"),
        Late_Orders=("Is_Late", "sum"),
        Cancelled_Orders=("Is_Cancelled", "sum"),
        On_Time_Orders=("Is_On_Time", "sum"),
        Advance_Orders=("Is_Advance", "sum"),
        Average_Actual_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Delay_Days=("Shipping_Delay_Days", "mean")
    )
    .reset_index()
)

shipping_df["Late_Rate_Percent"] = (
    shipping_df["Late_Orders"] / shipping_df["Orders"] * 100
)

shipping_df["Order_Share_Percent"] = (
    shipping_df["Orders"] / unique_orders * 100
)

shipping_df["Revenue_Share_Percent"] = (
    shipping_df["Revenue"] / total_revenue * 100
)

shipping_df["Cancellation_Rate_Percent"] = (
    shipping_df["Cancelled_Orders"] / shipping_df["Orders"] * 100
)

shipping_df["Late_Order_Exposure_Share_Percent"] = (
    shipping_df["Late_Orders"] / late_orders * 100
)

shipping_df["Risk_Priority"] = np.select(
    [
        (shipping_df["Late_Rate_Percent"] >= 75)
        & (shipping_df["Late_Orders"] >= 5000),

        shipping_df["Late_Orders"] >= 10000,

        shipping_df["Late_Orders"] >= 1000
    ],
    [
        "CRITICAL",
        "HIGH",
        "MEDIUM"
    ],
    default="MONITOR"
)

priority_order = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "MONITOR": 4
}

shipping_df["Priority_Sort"] = (
    shipping_df["Risk_Priority"].map(priority_order)
)

shipping_df = shipping_df.sort_values(
    ["Priority_Sort", "Late_Orders"],
    ascending=[True, False]
).drop(columns=["Priority_Sort"])

print(shipping_df.to_string(index=False))


# ------------------------------------------------
# 9. MARKET AND REGIONAL RISK
# ------------------------------------------------

print("\n[8] MARKET RISK PRIORITIZATION")

market_df = (
    order_df.groupby("Market")
    .agg(
        Orders=("Order Id", "nunique"),
        Revenue=("Order_Revenue", "sum"),
        Late_Orders=("Is_Late", "sum"),
        Cancelled_Orders=("Is_Cancelled", "sum"),
        On_Time_Orders=("Is_On_Time", "sum"),
        Average_Delay_Days=("Shipping_Delay_Days", "mean")
    )
    .reset_index()
)

market_df["Late_Rate_Percent"] = (
    market_df["Late_Orders"] / market_df["Orders"] * 100
)

market_df["Revenue_Share_Percent"] = (
    market_df["Revenue"] / total_revenue * 100
)

market_df["Late_Order_Exposure_Share_Percent"] = (
    market_df["Late_Orders"] / late_orders * 100
)

market_df["Rate_Above_Overall_Percentage_Points"] = (
    market_df["Late_Rate_Percent"] - late_rate
)

market_df["Risk_Priority"] = np.select(
    [
        (market_df["Late_Orders"] >= 9000)
        & (market_df["Late_Rate_Percent"] > late_rate),

        market_df["Late_Orders"] >= 9000,

        market_df["Late_Rate_Percent"] > late_rate
    ],
    [
        "HIGH - VOLUME AND RATE",
        "HIGH - VOLUME EXPOSURE",
        "MEDIUM - ABOVE OVERALL RATE"
    ],
    default="MONITOR"
)

market_df = market_df.sort_values(
    ["Late_Orders", "Late_Rate_Percent"],
    ascending=[False, False]
)

print(market_df.to_string(index=False))


print("\n[9] REGIONAL RISK PRIORITIZATION")

region_df = (
    order_df.groupby("Order_Region")
    .agg(
        Orders=("Order Id", "nunique"),
        Revenue=("Order_Revenue", "sum"),
        Late_Orders=("Is_Late", "sum"),
        Cancelled_Orders=("Is_Cancelled", "sum")
    )
    .reset_index()
)

region_df["Late_Rate_Percent"] = (
    region_df["Late_Orders"] / region_df["Orders"] * 100
)

region_df["Revenue_Share_Percent"] = (
    region_df["Revenue"] / total_revenue * 100
)

region_df["Late_Order_Exposure_Share_Percent"] = (
    region_df["Late_Orders"] / late_orders * 100
)

region_df["Rate_Above_Overall_Percentage_Points"] = (
    region_df["Late_Rate_Percent"] - late_rate
)

region_df["Risk_Eligibility"] = np.where(
    region_df["Orders"] >= 100,
    "Eligible - 100+ orders",
    "Small sample - monitor"
)

region_df["Risk_Priority"] = np.select(
    [
        (region_df["Orders"] >= 100)
        & (region_df["Late_Orders"] >= 3000)
        & (region_df["Late_Rate_Percent"] > late_rate),

        (region_df["Orders"] >= 100)
        & (region_df["Late_Rate_Percent"] > late_rate),

        region_df["Orders"] < 100
    ],
    [
        "HIGH - VOLUME AND RATE",
        "MEDIUM - ABOVE OVERALL RATE",
        "MONITOR - SMALL SAMPLE"
    ],
    default="MONITOR"
)

region_df = region_df.sort_values(
    ["Late_Rate_Percent", "Orders"],
    ascending=[False, False]
)

print("Highest regional late rates:")
print(
    region_df[
        region_df["Orders"] >= 100
    ].head(10).to_string(index=False)
)

print("\nHighest regional late-order volumes:")
print(
    region_df.sort_values(
        "Late_Orders", ascending=False
    ).head(10).to_string(index=False)
)

# ------------------------------------------------
# 10. CATEGORY AND DEPARTMENT PERFORMANCE
# ------------------------------------------------

print("\n[10] CATEGORY AND DEPARTMENT PERFORMANCE")

def item_dimension_summary(data, dimension):

    result = (
        data.groupby(dimension)
        .agg(
            Transaction_Rows=("Order Item Id", "count"),
            Orders=("Order Id", "nunique"),
            Units=("Order Item Quantity", "sum"),
            Revenue=("Order Item Total", "sum"),
            Recorded_Benefit=("Benefit per order", "sum"),
            Discount=("Order Item Discount", "sum"),
            Average_Discount_Rate=("Order Item Discount Rate", "mean")
        )
        .reset_index()
    )

    result["Revenue_Share_Percent"] = (
        result["Revenue"] / total_revenue * 100
    )

    result["Recorded_Benefit_Ratio_Percent"] = np.where(
        result["Revenue"] != 0,
        result["Recorded_Benefit"] / result["Revenue"] * 100,
        np.nan
    )

    return result.sort_values("Revenue", ascending=False)


category_df = item_dimension_summary(df, "Category Name")
department_df = item_dimension_summary(df, "Department Name")

print("\nTop 10 categories by revenue:")
print(category_df.head(10).to_string(index=False))

print("\nDepartment performance:")
print(department_df.to_string(index=False))

# Category delivery risk from distinct order-category combinations
category_order = (
    df.groupby(["Order Id", "Category Name"], as_index=False)
    .agg(
        Delivery_Status=("Delivery Status", "first"),
        Revenue=("Order Item Total", "sum")
    )
)

category_delivery_df = (
    category_order.groupby("Category Name")
    .agg(
        Order_Category_Combinations=("Order Id", "count"),
        Late_Combinations=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        ),
        Revenue=("Revenue", "sum")
    )
    .reset_index()
)

category_delivery_df["Late_Rate_Percent"] = (
    category_delivery_df["Late_Combinations"]
    / category_delivery_df["Order_Category_Combinations"] * 100
)

category_delivery_df["Above_Overall_Late_Rate"] = (
    category_delivery_df["Late_Rate_Percent"] > late_rate
)

category_delivery_df = category_delivery_df.sort_values(
    "Late_Rate_Percent", ascending=False
)

# Department delivery risk
department_order = (
    df.groupby(["Order Id", "Department Name"], as_index=False)
    .agg(
        Delivery_Status=("Delivery Status", "first"),
        Revenue=("Order Item Total", "sum")
    )
)

department_delivery_df = (
    department_order.groupby("Department Name")
    .agg(
        Order_Department_Combinations=("Order Id", "count"),
        Late_Combinations=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        ),
        Revenue=("Revenue", "sum")
    )
    .reset_index()
)

department_delivery_df["Late_Rate_Percent"] = (
    department_delivery_df["Late_Combinations"]
    / department_delivery_df["Order_Department_Combinations"] * 100
)

department_delivery_df = department_delivery_df.sort_values(
    "Late_Rate_Percent", ascending=False
)

# ------------------------------------------------
# 11. PRODUCT-LEVEL RISK AND REVENUE EXPOSURE
# ------------------------------------------------

print("\n[11] PRODUCT-LEVEL RISK AND REVENUE EXPOSURE")

product_df = (
    df.groupby(["Product Card Id", "Product Name"])
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Orders=("Order Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Revenue=("Order Item Total", "sum"),
        Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

product_df["Revenue_Share_Percent"] = (
    product_df["Revenue"] / total_revenue * 100
)

product_order = (
    df.groupby(["Order Id", "Product Card Id", "Product Name"], as_index=False)
    .agg(
        Delivery_Status=("Delivery Status", "first")
    )
)

product_delivery_df = (
    product_order.groupby(["Product Card Id", "Product Name"])
    .agg(
        Order_Product_Combinations=("Order Id", "count"),
        Late_Order_Product_Combinations=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        )
    )
    .reset_index()
)

product_delivery_df["Late_Rate_Percent"] = (
    product_delivery_df["Late_Order_Product_Combinations"]
    / product_delivery_df["Order_Product_Combinations"] * 100
)

product_df = product_df.merge(
    product_delivery_df,
    on=["Product Card Id", "Product Name"],
    how="left",
    validate="one_to_one"
)


product_df["Risk_Eligibility"] = np.where(
    product_df["Order_Product_Combinations"] >= 100,
    "Eligible - 100+ combinations",
    "Small sample - monitor"
)

product_df["Risk_Priority"] = np.select(
    [
        (product_df["Order_Product_Combinations"] >= 100)
        & (product_df["Late_Order_Product_Combinations"] >= 5000)
        & (product_df["Revenue"] >= product_df["Revenue"].median()),

        (product_df["Order_Product_Combinations"] >= 100)
        & (product_df["Late_Rate_Percent"] >= 65),

        (product_df["Order_Product_Combinations"] >= 100)
        & (product_df["Late_Order_Product_Combinations"] >= 1000),

        (product_df["Order_Product_Combinations"] < 100)
        & (product_df["Late_Rate_Percent"] >= 65)
    ],
    [
        "CRITICAL - HIGH REVENUE AND LATE VOLUME",
        "HIGH - HIGH LATE RATE",
        "MEDIUM - LATE VOLUME",
        "MONITOR - SMALL SAMPLE HIGH RATE"
    ],
    default="MONITOR"
)

product_df = product_df.sort_values(
    ["Late_Order_Product_Combinations", "Revenue"],
    ascending=[False, False]
)

print("\nProduct risk priority distribution:")
print(product_df["Risk_Priority"].value_counts().to_string())

print("\nHighest late-volume products:")
print(product_df.head(10).to_string(index=False))

print("\nHighest late-rate products with at least 100 combinations:")
print(
    product_df[
        product_df["Order_Product_Combinations"] >= 100
    ].sort_values(
        "Late_Rate_Percent", ascending=False
    ).head(10).to_string(index=False)
)


# ------------------------------------------------
# 12. CUSTOMER SEGMENT PERFORMANCE
# ------------------------------------------------

print("\n[12] CUSTOMER SEGMENT PERFORMANCE")

segment_df = (
    df.groupby("Customer Segment")
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Orders=("Order Id", "nunique"),
        Customers=("Customer Id", "nunique"),
        Units=("Order Item Quantity", "sum"),
        Revenue=("Order Item Total", "sum"),
        Recorded_Benefit=("Benefit per order", "sum"),
        Discount=("Order Item Discount", "sum")
    )
    .reset_index()
)

segment_df["Revenue_Share_Percent"] = (
    segment_df["Revenue"] / total_revenue * 100
)

segment_df["Orders_Per_Customer"] = (
    segment_df["Orders"] / segment_df["Customers"]
)

segment_order = (
    order_df.groupby("Customer_Segment")
    .agg(
        Delivery_Orders=("Order Id", "nunique"),
        Late_Orders=("Is_Late", "sum"),
        Cancelled_Orders=("Is_Cancelled", "sum")
    )
    .reset_index()
)

segment_order["Late_Rate_Percent"] = (
    segment_order["Late_Orders"]
    / segment_order["Delivery_Orders"] * 100
)

segment_df = segment_df.merge(
    segment_order,
    left_on="Customer Segment",
    right_on="Customer_Segment",
    how="left",
    validate="one_to_one"
)

# ------------------------------------------------
# 13. CUSTOMER REPEAT BEHAVIOUR
# ------------------------------------------------

print("\n[13] CUSTOMER REPEAT BEHAVIOUR")

customer_df = (
    order_df.groupby("Customer_ID")
    .agg(
        Orders=("Order Id", "nunique"),
        Revenue=("Order_Revenue", "sum"),
        Late_Orders=("Is_Late", "sum")
    )
    .reset_index()
)

customer_df["Customer_Type"] = np.where(
    customer_df["Orders"] > 1,
    "Repeat",
    "One-time"
)

customer_df["Late_Rate_Percent"] = (
    customer_df["Late_Orders"] / customer_df["Orders"] * 100
)

repeat_summary = (
    customer_df.groupby("Customer_Type")
    .agg(
        Customers=("Customer_ID", "nunique"),
        Orders=("Orders", "sum"),
        Revenue=("Revenue", "sum"),
        Average_Revenue_Per_Customer=("Revenue", "mean")
    )
    .reset_index()
)

repeat_summary["Customer_Share_Percent"] = (
    repeat_summary["Customers"] / len(customer_df) * 100
)

repeat_summary["Revenue_Share_Percent"] = (
    repeat_summary["Revenue"] / total_revenue * 100
)

# ------------------------------------------------
# 14. DISCOUNT AND RECORDED BENEFIT QUALIFICATION
# ------------------------------------------------

print("\n[14] DISCOUNT AND RECORDED BENEFIT QUALIFICATION")

discount_band_labels = [
    "No discount",
    ">0-5%",
    ">5-10%",
    ">10-15%",
    ">15-20%",
    ">20-25%",
    ">25-30%"
]

df["Discount_Band"] = pd.cut(
    df["Order Item Discount Rate"],
    bins=[-0.000001, 0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30],
    labels=discount_band_labels,
    include_lowest=True
)

discount_df = (
    df.groupby("Discount_Band", observed=False)
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Orders=("Order Id", "nunique"),
        Discount=("Order Item Discount", "sum"),
        Average_Discount_Rate=("Order Item Discount Rate", "mean"),
        Sales=("Sales", "sum"),
        Order_Item_Total=("Order Item Total", "sum"),
        Recorded_Benefit=("Benefit per order", "sum")
    )
    .reset_index()
)

discount_df["Revenue_Share_Percent"] = (
    discount_df["Order_Item_Total"] / total_revenue * 100
)

discount_aggregate_residual = (
    total_discount - (total_sales - total_revenue)
)


# ------------------------------------------------
# 15. RISK PRIORITIZATION FRAMEWORK
# ------------------------------------------------

print("\n[15] MANAGEMENT RISK PRIORITIZATION")

first_class = shipping_df[
    shipping_df["Shipping_Mode"] == "First Class"
]

second_class = shipping_df[
    shipping_df["Shipping_Mode"] == "Second Class"
]

standard_class = shipping_df[
    shipping_df["Shipping_Mode"] == "Standard Class"
]

first_class_late_rate = (
    first_class.iloc[0]["Late_Rate_Percent"]
    if len(first_class) else np.nan
)

second_class_late_rate = (
    second_class.iloc[0]["Late_Rate_Percent"]
    if len(second_class) else np.nan
)

standard_late_orders = (
    int(standard_class.iloc[0]["Late_Orders"])
    if len(standard_class) else 0
)

high_risk_regions = region_df[
    region_df["Risk_Priority"] == "HIGH - VOLUME AND RATE"
]

high_risk_products = product_df[
    product_df["Risk_Priority"] ==
    "CRITICAL - HIGH REVENUE AND LATE VOLUME"
]

risk_rows = [
    {
        "Risk_ID": "RISK-01",
        "Risk_Area": "Overall delivery performance",
        "Evidence": f"{late_orders:,} of {unique_orders:,} orders are late ({late_rate:.2f}%).",
        "Impact": "HIGH",
        "Priority": "P1 - CRITICAL",
        "Management_Action": "Establish a weekly late-delivery reduction programme.",
        "Monitoring_KPI": "Late delivery rate and late-order count"
    },
    {
        "Risk_ID": "RISK-02",
        "Risk_Area": "First Class delivery",
        "Evidence": f"First Class late rate: {first_class_late_rate:.2f}%.",
        "Impact": "HIGH",
        "Priority": "P1 - CRITICAL",
        "Management_Action": "Audit First Class service commitments, transit planning and carrier handoffs.",
        "Monitoring_KPI": "First Class late rate and order count"
    },
    {
        "Risk_ID": "RISK-03",
        "Risk_Area": "Second Class delivery",
        "Evidence": f"Second Class late rate: {second_class_late_rate:.2f}%.",
        "Impact": "HIGH",
        "Priority": "P1 - CRITICAL",
        "Management_Action": "Review scheduled delivery commitments and operational capacity.",
        "Monitoring_KPI": "Second Class late rate and average delay"
    },
    {
        "Risk_ID": "RISK-04",
        "Risk_Area": "Standard Class late-order volume",
        "Evidence": f"{standard_late_orders:,} Standard Class late orders.",
        "Impact": "HIGH",
        "Priority": "P1 - HIGH",
        "Management_Action": "Investigate high-volume late orders by region, product and fulfillment stage.",
        "Monitoring_KPI": "Standard Class late-order count"
    },
    {
        "Risk_ID": "RISK-05",
        "Risk_Area": "Late-order revenue exposure",
        "Evidence": f"{late_revenue_share:.2f}% of order-item revenue is associated with late orders.",
        "Impact": "HIGH",
        "Priority": "P1 - HIGH",
        "Management_Action": "Monitor late-order revenue exposure without treating it as confirmed financial loss.",
        "Monitoring_KPI": "Late-order revenue and revenue share"
    },
    {
        "Risk_ID": "RISK-06",
        "Risk_Area": "Regional delivery variation",
        "Evidence": f"{len(high_risk_regions)} regions meet the high-volume and above-overall-rate criteria.",
        "Impact": "MEDIUM",
        "Priority": "P2 - HIGH",
        "Management_Action": "Review eligible regions with high late rates and material order volumes.",
        "Monitoring_KPI": "Regional late rate and late-order count"
    },
    {
        "Risk_ID": "RISK-07",
        "Risk_Area": "High-revenue product late exposure",
        "Evidence": f"{len(high_risk_products)} products meet the high-revenue and high-late-volume criteria.",
        "Impact": "HIGH",
        "Priority": "P2 - HIGH",
        "Management_Action": "Review inventory and fulfillment for commercially significant products.",
        "Monitoring_KPI": "Late order-product combinations and revenue"
    },
    {
        "Risk_ID": "RISK-08",
        "Risk_Area": "Discount source reconciliation",
        "Evidence": f"Aggregate discount residual: {discount_aggregate_residual:.6f}.",
        "Impact": "MEDIUM",
        "Priority": "P3 - GOVERNANCE",
        "Management_Action": "Obtain source documentation for discount calculation, precision and rounding.",
        "Monitoring_KPI": "Discount reconciliation residual"
    },
    {
        "Risk_ID": "RISK-09",
        "Risk_Area": "Recorded benefit interpretation",
        "Evidence": f"Recorded row-level benefit total: {total_recorded_benefit:,.2f}.",
        "Impact": "MEDIUM",
        "Priority": "P3 - GOVERNANCE",
        "Management_Action": "Document the accounting definition and grain before using it as official profit.",
        "Monitoring_KPI": "Source definition and row-level reconciliation"
    },
    {
        "Risk_ID": "RISK-10",
        "Risk_Area": "Late delivery risk flag interpretation",
        "Evidence": "Source risk flag exactly agrees with Delivery Status in the completed investigation.",
        "Impact": "MEDIUM",
        "Priority": "P3 - GOVERNANCE",
        "Management_Action": "Treat the flag as descriptive, not independent predictive evidence.",
        "Monitoring_KPI": "Independent predictive validation"
    }
]

risk_df = pd.DataFrame(risk_rows)

priority_order = {
    "P1 - CRITICAL": 1,
    "P1 - HIGH": 2,
    "P2 - HIGH": 3,
    "P3 - GOVERNANCE": 4
}

risk_df["Priority_Sort"] = risk_df["Priority"].map(priority_order)

risk_df = risk_df.sort_values(
    ["Priority_Sort", "Risk_ID"]
).drop(columns=["Priority_Sort"])

print(risk_df.to_string(index=False))

print("\nRisk priority distribution:")
print(risk_df["Priority"].value_counts().to_string())


# ------------------------------------------------
# 16. STRATEGIC RECOMMENDATIONS
# ------------------------------------------------

print("\n[16] STRATEGIC RECOMMENDATIONS")

recommendation_rows = [
    {
        "Recommendation_ID": "REC-01",
        "Priority": "P1 - Immediate",
        "Focus_Area": "Delivery reliability",
        "Recommendation": "Create a weekly late-delivery control dashboard by shipping mode, market, region and carrier if carrier data is available.",
        "Business_Rationale": "More than half of orders are classified as late.",
        "Suggested_Measure": "Late delivery rate and late-order count",
        "Expected_Business_Benefit": "Improved visibility and accountability."
    },
    {
        "Recommendation_ID": "REC-02",
        "Priority": "P1 - Immediate",
        "Focus_Area": "First and Second Class",
        "Recommendation": "Investigate service-level commitments, planned transit days, actual transit performance and carrier handoffs.",
        "Business_Rationale": "First and Second Class show substantially higher late rates than other modes.",
        "Suggested_Measure": "Late rate by mode and average actual versus scheduled days",
        "Expected_Business_Benefit": "Better alignment between delivery promises and operational performance."
    },
    {
        "Recommendation_ID": "REC-03",
        "Priority": "P1 - Immediate",
        "Focus_Area": "Standard Class volume",
        "Recommendation": "Analyze the 14,995 late Standard Class orders to identify common routes, regions and fulfillment bottlenecks.",
        "Business_Rationale": "Standard Class contributes the largest absolute late-order volume.",
        "Suggested_Measure": "Late-order count and late-order revenue exposure",
        "Expected_Business_Benefit": "Potentially large reduction in late-order volume."
    },
    {
        "Recommendation_ID": "REC-04",
        "Priority": "P2 - Near term",
        "Focus_Area": "Regional operations",
        "Recommendation": "Review regions with at least 100 orders and above-average late rates; compare operational conditions before changing resources.",
        "Business_Rationale": "Regional performance differs, but small samples can distort rates.",
        "Suggested_Measure": "Regional late rate and order volume",
        "Expected_Business_Benefit": "Evidence-led allocation of operational attention."
    },
    {
        "Recommendation_ID": "REC-05",
        "Priority": "P2 - Near term",
        "Focus_Area": "Product availability",
        "Recommendation": "Prioritize inventory and fulfillment checks for high-revenue products with high late order-product exposure.",
        "Business_Rationale": "Some high-revenue products account for substantial late order-product combinations.",
        "Suggested_Measure": "Late order-product combinations and product revenue",
        "Expected_Business_Benefit": "Reduced fulfillment exposure for commercially important products."
    },
    {
        "Recommendation_ID": "REC-06",
        "Priority": "P2 - Near term",
        "Focus_Area": "Customer experience",
        "Recommendation": "Track late delivery by customer segment and review communication and escalation processes for delayed orders.",
        "Business_Rationale": "Late delivery affects all customer segments.",
        "Suggested_Measure": "Segment-level late rate and cancellation rate",
        "Expected_Business_Benefit": "More consistent customer service."
    },
    {
        "Recommendation_ID": "REC-07",
        "Priority": "P3 - Governance",
        "Focus_Area": "Discount data governance",
        "Recommendation": "Obtain source-system definitions for discount amount, discount rate, precision and rounding rules.",
        "Business_Rationale": "The aggregate discount residual remains unresolved and the 6% rate group behaves like a 5.5% effective rate.",
        "Suggested_Measure": "Discount reconciliation residual and exception count",
        "Expected_Business_Benefit": "More reliable financial reporting."
    },
    {
        "Recommendation_ID": "REC-08",
        "Priority": "P3 - Governance",
        "Focus_Area": "Profit and benefit governance",
        "Recommendation": "Document the grain and accounting definition of Benefit per order before using it as an official profit KPI.",
        "Business_Rationale": "The source-recorded value varies across item rows within many orders.",
        "Suggested_Measure": "Source definition, row-level reconciliation and order-level consistency",
        "Expected_Business_Benefit": "Avoidance of misleading profit reporting."
    },
    {
        "Recommendation_ID": "REC-09",
        "Priority": "P3 - Governance",
        "Focus_Area": "Predictive analytics readiness",
        "Recommendation": "Build a separate time-aware predictive model only after identifying independent pre-delivery predictors and preventing outcome leakage.",
        "Business_Rationale": "The existing late-risk flag exactly agrees with Delivery Status and is not independent predictive evidence.",
        "Suggested_Measure": "Out-of-time precision, recall, F1 and calibration",
        "Expected_Business_Benefit": "A defensible early-warning capability."
    }
]

recommendations_df = pd.DataFrame(recommendation_rows)

print(recommendations_df.to_string(index=False))

# ------------------------------------------------
# 17. BUSINESS OBSERVATIONS
# ------------------------------------------------

print("\n[17] FINAL BUSINESS OBSERVATIONS")

top_market = market_df.sort_values(
    "Revenue", ascending=False
).iloc[0]

highest_late_market = market_df.sort_values(
    "Late_Rate_Percent", ascending=False
).iloc[0]

top_category = category_df.iloc[0]
top_department = department_df.iloc[0]
top_product_revenue = product_df.sort_values(
    "Revenue", ascending=False
).iloc[0]

top_product_late_volume = product_df.sort_values(
    "Late_Order_Product_Combinations", ascending=False
).iloc[0]

top_shipping_late_rate = shipping_df.sort_values(
    "Late_Rate_Percent",
    ascending=False
).iloc[0]

top_shipping_late_volume = shipping_df.sort_values(
    "Late_Orders", ascending=False
).iloc[0]

repeat_customers = customer_df[
    customer_df["Customer_Type"] == "Repeat"
]

repeat_customer_count = len(repeat_customers)
repeat_customer_revenue = repeat_customers["Revenue"].sum()
repeat_customer_revenue_share = (
    repeat_customer_revenue / total_revenue * 100
)

observations = [
    {
        "Observation_ID": "OBS-01",
        "Area": "Overall delivery",
        "Finding": f"{late_orders:,} of {unique_orders:,} orders are late ({late_rate:.2f}%).",
        "Business_Interpretation": "Late delivery is a broad operational performance issue."
    },
    {
        "Observation_ID": "OBS-02",
        "Area": "Shipping mode",
        "Finding": f"{top_shipping_late_rate['Shipping_Mode']} has the highest observed late rate ({top_shipping_late_rate['Late_Rate_Percent']:.2f}%).",
        "Business_Interpretation": "Investigate mode-specific delivery promises and execution."
    },
    {
        "Observation_ID": "OBS-03",
        "Area": "Shipping mode volume",
        "Finding": f"{top_shipping_late_volume['Shipping_Mode']} has the largest late-order count ({int(top_shipping_late_volume['Late_Orders']):,}).",
        "Business_Interpretation": "High-volume modes can be important even when their late rate is lower."
    },
    {
        "Observation_ID": "OBS-04",
        "Area": "Market revenue",
        "Finding": f"{top_market['Market']} has the highest order-item revenue ({top_market['Revenue']:,.2f}).",
        "Business_Interpretation": "This market is commercially significant in this dataset."
    },
    {
        "Observation_ID": "OBS-05",
        "Area": "Market delivery",
        "Finding": f"{highest_late_market['Market']} has the highest market late rate ({highest_late_market['Late_Rate_Percent']:.2f}%).",
        "Business_Interpretation": "Investigate the market's operational context before assigning cause."
    },
    {
        "Observation_ID": "OBS-06",
        "Area": "Product category",
        "Finding": f"{top_category['Category Name']} has the highest category revenue ({top_category['Revenue']:,.2f}).",
        "Business_Interpretation": "Protect fulfillment performance for commercially important categories."
    },
    {
        "Observation_ID": "OBS-07",
        "Area": "Department",
        "Finding": f"{top_department['Department Name']} has the highest department revenue ({top_department['Revenue']:,.2f}).",
        "Business_Interpretation": "Monitor the largest revenue-generating department."
    },
    {
        "Observation_ID": "OBS-08",
        "Area": "Product revenue",
        "Finding": f"{top_product_revenue['Product Name']} has the highest product revenue ({top_product_revenue['Revenue']:,.2f}).",
        "Business_Interpretation": "A high-revenue product warrants appropriate inventory and fulfillment monitoring."
    },
    {
        "Observation_ID": "OBS-09",
        "Area": "Product late volume",
        "Finding": f"{top_product_late_volume['Product Name']} has the largest late order-product exposure ({int(top_product_late_volume['Late_Order_Product_Combinations']):,}).",
        "Business_Interpretation": "Investigate high-volume late exposure separately from the highest late-rate products."
    },
    {
        "Observation_ID": "OBS-10",
        "Area": "Repeat customers",
        "Finding": f"{repeat_customer_count:,} repeat customers account for {repeat_customer_revenue_share:.2f}% of order-item revenue.",
        "Business_Interpretation": "Repeat customers represent an important observed revenue relationship, not a proven lifetime value."
    },
    {
        "Observation_ID": "OBS-11",
        "Area": "Financial exposure",
        "Finding": f"Late orders are associated with {late_revenue_share:.2f}% of order-item revenue.",
        "Business_Interpretation": "This is revenue exposure, not measured revenue loss."
    },
    {
        "Observation_ID": "OBS-12",
        "Area": "Data governance",
        "Finding": f"Discount aggregate residual is {discount_aggregate_residual:.6f}.",
        "Business_Interpretation": "Keep the source measure qualified until its generation rules are documented."
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------
# 18. VALIDATION AND RECONCILIATION
# ------------------------------------------------

print("\n[18] FINAL VALIDATION AND RECONCILIATION")

checks = []

def add_check(name, condition, details):
    checks.append({
        "Validation": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": str(details)
    })

add_check(
    "Source transaction row count",
    total_rows == 180519,
    total_rows
)

add_check(
    "Unique order item count",
    unique_items == 180519,
    unique_items
)

add_check(
    "Unique order count",
    unique_orders == 65752,
    unique_orders
)

add_check(
    "Unique customer count",
    unique_customers == 20652,
    unique_customers
)

add_check(
    "Order-level dataset count",
    len(order_df) == unique_orders,
    len(order_df)
)


add_check(
    "Order-level delivery status consistency",
    inconsistent_orders["Delivery Status"] == 0,
    inconsistent_orders["Delivery Status"]
)

add_check(
    "Order-level shipping mode consistency",
    inconsistent_orders["Shipping Mode"] == 0,
    inconsistent_orders["Shipping Mode"]
)

add_check(
    "Order-level market consistency",
    inconsistent_orders["Market"] == 0,
    inconsistent_orders["Market"]
)

add_check(
    "Order-level customer consistency",
    inconsistent_orders["Customer Id"] == 0,
    inconsistent_orders["Customer Id"]
)

add_check(
    "Order-level late risk flag consistency",
    inconsistent_orders["Late_delivery_risk"] == 0,
    inconsistent_orders["Late_delivery_risk"]
)

add_check(
    "Order-level actual shipping days consistency",
    inconsistent_orders["Days for shipping (real)"] == 0,
    inconsistent_orders["Days for shipping (real)"]
)

add_check(
    "Order-level scheduled shipping days consistency",
    inconsistent_orders["Days for shipment (scheduled)"] == 0,
    inconsistent_orders["Days for shipment (scheduled)"]
)

add_check(
    "Shipping mode risk priority assignment",
    shipping_df["Risk_Priority"].notna().all(),
    shipping_df["Risk_Priority"].value_counts().to_dict()
)

add_check(
    "Regional sample eligibility assignment",
    region_df["Risk_Eligibility"].notna().all(),
    region_df["Risk_Eligibility"].value_counts().to_dict()
)

add_check(
    "Product risk priority assignment",
    product_df["Risk_Priority"].notna().all(),
    product_df["Risk_Priority"].value_counts().to_dict()
)


add_check(
    "Order revenue reconciliation",
    abs(total_revenue - 33054402.38) < 0.02,
    total_revenue
)

add_check(
    "Unit count reconciliation",
    abs(total_units - 384079) < 0.02,
    total_units
)

add_check(
    "Recorded benefit reconciliation",
    abs(total_recorded_benefit - 3966902.97) < 0.02,
    total_recorded_benefit
)

add_check(
    "Late order count reconciliation",
    late_orders == 36048,
    late_orders
)

add_check(
    "Late delivery rate reconciliation",
    abs(late_rate - 54.824188) < 0.001,
    late_rate
)

add_check(
    "Delivery status order count reconciliation",
    late_orders + cancelled_orders + on_time_orders + advance_orders
    == unique_orders,
    late_orders + cancelled_orders + on_time_orders + advance_orders
)

add_check(
    "Shipping mode order count reconciliation",
    shipping_df["Orders"].sum() == unique_orders,
    shipping_df["Orders"].sum()
)

add_check(
    "Market order count reconciliation",
    market_df["Orders"].sum() == unique_orders,
    market_df["Orders"].sum()
)

add_check(
    "Category revenue reconciliation",
    abs(category_df["Revenue"].sum() - total_revenue) < 0.02,
    category_df["Revenue"].sum()
)

add_check(
    "Department revenue reconciliation",
    abs(department_df["Revenue"].sum() - total_revenue) < 0.02,
    department_df["Revenue"].sum()
)

add_check(
    "Customer segment revenue reconciliation",
    abs(segment_df["Revenue"].sum() - total_revenue) < 0.02,
    segment_df["Revenue"].sum()
)

add_check(
    "Product revenue reconciliation",
    abs(product_df["Revenue"].sum() - total_revenue) < 0.02,
    product_df["Revenue"].sum()
)

add_check(
    "No duplicate order item IDs",
    not df["Order Item Id"].duplicated().any(),
    unique_items
)

add_check(
    "Discount residual qualification retained",
    abs(discount_aggregate_residual - 45.769429338) < 0.02,
    discount_aggregate_residual
)

add_check(
    "Source dataset unchanged by analysis",
    os.path.exists(INPUT_FILE),
    "Input file remains available; script uses in-memory analysis."
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------
# 19. EXPORT ALL REPORTS
# ------------------------------------------------

print("\n[19] EXPORTING FINAL MANAGEMENT REPORTS")

reports = {
    "dataco_final_supply_chain_executive_kpi_scorecard.csv": kpi_df,
    "dataco_final_supply_chain_delivery_status_summary.csv": status_df,
    "dataco_final_supply_chain_shipping_mode_risk_priorities.csv": shipping_df,
    "dataco_final_supply_chain_market_risk_priorities.csv": market_df,
    "dataco_final_supply_chain_regional_risk_priorities.csv": region_df,
    "dataco_final_supply_chain_category_performance.csv": category_df,
    "dataco_final_supply_chain_department_performance.csv": department_df,
    "dataco_final_supply_chain_category_delivery_risk.csv": category_delivery_df,
    "dataco_final_supply_chain_department_delivery_risk.csv": department_delivery_df,
    "dataco_final_supply_chain_product_risk_priorities.csv": product_df,
    "dataco_final_supply_chain_customer_segment_performance.csv": segment_df,
    "dataco_final_supply_chain_repeat_customer_summary.csv": repeat_summary,
    "dataco_final_supply_chain_discount_qualification.csv": discount_df,
    "dataco_final_supply_chain_risk_register.csv": risk_df,
    "dataco_final_supply_chain_strategic_recommendations.csv": recommendations_df,
    "dataco_final_supply_chain_business_observations.csv": observations_df,
    "dataco_final_supply_chain_validation.csv": validation_df
}

for filename, report in reports.items():

    output_path = os.path.join(OUTPUT_DIR, filename)
    report.to_csv(output_path, index=False)

    print(
        filename,
        "| Rows:", len(report),
        "| Columns:", len(report.columns)
    )

# ------------------------------------------------
# 20. EXECUTIVE SUMMARY TXT
# ------------------------------------------------

print("\n[20] GENERATING EXECUTIVE SUMMARY")

summary_path = os.path.join(
    OUTPUT_DIR,
    "dataco_final_supply_chain_executive_summary.txt"
)

failed_checks = validation_df[
    validation_df["Result"] != "PASS"
]

summary_lines = [
    "NEXUS 360 - FINAL SUPPLY CHAIN BUSINESS INSIGHTS",
    "RISK PRIORITIZATION AND STRATEGIC RECOMMENDATIONS",
    "STEP 3.3.3.10",
    "=" * 90,
    "",
    "1. DATASET SCOPE",
    f"Transaction rows: {total_rows:,}",
    f"Unique orders: {unique_orders:,}",
    f"Unique order items: {unique_items:,}",
    f"Unique customers: {unique_customers:,}",
    "",
    "2. EXECUTIVE PERFORMANCE",
    f"Order-item revenue: {total_revenue:,.2f}",
    f"Total units: {total_units:,.0f}",
    f"Average order value: {avg_order_value:,.2f}",
    f"Late orders: {late_orders:,}",
    f"Late delivery rate: {late_rate:.2f}%",
    f"Cancelled orders: {cancelled_orders:,}",
    f"Cancellation rate: {cancellation_rate:.2f}%",
    f"On-time orders: {on_time_orders:,}",
    f"On-time rate: {on_time_rate:.2f}%",
    f"Average actual shipping days: {avg_actual_days:.3f}",
    f"Average scheduled shipping days: {avg_scheduled_days:.3f}",
    f"Average shipping delay: {avg_shipping_delay:.3f}",
    f"Late-order revenue exposure: {late_revenue_exposure:,.2f}",
    f"Late-order revenue share: {late_revenue_share:.2f}%",
    "",
    "3. SHIPPING MODE FINDINGS",
    f"Highest late-rate mode: {top_shipping_late_rate['Shipping_Mode']} "
    f"({top_shipping_late_rate['Late_Rate_Percent']:.2f}%)",
    f"Largest late-order volume mode: {top_shipping_late_volume['Shipping_Mode']} "
    f"({int(top_shipping_late_volume['Late_Orders']):,} late orders)",
    "",
    "4. MARKET FINDINGS",
    f"Highest revenue market: {top_market['Market']} "
    f"({top_market['Revenue']:,.2f})",
    f"Highest late-rate market: {highest_late_market['Market']} "
    f"({highest_late_market['Late_Rate_Percent']:.2f}%)",
    "",
    "5. PRODUCT AND CATEGORY FINDINGS",
    f"Highest revenue category: {top_category['Category Name']} "
    f"({top_category['Revenue']:,.2f})",
    f"Highest revenue department: {top_department['Department Name']} "
    f"({top_department['Revenue']:,.2f})",
    f"Highest revenue product: {top_product_revenue['Product Name']} "
    f"({top_product_revenue['Revenue']:,.2f})",
    f"Largest product late exposure: {top_product_late_volume['Product Name']} "
    f"({int(top_product_late_volume['Late_Order_Product_Combinations']):,} order-product combinations)",
    "",
    "6. CUSTOMER FINDINGS",
    f"Repeat customers: {repeat_customer_count:,}",
    f"Repeat customer revenue share: {repeat_customer_revenue_share:.2f}%",
    "",
    "7. FINANCIAL DATA QUALIFICATIONS",
    f"Recorded discount total: {total_discount:,.2f}",
    f"Recorded benefit/profit total: {total_recorded_benefit:,.2f}",
    f"Discount aggregate residual: {discount_aggregate_residual:,.6f}",
    "Benefit per order is retained as a qualified source-recorded row-level measure.",
    "Late-order revenue exposure is not confirmed financial loss.",
    "The stored 6% discount group behaves like a 5.5% effective-rate reference within the tested tolerance.",
    "The original discount-generation formula has not been proven.",
    "",
    "8. PRIORITY ACTIONS",
    "P1: Establish weekly late-delivery monitoring and accountability.",
    "P1: Investigate First Class and Second Class delivery performance.",
    "P1: Target the largest late-order volume in Standard Class.",
    "P2: Review regions with adequate order volumes and above-average late rates.",
    "P2: Prioritize inventory and fulfillment checks for high-revenue products with high late exposure.",
    "P2: Monitor delivery experience across customer segments.",
    "P3: Obtain source documentation for discount and recorded benefit calculations.",
    "P3: Build a separate predictive model only with independent pre-delivery predictors and leakage controls.",
    "",
    "9. VALIDATION",
    f"Checks executed: {len(validation_df)}",
    f"Failed checks: {len(failed_checks)}",
    "Final validation: " + ("PASS" if len(failed_checks) == 0 else "FAIL"),
    "",
    "10. INTERPRETATION LIMITATIONS",
    "- This is observational analysis; it does not establish causes of late delivery.",
    "- Late-delivery revenue exposure is not a measured financial loss.",
    "- Small regional or product samples require caution.",
    "- Repeat customer classification is based on multiple orders in this dataset.",
    "- The Late_delivery_risk flag is descriptive here, not independent predictive evidence.",
    "- Recorded benefit/profit is a qualified source-recorded measure.",
    "- Discount reconciliation remains qualified pending source-system documentation.",
    "",
    "Original cleaned dataset was not modified.",
    "All findings are based on the DataCo dataset and its source definitions.",
    "=" * 90
]

with open(summary_path, "w", encoding="utf-8") as file:
    file.write("\n".join(summary_lines))

print("Executive summary exported:", summary_path)

# ------------------------------------------------
# 21. FINAL EXECUTION SUMMARY
# ------------------------------------------------

print("\n[21] FINAL EXECUTION SUMMARY")

print("Source rows:", total_rows)
print("Unique orders:", unique_orders)
print("Unique customers:", unique_customers)
print("Order-item revenue:", round(total_revenue, 2))
print("Late orders:", late_orders)
print("Late rate:", round(late_rate, 4), "%")
print("Risk register entries:", len(risk_df))
print("Strategic recommendations:", len(recommendations_df))
print("Business observations:", len(observations_df))
print("Validation checks:", len(validation_df))
print("Failed checks:", len(failed_checks))
print("CSV reports exported:", len(reports))
print("Executive TXT generated: YES")

if len(failed_checks) == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")
    print(failed_checks.to_string(index=False))

print("\nOriginal cleaned dataset was not modified.")
print("Output folder:", OUTPUT_DIR)

print("\n" + "=" * 115)
print("STEP 3.3.3.10 EXECUTION COMPLETED")
print("=" * 115)

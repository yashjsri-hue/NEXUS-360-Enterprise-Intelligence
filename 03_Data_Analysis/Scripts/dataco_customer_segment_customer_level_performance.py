
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# NEXUS 360 - CUSTOMER SEGMENT AND CUSTOMER-LEVEL PERFORMANCE
# STEP 3.3.3.6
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
print("NEXUS 360 - CUSTOMER SEGMENT AND CUSTOMER-LEVEL PERFORMANCE")
print("STEP 3.3.3.6")
print("=" * 110)


# ============================================================
# [1] INPUT FILE VALIDATION
# ============================================================

print("\n[1] INPUT FILE VALIDATION")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}"
    )

print("Input file:", INPUT_FILE)
print(
    "File size (MB):",
    round(INPUT_FILE.stat().st_size / (1024 * 1024), 2)
)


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
    "Customer Id",
    "Customer Segment",
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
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

print("Required columns validation: PASS")


# ============================================================
# [3] DATA QUALITY AND CUSTOMER IDENTIFIER VALIDATION
# ============================================================

print("\n[3] DATA QUALITY AND CUSTOMER IDENTIFIER VALIDATION")

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Benefit per order",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

print("\nMissing values in required fields:")

for col in required_columns:
    print(f"{col}: {df[col].isna().sum()}")

if df[required_columns].isna().any().any():
    raise ValueError(
        "Missing values found in required analytical columns."
    )

data = df.copy()

# Normalize text fields for consistent grouping.
data["Customer Segment"] = (
    data["Customer Segment"].astype(str).str.strip()
)

data["Delivery Status"] = (
    data["Delivery Status"].astype(str).str.strip()
)

print("\nUnique customers:", data["Customer Id"].nunique())
print("Unique customer segments:", data["Customer Segment"].nunique())
print("Unique orders:", data["Order Id"].nunique())
print("Unique order items:", data["Order Item Id"].nunique())

print("\nCustomer segment distribution:")

print(
    data.groupby("Customer Segment")["Customer Id"]
    .nunique()
    .sort_values(ascending=False)
    .to_string()
)

# Check whether a customer belongs to more than one segment.
customer_segment_counts = (
    data.groupby("Customer Id")["Customer Segment"].nunique()
)

customers_with_multiple_segments = int(
    (customer_segment_counts > 1).sum()
)

print(
    "\nCustomers associated with multiple segments:",
    customers_with_multiple_segments
)

if customers_with_multiple_segments > 0:
    raise ValueError(
        "Some customer IDs are associated with multiple segments. "
        "Investigate customer-segment consistency."
    )

# Check whether one order maps to more than one customer.
order_customer_counts = (
    data.groupby("Order Id")["Customer Id"].nunique()
)

inconsistent_customer_orders = int(
    (order_customer_counts > 1).sum()
)

print(
    "Orders associated with multiple customers:",
    inconsistent_customer_orders
)

if inconsistent_customer_orders > 0:
    raise ValueError(
        "Some orders map to multiple customer IDs."
    )

# Check whether one order maps to multiple customer segments.
order_segment_counts = (
    data.groupby("Order Id")["Customer Segment"].nunique()
)

inconsistent_segment_orders = int(
    (order_segment_counts > 1).sum()
)

print(
    "Orders associated with multiple customer segments:",
    inconsistent_segment_orders
)

if inconsistent_segment_orders > 0:
    raise ValueError(
        "Some orders map to multiple customer segments."
    )

# Validate delivery status consistency at order level.
order_status_counts = (
    data.groupby("Order Id")["Delivery Status"].nunique()
)

inconsistent_delivery_orders = int(
    (order_status_counts > 1).sum()
)

print(
    "Orders with inconsistent delivery status:",
    inconsistent_delivery_orders
)

if inconsistent_delivery_orders > 0:
    raise ValueError(
        "Delivery status is inconsistent within one or more orders."
    )


# ============================================================
# [4] ORDER-LEVEL CUSTOMER DATASET
# ============================================================

print("\n[4] ORDER-LEVEL CUSTOMER DATASET")

# One row per order.
# Order revenue is calculated by summing its transaction rows.

order_level = (
    data.groupby("Order Id", as_index=False)
    .agg(
        Customer_Id=("Customer Id", "first"),
        Customer_Segment=("Customer Segment", "first"),
        Delivery_Status=("Delivery Status", "first"),
        Order_Revenue=("Order Item Total", "sum"),
        Order_Units=("Order Item Quantity", "sum"),
        Order_Recorded_Benefit_Profit=(
            "Benefit per order", "sum"
        ),
        Actual_Shipping_Days=(
            "Days for shipping (real)", "first"
        ),
        Scheduled_Shipping_Days=(
            "Days for shipment (scheduled)", "first"
        ),
        Order_Item_Count=("Order Item Id", "nunique")
    )
)

print("Order-level rows:", len(order_level))
print("Unique order IDs:", order_level["Order Id"].nunique())

if order_level["Order Id"].duplicated().any():
    raise ValueError(
        "Duplicate order IDs found in order-level dataset."
    )

print("One row per order validation: PASS")


# ============================================================
# [5] CUSTOMER-LEVEL PERFORMANCE
# ============================================================

print("\n[5] CUSTOMER-LEVEL PERFORMANCE")

customer_financials = (
    data.groupby("Customer Id", as_index=False)
    .agg(
        Customer_Segment=("Customer Segment", "first"),
        Transaction_Rows=("Order Item Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=(
            "Benefit per order", "sum"
        )
    )
)

customer_orders = (
    order_level.groupby("Customer_Id", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Average_Order_Value=("Order_Revenue", "mean"),
        Highest_Order_Value=("Order_Revenue", "max"),
        Lowest_Order_Value=("Order_Revenue", "min"),
        Average_Actual_Shipping_Days=(
            "Actual_Shipping_Days", "mean"
        ),
        Average_Scheduled_Shipping_Days=(
            "Scheduled_Shipping_Days", "mean"
        )
    )
)

customer_performance = customer_financials.merge(
    customer_orders,
    left_on="Customer Id",
    right_on="Customer_Id",
    how="left",
    validate="one_to_one"
)

customer_performance.drop(
    columns=["Customer_Id"],
    inplace=True
)

customer_performance["Revenue_Percent_Contribution"] = (
    customer_performance["Total_Revenue"]
    / customer_performance["Total_Revenue"].sum()
    * 100
)

customer_performance["Recorded_Benefit_Percent"] = (
    customer_performance["Total_Recorded_Benefit_Profit"]
    / customer_performance["Total_Revenue"].replace(0, np.nan)
    * 100
)

customer_performance["Customer_Order_Type"] = np.where(
    customer_performance["Unique_Orders"] == 1,
    "One-Time Customer",
    "Repeat Customer"
)

customer_performance = customer_performance.sort_values(
    "Total_Revenue",
    ascending=False
)

customer_performance["Customer_Revenue_Rank"] = (
    customer_performance["Total_Revenue"]
    .rank(method="min", ascending=False)
    .astype(int)
)

print("Customers analyzed:", len(customer_performance))

print("\nTop 15 customers by revenue:")

print(
    customer_performance[
        [
            "Customer Id",
            "Customer_Segment",
            "Unique_Orders",
            "Transaction_Rows",
            "Total_Units",
            "Total_Revenue",
            "Average_Order_Value",
            "Revenue_Percent_Contribution"
        ]
    ].head(15).to_string(index=False)
)



# ============================================================
# [6] CUSTOMER SEGMENT PERFORMANCE
# ============================================================

print("\n[6] CUSTOMER SEGMENT PERFORMANCE")

segment_financials = (
    data.groupby("Customer Segment", as_index=False)
    .agg(
        Transaction_Rows=("Order Item Id", "nunique"),
        Total_Units=("Order Item Quantity", "sum"),
        Total_Revenue=("Order Item Total", "sum"),
        Total_Recorded_Benefit_Profit=(
            "Benefit per order", "sum"
        )
    )
)

segment_orders = (
    order_level.groupby("Customer_Segment", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Average_Order_Value=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=(
            "Actual_Shipping_Days", "mean"
        ),
        Average_Scheduled_Shipping_Days=(
            "Scheduled_Shipping_Days", "mean"
        )
    )
)

segment_customers = (
    customer_performance.groupby(
        "Customer_Segment", as_index=False
    )
    .agg(
        Unique_Customers=("Customer Id", "nunique"),
        Repeat_Customers=(
            "Customer_Order_Type",
            lambda x: (x == "Repeat Customer").sum()
        ),
        One_Time_Customers=(
            "Customer_Order_Type",
            lambda x: (x == "One-Time Customer").sum()
        )
    )
)

# Standardize segment column names before merging.
segment_orders = segment_orders.rename(
    columns={"Customer_Segment": "Customer Segment"}
)

segment_customers = segment_customers.rename(
    columns={"Customer_Segment": "Customer Segment"}
)

# Merge all segment-level datasets using one common key.
segment_performance = (
    segment_financials
    .merge(
        segment_orders,
        on="Customer Segment",
        how="left",
        validate="one_to_one"
    )
    .merge(
        segment_customers,
        on="Customer Segment",
        how="left",
        validate="one_to_one"
    )
)

segment_performance["Revenue_Share_Percent"] = (
    segment_performance["Total_Revenue"]
    / segment_performance["Total_Revenue"].sum()
    * 100
)

segment_performance["Customer_Share_Percent"] = (
    segment_performance["Unique_Customers"]
    / segment_performance["Unique_Customers"].sum()
    * 100
)

segment_performance["Orders_Per_Customer"] = (
    segment_performance["Unique_Orders"]
    / segment_performance["Unique_Customers"].replace(0, np.nan)
)

segment_performance["Repeat_Customer_Rate_Percent"] = (
    segment_performance["Repeat_Customers"]
    / segment_performance["Unique_Customers"].replace(0, np.nan)
    * 100
)

segment_performance["Recorded_Benefit_Percent"] = (
    segment_performance["Total_Recorded_Benefit_Profit"]
    / segment_performance["Total_Revenue"].replace(0, np.nan)
    * 100
)

segment_performance = segment_performance.sort_values(
    "Total_Revenue",
    ascending=False
)

print("Customer segments analyzed:", len(segment_performance))

print("\nCustomer segment performance:")

print(
    segment_performance.to_string(index=False)
)


# ============================================================
# [7] CUSTOMER ORDER FREQUENCY AND REPEAT BEHAVIOUR
# ============================================================

print("\n[7] CUSTOMER ORDER FREQUENCY AND REPEAT BEHAVIOUR")

frequency_summary = (
    customer_performance.groupby(
        "Customer_Order_Type", as_index=False
    )
    .agg(
        Customer_Count=("Customer Id", "nunique"),
        Total_Revenue=("Total_Revenue", "sum"),
        Total_Orders=("Unique_Orders", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Customer_Revenue=("Total_Revenue", "mean"),
        Average_Orders_Per_Customer=("Unique_Orders", "mean")
    )
)

frequency_summary["Customer_Share_Percent"] = (
    frequency_summary["Customer_Count"]
    / customer_performance["Customer Id"].nunique()
    * 100
)

frequency_summary["Revenue_Share_Percent"] = (
    frequency_summary["Total_Revenue"]
    / customer_performance["Total_Revenue"].sum()
    * 100
)

print("\nOne-time versus repeat customer performance:")

print(frequency_summary.to_string(index=False))

# Order frequency distribution.
customer_frequency = (
    customer_performance.groupby(
        "Unique_Orders", as_index=False
    )
    .agg(
        Customer_Count=("Customer Id", "nunique"),
        Total_Revenue=("Total_Revenue", "sum")
    )
    .sort_values("Unique_Orders")
)

customer_frequency["Customer_Share_Percent"] = (
    customer_frequency["Customer_Count"]
    / customer_performance["Customer Id"].nunique()
    * 100
)

print("\nCustomer order frequency distribution:")

print(customer_frequency.to_string(index=False))


# ============================================================
# [8] CUSTOMER-LEVEL DELIVERY PERFORMANCE
# ============================================================

print("\n[8] CUSTOMER-LEVEL DELIVERY PERFORMANCE")

customer_delivery = (
    order_level.groupby("Customer_Id", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Late_Orders=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        ),
        Advance_Orders=(
            "Delivery_Status",
            lambda x: (x == "Advance shipping").sum()
        ),
        On_Time_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping on time").sum()
        ),
        Cancelled_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping canceled").sum()
        )
    )
)

customer_delivery["Delivery_Status_Total"] = (
    customer_delivery[
        [
            "Late_Orders",
            "Advance_Orders",
            "On_Time_Orders",
            "Cancelled_Orders"
        ]
    ].sum(axis=1)
)

customer_delivery["Delivery_Status_Reconciles"] = (
    customer_delivery["Delivery_Status_Total"]
    == customer_delivery["Unique_Orders"]
)

customer_delivery["Late_Delivery_Rate_Percent"] = (
    customer_delivery["Late_Orders"]
    / customer_delivery["Unique_Orders"].replace(0, np.nan)
    * 100
)

customer_delivery["Cancellation_Rate_Percent"] = (
    customer_delivery["Cancelled_Orders"]
    / customer_delivery["Unique_Orders"].replace(0, np.nan)
    * 100
)

customer_delivery = customer_delivery.merge(
    customer_performance[
        [
            "Customer Id",
            "Customer_Segment",
            "Total_Revenue",
            "Revenue_Percent_Contribution",
            "Customer_Order_Type"
        ]
    ],
    left_on="Customer_Id",
    right_on="Customer Id",
    how="left",
    validate="one_to_one"
)

customer_delivery.drop(
    columns=["Customer Id"],
    inplace=True
)

print(
    "Customers with delivery performance:",
    len(customer_delivery)
)

print("\nTop 15 customers by late-delivery rate:")

print(
    customer_delivery.sort_values(
        [
            "Late_Delivery_Rate_Percent",
            "Unique_Orders"
        ],
        ascending=[False, False]
    )[
        [
            "Customer_Id",
            "Customer_Segment",
            "Unique_Orders",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancelled_Orders",
            "Cancellation_Rate_Percent"
        ]
    ].head(15).to_string(index=False)
)



# ============================================================
# [9] CUSTOMER SEGMENT DELIVERY PERFORMANCE
# ============================================================

print("\n[9] CUSTOMER SEGMENT DELIVERY PERFORMANCE")

segment_delivery = (
    order_level.groupby("Customer_Segment", as_index=False)
    .agg(
        Unique_Orders=("Order Id", "nunique"),
        Late_Orders=(
            "Delivery_Status",
            lambda x: (x == "Late delivery").sum()
        ),
        Advance_Orders=(
            "Delivery_Status",
            lambda x: (x == "Advance shipping").sum()
        ),
        On_Time_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping on time").sum()
        ),
        Cancelled_Orders=(
            "Delivery_Status",
            lambda x: (x == "Shipping canceled").sum()
        )
    )
)

# Standardize segment key before merging.
segment_delivery = segment_delivery.rename(
    columns={"Customer_Segment": "Customer Segment"}
)

segment_delivery["Delivery_Status_Total"] = (
    segment_delivery[
        [
            "Late_Orders",
            "Advance_Orders",
            "On_Time_Orders",
            "Cancelled_Orders"
        ]
    ].sum(axis=1)
)

segment_delivery["Delivery_Status_Reconciles"] = (
    segment_delivery["Delivery_Status_Total"]
    == segment_delivery["Unique_Orders"]
)

segment_delivery["Late_Delivery_Rate_Percent"] = (
    segment_delivery["Late_Orders"]
    / segment_delivery["Unique_Orders"].replace(0, np.nan)
    * 100
)

segment_delivery["Cancellation_Rate_Percent"] = (
    segment_delivery["Cancelled_Orders"]
    / segment_delivery["Unique_Orders"].replace(0, np.nan)
    * 100
)

segment_delivery = segment_delivery.merge(
    segment_performance[
        [
            "Customer Segment",
            "Unique_Customers",
            "Total_Revenue",
            "Revenue_Share_Percent",
            "Average_Order_Value"
        ]
    ],
    on="Customer Segment",
    how="left",
    validate="one_to_one"
)

print("\nCustomer segment delivery performance:")

print(
    segment_delivery.sort_values(
        "Late_Delivery_Rate_Percent",
        ascending=False
    ).to_string(index=False)
)


# ============================================================
# [10] HIGH-VALUE CUSTOMER DELIVERY RISK
# ============================================================

print("\n[10] HIGH-VALUE CUSTOMER DELIVERY RISK")

overall_late_rate = (
    order_level["Delivery_Status"]
    .eq("Late delivery")
    .mean() * 100
)

customer_revenue_threshold = (
    customer_performance["Total_Revenue"].quantile(0.75)
)

customer_risk = customer_delivery.copy()

customer_risk["Above_Overall_Late_Rate"] = (
    customer_risk["Late_Delivery_Rate_Percent"]
    > overall_late_rate
)

customer_risk["High_Revenue_Customer"] = (
    customer_risk["Total_Revenue"]
    >= customer_revenue_threshold
)

customer_risk["Risk_Classification"] = np.select(
    [
        (
            customer_risk["High_Revenue_Customer"]
            & customer_risk["Above_Overall_Late_Rate"]
        ),
        (
            customer_risk["High_Revenue_Customer"]
            & ~customer_risk["Above_Overall_Late_Rate"]
        ),
        (
            ~customer_risk["High_Revenue_Customer"]
            & customer_risk["Above_Overall_Late_Rate"]
        )
    ],
    [
        "High Revenue - Above Benchmark Late Rate",
        "High Revenue - At or Below Benchmark",
        "Lower Revenue - Above Benchmark Late Rate"
    ],
    default="Lower Revenue - At or Below Benchmark"
)

high_value_delivery_risk = customer_risk[
    customer_risk["High_Revenue_Customer"]
    & customer_risk["Above_Overall_Late_Rate"]
].sort_values(
    "Total_Revenue",
    ascending=False
)

print("Overall order-level late-delivery benchmark:",
      round(overall_late_rate, 4), "%")

print(
    "75th percentile customer revenue threshold:",
    round(customer_revenue_threshold, 2)
)

print(
    "\nHigh-revenue customers above overall late-delivery benchmark:"
)

print(
    high_value_delivery_risk[
        [
            "Customer_Id",
            "Customer_Segment",
            "Unique_Orders",
            "Total_Revenue",
            "Revenue_Percent_Contribution",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Risk_Classification"
        ]
    ].head(20).to_string(index=False)
)


# ============================================================
# [11] CUSTOMER REVENUE CONCENTRATION
# ============================================================

print("\n[11] CUSTOMER REVENUE CONCENTRATION")

total_customer_revenue = customer_performance[
    "Total_Revenue"
].sum()

customer_revenue_sorted = customer_performance.sort_values(
    "Total_Revenue",
    ascending=False
).copy()

concentration_rows = []

for n in [10, 25, 50, 100]:
    top_n = customer_revenue_sorted.head(n)

    top_n_revenue = top_n["Total_Revenue"].sum()

    concentration_rows.append({
        "Customer_Group": f"Top {n} Customers",
        "Customer_Count": len(top_n),
        "Revenue": top_n_revenue,
        "Revenue_Share_Percent": (
            top_n_revenue / total_customer_revenue * 100
        )
    })

concentration_summary = pd.DataFrame(
    concentration_rows
)

print("\nRevenue concentration:")

print(concentration_summary.to_string(index=False))

# Cumulative revenue contribution by customer rank.
customer_revenue_sorted["Cumulative_Revenue"] = (
    customer_revenue_sorted["Total_Revenue"].cumsum()
)

customer_revenue_sorted["Cumulative_Revenue_Share_Percent"] = (
    customer_revenue_sorted["Cumulative_Revenue"]
    / total_customer_revenue
    * 100
)

customer_revenue_sorted["Customer_Rank"] = range(
    1, len(customer_revenue_sorted) + 1
)


# ============================================================
# [12] CUSTOMER AND SEGMENT RECONCILIATION
# ============================================================

print("\n[12] CUSTOMER AND SEGMENT RECONCILIATION")

source_revenue = data["Order Item Total"].sum()
source_units = data["Order Item Quantity"].sum()
source_benefit = data["Benefit per order"].sum()
source_orders = data["Order Id"].nunique()
source_items = data["Order Item Id"].nunique()
source_customers = data["Customer Id"].nunique()

customer_revenue_total = customer_performance[
    "Total_Revenue"
].sum()

segment_revenue_total = segment_performance[
    "Total_Revenue"
].sum()

customer_units_total = customer_performance[
    "Total_Units"
].sum()

segment_units_total = segment_performance[
    "Total_Units"
].sum()

customer_benefit_total = customer_performance[
    "Total_Recorded_Benefit_Profit"
].sum()

segment_benefit_total = segment_performance[
    "Total_Recorded_Benefit_Profit"
].sum()

checks = [
    (
        "Customer revenue reconciliation",
        abs(customer_revenue_total - source_revenue) < 0.01
    ),
    (
        "Segment revenue reconciliation",
        abs(segment_revenue_total - source_revenue) < 0.01
    ),
    (
        "Customer unit reconciliation",
        abs(customer_units_total - source_units) < 0.01
    ),
    (
        "Segment unit reconciliation",
        abs(segment_units_total - source_units) < 0.01
    ),
    (
        "Customer recorded benefit/profit reconciliation",
        abs(customer_benefit_total - source_benefit) < 0.01
    ),
    (
        "Segment recorded benefit/profit reconciliation",
        abs(segment_benefit_total - source_benefit) < 0.01
    ),
    (
        "Order-level count reconciliation",
        len(order_level) == source_orders
    ),
    (
        "Customer count reconciliation",
        customer_performance["Customer Id"].nunique()
        == source_customers
    ),
    (
        "Order-item count reconciliation",
        data["Order Item Id"].nunique() == source_items
    ),
    (
        "Customer delivery count reconciliation",
        len(customer_delivery) == source_customers
    ),
    (
        "Customer delivery status reconciliation",
        customer_delivery["Delivery_Status_Reconciles"].all()
    ),
    (
        "Segment delivery status reconciliation",
        segment_delivery["Delivery_Status_Reconciles"].all()
    ),
    (
        "Customer segment revenue coverage",
        len(segment_performance)
        == data["Customer Segment"].nunique()
    ),
    (
        "Customer ID uniqueness",
        customer_performance["Customer Id"].is_unique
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
        "One or more customer-level validation checks failed. "
        "Review the validation report."
    )


# ============================================================
# [13] CUSTOMER BUSINESS OBSERVATIONS
# ============================================================

print("\n[13] CUSTOMER BUSINESS OBSERVATIONS")

top_segment = segment_performance.sort_values(
    "Total_Revenue",
    ascending=False
).iloc[0]

top_customer = customer_performance.iloc[0]

top_repeat_customer = customer_performance.sort_values(
    "Unique_Orders",
    ascending=False
).iloc[0]

highest_late_segment = segment_delivery.sort_values(
    "Late_Delivery_Rate_Percent",
    ascending=False
).iloc[0]

highest_late_customer = customer_delivery.sort_values(
    [
        "Late_Delivery_Rate_Percent",
        "Unique_Orders"
    ],
    ascending=[False, False]
).iloc[0]

top_10_share = concentration_summary.loc[
    concentration_summary["Customer_Group"] == "Top 10 Customers",
    "Revenue_Share_Percent"
].iloc[0]

observations = [
    {
        "Observation_ID": "CUST-01",
        "Area": "Customer Segment Revenue",
        "Entity": top_segment["Customer Segment"],
        "Metric_Value": top_segment["Total_Revenue"],
        "Observation": (
            f"{top_segment['Customer Segment']} "
            "has the highest customer-segment revenue."
        ),
        "Business_Interpretation": (
            "This segment is the largest revenue contributor "
            "within the DataCo dataset."
        )
    },
    {
        "Observation_ID": "CUST-02",
        "Area": "Customer Revenue",
        "Entity": str(top_customer["Customer Id"]),
        "Metric_Value": top_customer["Total_Revenue"],
        "Observation": (
            f"Customer {top_customer['Customer Id']} "
            "has the highest total revenue."
        ),
        "Business_Interpretation": (
            "Review this customer's order history and service experience."
        )
    },
    {
        "Observation_ID": "CUST-03",
        "Area": "Order Frequency",
        "Entity": str(top_repeat_customer["Customer Id"]),
        "Metric_Value": top_repeat_customer["Unique_Orders"],
        "Observation": (
            f"Customer {top_repeat_customer['Customer Id']} "
            "has the highest order frequency."
        ),
        "Business_Interpretation": (
            "This customer has the largest observed order count."
        )
    },
    {
        "Observation_ID": "CUST-04",
        "Area": "Segment Delivery Risk",
        "Entity": highest_late_segment["Customer Segment"],
        "Metric_Value": highest_late_segment[
            "Late_Delivery_Rate_Percent"
        ],
        "Observation": (
            f"{highest_late_segment['Customer Segment']} "
            "has the highest segment-level late-delivery rate."
        ),
        "Business_Interpretation": (
            "Compare both late-delivery rate and order volume "
            "before setting operational priorities."
        )
    },
    {
        "Observation_ID": "CUST-05",
        "Area": "Customer Delivery Risk",
        "Entity": str(highest_late_customer["Customer_Id"]),
        "Metric_Value": highest_late_customer[
            "Late_Delivery_Rate_Percent"
        ],
        "Observation": (
            f"Customer {highest_late_customer['Customer_Id']} "
            "has the highest customer-level late-delivery rate "
            "among customers with the highest rate."
        ),
        "Business_Interpretation": (
            f"Interpret alongside "
            f"{highest_late_customer['Unique_Orders']} orders."
        )
    },
    {
        "Observation_ID": "CUST-06",
        "Area": "Revenue Concentration",
        "Entity": "Top 10 Customers",
        "Metric_Value": top_10_share,
        "Observation": (
            f"The top 10 customers contribute "
            f"{top_10_share:.2f}% of customer revenue."
        ),
        "Business_Interpretation": (
            "Monitor revenue concentration and avoid depending "
            "too heavily on a small customer group."
        )
    },
    {
        "Observation_ID": "CUST-07",
        "Area": "Overall Delivery",
        "Entity": "All Customers",
        "Metric_Value": overall_late_rate,
        "Observation": (
            f"Overall order-level late-delivery rate is "
            f"{overall_late_rate:.2f}%."
        ),
        "Business_Interpretation": (
            "Use this as the descriptive benchmark for customer comparisons."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))


# ============================================================
# [14] EXPORT REPORTS
# ============================================================

print("\n[14] EXPORT REPORTS")

reports = {
    "dataco_customer_level_performance.csv":
        customer_performance,

    "dataco_customer_segment_performance.csv":
        segment_performance,

    "dataco_customer_order_frequency_summary.csv":
        frequency_summary,

    "dataco_customer_order_frequency_distribution.csv":
        customer_frequency,

    "dataco_customer_delivery_performance.csv":
        customer_delivery,

    "dataco_customer_segment_delivery_performance.csv":
        segment_delivery,

    "dataco_high_value_customer_delivery_risk.csv":
        high_value_delivery_risk,

    "dataco_customer_revenue_concentration.csv":
        concentration_summary,

    "dataco_customer_cumulative_revenue_contribution.csv":
        customer_revenue_sorted,

    "dataco_customer_level_validation.csv":
        validation_report,

    "dataco_customer_level_business_observations.csv":
        observations_df
}

for filename, report in reports.items():
    output_path = OUTPUT_DIR / filename

    report.to_csv(
        output_path,
        index=False
    )

    print(
        f"Exported: {filename} | "
        f"Rows: {len(report)} | "
        f"Columns: {len(report.columns)}"
    )


# ============================================================
# [15] FINAL SUMMARY
# ============================================================

print("\n[15] FINAL SUMMARY")

print("Source transaction rows:", len(data))
print("Unique orders:", source_orders)
print("Unique order items:", source_items)
print("Unique customers:", source_customers)
print("Customer segments:", data["Customer Segment"].nunique())

print("Total order-item revenue:", round(source_revenue, 2))
print("Total units:", round(source_units, 2))

print(
    "Total source-recorded order-item benefit/profit:",
    round(source_benefit, 2)
)

print(
    "Overall order-level late-delivery rate:",
    round(overall_late_rate, 4),
    "%"
)

print(
    "Top 10 customer revenue share:",
    round(top_10_share, 4),
    "%"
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
    "Customer revenue is calculated from transaction rows, "
    "while order counts and delivery status use distinct orders."
)
print(
    "Repeat customer means a customer with more than one order "
    "in the available dataset."
)
print(
    "This dataset does not establish customer retention or lifetime value "
    "without a validated observation period and additional assumptions."
)
print(
    "Benefit per order is retained as a source-recorded row-level measure, "
    "not independently verified accounting profit."
)
print(
    "Customer IDs are dataset identifiers and should not be interpreted "
    "as verified real-world identities."
)

print("\nFINAL VALIDATION: PASS")
print("=" * 110)

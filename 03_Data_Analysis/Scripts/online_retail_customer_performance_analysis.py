
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - CUSTOMER-LEVEL SALES AND REVENUE ANALYSIS
# STEP 3.2.2.6
# ============================================================

print("=" * 105)
print("NEXUS 360 - CUSTOMER-LEVEL SALES AND REVENUE PERFORMANCE")
print("=" * 105)

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = (
    r"D:\Real_Life_Problems"
    r"\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "online_retail_II_final_cleaned.xlsx"
)

OUTPUT_FOLDER = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Online_Retail_Business_Analysis"
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ------------------------------------------------------------
# 2. INPUT FILE VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file exists:", os.path.exists(INPUT_FILE))
print(
    "File size (MB):",
    round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2)
)

# ------------------------------------------------------------
# 3. DATASET LOADING
# ------------------------------------------------------------

print("\n[2] DATASET LOADING")

df = pd.read_excel(INPUT_FILE)

print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Invoice",
    "Customer ID",
    "Quantity",
    "Price",
    "Country"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# ------------------------------------------------------------
# 4. ANALYTICAL DATA PREPARATION
# ------------------------------------------------------------

print("\n[3] ANALYTICAL DATA PREPARATION")

# Preserve the original Customer ID missingness.
df["Customer_ID_Missing"] = df["Customer ID"].isna()

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Positive_Sales"] = np.where(
    df["Line_Value"] > 0,
    df["Line_Value"],
    0
)

df["Negative_Adjustments"] = np.where(
    df["Line_Value"] < 0,
    df["Line_Value"],
    0
)

df["Positive_Units"] = np.where(
    df["Quantity"] > 0,
    df["Quantity"],
    0
)

df["Negative_Units"] = np.where(
    df["Quantity"] < 0,
    df["Quantity"],
    0
)

df["Zero_Value_Lines"] = (
    df["Line_Value"] == 0
).astype(int)

df["Invoice_Cancelled"] = (
    df["Invoice"].astype(str).str.startswith("C")
)

# ------------------------------------------------------------
# 5. IDENTIFIED AND UNIDENTIFIED CUSTOMER SPLIT
# ------------------------------------------------------------

print("\n[4] CUSTOMER IDENTIFICATION ANALYSIS")

identified_df = df[
    df["Customer ID"].notna()
].copy()

unidentified_df = df[
    df["Customer ID"].isna()
].copy()

print("Total transaction lines:", len(df))
print("Identified customer lines:", len(identified_df))
print("Unidentified customer lines:", len(unidentified_df))

print(
    "Identified customer percentage:",
    round(len(identified_df) / len(df) * 100, 2)
)

print(
    "Unidentified customer percentage:",
    round(len(unidentified_df) / len(df) * 100, 2)
)

print(
    "Unique identified customers:",
    identified_df["Customer ID"].nunique()
)

# ------------------------------------------------------------
# 6. CUSTOMER-LEVEL AGGREGATION
# ------------------------------------------------------------

print("\n[5] CUSTOMER-LEVEL PERFORMANCE AGGREGATION")

customer_summary = (
    identified_df
    .groupby("Customer ID")
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Total_Invoices=("Invoice", "nunique"),
        Countries_Operated=("Country", "nunique"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Units=("Positive_Units", "sum"),
        Negative_Units=("Negative_Units", "sum"),
        Zero_Value_Lines=("Zero_Value_Lines", "sum"),
        Cancellation_Invoice_Count=("Invoice_Cancelled", "sum")
    )
    .reset_index()
)

customer_summary["Average_Net_Revenue_Per_Invoice"] = (
    customer_summary["Net_Revenue"]
    / customer_summary["Total_Invoices"].replace(0, np.nan)
)

customer_summary["Average_Positive_Sales_Per_Invoice"] = (
    customer_summary["Positive_Sales"]
    / customer_summary["Total_Invoices"].replace(0, np.nan)
)

customer_summary["Average_Lines_Per_Invoice"] = (
    customer_summary["Transaction_Lines"]
    / customer_summary["Total_Invoices"].replace(0, np.nan)
)

print("Unique customers:", len(customer_summary))
print("Customer aggregation completed.")

# ------------------------------------------------------------
# 7. TOP 20 CUSTOMERS BY POSITIVE SALES
# ------------------------------------------------------------

print("\n[6] TOP 20 CUSTOMERS BY POSITIVE SALES")

top_positive_customers = (
    customer_summary
    .sort_values("Positive_Sales", ascending=False)
    .head(20)
)

print(
    top_positive_customers[
        [
            "Customer ID",
            "Positive_Sales",
            "Net_Revenue",
            "Total_Invoices",
            "Positive_Units"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 8. TOP 20 CUSTOMERS BY NET REVENUE
# ------------------------------------------------------------

print("\n[7] TOP 20 CUSTOMERS BY NET REVENUE")

top_net_customers = (
    customer_summary
    .sort_values("Net_Revenue", ascending=False)
    .head(20)
)

print(
    top_net_customers[
        [
            "Customer ID",
            "Net_Revenue",
            "Positive_Sales",
            "Negative_Adjustments",
            "Total_Invoices"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 9. TOP 20 CUSTOMERS BY PURCHASE FREQUENCY
# ------------------------------------------------------------

print("\n[8] TOP 20 CUSTOMERS BY PURCHASE FREQUENCY")

top_frequency_customers = (
    customer_summary
    .sort_values(
        ["Total_Invoices", "Net_Revenue"],
        ascending=[False, False]
    )
    .head(20)
)

print(
    top_frequency_customers[
        [
            "Customer ID",
            "Total_Invoices",
            "Net_Revenue",
            "Positive_Sales",
            "Transaction_Lines"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 10. CUSTOMER REVENUE DISTRIBUTION
# ------------------------------------------------------------

print("\n[9] CUSTOMER REVENUE DISTRIBUTION")

positive_net_customers = customer_summary[
    customer_summary["Net_Revenue"] > 0
]

if len(positive_net_customers) > 0:

    revenue_distribution = (
        positive_net_customers["Net_Revenue"]
        .describe(
            percentiles=[
                0.25, 0.50, 0.75, 0.90, 0.95, 0.99
            ]
        )
    )

    print(revenue_distribution.to_string())

else:
    revenue_distribution = pd.Series(dtype=float)
    print("No customers with positive net revenue.")

# ------------------------------------------------------------
# 11. CUSTOMER REVENUE CONTRIBUTION
# ------------------------------------------------------------

print("\n[10] CUSTOMER REVENUE CONTRIBUTION")

identified_net_revenue = identified_df["Line_Value"].sum()
identified_positive_sales = identified_df["Positive_Sales"].sum()

customer_summary["Net_Revenue_Share_Percent"] = (
    customer_summary["Net_Revenue"]
    / identified_net_revenue * 100
    if identified_net_revenue != 0 else 0
)

customer_summary["Positive_Sales_Share_Percent"] = (
    customer_summary["Positive_Sales"]
    / identified_positive_sales * 100
    if identified_positive_sales != 0 else 0
)

customer_summary = customer_summary.sort_values(
    "Positive_Sales",
    ascending=False
).reset_index(drop=True)

customer_summary["Positive_Sales_Rank"] = (
    np.arange(1, len(customer_summary) + 1)
)

customer_summary["Cumulative_Positive_Sales_Share_Percent"] = (
    customer_summary["Positive_Sales_Share_Percent"].cumsum()
)

top_10_share = (
    customer_summary.head(10)[
        "Positive_Sales_Share_Percent"
    ].sum()
)

top_20_share = (
    customer_summary.head(20)[
        "Positive_Sales_Share_Percent"
    ].sum()
)

top_50_share = (
    customer_summary.head(50)[
        "Positive_Sales_Share_Percent"
    ].sum()
)

print("Top 10 customers positive sales share (%):",
      round(top_10_share, 2))

print("Top 20 customers positive sales share (%):",
      round(top_20_share, 2))

print("Top 50 customers positive sales share (%):",
      round(top_50_share, 2))

# ------------------------------------------------------------
# 12. CUSTOMER NEGATIVE ADJUSTMENT ANALYSIS
# ------------------------------------------------------------

print("\n[11] CUSTOMERS WITH HIGHEST NEGATIVE ADJUSTMENTS")

negative_adjustment_customers = (
    customer_summary[
        customer_summary["Negative_Adjustments"] < 0
    ]
    .sort_values(
        "Negative_Adjustments",
        ascending=True
    )
    .head(20)
)

print(
    negative_adjustment_customers[
        [
            "Customer ID",
            "Negative_Adjustments",
            "Negative_Units",
            "Total_Invoices",
            "Net_Revenue"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 13. IDENTIFIED VS UNIDENTIFIED CUSTOMER PERFORMANCE
# ------------------------------------------------------------

print("\n[12] IDENTIFIED VS UNIDENTIFIED CUSTOMER PERFORMANCE")

identified_positive = identified_df["Positive_Sales"].sum()
unidentified_positive = unidentified_df["Positive_Sales"].sum()

identified_negative = identified_df["Negative_Adjustments"].sum()
unidentified_negative = unidentified_df["Negative_Adjustments"].sum()

identified_net = identified_df["Line_Value"].sum()
unidentified_net = unidentified_df["Line_Value"].sum()

identification_comparison = pd.DataFrame([
    {
        "Customer_Category": "Identified Customers",
        "Transaction_Lines": len(identified_df),
        "Unique_Invoices": identified_df["Invoice"].nunique(),
        "Positive_Sales": identified_positive,
        "Negative_Adjustments": identified_negative,
        "Net_Revenue": identified_net
    },
    {
        "Customer_Category": "Unidentified Customers",
        "Transaction_Lines": len(unidentified_df),
        "Unique_Invoices": unidentified_df["Invoice"].nunique(),
        "Positive_Sales": unidentified_positive,
        "Negative_Adjustments": unidentified_negative,
        "Net_Revenue": unidentified_net
    }
])

print(identification_comparison.to_string(index=False))

# ------------------------------------------------------------
# 14. CUSTOMER SEGMENTATION
# ------------------------------------------------------------

print("\n[13] CUSTOMER REVENUE SEGMENTATION")

customer_summary["Revenue_Segment"] = np.select(
    [
        customer_summary["Net_Revenue"] > 0,
        customer_summary["Net_Revenue"] < 0,
        customer_summary["Net_Revenue"] == 0
    ],
    [
        "Positive Revenue",
        "Negative Revenue",
        "Zero Revenue"
    ],
    default="Unclassified"
)

customer_segmentation = (
    customer_summary
    .groupby("Revenue_Segment")
    .agg(
        Customer_Count=("Customer ID", "nunique"),
        Transaction_Lines=("Transaction_Lines", "sum"),
        Total_Invoices=("Total_Invoices", "sum"),
        Total_Net_Revenue=("Net_Revenue", "sum"),
        Total_Positive_Sales=("Positive_Sales", "sum"),
        Total_Negative_Adjustments=("Negative_Adjustments", "sum")
    )
    .reset_index()
)

customer_segmentation["Customer_Percentage"] = (
    customer_segmentation["Customer_Count"]
    / len(customer_summary) * 100
)

print(customer_segmentation.to_string(index=False))

# ------------------------------------------------------------
# 15. CUSTOMER KPI SUMMARY
# ------------------------------------------------------------

print("\n[14] CUSTOMER BUSINESS KPI SUMMARY")

highest_net_customer = (
    customer_summary.sort_values(
        "Net_Revenue", ascending=False
    ).iloc[0]
)

highest_positive_customer = (
    customer_summary.sort_values(
        "Positive_Sales", ascending=False
    ).iloc[0]
)

highest_frequency_customer = (
    customer_summary.sort_values(
        "Total_Invoices", ascending=False
    ).iloc[0]
)

highest_negative_customer = (
    customer_summary.sort_values(
        "Negative_Adjustments", ascending=True
    ).iloc[0]
)

identified_customers = customer_summary["Customer ID"].nunique()

kpi_data = [
    ("Total Identified Customers", identified_customers),
    ("Identified Customer Transaction Lines", len(identified_df)),
    ("Unidentified Customer Transaction Lines", len(unidentified_df)),
    ("Identified Customer Invoices", identified_df["Invoice"].nunique()),
    ("Identified Customer Positive Sales", identified_positive),
    ("Identified Customer Negative Adjustments", identified_negative),
    ("Identified Customer Net Revenue", identified_net),
    ("Customers With Positive Net Revenue",
     (customer_summary["Net_Revenue"] > 0).sum()),
    ("Customers With Negative Net Revenue",
     (customer_summary["Net_Revenue"] < 0).sum()),
    ("Customers With Zero Net Revenue",
     (customer_summary["Net_Revenue"] == 0).sum()),
    ("Highest Net Revenue Customer ID",
     highest_net_customer["Customer ID"]),
    ("Highest Net Revenue Customer Value",
     highest_net_customer["Net_Revenue"]),
    ("Highest Positive Sales Customer ID",
     highest_positive_customer["Customer ID"]),
    ("Highest Positive Sales Customer Value",
     highest_positive_customer["Positive_Sales"]),
    ("Highest Purchase Frequency Customer ID",
     highest_frequency_customer["Customer ID"]),
    ("Highest Purchase Frequency Invoices",
     highest_frequency_customer["Total_Invoices"]),
    ("Highest Negative Adjustment Customer ID",
     highest_negative_customer["Customer ID"]),
    ("Highest Negative Adjustment Value",
     highest_negative_customer["Negative_Adjustments"]),
    ("Top 10 Customers Positive Sales Share (%)", top_10_share),
    ("Top 20 Customers Positive Sales Share (%)", top_20_share),
    ("Top 50 Customers Positive Sales Share (%)", top_50_share)
]

customer_kpi_summary = pd.DataFrame(
    kpi_data,
    columns=["KPI", "Value"]
)

print(customer_kpi_summary.to_string(index=False))

# ------------------------------------------------------------
# 16. SOURCE RECONCILIATION
# ------------------------------------------------------------

print("\n[15] CUSTOMER DATA RECONCILIATION")

source_net = df["Line_Value"].sum()
identified_net = identified_df["Line_Value"].sum()
unidentified_net_check = unidentified_df["Line_Value"].sum()

source_positive = df["Positive_Sales"].sum()
identified_positive_check = identified_df["Positive_Sales"].sum()
unidentified_positive_check = unidentified_df["Positive_Sales"].sum()

source_negative = df["Negative_Adjustments"].sum()
identified_negative_check = identified_df["Negative_Adjustments"].sum()
unidentified_negative_check = unidentified_df["Negative_Adjustments"].sum()

source_lines = len(df)
split_lines = len(identified_df) + len(unidentified_df)

source_invoices = df["Invoice"].nunique()
identified_invoice_count = identified_df["Invoice"].nunique()
unidentified_invoice_count = unidentified_df["Invoice"].nunique()

# Invoice counts are not additive across the two groups:
# an invoice may contain both identified and unidentified lines.

reconciliation = {
    "Net Revenue": np.isclose(
        source_net,
        identified_net + unidentified_net_check
    ),
    "Positive Sales": np.isclose(
        source_positive,
        identified_positive_check + unidentified_positive_check
    ),
    "Negative Adjustments": np.isclose(
        source_negative,
        identified_negative_check + unidentified_negative_check
    ),
    "Transaction Lines": source_lines == split_lines,
    "Unique Customers": (
        identified_customers
        == df["Customer ID"].nunique()
    ),
    "Source Invoice Count": (
        source_invoices == df["Invoice"].nunique()
    )
}

print("Source net revenue:", source_net)
print("Identified + unidentified net revenue:",
      identified_net + unidentified_net_check)

print("Source positive sales:", source_positive)
print("Identified + unidentified positive sales:",
      identified_positive_check + unidentified_positive_check)

print("Source negative adjustments:", source_negative)
print("Identified + unidentified negative adjustments:",
      identified_negative_check + unidentified_negative_check)

print("Source transaction lines:", source_lines)
print("Split transaction lines:", split_lines)

print("Source unique invoices:", source_invoices)
print("Identified customer invoices:", identified_invoice_count)
print("Unidentified customer invoices:", unidentified_invoice_count)

for name, result in reconciliation.items():
    print(
        f"{name} reconciliation:",
        "PASS" if result else "FAIL"
    )

passed = sum(reconciliation.values())
failed = len(reconciliation) - passed

print("Reconciliation passed:", passed)
print("Reconciliation failed:", failed)

if failed > 0:
    raise ValueError(
        "Customer-level reconciliation failed. "
        "Investigate before using reports."
    )

# ------------------------------------------------------------
# 17. REPORT EXPORT
# ------------------------------------------------------------

print("\n[16] REPORT EXPORT")

reports = {
    "online_retail_customer_performance_summary.csv":
        customer_summary,

    "online_retail_top_20_customers_positive_sales.csv":
        top_positive_customers,

    "online_retail_top_20_customers_net_revenue.csv":
        top_net_customers,

    "online_retail_top_20_customers_purchase_frequency.csv":
        top_frequency_customers,

    "online_retail_top_20_customers_negative_adjustments.csv":
        negative_adjustment_customers,

    "online_retail_customer_identification_analysis.csv":
        identification_comparison,

    "online_retail_customer_revenue_segmentation.csv":
        customer_segmentation,

    "online_retail_customer_kpi_summary.csv":
        customer_kpi_summary
}

for filename, report in reports.items():

    output_path = os.path.join(
        OUTPUT_FOLDER,
        filename
    )

    report.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(filename)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\n" + "=" * 105)
print("STEP 3.2.2.6 CUSTOMER-LEVEL PERFORMANCE ANALYSIS COMPLETED")
print("CUSTOMER BUSINESS PERFORMANCE REPORTS GENERATED")
print("=" * 105)

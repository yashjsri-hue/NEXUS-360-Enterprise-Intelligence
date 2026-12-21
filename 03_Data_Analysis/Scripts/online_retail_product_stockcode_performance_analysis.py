
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - PRODUCT AND STOCKCODE PERFORMANCE ANALYSIS
# STEP 3.2.2.5
# ============================================================

print("=" * 105)
print("NEXUS 360 - PRODUCT AND STOCKCODE PERFORMANCE ANALYSIS")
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
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}"
    )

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
    "StockCode",
    "Description",
    "Quantity",
    "Price",
    "Customer ID",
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

df["StockCode"] = (
    df["StockCode"].astype(str).str.strip()
)

df["Description"] = (
    df["Description"]
    .fillna("Unknown Description")
    .astype(str)
    .str.strip()
    .replace("", "Unknown Description")
)

print("Revenue calculation completed.")
print("Missing StockCode records:", df["StockCode"].isna().sum())
print("Missing descriptions:", (
    df["Description"] == "Unknown Description"
).sum())

print("Revenue formula: Quantity * Price")

# ------------------------------------------------------------
# 5. PRODUCT-LEVEL AGGREGATION
# ------------------------------------------------------------

print("\n[4] PRODUCT-LEVEL PERFORMANCE AGGREGATION")

product_summary = (
    df.groupby("StockCode")
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Total_Invoices=("Invoice", "nunique"),
        Unique_Customers=("Customer ID", "nunique"),
        Unique_Countries=("Country", "nunique"),
        Description_Variants=("Description", "nunique"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Units=("Positive_Units", "sum"),
        Negative_Units=("Negative_Units", "sum"),
        Zero_Value_Lines=("Zero_Value_Lines", "sum")
    )
    .reset_index()
)

# Select the most frequently occurring non-placeholder description.
description_summary = (
    df[df["Description"] != "Unknown Description"]
    .groupby(["StockCode", "Description"])
    .size()
    .reset_index(name="Description_Frequency")
    .sort_values(
        ["StockCode", "Description_Frequency", "Description"],
        ascending=[True, False, True]
    )
    .drop_duplicates("StockCode")
)

product_summary = product_summary.merge(
    description_summary[
        ["StockCode", "Description"]
    ],
    on="StockCode",
    how="left"
)

product_summary["Description"] = (
    product_summary["Description"]
    .fillna("Unknown Description")
)

product_summary["Average_Positive_Sales_Per_Invoice"] = (
    product_summary["Positive_Sales"]
    / product_summary["Total_Invoices"].replace(0, np.nan)
)

product_summary["Average_Net_Revenue_Per_Invoice"] = (
    product_summary["Net_Revenue"]
    / product_summary["Total_Invoices"].replace(0, np.nan)
)

product_summary["Net_Revenue_Per_Positive_Unit"] = (
    product_summary["Net_Revenue"]
    / product_summary["Positive_Units"].replace(0, np.nan)
)

print("Unique StockCodes:", len(product_summary))
print("Product aggregation completed.")

# ------------------------------------------------------------
# 6. TOP 20 PRODUCTS BY POSITIVE SALES
# ------------------------------------------------------------

print("\n[5] TOP 20 PRODUCTS BY POSITIVE SALES")

top_positive_sales = (
    product_summary
    .sort_values("Positive_Sales", ascending=False)
    .head(20)
)

print(
    top_positive_sales[
        [
            "StockCode",
            "Description",
            "Positive_Sales",
            "Positive_Units",
            "Total_Invoices"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 7. TOP 20 PRODUCTS BY NET REVENUE
# ------------------------------------------------------------

print("\n[6] TOP 20 PRODUCTS BY NET REVENUE")

top_net_revenue = (
    product_summary
    .sort_values("Net_Revenue", ascending=False)
    .head(20)
)

print(
    top_net_revenue[
        [
            "StockCode",
            "Description",
            "Net_Revenue",
            "Positive_Sales",
            "Negative_Adjustments"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 8. TOP 20 PRODUCTS BY POSITIVE QUANTITY
# ------------------------------------------------------------

print("\n[7] TOP 20 PRODUCTS BY POSITIVE QUANTITY SOLD")

top_quantity = (
    product_summary
    .sort_values("Positive_Units", ascending=False)
    .head(20)
)

print(
    top_quantity[
        [
            "StockCode",
            "Description",
            "Positive_Units",
            "Total_Invoices",
            "Positive_Sales"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 9. PRODUCTS WITH HIGHEST NEGATIVE ADJUSTMENTS
# ------------------------------------------------------------

print("\n[8] PRODUCTS WITH HIGHEST NEGATIVE ADJUSTMENTS")

negative_products = (
    product_summary[
        product_summary["Negative_Adjustments"] < 0
    ]
    .sort_values(
        "Negative_Adjustments",
        ascending=True
    )
    .head(20)
)

print(
    negative_products[
        [
            "StockCode",
            "Description",
            "Negative_Adjustments",
            "Negative_Units",
            "Total_Invoices"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 10. PRODUCT REVENUE CONTRIBUTION
# ------------------------------------------------------------

print("\n[9] PRODUCT REVENUE CONTRIBUTION")

total_positive_sales = df["Positive_Sales"].sum()
total_net_revenue = df["Line_Value"].sum()

product_summary["Positive_Sales_Share_Percent"] = (
    product_summary["Positive_Sales"]
    / total_positive_sales * 100
)

product_summary["Net_Revenue_Share_Percent"] = (
    product_summary["Net_Revenue"]
    / total_net_revenue * 100
)

product_summary = product_summary.sort_values(
    "Positive_Sales",
    ascending=False
).reset_index(drop=True)

product_summary["Positive_Sales_Rank"] = (
    np.arange(1, len(product_summary) + 1)
)

product_summary["Cumulative_Positive_Sales_Share_Percent"] = (
    product_summary["Positive_Sales_Share_Percent"].cumsum()
)

top_10_positive_share = (
    product_summary.head(10)["Positive_Sales_Share_Percent"].sum()
)

top_20_positive_share = (
    product_summary.head(20)["Positive_Sales_Share_Percent"].sum()
)

top_50_positive_share = (
    product_summary.head(50)["Positive_Sales_Share_Percent"].sum()
)

print("Top 10 products positive sales share (%):",
      round(top_10_positive_share, 2))

print("Top 20 products positive sales share (%):",
      round(top_20_positive_share, 2))

print("Top 50 products positive sales share (%):",
      round(top_50_positive_share, 2))

# ------------------------------------------------------------
# 11. PRODUCT PERFORMANCE SEGMENTATION
# ------------------------------------------------------------

print("\n[10] PRODUCT PERFORMANCE SEGMENTATION")

product_summary["Revenue_Segment"] = np.select(
    [
        product_summary["Net_Revenue"] > 0,
        product_summary["Net_Revenue"] < 0,
        product_summary["Net_Revenue"] == 0
    ],
    [
        "Positive Revenue",
        "Negative Revenue",
        "Zero Revenue"
    ],
    default="Unclassified"
)

product_segmentation = (
    product_summary
    .groupby("Revenue_Segment")
    .agg(
        Product_Count=("StockCode", "nunique"),
        Transaction_Lines=("Transaction_Lines", "sum"),
        Total_Invoices=("Total_Invoices", "sum"),
        Total_Net_Revenue=("Net_Revenue", "sum"),
        Total_Positive_Sales=("Positive_Sales", "sum"),
        Total_Negative_Adjustments=("Negative_Adjustments", "sum")
    )
    .reset_index()
)

product_segmentation["Product_Percentage"] = (
    product_segmentation["Product_Count"]
    / len(product_summary) * 100
)

print(product_segmentation.to_string(index=False))

# ------------------------------------------------------------
# 12. PRODUCT KPI SUMMARY
# ------------------------------------------------------------

print("\n[11] PRODUCT BUSINESS KPI SUMMARY")

total_products = product_summary["StockCode"].nunique()

products_with_positive_revenue = (
    product_summary["Net_Revenue"] > 0
).sum()

products_with_negative_revenue = (
    product_summary["Net_Revenue"] < 0
).sum()

products_with_zero_revenue = (
    product_summary["Net_Revenue"] == 0
).sum()

highest_revenue_product = (
    product_summary.sort_values(
        "Net_Revenue", ascending=False
    ).iloc[0]
)

highest_quantity_product = (
    product_summary.sort_values(
        "Positive_Units", ascending=False
    ).iloc[0]
)

highest_adjustment_product = (
    product_summary.sort_values(
        "Negative_Adjustments", ascending=True
    ).iloc[0]
)

kpi_data = [
    ("Total Unique StockCodes", total_products),
    ("Total Transaction Lines", len(df)),
    ("Total Invoices", df["Invoice"].nunique()),
    ("Total Identified Customers", df["Customer ID"].nunique()),
    ("Total Positive Sales", total_positive_sales),
    ("Total Negative Adjustments", df["Negative_Adjustments"].sum()),
    ("Total Net Revenue", total_net_revenue),
    ("Products With Positive Net Revenue", products_with_positive_revenue),
    ("Products With Negative Net Revenue", products_with_negative_revenue),
    ("Products With Zero Net Revenue", products_with_zero_revenue),
    ("Highest Net Revenue StockCode", highest_revenue_product["StockCode"]),
    ("Highest Net Revenue Product", highest_revenue_product["Description"]),
    ("Highest Product Net Revenue", highest_revenue_product["Net_Revenue"]),
    ("Highest Quantity StockCode", highest_quantity_product["StockCode"]),
    ("Highest Quantity Product", highest_quantity_product["Description"]),
    ("Highest Positive Units", highest_quantity_product["Positive_Units"]),
    ("Highest Negative Adjustment StockCode", highest_adjustment_product["StockCode"]),
    ("Highest Negative Adjustment Product", highest_adjustment_product["Description"]),
    ("Highest Negative Adjustment Value", highest_adjustment_product["Negative_Adjustments"]),
    ("Top 10 Products Positive Sales Share (%)", top_10_positive_share),
    ("Top 20 Products Positive Sales Share (%)", top_20_positive_share),
    ("Top 50 Products Positive Sales Share (%)", top_50_positive_share)
]

product_kpi_summary = pd.DataFrame(
    kpi_data,
    columns=["KPI", "Value"]
)

print(product_kpi_summary.to_string(index=False))

# ------------------------------------------------------------
# 13. SOURCE DATA RECONCILIATION
# ------------------------------------------------------------

print("\n[12] PRODUCT DATA RECONCILIATION")

source_net_revenue = df["Line_Value"].sum()
product_net_revenue = product_summary["Net_Revenue"].sum()

source_positive_sales = df["Positive_Sales"].sum()
product_positive_sales = product_summary["Positive_Sales"].sum()

source_negative_adjustments = df["Negative_Adjustments"].sum()
product_negative_adjustments = product_summary["Negative_Adjustments"].sum()

source_transaction_lines = len(df)
product_transaction_lines = product_summary["Transaction_Lines"].sum()

source_invoices = df["Invoice"].nunique()

# Invoice count across products is not additive:
# one invoice can contain multiple StockCodes.
# Therefore, validate invoice count independently at source level.

reconciliation = {
    "Net Revenue": np.isclose(
        source_net_revenue, product_net_revenue
    ),
    "Positive Sales": np.isclose(
        source_positive_sales, product_positive_sales
    ),
    "Negative Adjustments": np.isclose(
        source_negative_adjustments, product_negative_adjustments
    ),
    "Transaction Lines": (
        source_transaction_lines == product_transaction_lines
    ),
    "Unique StockCodes": (
        df["StockCode"].nunique()
        == product_summary["StockCode"].nunique()
    ),
    "Source Invoice Count": (
        source_invoices == df["Invoice"].nunique()
    )
}

print("Source net revenue:", source_net_revenue)
print("Product net revenue:", product_net_revenue)

print("Source positive sales:", source_positive_sales)
print("Product positive sales:", product_positive_sales)

print("Source negative adjustments:", source_negative_adjustments)
print("Product negative adjustments:", product_negative_adjustments)

print("Source transaction lines:", source_transaction_lines)
print("Product transaction lines:", product_transaction_lines)

print("Source unique invoices:", source_invoices)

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
        "Product-level reconciliation failed. "
        "Investigate before using the reports."
    )

# ------------------------------------------------------------
# 14. REPORT EXPORT
# ------------------------------------------------------------

print("\n[13] REPORT EXPORT")

reports = {
    "online_retail_product_performance_summary.csv":
        product_summary,

    "online_retail_top_20_products_positive_sales.csv":
        top_positive_sales,

    "online_retail_top_20_products_net_revenue.csv":
        top_net_revenue,

    "online_retail_top_20_products_quantity.csv":
        top_quantity,

    "online_retail_top_20_products_negative_adjustments.csv":
        negative_products,

    "online_retail_product_revenue_segmentation.csv":
        product_segmentation,

    "online_retail_product_kpi_summary.csv":
        product_kpi_summary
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
print("STEP 3.2.2.5 PRODUCT AND STOCKCODE PERFORMANCE ANALYSIS COMPLETED")
print("PRODUCT-LEVEL BUSINESS PERFORMANCE REPORTS GENERATED")
print("=" * 105)

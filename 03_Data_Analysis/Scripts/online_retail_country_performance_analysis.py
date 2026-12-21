
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ONLINE RETAIL II
# COUNTRY-WISE SALES AND REVENUE PERFORMANCE ANALYSIS
# STEP 3.2.2.4
# ============================================================

print("=" * 100)
print("NEXUS 360 - COUNTRY-WISE SALES AND REVENUE PERFORMANCE")
print("=" * 100)

# 1. PATH CONFIGURATION

BASE_DIR = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

INPUT_FILE = os.path.join(
    BASE_DIR,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "online_retail_II_final_cleaned.xlsx"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "03_Data_Analysis",
    "Planning_Reports",
    "Online_Retail_Business_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# 2. INPUT FILE VALIDATION

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file exists:", True)
print("File size (MB):",
      round(os.path.getsize(INPUT_FILE) / (1024 ** 2), 2))

# 3. DATASET LOADING

print("\n[2] DATASET LOADING")

df = pd.read_excel(INPUT_FILE, engine="openpyxl")

print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Invoice",
    "StockCode",
    "Quantity",
    "Price",
    "Customer ID",
    "Country",
    "InvoiceDate",
    "Is_Cancellation"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# 4. ANALYTICAL DATA PREPARATION

print("\n[3] ANALYTICAL DATA PREPARATION")

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"], errors="coerce"
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

if df[
    ["Quantity", "Price", "InvoiceDate"]
].isna().any().any():
    raise ValueError("Invalid analytical values detected.")

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Positive_Sales"] = df["Line_Value"].clip(lower=0)

df["Negative_Adjustments"] = df["Line_Value"].clip(upper=0)

df["Positive_Quantity"] = df["Quantity"].clip(lower=0)

df["Negative_Quantity"] = df["Quantity"].clip(upper=0)

df["Is_Cancellation"] = (
    df["Is_Cancellation"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
)

missing_country_records = df["Country"].isna().sum()

if missing_country_records > 0:
    raise ValueError(
        f"Missing country records detected: {missing_country_records}"
    )

print("Revenue calculation completed.")
print("Missing country records:", missing_country_records)
print("Revenue formula: Quantity * Price")

# 5. COUNTRY-WISE TRANSACTION PERFORMANCE

print("\n[4] COUNTRY-WISE TRANSACTION PERFORMANCE")

country_summary = (
    df.groupby("Country")
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Total_Invoices=("Invoice", "nunique"),
        Unique_Products=("StockCode", "nunique"),
        Identified_Customers=("Customer ID", "nunique"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Units=("Positive_Quantity", "sum"),
        Negative_Units=("Negative_Quantity", "sum"),
        Zero_Value_Lines=("Line_Value", lambda x: (x == 0).sum())
    )
    .reset_index()
)

print("Countries identified:", len(country_summary))
print(country_summary.to_string(index=False))

# 6. COUNTRY-WISE INVOICE CANCELLATION ANALYSIS

print("\n[5] COUNTRY-WISE INVOICE CANCELLATION ANALYSIS")

country_invoice = (
    df.groupby(["Country", "Invoice"])
    .agg(
        Invoice_Cancellation=("Is_Cancellation", "max"),
        Invoice_Net_Revenue=("Line_Value", "sum"),
        Invoice_Positive_Sales=("Positive_Sales", "sum"),
        Invoice_Negative_Adjustments=("Negative_Adjustments", "sum")
    )
    .reset_index()
)

country_cancellation = (
    country_invoice.groupby("Country")
    .agg(
        Cancellation_Invoices=("Invoice_Cancellation", "sum"),
        Negative_Adjustment_Invoices=(
            "Invoice_Negative_Adjustments",
            lambda x: (x < 0).sum()
        ),
        Positive_Revenue_Invoices=(
            "Invoice_Positive_Sales",
            lambda x: (x > 0).sum()
        )
    )
    .reset_index()
)

country_summary = country_summary.merge(
    country_cancellation,
    on="Country",
    how="left",
    validate="one_to_one"
)

country_summary["Cancellation_Rate_Percent"] = np.where(
    country_summary["Total_Invoices"] > 0,
    country_summary["Cancellation_Invoices"] /
    country_summary["Total_Invoices"] * 100,
    0
)

country_summary["Negative_Adjustment_Invoice_Rate_Percent"] = np.where(
    country_summary["Total_Invoices"] > 0,
    country_summary["Negative_Adjustment_Invoices"] /
    country_summary["Total_Invoices"] * 100,
    0
)

print(country_summary[
    [
        "Country",
        "Total_Invoices",
        "Cancellation_Invoices",
        "Negative_Adjustment_Invoices",
        "Cancellation_Rate_Percent",
        "Negative_Adjustment_Invoice_Rate_Percent"
    ]
].to_string(index=False))

# 7. REVENUE CONTRIBUTION ANALYSIS

print("\n[6] COUNTRY-WISE REVENUE CONTRIBUTION")

total_net_revenue = df["Line_Value"].sum()

total_positive_sales = df["Positive_Sales"].sum()

country_summary["Net_Revenue_Share_Percent"] = (
    country_summary["Net_Revenue"] /
    total_net_revenue * 100
)

country_summary["Positive_Sales_Share_Percent"] = (
    country_summary["Positive_Sales"] /
    total_positive_sales * 100
)

country_summary["Average_Net_Revenue_Per_Invoice"] = np.where(
    country_summary["Total_Invoices"] > 0,
    country_summary["Net_Revenue"] /
    country_summary["Total_Invoices"],
    0
)

country_summary["Average_Positive_Sales_Per_Invoice"] = np.where(
    country_summary["Positive_Revenue_Invoices"] > 0,
    country_summary["Positive_Sales"] /
    country_summary["Positive_Revenue_Invoices"],
    0
)

country_summary = country_summary.sort_values(
    "Net_Revenue", ascending=False
).reset_index(drop=True)

country_summary["Revenue_Rank"] = (
    country_summary.index + 1
)

country_summary["Cumulative_Positive_Sales_Share_Percent"] = (
    country_summary["Positive_Sales_Share_Percent"].cumsum()
)

print(country_summary[
    [
        "Revenue_Rank",
        "Country",
        "Net_Revenue",
        "Net_Revenue_Share_Percent",
        "Positive_Sales",
        "Positive_Sales_Share_Percent",
        "Total_Invoices"
    ]
].to_string(index=False))

# 8. TOP AND BOTTOM COUNTRY PERFORMANCE

print("\n[7] TOP 10 COUNTRIES BY NET REVENUE")

top_10_countries = country_summary.head(10).copy()

print(top_10_countries[
    [
        "Country",
        "Net_Revenue",
        "Positive_Sales",
        "Total_Invoices",
        "Identified_Customers",
        "Net_Revenue_Share_Percent"
    ]
].to_string(index=False))

print("\nBOTTOM 10 COUNTRIES BY NET REVENUE")

bottom_10_countries = (
    country_summary
    .sort_values("Net_Revenue", ascending=True)
    .head(10)
    .copy()
)

print(bottom_10_countries[
    [
        "Country",
        "Net_Revenue",
        "Positive_Sales",
        "Total_Invoices",
        "Identified_Customers"
    ]
].to_string(index=False))

# 9. CUSTOMER AND PRODUCT MARKET ANALYSIS

print("\n[8] COUNTRY-WISE CUSTOMER AND PRODUCT ANALYSIS")

country_market = country_summary[
    [
        "Country",
        "Total_Invoices",
        "Transaction_Lines",
        "Identified_Customers",
        "Unique_Products",
        "Positive_Sales",
        "Net_Revenue",
        "Average_Net_Revenue_Per_Invoice"
    ]
].copy()

country_market["Invoices_Per_Identified_Customer"] = np.where(
    country_market["Identified_Customers"] > 0,
    country_market["Total_Invoices"] /
    country_market["Identified_Customers"],
    np.nan
)

print(country_market.to_string(index=False))

# 10. COUNTRY PERFORMANCE SEGMENTATION

print("\n[9] COUNTRY PERFORMANCE SEGMENTATION")

country_summary["Revenue_Segment"] = np.select(
    [
        country_summary["Net_Revenue"] < 0,
        country_summary["Net_Revenue"] == 0,
        country_summary["Net_Revenue"] > 0
    ],
    [
        "Negative Revenue",
        "Zero Revenue",
        "Positive Revenue"
    ],
    default="Unclassified"
)

country_segmentation = (
    country_summary.groupby("Revenue_Segment")
    .agg(
        Country_Count=("Country", "nunique"),
        Total_Invoices=("Total_Invoices", "sum"),
        Total_Net_Revenue=("Net_Revenue", "sum"),
        Total_Positive_Sales=("Positive_Sales", "sum")
    )
    .reset_index()
)

country_segmentation["Country_Percentage"] = (
    country_segmentation["Country_Count"] /
    len(country_summary) * 100
)

print(country_segmentation.to_string(index=False))

# 11. COUNTRY-WISE BUSINESS KPI SUMMARY

print("\n[10] COUNTRY-WISE BUSINESS KPI SUMMARY")

top_country = country_summary.iloc[0]

top_5_positive_sales_share = (
    country_summary
    .nlargest(5, "Positive_Sales")["Positive_Sales"].sum()
    / total_positive_sales * 100
)

highest_cancellation_country = (
    country_summary
    .sort_values(
        "Cancellation_Rate_Percent",
        ascending=False
    )
    .iloc[0]
)

kpis = [
    ("Total Countries", len(country_summary)),
    ("Total Transaction Lines", len(df)),
    ("Total Invoices", df["Invoice"].nunique()),
    ("Total Identified Customers", df["Customer ID"].nunique()),
    ("Total Positive Sales", round(total_positive_sales, 2)),
    ("Total Negative Adjustments",
     round(df["Negative_Adjustments"].sum(), 2)),
    ("Total Net Revenue", round(total_net_revenue, 2)),
    ("Highest Revenue Country", top_country["Country"]),
    ("Highest Country Net Revenue",
     round(top_country["Net_Revenue"], 2)),
    ("Highest Country Revenue Share (%)",
     round(top_country["Net_Revenue_Share_Percent"], 2)),
    ("Top 5 Positive Sales Share (%)",
     round(top_5_positive_sales_share, 2)),
    ("Highest Cancellation Rate Country",
     highest_cancellation_country["Country"]),
    ("Highest Cancellation Rate (%)",
     round(highest_cancellation_country["Cancellation_Rate_Percent"], 2))
]

kpi_summary = pd.DataFrame(
    kpis,
    columns=["KPI", "Value"]
)

print(kpi_summary.to_string(index=False))

# 12. DATA RECONCILIATION

print("\n[11] COUNTRY DATA RECONCILIATION")

source_net_revenue = df["Line_Value"].sum()

country_net_revenue = country_summary["Net_Revenue"].sum()

source_positive_sales = df["Positive_Sales"].sum()

country_positive_sales = country_summary["Positive_Sales"].sum()

source_negative_adjustments = df["Negative_Adjustments"].sum()

country_negative_adjustments = (
    country_summary["Negative_Adjustments"].sum()
)

source_invoice_count = df["Invoice"].nunique()

country_invoice_count = (
    country_invoice["Invoice"].nunique()
)

source_transaction_lines = len(df)

country_transaction_lines = (
    country_summary["Transaction_Lines"].sum()
)

checks = {
    "Net revenue": np.isclose(
        source_net_revenue, country_net_revenue
    ),
    "Positive sales": np.isclose(
        source_positive_sales, country_positive_sales
    ),
    "Negative adjustments": np.isclose(
        source_negative_adjustments, country_negative_adjustments
    ),
    "Invoice count": (
        source_invoice_count == country_invoice_count
    ),
    "Transaction lines": (
        source_transaction_lines == country_transaction_lines
    )
}

print("Source net revenue:", round(source_net_revenue, 2))
print("Country net revenue:", round(country_net_revenue, 2))

print("Source positive sales:", round(source_positive_sales, 2))
print("Country positive sales:", round(country_positive_sales, 2))

print("Source negative adjustments:",
      round(source_negative_adjustments, 2))
print("Country negative adjustments:",
      round(country_negative_adjustments, 2))

print("Source invoices:", source_invoice_count)
print("Country invoices:", country_invoice_count)

print("Source transaction lines:", source_transaction_lines)
print("Country transaction lines:", country_transaction_lines)

for name, result in checks.items():
    print(f"{name} reconciliation:", "PASS" if result else "FAIL")

passed = sum(checks.values())
failed = len(checks) - passed

print("Reconciliation passed:", passed)
print("Reconciliation failed:", failed)

if failed > 0:
    raise ValueError("Country-level reconciliation failed.")

# 13. REPORT EXPORT

print("\n[12] REPORT EXPORT")

reports = {
    "online_retail_country_performance_summary.csv":
        country_summary,

    "online_retail_top_10_countries.csv":
        top_10_countries,

    "online_retail_bottom_10_countries.csv":
        bottom_10_countries,

    "online_retail_country_market_analysis.csv":
        country_market,

    "online_retail_country_segmentation.csv":
        country_segmentation,

    "online_retail_country_kpi_summary.csv":
        kpi_summary
}

for filename, report in reports.items():
    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False
    )
    print(filename)

print("\nOutput folder:")
print(OUTPUT_DIR)

# 14. FINAL COMPLETION

print("\n" + "=" * 100)
print("STEP 3.2.2.4 COUNTRY-WISE SALES AND REVENUE ANALYSIS COMPLETED")
print("COUNTRY-LEVEL BUSINESS PERFORMANCE REPORTS GENERATED")
print("=" * 100)


import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ONLINE RETAIL II
# INVOICE AND TRANSACTION ANALYSIS
# STEP 3.2.2.3
# ============================================================

print("=" * 100)
print("NEXUS 360 - INVOICE AND TRANSACTION ANALYSIS")
print("=" * 100)

# 1. PATH CONFIGURATION

BASE_DIR = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

INPUT_FILE = os.path.join(
    BASE_DIR,
    "02_Data_Analysis",
    "Final_Cleaned_Data",
    "online_retail_II_final_cleaned.xlsx"
)

# Use the actual cleaned-data location from the previous steps.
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

# 2. INPUT VALIDATION

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file exists:", True)
print("File size (MB):", round(os.path.getsize(INPUT_FILE) / (1024 ** 2), 2))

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
    "InvoiceDate",
    "Customer ID",
    "Country",
    "Is_Cancellation"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

if df["Invoice"].isna().any():
    raise ValueError("Missing invoice identifiers detected.")

# 4. DATA PREPARATION

print("\n[3] ANALYTICAL DATA PREPARATION")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"], errors="coerce"
)

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"], errors="coerce"
)

if df[["InvoiceDate", "Quantity", "Price"]].isna().any().any():
    raise ValueError("Invalid analytical values detected.")

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Is_Cancellation"] = (
    df["Is_Cancellation"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

df["Positive_Sales"] = df["Line_Value"].clip(lower=0)

df["Negative_Adjustments"] = df["Line_Value"].clip(upper=0)

df["Positive_Quantity"] = df["Quantity"].clip(lower=0)

df["Negative_Quantity"] = df["Quantity"].clip(upper=0)

print("Revenue formula: Quantity * Price")
print("Invalid values: 0")
print("Analytical preparation completed.")

# 5. INVOICE-LEVEL AGGREGATION

print("\n[4] INVOICE-LEVEL AGGREGATION")

def unique_text_or_multiple(series):
    values = series.dropna().astype(str).unique()

    if len(values) == 0:
        return "Unknown"

    if len(values) == 1:
        return values[0]

    return "MULTIPLE"

invoice_summary = (
    df.groupby("Invoice", as_index=False)
    .agg(
        Invoice_Date=("InvoiceDate", "min"),
        Transaction_Lines=("Invoice", "size"),
        Unique_Products=("StockCode", "nunique"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Positive_Quantity=("Positive_Quantity", "sum"),
        Negative_Quantity=("Negative_Quantity", "sum"),
        Zero_Value_Lines=("Line_Value", lambda x: (x == 0).sum()),
        Cancellation_Invoice=("Is_Cancellation", "max"),
        Customer_ID=("Customer ID", unique_text_or_multiple),
        Country=("Country", unique_text_or_multiple)
    )
)

invoice_summary["Invoice_Date"] = pd.to_datetime(
    invoice_summary["Invoice_Date"]
)

invoice_summary["Year_Month"] = (
    invoice_summary["Invoice_Date"].dt.to_period("M").astype(str)
)

print("Invoice-level records:", len(invoice_summary))
print("Transaction lines:", invoice_summary["Transaction_Lines"].sum())

# 6. INVOICE VALUE DISTRIBUTION

print("\n[5] INVOICE VALUE DISTRIBUTION")

positive_invoices = invoice_summary[
    invoice_summary["Net_Revenue"] > 0
].copy()

negative_invoices = invoice_summary[
    invoice_summary["Net_Revenue"] < 0
].copy()

zero_invoices = invoice_summary[
    invoice_summary["Net_Revenue"] == 0
].copy()

print("Positive net-value invoices:", len(positive_invoices))
print("Negative net-value invoices:", len(negative_invoices))
print("Zero net-value invoices:", len(zero_invoices))

distribution = positive_invoices["Net_Revenue"].describe(
    percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
)

print("\nPositive invoice value statistics:")
print(distribution.to_string())

# 7. TRANSACTION AND BASKET ANALYSIS

print("\n[6] TRANSACTION AND BASKET ANALYSIS")

total_invoices = len(invoice_summary)

average_lines = (
    invoice_summary["Transaction_Lines"].mean()
)

average_products = (
    invoice_summary["Unique_Products"].mean()
)

average_positive_basket_quantity = (
    positive_invoices["Positive_Quantity"].mean()
    if len(positive_invoices) else 0
)

average_invoice_value = (
    invoice_summary["Net_Revenue"].sum() / total_invoices
    if total_invoices else 0
)

average_positive_invoice_value = (
    positive_invoices["Net_Revenue"].mean()
    if len(positive_invoices) else 0
)

print("Average lines per invoice:", round(average_lines, 2))
print("Average distinct products per invoice:", round(average_products, 2))
print("Average positive basket quantity:",
      round(average_positive_basket_quantity, 2))
print("Average net invoice value:", round(average_invoice_value, 2))
print("Average positive invoice value:",
      round(average_positive_invoice_value, 2))

# 8. HIGHEST AND LOWEST VALUE INVOICES

print("\n[7] HIGHEST AND LOWEST VALUE INVOICES")

top_20_invoices = (
    positive_invoices
    .sort_values("Net_Revenue", ascending=False)
    .head(20)
)

bottom_20_invoices = (
    positive_invoices
    .sort_values("Net_Revenue", ascending=True)
    .head(20)
)

print("\nTOP 10 HIGH-VALUE INVOICES")

print(
    top_20_invoices[
        ["Invoice", "Net_Revenue", "Transaction_Lines",
         "Unique_Products", "Customer_ID", "Country"]
    ].head(10).to_string(index=False)
)

print("\nBOTTOM 10 POSITIVE-VALUE INVOICES")

print(
    bottom_20_invoices[
        ["Invoice", "Net_Revenue", "Transaction_Lines",
         "Unique_Products", "Customer_ID", "Country"]
    ].head(10).to_string(index=False)
)

# 9. INVOICE CANCELLATION ANALYSIS

print("\n[8] INVOICE CANCELLATION ANALYSIS")

cancellation_invoices = invoice_summary[
    invoice_summary["Cancellation_Invoice"]
]

non_cancellation_invoices = invoice_summary[
    ~invoice_summary["Cancellation_Invoice"]
]

negative_adjustment_invoices = invoice_summary[
    invoice_summary["Negative_Adjustments"] < 0
]

positive_sales_invoices = invoice_summary[
    invoice_summary["Positive_Sales"] > 0
]

cancellation_count = len(cancellation_invoices)

negative_adjustment_count = len(negative_adjustment_invoices)

cancellation_rate = (
    cancellation_count / total_invoices * 100
    if total_invoices else 0
)

negative_adjustment_rate = (
    negative_adjustment_count / total_invoices * 100
    if total_invoices else 0
)

print("Cancellation invoices:", cancellation_count)
print("Non-cancellation invoices:", len(non_cancellation_invoices))
print("Invoices with negative adjustments:", negative_adjustment_count)
print("Invoices with positive sales:", len(positive_sales_invoices))
print("Cancellation invoice rate (%):", round(cancellation_rate, 2))
print("Negative adjustment invoice rate (%):",
      round(negative_adjustment_rate, 2))

# 10. INVOICE VALUE SEGMENTATION

print("\n[9] INVOICE VALUE SEGMENTATION")

if positive_invoices.empty:
    raise ValueError("No positive-value invoices available for segmentation.")

q25 = positive_invoices["Net_Revenue"].quantile(0.25)
q50 = positive_invoices["Net_Revenue"].quantile(0.50)
q75 = positive_invoices["Net_Revenue"].quantile(0.75)

invoice_summary["Invoice_Segment"] = np.select(
    [
        invoice_summary["Net_Revenue"] < 0,
        invoice_summary["Net_Revenue"] == 0,
        (invoice_summary["Net_Revenue"] > 0) &
        (invoice_summary["Net_Revenue"] <= q25),
        (invoice_summary["Net_Revenue"] > q25) &
        (invoice_summary["Net_Revenue"] <= q50),
        (invoice_summary["Net_Revenue"] > q50) &
        (invoice_summary["Net_Revenue"] <= q75),
        invoice_summary["Net_Revenue"] > q75
    ],
    [
        "Negative Value",
        "Zero Value",
        "Low Value",
        "Lower-Middle Value",
        "Upper-Middle Value",
        "High Value"
    ],
    default="Unclassified"
)

segmentation = (
    invoice_summary.groupby("Invoice_Segment")
    .agg(
        Invoice_Count=("Invoice", "nunique"),
        Total_Net_Revenue=("Net_Revenue", "sum"),
        Average_Invoice_Value=("Net_Revenue", "mean"),
        Average_Transaction_Lines=("Transaction_Lines", "mean"),
        Average_Products=("Unique_Products", "mean")
    )
    .reset_index()
)

segmentation["Invoice_Percentage"] = (
    segmentation["Invoice_Count"] / total_invoices * 100
)

print("Positive invoice Q25:", round(q25, 2))
print("Positive invoice median:", round(q50, 2))
print("Positive invoice Q75:", round(q75, 2))

print("\nInvoice segmentation:")
print(segmentation.to_string(index=False))

# 11. CUSTOMER AND COUNTRY CONTRIBUTION

print("\n[10] CUSTOMER AND COUNTRY CONTRIBUTION")

identified_invoices = invoice_summary[
    ~invoice_summary["Customer_ID"].isin(["Unknown", "MULTIPLE"])
].copy()

customer_performance = (
    identified_invoices.groupby("Customer_ID")
    .agg(
        Invoice_Count=("Invoice", "nunique"),
        Net_Revenue=("Net_Revenue", "sum"),
        Positive_Sales=("Positive_Sales", "sum")
    )
    .reset_index()
    .sort_values("Net_Revenue", ascending=False)
)

country_performance = (
    invoice_summary.groupby("Country")
    .agg(
        Invoice_Count=("Invoice", "nunique"),
        Net_Revenue=("Net_Revenue", "sum"),
        Positive_Sales=("Positive_Sales", "sum")
    )
    .reset_index()
    .sort_values("Net_Revenue", ascending=False)
)

print("Identified customer invoices:", len(identified_invoices))
print("\nTOP 10 CUSTOMERS BY NET REVENUE")
print(customer_performance.head(10).to_string(index=False))

print("\nTOP 10 COUNTRIES BY NET REVENUE")
print(country_performance.head(10).to_string(index=False))

# 12. OVERALL INVOICE KPI SUMMARY

print("\n[11] INVOICE KPI SUMMARY")

kpis = [
    ("Total Transaction Lines", len(df)),
    ("Total Invoices", total_invoices),
    ("Positive Net-Value Invoices", len(positive_invoices)),
    ("Negative Net-Value Invoices", len(negative_invoices)),
    ("Zero Net-Value Invoices", len(zero_invoices)),
    ("Average Net Invoice Value", round(average_invoice_value, 2)),
    ("Average Positive Invoice Value",
     round(average_positive_invoice_value, 2)),
    ("Average Lines Per Invoice", round(average_lines, 2)),
    ("Average Products Per Invoice", round(average_products, 2)),
    ("Average Positive Basket Quantity",
     round(average_positive_basket_quantity, 2)),
    ("Cancellation Invoices", cancellation_count),
    ("Cancellation Invoice Rate (%)", round(cancellation_rate, 2)),
    ("Negative Adjustment Invoices", negative_adjustment_count),
    ("Negative Adjustment Invoice Rate (%)",
     round(negative_adjustment_rate, 2)),
    ("Positive Invoice Q25", round(q25, 2)),
    ("Positive Invoice Median", round(q50, 2)),
    ("Positive Invoice Q75", round(q75, 2))
]

kpi_summary = pd.DataFrame(
    kpis,
    columns=["KPI", "Value"]
)

print(kpi_summary.to_string(index=False))

# 13. DATA RECONCILIATION

print("\n[12] INVOICE DATA RECONCILIATION")

source_revenue = df["Line_Value"].sum()

invoice_revenue = invoice_summary["Net_Revenue"].sum()

source_positive_sales = df["Positive_Sales"].sum()

invoice_positive_sales = invoice_summary["Positive_Sales"].sum()

source_negative_adjustments = df["Negative_Adjustments"].sum()

invoice_negative_adjustments = invoice_summary["Negative_Adjustments"].sum()

source_invoices = df["Invoice"].nunique()

aggregated_invoices = invoice_summary["Invoice"].nunique()

source_lines = len(df)

aggregated_lines = invoice_summary["Transaction_Lines"].sum()

print("Source net revenue:", round(source_revenue, 2))
print("Invoice net revenue:", round(invoice_revenue, 2))

print("Source positive sales:", round(source_positive_sales, 2))
print("Invoice positive sales:", round(invoice_positive_sales, 2))

print("Source negative adjustments:",
      round(source_negative_adjustments, 2))
print("Invoice negative adjustments:",
      round(invoice_negative_adjustments, 2))

print("Source invoices:", source_invoices)
print("Aggregated invoices:", aggregated_invoices)

print("Source transaction lines:", source_lines)
print("Aggregated transaction lines:", aggregated_lines)

checks = {
    "Net revenue": np.isclose(source_revenue, invoice_revenue),
    "Positive sales": np.isclose(
        source_positive_sales, invoice_positive_sales
    ),
    "Negative adjustments": np.isclose(
        source_negative_adjustments, invoice_negative_adjustments
    ),
    "Invoice count": source_invoices == aggregated_invoices,
    "Transaction lines": source_lines == aggregated_lines
}

for name, result in checks.items():
    print(f"{name} reconciliation:", "PASS" if result else "FAIL")

passed = sum(checks.values())
failed = len(checks) - passed

print("Reconciliation passed:", passed)
print("Reconciliation failed:", failed)

if failed > 0:
    raise ValueError("Invoice reconciliation failed.")

# 14. REPORT EXPORT

print("\n[13] REPORT EXPORT")

reports = {
    "online_retail_invoice_transaction_summary.csv": invoice_summary,
    "online_retail_top_20_invoices.csv": top_20_invoices,
    "online_retail_bottom_20_invoices.csv": bottom_20_invoices,
    "online_retail_invoice_segmentation.csv": segmentation,
    "online_retail_customer_invoice_performance.csv": customer_performance,
    "online_retail_country_invoice_performance.csv": country_performance,
    "online_retail_invoice_kpi_summary.csv": kpi_summary
}

for filename, report in reports.items():
    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False
    )
    print(filename)

print("\nOutput folder:")
print(OUTPUT_DIR)

# 15. FINAL COMPLETION

print("\n" + "=" * 100)
print("STEP 3.2.2.3 INVOICE AND TRANSACTION ANALYSIS COMPLETED")
print("INVOICE-LEVEL BUSINESS PERFORMANCE REPORTS GENERATED")
print("=" * 100)

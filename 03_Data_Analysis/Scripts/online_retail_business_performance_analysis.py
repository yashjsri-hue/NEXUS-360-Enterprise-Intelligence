
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ONLINE RETAIL II
# OVERALL BUSINESS PERFORMANCE ANALYSIS
# STEP 3.2.2.1
# ============================================================

print("=" * 100)
print("NEXUS 360 - ONLINE RETAIL II BUSINESS PERFORMANCE ANALYSIS")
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

# 2. INPUT VALIDATION

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

print("Input file:", INPUT_FILE)
print("File size (MB):", round(os.path.getsize(INPUT_FILE) / (1024 ** 2), 2))

# 3. DATASET LOADING

print("\n[2] DATASET LOADING")

df = pd.read_excel(INPUT_FILE, engine="openpyxl")

print("Dataset loaded successfully.")
print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Invoice", "StockCode", "Description", "Quantity",
    "InvoiceDate", "Price", "Customer ID", "Country",
    "Is_Cancellation"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# 4. ANALYTICAL PREPARATION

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

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Is_Cancellation"] = (
    df["Is_Cancellation"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

df["Revenue_Category"] = np.select(
    [
        df["Line_Value"] > 0,
        df["Line_Value"] < 0,
        df["Line_Value"] == 0
    ],
    [
        "Positive Sales",
        "Negative Adjustments",
        "Zero Value"
    ],
    default="Invalid"
)

print("Revenue calculation completed.")
print("Formula: Quantity * Price")

# 5. OVERALL DATASET PROFILE

print("\n[4] OVERALL BUSINESS PROFILE")

total_records = len(df)
total_columns = len(df.columns)

total_invoices = df["Invoice"].nunique()
total_products = df["StockCode"].nunique()
total_countries = df["Country"].nunique()
total_customers = df["Customer ID"].nunique()

date_min = df["InvoiceDate"].min()
date_max = df["InvoiceDate"].max()

missing_customer_ids = df["Customer ID"].isna().sum()
missing_descriptions = df["Description"].isna().sum()

print("Total records:", total_records)
print("Total invoices:", total_invoices)
print("Unique products:", total_products)
print("Countries:", total_countries)
print("Identified customers:", total_customers)
print("Missing Customer IDs:", missing_customer_ids)
print("Missing descriptions:", missing_descriptions)
print("First transaction date:", date_min)
print("Last transaction date:", date_max)

# 6. FINANCIAL PERFORMANCE

print("\n[5] FINANCIAL PERFORMANCE")

positive_sales = df.loc[
    df["Line_Value"] > 0, "Line_Value"
].sum()

negative_adjustments = df.loc[
    df["Line_Value"] < 0, "Line_Value"
].sum()

zero_value_records = (df["Line_Value"] == 0).sum()

net_revenue = df["Line_Value"].sum()

positive_units = df.loc[
    df["Quantity"] > 0, "Quantity"
].sum()

negative_units = df.loc[
    df["Quantity"] < 0, "Quantity"
].sum()

average_selling_price = (
    positive_sales / positive_units
    if positive_units else 0
)

print("Positive sales value:", round(positive_sales, 2))
print("Negative adjustments:", round(negative_adjustments, 2))
print("Net revenue:", round(net_revenue, 2))
print("Positive units:", positive_units)
print("Negative units:", negative_units)
print("Zero-value records:", zero_value_records)
print("Average selling price:", round(average_selling_price, 2))

# 7. INVOICE PERFORMANCE

print("\n[6] INVOICE PERFORMANCE")

invoice_data = df.dropna(subset=["Invoice"]).copy()

invoice_summary = (
    invoice_data.groupby("Invoice")
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Sales=("Line_Value",
                        lambda x: x[x > 0].sum()),
        Negative_Adjustments=("Line_Value",
                              lambda x: x[x < 0].sum()),
        Total_Quantity=("Quantity", "sum"),
        Unique_Products=("StockCode", "nunique"),
        Cancellation_Invoice=("Is_Cancellation", "max"),
        Customer_ID=("Customer ID", "first")
    )
    .reset_index()
)

invoice_count = len(invoice_summary)

positive_revenue_invoices = (
    invoice_summary["Positive_Sales"] > 0
).sum()

cancellation_invoices = (
    invoice_summary["Cancellation_Invoice"]
).sum()

average_net_invoice_value = (
    net_revenue / invoice_count if invoice_count else 0
)

average_positive_invoice_value = (
    positive_sales / positive_revenue_invoices
    if positive_revenue_invoices else 0
)

cancellation_rate = (
    cancellation_invoices / invoice_count * 100
    if invoice_count else 0
)

print("Distinct invoices:", invoice_count)
print("Invoices with positive sales:", positive_revenue_invoices)
print("Cancellation invoices:", cancellation_invoices)
print("Cancellation invoice rate (%):", round(cancellation_rate, 2))
print("Average net invoice value:", round(average_net_invoice_value, 2))
print("Average positive invoice value:",
      round(average_positive_invoice_value, 2))

# 8. BUSINESS FLAG ANALYSIS

print("\n[7] BUSINESS FLAG ANALYSIS")

flag_columns = [
    "Is_Cancellation",
    "Customer_ID_Missing_Flag",
    "Negative_Quantity_Flag",
    "Zero_Quantity_Flag",
    "Negative_Price_Flag",
    "Zero_Price_Flag",
    "Financial_Adjustment_Flag",
    "Exceptional_Cancellation_Flag",
    "Negative_Quantity_NonCancellation_Flag",
    "Zero_Price_Investigation_Flag"
]

flag_rows = []

for col in flag_columns:
    if col not in df.columns:
        continue

    values = (
        df[col].astype(str).str.strip().str.lower()
        .isin(["true", "1", "yes"])
    )

    flag_rows.append({
        "Flag": col,
        "True_Count": int(values.sum()),
        "False_Count": int((~values).sum()),
        "Percentage": round(values.mean() * 100, 4)
    })

flag_summary = pd.DataFrame(flag_rows)

print(flag_summary.to_string(index=False))

# 9. OVERALL KPI SUMMARY

print("\n[8] OVERALL BUSINESS KPI SUMMARY")

kpis = [
    ("Total Records", total_records),
    ("Total Invoices", total_invoices),
    ("Unique Products", total_products),
    ("Countries", total_countries),
    ("Identified Customers", total_customers),
    ("Positive Sales Value", round(positive_sales, 2)),
    ("Negative Adjustments", round(negative_adjustments, 2)),
    ("Net Revenue", round(net_revenue, 2)),
    ("Positive Units Sold", positive_units),
    ("Negative Units", negative_units),
    ("Average Selling Price", round(average_selling_price, 2)),
    ("Positive Revenue Invoices", int(positive_revenue_invoices)),
    ("Cancellation Invoices", int(cancellation_invoices)),
    ("Cancellation Rate (%)", round(cancellation_rate, 2)),
    ("Average Net Invoice Value", round(average_net_invoice_value, 2)),
    ("Average Positive Invoice Value",
     round(average_positive_invoice_value, 2)),
    ("Missing Customer IDs", int(missing_customer_ids)),
    ("Missing Descriptions", int(missing_descriptions)),
    ("Zero Value Records", int(zero_value_records))
]

kpi_summary = pd.DataFrame(
    kpis,
    columns=["KPI", "Value"]
)

print(kpi_summary.to_string(index=False))

# 10. REPORT EXPORT

print("\n[9] REPORT EXPORT")

invoice_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_invoice_performance.csv"
)

flag_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_business_flag_summary.csv"
)

kpi_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_overall_business_kpis.csv"
)

invoice_summary.to_csv(invoice_file, index=False)
flag_summary.to_csv(flag_file, index=False)
kpi_summary.to_csv(kpi_file, index=False)

print("1. online_retail_invoice_performance.csv")
print("2. online_retail_business_flag_summary.csv")
print("3. online_retail_overall_business_kpis.csv")

print("\nOutput folder:")
print(OUTPUT_DIR)

# 11. FINAL COMPLETION

print("\n" + "=" * 100)
print("STEP 3.2.2.1 OVERALL BUSINESS PERFORMANCE ANALYSIS COMPLETED")
print("BUSINESS KPI BASELINE GENERATED SUCCESSFULLY")
print("=" * 100)

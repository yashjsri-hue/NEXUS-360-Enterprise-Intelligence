
import os
import pandas as pd
import numpy as np

print("=" * 105)
print("NEXUS 360 - RETURNS, CANCELLATIONS AND NEGATIVE ADJUSTMENT ANALYSIS")
print("=" * 105)

# ============================================================
# PATH CONFIGURATION
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "online_retail_II_final_cleaned.xlsx"
)

OUTPUT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Online_Retail_Business_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 1. INPUT VALIDATION AND DATA LOADING
# ============================================================

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file exists:", os.path.exists(INPUT_FILE))
print("File size (MB):", round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2))

df = pd.read_excel(INPUT_FILE)

required_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

print("\n[2] DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ============================================================
# 2. ANALYTICAL FLAG CREATION
# ============================================================

print("\n[3] ANALYTICAL FLAG CREATION")

df["Invoice"] = df["Invoice"].astype(str).str.strip()
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Is_Cancellation_Invoice"] = (
    df["Invoice"].str.upper().str.startswith("C")
)

df["Is_Negative_Quantity"] = df["Quantity"] < 0
df["Is_Positive_Quantity"] = df["Quantity"] > 0
df["Is_Negative_Price"] = df["Price"] < 0
df["Is_Negative_Revenue"] = df["Line_Value"] < 0
df["Is_Positive_Revenue"] = df["Line_Value"] > 0
df["Is_Zero_Revenue"] = df["Line_Value"] == 0

# More specific transaction classifications
conditions = [
    (df["Quantity"] < 0) & (df["Price"] > 0),
    (df["Quantity"] > 0) & (df["Price"] < 0),
    (df["Quantity"] < 0) & (df["Price"] < 0),
    (df["Quantity"] > 0) & (df["Price"] > 0),
    (df["Line_Value"] == 0)
]

choices = [
    "Negative Quantity - Return-like",
    "Negative Price - Adjustment",
    "Negative Quantity and Negative Price",
    "Positive Sales Transaction",
    "Zero Value Transaction"
]

df["Transaction_Type"] = np.select(
    conditions,
    choices,
    default="Other / Unclassified"
)

print("Cancellation invoice lines:", int(df["Is_Cancellation_Invoice"].sum()))
print("Negative quantity lines:", int(df["Is_Negative_Quantity"].sum()))
print("Negative price lines:", int(df["Is_Negative_Price"].sum()))
print("Negative revenue lines:", int(df["Is_Negative_Revenue"].sum()))
print("Positive revenue lines:", int(df["Is_Positive_Revenue"].sum()))
print("Zero revenue lines:", int(df["Is_Zero_Revenue"].sum()))

# ============================================================
# 3. CANCELLATION INVOICE ANALYSIS
# ============================================================

print("\n[4] CANCELLATION INVOICE ANALYSIS")

invoice_analysis = (
    df.groupby("Invoice", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Positive_Sales=("Line_Value", lambda x: x[x > 0].sum()),
        Negative_Adjustments=("Line_Value", lambda x: x[x < 0].sum()),
        Net_Revenue=("Line_Value", "sum"),
        Negative_Quantity_Lines=("Is_Negative_Quantity", "sum"),
        Negative_Revenue_Lines=("Is_Negative_Revenue", "sum"),
        Invoice_Date=("InvoiceDate", "min"),
        Customer_Count=("Customer ID", "nunique"),
        Country_Count=("Country", "nunique")
    )
)

invoice_analysis["Is_Cancellation_Invoice"] = (
    invoice_analysis["Invoice"].str.upper().str.startswith("C")
)

invoice_analysis["Has_Negative_Adjustment"] = (
    invoice_analysis["Negative_Adjustments"] < 0
)

invoice_analysis["Has_Negative_Quantity"] = (
    invoice_analysis["Negative_Quantity_Lines"] > 0
)

cancellation_invoices = invoice_analysis[
    invoice_analysis["Is_Cancellation_Invoice"]
].copy()

negative_adjustment_invoices = invoice_analysis[
    invoice_analysis["Has_Negative_Adjustment"]
].copy()

print("Total unique invoices:", invoice_analysis["Invoice"].nunique())
print("Cancellation invoices:", len(cancellation_invoices))
print("Invoices with negative adjustments:", len(negative_adjustment_invoices))
print(
    "Cancellation invoices with negative adjustments:",
    int(
        (
            invoice_analysis["Is_Cancellation_Invoice"]
            & invoice_analysis["Has_Negative_Adjustment"]
        ).sum()
    )
)

print(
    "Cancellation invoice rate (%):",
    round(
        len(cancellation_invoices) /
        invoice_analysis["Invoice"].nunique() * 100, 2
    )
)

# ============================================================
# 4. NEGATIVE QUANTITY AND RETURN-LIKE ANALYSIS
# ============================================================

print("\n[5] NEGATIVE QUANTITY AND RETURN-LIKE ANALYSIS")

negative_quantity_df = df[
    df["Is_Negative_Quantity"]
].copy()

return_like_df = df[
    (df["Quantity"] < 0) & (df["Price"] > 0)
].copy()

print("Negative quantity lines:", len(negative_quantity_df))
print("Negative quantity and positive price lines:", len(return_like_df))
print(
    "Negative quantity units:",
    int(negative_quantity_df["Quantity"].sum())
)
print(
    "Return-like negative line value:",
    round(return_like_df["Line_Value"].sum(), 2)
)

# ============================================================
# 5. NEGATIVE REVENUE AND ADJUSTMENT ANALYSIS
# ============================================================

print("\n[6] NEGATIVE REVENUE AND ADJUSTMENT ANALYSIS")

negative_revenue_df = df[
    df["Is_Negative_Revenue"]
].copy()

transaction_type_summary = (
    df.groupby("Transaction_Type", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Unique_Invoices=("Invoice", "nunique"),
        Total_Quantity=("Quantity", "sum"),
        Total_Line_Value=("Line_Value", "sum"),
        Unique_StockCodes=("StockCode", "nunique")
    )
    .sort_values("Total_Line_Value")
)

print("Negative revenue transaction lines:", len(negative_revenue_df))
print(
    "Total negative revenue adjustments:",
    round(negative_revenue_df["Line_Value"].sum(), 2)
)

# ============================================================
# 6. PRODUCT-WISE NEGATIVE ADJUSTMENT ANALYSIS
# ============================================================

print("\n[7] PRODUCT-WISE NEGATIVE ADJUSTMENT ANALYSIS")

product_adjustments = (
    negative_revenue_df
    .groupby(["StockCode", "Description"], dropna=False, as_index=False)
    .agg(
        Negative_Adjustment_Value=("Line_Value", "sum"),
        Negative_Quantity=("Quantity", lambda x: x[x < 0].sum()),
        Negative_Transaction_Lines=("Invoice", "size"),
        Affected_Invoices=("Invoice", "nunique"),
        Affected_Customers=("Customer ID", "nunique")
    )
    .sort_values("Negative_Adjustment_Value")
)

print("\nTop 20 products / codes by negative adjustment:")
print(product_adjustments.head(20).to_string(index=False))

# ============================================================
# 7. COUNTRY-WISE RETURNS AND CANCELLATIONS
# ============================================================

print("\n[8] COUNTRY-WISE RETURNS AND CANCELLATIONS")

country_df = df.copy()
country_df["Country"] = country_df["Country"].fillna("Unknown")

country_analysis = (
    country_df
    .groupby("Country", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Total_Invoices=("Invoice", "nunique"),
        Cancellation_Lines=("Is_Cancellation_Invoice", "sum"),
        Negative_Quantity_Lines=("Is_Negative_Quantity", "sum"),
        Negative_Revenue_Lines=("Is_Negative_Revenue", "sum"),
        Positive_Sales=("Line_Value", lambda x: x[x > 0].sum()),
        Negative_Adjustments=("Line_Value", lambda x: x[x < 0].sum()),
        Net_Revenue=("Line_Value", "sum")
    )
)

country_invoice = (
    country_df.groupby(["Country", "Invoice"], as_index=False)
    .agg(
        Is_Cancellation=("Is_Cancellation_Invoice", "max"),
        Has_Negative_Adjustment=("Is_Negative_Revenue", "any")
    )
    .groupby("Country", as_index=False)
    .agg(
        Cancellation_Invoices=("Is_Cancellation", "sum"),
        Negative_Adjustment_Invoices=("Has_Negative_Adjustment", "sum")
    )
)

country_analysis = country_analysis.merge(
    country_invoice,
    on="Country",
    how="left"
)

country_analysis["Cancellation_Invoice_Rate_Percent"] = (
    country_analysis["Cancellation_Invoices"] /
    country_analysis["Total_Invoices"] * 100
)

country_analysis = country_analysis.sort_values(
    "Negative_Adjustments"
)

# ============================================================
# 8. CUSTOMER-WISE RETURNS AND CANCELLATIONS
# ============================================================

print("\n[9] CUSTOMER-WISE RETURNS AND CANCELLATIONS")

identified_df = df[df["Customer ID"].notna()].copy()

customer_negative = (
    identified_df[identified_df["Is_Negative_Revenue"]]
    .groupby("Customer ID", as_index=False)
    .agg(
        Negative_Adjustments=("Line_Value", "sum"),
        Negative_Quantity=("Quantity", lambda x: x[x < 0].sum()),
        Negative_Transaction_Lines=("Invoice", "size"),
        Affected_Invoices=("Invoice", "nunique")
    )
    .sort_values("Negative_Adjustments")
)

customer_invoice = (
    identified_df.groupby(["Customer ID", "Invoice"], as_index=False)
    .agg(
        Is_Cancellation=("Is_Cancellation_Invoice", "max"),
        Has_Negative_Adjustment=("Is_Negative_Revenue", "any")
    )
)

customer_cancellations = (
    customer_invoice.groupby("Customer ID", as_index=False)
    .agg(
        Total_Invoices=("Invoice", "nunique"),
        Cancellation_Invoices=("Is_Cancellation", "sum"),
        Negative_Adjustment_Invoices=("Has_Negative_Adjustment", "sum")
    )
)

customer_cancellations["Cancellation_Invoice_Rate_Percent"] = (
    customer_cancellations["Cancellation_Invoices"] /
    customer_cancellations["Total_Invoices"] * 100
)

print("\nTop 20 customers by negative adjustments:")
print(customer_negative.head(20).to_string(index=False))

# ============================================================
# 9. MONTHLY RETURNS AND CANCELLATION TRENDS
# ============================================================

print("\n[10] MONTHLY RETURNS AND CANCELLATION TRENDS")

monthly_df = df[df["InvoiceDate"].notna()].copy()

monthly_df["Month"] = (
    monthly_df["InvoiceDate"].dt.to_period("M").astype(str)
)

monthly_analysis = (
    monthly_df.groupby("Month", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Total_Invoices=("Invoice", "nunique"),
        Negative_Quantity_Lines=("Is_Negative_Quantity", "sum"),
        Negative_Revenue_Lines=("Is_Negative_Revenue", "sum"),
        Cancellation_Lines=("Is_Cancellation_Invoice", "sum"),
        Positive_Sales=("Line_Value", lambda x: x[x > 0].sum()),
        Negative_Adjustments=("Line_Value", lambda x: x[x < 0].sum()),
        Net_Revenue=("Line_Value", "sum")
    )
)

monthly_invoice = (
    monthly_df.groupby(["Month", "Invoice"], as_index=False)
    .agg(
        Is_Cancellation=("Is_Cancellation_Invoice", "max"),
        Has_Negative_Adjustment=("Is_Negative_Revenue", "any")
    )
    .groupby("Month", as_index=False)
    .agg(
        Cancellation_Invoices=("Is_Cancellation", "sum"),
        Negative_Adjustment_Invoices=("Has_Negative_Adjustment", "sum")
    )
)

monthly_analysis = monthly_analysis.merge(
    monthly_invoice,
    on="Month",
    how="left"
)

monthly_analysis["Cancellation_Invoice_Rate_Percent"] = (
    monthly_analysis["Cancellation_Invoices"] /
    monthly_analysis["Total_Invoices"] * 100
)

# ============================================================
# 10. FINANCIAL IMPACT AND RECONCILIATION
# ============================================================

print("\n[11] FINANCIAL IMPACT AND RECONCILIATION")

total_positive_sales = df.loc[
    df["Line_Value"] > 0, "Line_Value"
].sum()

total_negative_adjustments = df.loc[
    df["Line_Value"] < 0, "Line_Value"
].sum()

total_net_revenue = df["Line_Value"].sum()

negative_adjustment_impact_percent = (
    abs(total_negative_adjustments) /
    total_positive_sales * 100
)

cancellation_invoice_count = len(cancellation_invoices)
total_invoice_count = invoice_analysis["Invoice"].nunique()

kpi_summary = pd.DataFrame([
    ["Total Transaction Lines", len(df)],
    ["Total Unique Invoices", total_invoice_count],
    ["Cancellation Invoices", cancellation_invoice_count],
    ["Cancellation Invoice Rate (%)",
     cancellation_invoice_count / total_invoice_count * 100],
    ["Invoices With Negative Adjustments", len(negative_adjustment_invoices)],
    ["Negative Quantity Lines", int(df["Is_Negative_Quantity"].sum())],
    ["Negative Revenue Lines", int(df["Is_Negative_Revenue"].sum())],
    ["Zero Revenue Lines", int(df["Is_Zero_Revenue"].sum())],
    ["Positive Sales", total_positive_sales],
    ["Negative Adjustments", total_negative_adjustments],
    ["Net Revenue", total_net_revenue],
    ["Negative Adjustment Impact on Positive Sales (%)",
     negative_adjustment_impact_percent],
    ["Negative Quantity Units", int(df.loc[df["Quantity"] < 0, "Quantity"].sum())],
    ["Return-like Line Value", return_like_df["Line_Value"].sum()],
    ["Products / StockCodes With Negative Revenue",
     negative_revenue_df["StockCode"].nunique()]
], columns=["KPI", "Value"])

print("\nFinancial impact:")
print(kpi_summary.to_string(index=False))

# Reconciliation checks
checks = []

checks.append((
    "Positive sales",
    np.isclose(
        total_positive_sales,
        df.loc[df["Line_Value"] > 0, "Line_Value"].sum()
    )
))

checks.append((
    "Negative adjustments",
    np.isclose(
        total_negative_adjustments,
        df.loc[df["Line_Value"] < 0, "Line_Value"].sum()
    )
))

checks.append((
    "Net revenue",
    np.isclose(
        total_net_revenue,
        total_positive_sales + total_negative_adjustments
    )
))

checks.append((
    "Transaction lines",
    len(df) == (
        int(df["Is_Positive_Revenue"].sum()) +
        int(df["Is_Negative_Revenue"].sum()) +
        int(df["Is_Zero_Revenue"].sum())
    )
))

checks.append((
    "Unique invoice count",
    total_invoice_count == df["Invoice"].nunique()
))

checks.append((
    "Cancellation invoice count",
    cancellation_invoice_count ==
    invoice_analysis["Is_Cancellation_Invoice"].sum()
))

print("\nRECONCILIATION RESULTS")

passed = 0
failed = 0

for name, result in checks:
    print(name + ":", "PASS" if result else "FAIL")

    if result:
        passed += 1
    else:
        failed += 1

print("Reconciliation passed:", passed)
print("Reconciliation failed:", failed)

# ============================================================
# 11. REPORT EXPORT
# ============================================================

print("\n[12] REPORT EXPORT")

reports = {
    "online_retail_returns_cancellations_kpi_summary.csv":
        kpi_summary,

    "online_retail_cancellation_invoice_analysis.csv":
        cancellation_invoices,

    "online_retail_invoice_negative_adjustment_analysis.csv":
        negative_adjustment_invoices,

    "online_retail_transaction_type_analysis.csv":
        transaction_type_summary,

    "online_retail_product_negative_adjustment_analysis.csv":
        product_adjustments,

    "online_retail_country_returns_cancellations_analysis.csv":
        country_analysis,

    "online_retail_customer_returns_cancellations_analysis.csv":
        customer_negative.merge(
            customer_cancellations,
            on="Customer ID",
            how="left"
        ),

    "online_retail_monthly_returns_cancellations_analysis.csv":
        monthly_analysis
}

for filename, report_df in reports.items():
    report_df.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False
    )
    print(filename)

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\n" + "=" * 105)

if failed == 0:
    print("STEP 3.2.2.7 RETURNS AND CANCELLATIONS ANALYSIS COMPLETED")
else:
    print("ANALYSIS COMPLETED WITH RECONCILIATION FAILURES - INVESTIGATION REQUIRED")

print("REPORTS GENERATED:", len(reports))
print("=" * 105)

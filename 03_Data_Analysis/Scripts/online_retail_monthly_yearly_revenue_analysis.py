
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ONLINE RETAIL II
# MONTHLY AND YEARLY REVENUE TREND ANALYSIS
# STEP 3.2.2.2
# ============================================================

print("=" * 100)
print("NEXUS 360 - MONTHLY AND YEARLY REVENUE TREND ANALYSIS")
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
    raise FileNotFoundError(INPUT_FILE)

print("Input file exists:", os.path.exists(INPUT_FILE))
print("File size (MB):", round(os.path.getsize(INPUT_FILE) / (1024 ** 2), 2))

# 3. DATASET LOADING

print("\n[2] DATASET LOADING")

df = pd.read_excel(INPUT_FILE, engine="openpyxl")

print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Invoice", "InvoiceDate", "Quantity",
    "Price", "Is_Cancellation"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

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

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Is_Cancellation"] = (
    df["Is_Cancellation"]
    .astype(str).str.strip().str.lower()
    .isin(["true", "1", "yes"])
)

invalid_dates = df["InvoiceDate"].isna().sum()
invalid_values = df["Line_Value"].isna().sum()

if invalid_dates > 0 or invalid_values > 0:
    raise ValueError(
        f"Invalid dates: {invalid_dates}; "
        f"Invalid calculated values: {invalid_values}"
    )

df["Year"] = df["InvoiceDate"].dt.year
df["Month_Number"] = df["InvoiceDate"].dt.month
df["Month"] = df["InvoiceDate"].dt.strftime("%b")
df["Year_Month"] = df["InvoiceDate"].dt.to_period("M")

df["Positive_Sales"] = df["Line_Value"].clip(lower=0)
df["Negative_Adjustments"] = df["Line_Value"].clip(upper=0)

df["Positive_Units"] = df["Quantity"].clip(lower=0)
df["Negative_Units"] = df["Quantity"].clip(upper=0)

print("Date preparation completed.")
print("Invalid dates:", invalid_dates)
print("Invalid calculated values:", invalid_values)

# 5. MONTHLY LINE-LEVEL PERFORMANCE

print("\n[4] MONTHLY REVENUE PERFORMANCE")

monthly_sales = (
    df.groupby("Year_Month")
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Units=("Positive_Units", "sum"),
        Negative_Units=("Negative_Units", "sum"),
        Zero_Value_Lines=("Line_Value", lambda x: (x == 0).sum())
    )
    .reset_index()
)

monthly_sales["Year"] = monthly_sales["Year_Month"].dt.year
monthly_sales["Month_Number"] = monthly_sales["Year_Month"].dt.month
monthly_sales["Year_Month"] = (
    monthly_sales["Year_Month"].astype(str)
)

# 6. INVOICE-LEVEL MONTHLY PERFORMANCE

print("\n[5] MONTHLY INVOICE PERFORMANCE")

invoice_df = df.dropna(subset=["Invoice"]).copy()

invoice_summary = (
    invoice_df.groupby("Invoice")
    .agg(
        InvoiceDate=("InvoiceDate", "min"),
        Net_Revenue=("Line_Value", "sum"),
        Positive_Sales=("Positive_Sales", "sum"),
        Cancellation_Invoice=("Is_Cancellation", "max")
    )
    .reset_index()
)

invoice_summary["Year_Month"] = (
    invoice_summary["InvoiceDate"].dt.to_period("M")
)

monthly_invoices = (
    invoice_summary.groupby("Year_Month")
    .agg(
        Total_Invoices=("Invoice", "nunique"),
        Positive_Revenue_Invoices=(
            "Positive_Sales",
            lambda x: (x > 0).sum()
        ),
        Cancellation_Invoices=(
            "Cancellation_Invoice", "sum"
        )
    )
    .reset_index()
)

monthly_invoices["Year_Month"] = (
    monthly_invoices["Year_Month"].astype(str)
)

# 7. COMBINED MONTHLY PERFORMANCE

print("\n[6] COMBINED MONTHLY PERFORMANCE")

monthly = monthly_sales.merge(
    monthly_invoices,
    on="Year_Month",
    how="left",
    validate="one_to_one"
)

monthly["Cancellation_Rate_Percent"] = np.where(
    monthly["Total_Invoices"] > 0,
    monthly["Cancellation_Invoices"] /
    monthly["Total_Invoices"] * 100,
    0
)

monthly["Average_Net_Invoice_Value"] = np.where(
    monthly["Total_Invoices"] > 0,
    monthly["Net_Revenue"] /
    monthly["Total_Invoices"],
    0
)

monthly["Average_Positive_Invoice_Value"] = np.where(
    monthly["Positive_Revenue_Invoices"] > 0,
    monthly["Positive_Sales"] /
    monthly["Positive_Revenue_Invoices"],
    0
)

monthly = monthly.sort_values(
    ["Year", "Month_Number"]
).reset_index(drop=True)

monthly["MoM_Revenue_Growth_Percent"] = (
    monthly["Net_Revenue"].pct_change() * 100
)

monthly["YoY_Revenue_Growth_Percent"] = (
    monthly.groupby("Month_Number")["Net_Revenue"]
    .pct_change() * 100
)

print(monthly.to_string(index=False))

# 8. YEARLY PERFORMANCE

print("\n[7] YEARLY BUSINESS PERFORMANCE")

yearly = (
    monthly.groupby("Year")
    .agg(
        Total_Transaction_Lines=("Transaction_Lines", "sum"),
        Total_Invoices=("Total_Invoices", "sum"),
        Positive_Revenue_Invoices=(
            "Positive_Revenue_Invoices", "sum"
        ),
        Cancellation_Invoices=("Cancellation_Invoices", "sum"),
        Positive_Sales=("Positive_Sales", "sum"),
        Negative_Adjustments=("Negative_Adjustments", "sum"),
        Net_Revenue=("Net_Revenue", "sum"),
        Positive_Units=("Positive_Units", "sum"),
        Negative_Units=("Negative_Units", "sum"),
        Zero_Value_Lines=("Zero_Value_Lines", "sum")
    )
    .reset_index()
)

yearly["Cancellation_Rate_Percent"] = np.where(
    yearly["Total_Invoices"] > 0,
    yearly["Cancellation_Invoices"] /
    yearly["Total_Invoices"] * 100,
    0
)

yearly["Average_Net_Invoice_Value"] = np.where(
    yearly["Total_Invoices"] > 0,
    yearly["Net_Revenue"] /
    yearly["Total_Invoices"],
    0
)

yearly["YoY_Revenue_Growth_Percent"] = (
    yearly["Net_Revenue"].pct_change() * 100
)

print(yearly.to_string(index=False))

# 9. BEST AND WEAKEST MONTHS

print("\n[8] MONTHLY PERFORMANCE HIGHLIGHTS")

best_month = monthly.loc[
    monthly["Net_Revenue"].idxmax()
]

weakest_month = monthly.loc[
    monthly["Net_Revenue"].idxmin()
]

best_positive_month = monthly.loc[
    monthly["Positive_Sales"].idxmax()
]

highest_cancellation_month = monthly.loc[
    monthly["Cancellation_Rate_Percent"].idxmax()
]

print(
    "Highest net revenue month:",
    best_month["Year_Month"],
    "| Revenue:",
    round(best_month["Net_Revenue"], 2)
)

print(
    "Lowest net revenue month:",
    weakest_month["Year_Month"],
    "| Revenue:",
    round(weakest_month["Net_Revenue"], 2)
)

print(
    "Highest positive sales month:",
    best_positive_month["Year_Month"],
    "| Sales:",
    round(best_positive_month["Positive_Sales"], 2)
)

print(
    "Highest cancellation-rate month:",
    highest_cancellation_month["Year_Month"],
    "| Rate:",
    round(highest_cancellation_month["Cancellation_Rate_Percent"], 2),
    "%"
)

# 10. MONTHLY SEASONALITY COMPARISON

print("\n[9] MONTH-WISE SEASONALITY ANALYSIS")

seasonality = (
    monthly.groupby("Month_Number")
    .agg(
        Average_Monthly_Revenue=("Net_Revenue", "mean"),
        Total_Revenue=("Net_Revenue", "sum"),
        Average_Invoices=("Total_Invoices", "mean"),
        Total_Invoices=("Total_Invoices", "sum")
    )
    .reset_index()
)

seasonality["Month"] = pd.to_datetime(
    seasonality["Month_Number"], format="%m"
).dt.strftime("%B")

print(seasonality.to_string(index=False))

# 11. DATA RECONCILIATION

print("\n[10] REVENUE RECONCILIATION")

source_net_revenue = df["Line_Value"].sum()
monthly_net_revenue = monthly["Net_Revenue"].sum()
yearly_net_revenue = yearly["Net_Revenue"].sum()

source_invoice_count = df["Invoice"].nunique()
monthly_invoice_count = monthly["Total_Invoices"].sum()
yearly_invoice_count = yearly["Total_Invoices"].sum()

print("Source net revenue:", round(source_net_revenue, 2))
print("Monthly net revenue:", round(monthly_net_revenue, 2))
print("Yearly net revenue:", round(yearly_net_revenue, 2))

print("Source invoice count:", source_invoice_count)
print("Monthly invoice count:", monthly_invoice_count)
print("Yearly invoice count:", yearly_invoice_count)

revenue_match = (
    np.isclose(source_net_revenue, monthly_net_revenue)
    and np.isclose(source_net_revenue, yearly_net_revenue)
)

invoice_match = (
    source_invoice_count == monthly_invoice_count
    == yearly_invoice_count
)

print("Revenue reconciliation:", "PASS" if revenue_match else "FAIL")
print("Invoice reconciliation:", "PASS" if invoice_match else "FAIL")

if not revenue_match or not invoice_match:
    raise ValueError("Monthly/yearly reconciliation failed.")

# 12. REPORT EXPORT

print("\n[11] REPORT EXPORT")

monthly_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_monthly_revenue_analysis.csv"
)

yearly_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_yearly_revenue_analysis.csv"
)

seasonality_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_monthly_seasonality_analysis.csv"
)

monthly.to_csv(monthly_file, index=False)
yearly.to_csv(yearly_file, index=False)
seasonality.to_csv(seasonality_file, index=False)

print("1. online_retail_monthly_revenue_analysis.csv")
print("2. online_retail_yearly_revenue_analysis.csv")
print("3. online_retail_monthly_seasonality_analysis.csv")

print("\nOutput folder:")
print(OUTPUT_DIR)

# 13. FINAL COMPLETION

print("\n" + "=" * 100)
print("STEP 3.2.2.2 MONTHLY AND YEARLY REVENUE TREND ANALYSIS COMPLETED")
print("MONTHLY AND YEARLY PERFORMANCE REPORTS GENERATED")
print("=" * 100)

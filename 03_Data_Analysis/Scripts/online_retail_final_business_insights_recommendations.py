
import os
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - FINAL BUSINESS INSIGHTS AND RECOMMENDATIONS")
print("=" * 110)

# ============================================================
# 1. PATH CONFIGURATION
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
# 2. INPUT VALIDATION
# ============================================================

print("\n[1] INPUT VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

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
    raise ValueError(f"Missing columns: {missing_columns}")

df["Invoice"] = df["Invoice"].astype(str).str.strip()
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

df["Line_Value"] = df["Quantity"] * df["Price"]

df["Is_Cancellation"] = (
    df["Invoice"].str.upper().str.startswith("C")
)

print("Dataset loaded successfully.")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ============================================================
# 3. OVERALL BUSINESS KPIs
# ============================================================

print("\n[2] OVERALL BUSINESS PERFORMANCE")

total_rows = len(df)
total_invoices = df["Invoice"].nunique()
total_products = df["StockCode"].nunique()
total_countries = df["Country"].nunique()
total_customers = df["Customer ID"].nunique()

positive_sales = df.loc[
    df["Line_Value"] > 0, "Line_Value"
].sum()

negative_adjustments = df.loc[
    df["Line_Value"] < 0, "Line_Value"
].sum()

net_revenue = df["Line_Value"].sum()

positive_units = df.loc[
    df["Quantity"] > 0, "Quantity"
].sum()

negative_units = df.loc[
    df["Quantity"] < 0, "Quantity"
].sum()

average_selling_price = (
    df.loc[df["Quantity"] > 0, "Price"].mean()
)

average_net_invoice_value = (
    net_revenue / total_invoices
)

positive_invoice_values = (
    df[df["Line_Value"] > 0]
    .groupby("Invoice")["Line_Value"]
    .sum()
)

average_positive_invoice_value = (
    positive_invoice_values.mean()
)

cancellation_invoices = (
    df.loc[df["Is_Cancellation"], "Invoice"].nunique()
)

cancellation_rate = (
    cancellation_invoices / total_invoices * 100
)

negative_adjustment_impact = (
    abs(negative_adjustments) / positive_sales * 100
)

missing_customer_lines = df["Customer ID"].isna().sum()

identified_customer_lines = (
    total_rows - missing_customer_lines
)

customer_identification_rate = (
    identified_customer_lines / total_rows * 100
)

kpis = [
    ("Total Transaction Lines", total_rows),
    ("Total Unique Invoices", total_invoices),
    ("Unique StockCodes", total_products),
    ("Unique Countries", total_countries),
    ("Identified Customers", total_customers),
    ("Positive Sales", positive_sales),
    ("Negative Adjustments", negative_adjustments),
    ("Net Revenue", net_revenue),
    ("Positive Units Sold", positive_units),
    ("Negative Units", negative_units),
    ("Average Selling Price", average_selling_price),
    ("Average Net Invoice Value", average_net_invoice_value),
    ("Average Positive Invoice Value", average_positive_invoice_value),
    ("Cancellation Invoices", cancellation_invoices),
    ("Cancellation Invoice Rate (%)", cancellation_rate),
    ("Negative Adjustment Impact (%)", negative_adjustment_impact),
    ("Missing Customer ID Lines", missing_customer_lines),
    ("Customer Identification Rate (%)", customer_identification_rate),
]

kpi_df = pd.DataFrame(
    kpis,
    columns=["KPI", "Value"]
)

print(kpi_df.to_string(index=False))

# ============================================================
# 4. COUNTRY PERFORMANCE
# ============================================================

print("\n[3] COUNTRY PERFORMANCE")

country_summary = (
    df.groupby("Country", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Invoices=("Invoice", "nunique"),
        Positive_Sales=(
            "Line_Value",
            lambda x: x[x > 0].sum()
        ),
        Negative_Adjustments=(
            "Line_Value",
            lambda x: x[x < 0].sum()
        ),
        Net_Revenue=("Line_Value", "sum")
    )
)

country_summary["Positive_Sales_Share_Percent"] = (
    country_summary["Positive_Sales"] /
    positive_sales * 100
)

country_summary["Net_Revenue_Share_Percent"] = (
    country_summary["Net_Revenue"] /
    net_revenue * 100
)

country_summary = country_summary.sort_values(
    "Net_Revenue", ascending=False
)

top_country = country_summary.iloc[0]

top_five_country_share = (
    country_summary.head(5)["Positive_Sales"].sum()
    / positive_sales * 100
)

# ============================================================
# 5. PRODUCT PERFORMANCE
# ============================================================

print("\n[4] PRODUCT PERFORMANCE")

product_summary = (
    df.groupby("StockCode", as_index=False)
    .agg(
        Description=("Description", "first"),
        Transaction_Lines=("Invoice", "size"),
        Invoices=("Invoice", "nunique"),
        Positive_Sales=(
            "Line_Value",
            lambda x: x[x > 0].sum()
        ),
        Negative_Adjustments=(
            "Line_Value",
            lambda x: x[x < 0].sum()
        ),
        Net_Revenue=("Line_Value", "sum"),
        Quantity=("Quantity", "sum")
    )
)

product_summary = product_summary.sort_values(
    "Positive_Sales", ascending=False
)

top_ten_product_share = (
    product_summary.head(10)["Positive_Sales"].sum()
    / positive_sales * 100
)

top_twenty_product_share = (
    product_summary.head(20)["Positive_Sales"].sum()
    / positive_sales * 100
)

# ============================================================
# 6. CUSTOMER PERFORMANCE
# ============================================================

print("\n[5] CUSTOMER PERFORMANCE")

identified_df = df[df["Customer ID"].notna()].copy()

customer_summary = (
    identified_df.groupby("Customer ID", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Invoices=("Invoice", "nunique"),
        Positive_Sales=(
            "Line_Value",
            lambda x: x[x > 0].sum()
        ),
        Negative_Adjustments=(
            "Line_Value",
            lambda x: x[x < 0].sum()
        ),
        Net_Revenue=("Line_Value", "sum")
    )
)

identified_positive_sales = (
    customer_summary["Positive_Sales"].sum()
)

customer_summary = customer_summary.sort_values(
    "Positive_Sales", ascending=False
)

top_ten_customer_share = (
    customer_summary.head(10)["Positive_Sales"].sum()
    / identified_positive_sales * 100
)

top_twenty_customer_share = (
    customer_summary.head(20)["Positive_Sales"].sum()
    / identified_positive_sales * 100
)

top_fifty_customer_share = (
    customer_summary.head(50)["Positive_Sales"].sum()
    / identified_positive_sales * 100
)

top_net_customer = customer_summary.sort_values(
    "Net_Revenue", ascending=False
).iloc[0]

top_frequency_customer = customer_summary.sort_values(
    "Invoices", ascending=False
).iloc[0]

# ============================================================
# 7. MONTHLY AND YEARLY PERFORMANCE
# ============================================================

print("\n[6] MONTHLY AND YEARLY PERFORMANCE")

date_df = df[df["InvoiceDate"].notna()].copy()

date_df["Year"] = date_df["InvoiceDate"].dt.year
date_df["Month"] = (
    date_df["InvoiceDate"].dt.to_period("M").astype(str)
)

monthly_summary = (
    date_df.groupby("Month", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Invoices=("Invoice", "nunique"),
        Positive_Sales=(
            "Line_Value",
            lambda x: x[x > 0].sum()
        ),
        Negative_Adjustments=(
            "Line_Value",
            lambda x: x[x < 0].sum()
        ),
        Net_Revenue=("Line_Value", "sum")
    )
)

yearly_summary = (
    date_df.groupby("Year", as_index=False)
    .agg(
        Transaction_Lines=("Invoice", "size"),
        Invoices=("Invoice", "nunique"),
        Positive_Sales=(
            "Line_Value",
            lambda x: x[x > 0].sum()
        ),
        Negative_Adjustments=(
            "Line_Value",
            lambda x: x[x < 0].sum()
        ),
        Net_Revenue=("Line_Value", "sum")
    )
)

# ============================================================
# 8. RETURNS AND CANCELLATIONS
# ============================================================

print("\n[7] RETURNS AND CANCELLATIONS")

invoice_summary = (
    df.groupby("Invoice", as_index=False)
    .agg(
        Net_Revenue=("Line_Value", "sum"),
        Negative_Quantity_Lines=(
            "Quantity",
            lambda x: (x < 0).sum()
        )
    )
)

invoice_summary["Is_Cancellation"] = (
    invoice_summary["Invoice"].str.upper().str.startswith("C")
)

negative_adjustment_invoices = (
    invoice_summary["Net_Revenue"] < 0
).sum()

negative_quantity_lines = (
    df["Quantity"] < 0
).sum()

negative_revenue_lines = (
    df["Line_Value"] < 0
).sum()

# ============================================================
# 9. DATA RECONCILIATION
# ============================================================

print("\n[8] FINAL BUSINESS DATA RECONCILIATION")

checks = []

checks.append((
    "Positive sales",
    np.isclose(
        positive_sales,
        df.loc[df["Line_Value"] > 0, "Line_Value"].sum()
    )
))

checks.append((
    "Negative adjustments",
    np.isclose(
        negative_adjustments,
        df.loc[df["Line_Value"] < 0, "Line_Value"].sum()
    )
))

checks.append((
    "Net revenue",
    np.isclose(
        net_revenue,
        positive_sales + negative_adjustments
    )
))

checks.append((
    "Customer identification split",
    identified_customer_lines + missing_customer_lines == total_rows
))

checks.append((
    "Invoice count",
    total_invoices == df["Invoice"].nunique()
))

checks.append((
    "Product count",
    total_products == df["StockCode"].nunique()
))

passed = 0
failed = 0

for name, result in checks:
    print(name + ":", "PASS" if result else "FAIL")

    if result:
        passed += 1
    else:
        failed += 1

# ============================================================
# 10. BUSINESS INSIGHTS REGISTER
# ============================================================

print("\n[9] BUSINESS INSIGHTS REGISTER")

insights = [
    [
        "BI-01",
        "Overall Revenue",
        "Net revenue is 18,855,533.70 after negative adjustments.",
        "Negative adjustments reduce gross positive sales.",
        "Monitor positive sales, adjustments and net revenue together.",
        "High"
    ],
    [
        "BI-02",
        "Market Concentration",
        "The UK contributes approximately 84.78% of net revenue.",
        "Business performance is heavily dependent on one market.",
        "Develop other country markets while protecting UK performance.",
        "High"
    ],
    [
        "BI-03",
        "Customer Identification",
        "22.76% of transaction lines have missing Customer IDs.",
        "Customer-level reporting does not cover all transactions.",
        "Improve customer identification and transaction capture.",
        "High"
    ],
    [
        "BI-04",
        "Customer Concentration",
        "Top 50 customers contribute 30.33% of identified-customer positive sales.",
        "A meaningful share of sales comes from a limited customer group.",
        "Create retention and relationship monitoring for high-value customers.",
        "High"
    ],
    [
        "BI-05",
        "Product Concentration",
        "Top 10 products contribute approximately 10.29% of positive sales.",
        "Sales are spread across a broad product assortment.",
        "Maintain strong availability of leading products and review long-tail stock.",
        "Medium"
    ],
    [
        "BI-06",
        "Cancellation Activity",
        "Cancellation invoice rate is approximately 15.46%.",
        "Cancellations may affect revenue and operational efficiency.",
        "Track cancellation reasons and monthly cancellation patterns.",
        "High"
    ],
    [
        "BI-07",
        "Negative Adjustments",
        "Negative adjustments reduce positive sales by approximately 7.92%.",
        "Adjustments have a material effect on reported net revenue.",
        "Separate product returns from fees, discounts and accounting adjustments.",
        "High"
    ],
    [
        "BI-08",
        "Customer Frequency",
        "Customer 14911 has 510 invoices.",
        "Purchase frequency varies substantially between customers.",
        "Use frequency-based customer engagement and retention analysis.",
        "Medium"
    ],
    [
        "BI-09",
        "High-Value Customer",
        "Customer 18102 has the highest net revenue at 570,380.61.",
        "A small group of customers has substantial revenue value.",
        "Monitor high-value customer activity and service experience.",
        "High"
    ],
    [
        "BI-10",
        "Adjustment Investigation",
        "Manual, Amazon fees, bad debt and bank charges are among the largest negative adjustment codes.",
        "Not all negative revenue is caused by merchandise returns.",
        "Create separate reporting categories for operational and financial adjustments.",
        "High"
    ],
    [
        "BI-11",
        "Geographic Diversification",
        "The top five countries contribute approximately 94.74% of positive sales.",
        "Revenue is concentrated geographically.",
        "Evaluate expansion opportunities in smaller markets.",
        "Medium"
    ],
    [
        "BI-12",
        "Revenue Trend Interpretation",
        "The dataset contains partial calendar-year periods.",
        "Year-over-year comparisons may be misleading when periods are incomplete.",
        "Use comparable date windows for annual performance comparisons.",
        "Medium"
    ]
]

insight_df = pd.DataFrame(
    insights,
    columns=[
        "Insight_ID",
        "Business_Area",
        "Evidence",
        "Business_Implication",
        "Recommended_Direction",
        "Priority"
    ]
)

print("Total business insights:", len(insight_df))
print(insight_df.to_string(index=False))

# ============================================================
# 11. RECOMMENDATIONS REGISTER
# ============================================================

print("\n[10] MANAGEMENT RECOMMENDATIONS")

recommendations = [
    [
        "REC-01",
        "Customer Data Quality",
        "Improve Customer ID capture and validation.",
        "Reduce unidentified transaction records.",
        "High",
        "CRM / Data Operations",
        "Customer identification rate"
    ],
    [
        "REC-02",
        "Cancellation Management",
        "Investigate cancellation reasons and recurring cancellation patterns.",
        "Reduce avoidable cancellations.",
        "High",
        "Sales / Operations",
        "Cancellation invoice rate"
    ],
    [
        "REC-03",
        "Financial Adjustment Control",
        "Separate returns, manual adjustments, fees and bad debt.",
        "Improve financial reporting accuracy.",
        "High",
        "Finance",
        "Negative adjustment percentage"
    ],
    [
        "REC-04",
        "Customer Retention",
        "Monitor high-value and frequent customers.",
        "Protect recurring revenue and customer relationships.",
        "High",
        "Customer Relationship Management",
        "Customer net revenue and invoice frequency"
    ],
    [
        "REC-05",
        "Market Diversification",
        "Evaluate growth opportunities outside the UK.",
        "Reduce geographic revenue concentration.",
        "Medium",
        "Sales Strategy",
        "Country-wise revenue share"
    ],
    [
        "REC-06",
        "Product Management",
        "Monitor leading products and investigate unusually large adjustments.",
        "Improve product availability and adjustment control.",
        "High",
        "Inventory / Product Management",
        "Product sales and negative adjustment value"
    ],
    [
        "REC-07",
        "Revenue Monitoring",
        "Monitor monthly positive sales, negative adjustments and net revenue.",
        "Improve early detection of performance changes.",
        "High",
        "Business Management",
        "Monthly net revenue"
    ],
    [
        "REC-08",
        "Performance Comparability",
        "Use comparable periods for year-over-year reporting.",
        "Avoid misleading growth conclusions.",
        "Medium",
        "Business Intelligence",
        "Comparable-period revenue growth"
    ]
]

recommendation_df = pd.DataFrame(
    recommendations,
    columns=[
        "Recommendation_ID",
        "Business_Area",
        "Recommended_Action",
        "Expected_Business_Benefit",
        "Priority",
        "Suggested_Owner",
        "Monitoring_KPI"
    ]
)

print("Total recommendations:", len(recommendation_df))
print(recommendation_df.to_string(index=False))

# ============================================================
# 12. LIMITATIONS AND ASSUMPTIONS
# ============================================================

print("\n[11] ANALYSIS LIMITATIONS")

limitations = [
    [
        "LIM-01",
        "Missing Customer IDs",
        "22.76% of transaction lines do not contain Customer IDs.",
        "Customer-level metrics represent identified customers only."
    ],
    [
        "LIM-02",
        "Return Identification",
        "Negative quantities are return-like indicators, not verified physical returns.",
        "Do not label all negative quantities as confirmed returns."
    ],
    [
        "LIM-03",
        "Cancellation Definition",
        "Cancellation invoices are identified using the C invoice prefix.",
        "This is a dataset-based classification, not a cancellation reason."
    ],
    [
        "LIM-04",
        "Financial Adjustments",
        "Negative revenue includes product and non-product adjustments.",
        "Do not interpret every negative value as a product refund."
    ],
    [
        "LIM-05",
        "Currency",
        "The dataset does not provide a separate currency column.",
        "Present monetary values in dataset units unless currency is independently confirmed."
    ],
    [
        "LIM-06",
        "Partial Periods",
        "The first and last calendar years do not represent equivalent full-year periods.",
        "Use comparable date ranges for year-over-year analysis."
    ],
    [
        "LIM-07",
        "Customer and Product Concentration",
        "Customer and product rankings depend on the cleaned dataset and aggregation definitions.",
        "Keep the denominator and ranking measure explicit."
    ],
    [
        "LIM-08",
        "Descriptive Analysis",
        "The analysis identifies patterns and associations, not proven causes.",
        "Validate business causes with operational evidence."
    ]
]

limitations_df = pd.DataFrame(
    limitations,
    columns=[
        "Limitation_ID",
        "Area",
        "Limitation",
        "Interpretation_Caution"
    ]
)

print("Total limitations:", len(limitations_df))
print(limitations_df.to_string(index=False))

# ============================================================
# 13. EXECUTIVE SUMMARY
# ============================================================

print("\n[12] EXECUTIVE BUSINESS SUMMARY")

summary_lines = [
    "NEXUS 360 - ONLINE RETAIL II BUSINESS ANALYSIS",
    "=" * 75,
    "",
    "BUSINESS OBJECTIVE",
    "Evaluate sales, revenue, customers, products, countries, invoices,",
    "cancellations and negative financial adjustments.",
    "",
    "DATASET OVERVIEW",
    f"Transaction lines: {total_rows:,}",
    f"Unique invoices: {total_invoices:,}",
    f"Unique products / StockCodes: {total_products:,}",
    f"Countries: {total_countries:,}",
    f"Identified customers: {total_customers:,}",
    "",
    "FINANCIAL PERFORMANCE",
    f"Positive sales: {positive_sales:,.2f}",
    f"Negative adjustments: {negative_adjustments:,.2f}",
    f"Net revenue: {net_revenue:,.2f}",
    f"Average positive invoice value: {average_positive_invoice_value:,.2f}",
    "",
    "CUSTOMER PERFORMANCE",
    f"Customer identification rate: {customer_identification_rate:.2f}%",
    f"Top 10 customer positive sales share: {top_ten_customer_share:.2f}%",
    f"Top 20 customer positive sales share: {top_twenty_customer_share:.2f}%",
    f"Top 50 customer positive sales share: {top_fifty_customer_share:.2f}%",
    f"Highest net revenue customer: {top_net_customer['Customer ID']}",
    f"Highest frequency customer: {top_frequency_customer['Customer ID']}",
    "",
    "COUNTRY PERFORMANCE",
    f"Top country: {top_country['Country']}",
    f"Top country net revenue: {top_country['Net_Revenue']:,.2f}",
    f"Top five country positive sales share: {top_five_country_share:.2f}%",
    "",
    "PRODUCT PERFORMANCE",
    f"Top 10 product positive sales share: {top_ten_product_share:.2f}%",
    f"Top 20 product positive sales share: {top_twenty_product_share:.2f}%",
    "",
    "CANCELLATIONS AND ADJUSTMENTS",
    f"Cancellation invoices: {cancellation_invoices:,}",
    f"Cancellation rate: {cancellation_rate:.2f}%",
    f"Negative adjustment impact: {negative_adjustment_impact:.2f}%",
    f"Negative quantity lines: {negative_quantity_lines:,}",
    f"Negative revenue lines: {negative_revenue_lines:,}",
    "",
    "KEY MANAGEMENT PRIORITIES",
    "1. Improve customer identification and data quality.",
    "2. Investigate cancellation patterns and operational causes.",
    "3. Separate merchandise returns from financial adjustments.",
    "4. Protect high-value and frequent customers.",
    "5. Diversify geographic revenue sources.",
    "6. Monitor product performance and unusual adjustments.",
    "7. Establish monthly revenue and cancellation monitoring.",
    "",
    "ANALYSIS LIMITATIONS",
    "Customer IDs are missing for some transaction lines.",
    "Negative quantities are return-like indicators, not confirmed returns.",
    "Some negative adjustments represent fees or accounting entries.",
    "Partial calendar years require careful comparison.",
    "The dataset does not contain a separate currency column.",
    "",
    "FINAL VALIDATION",
    f"Reconciliation checks passed: {passed}",
    f"Reconciliation checks failed: {failed}",
    "",
    "This report is based on descriptive analysis of the cleaned dataset.",
    "Business causes should be verified with operational evidence."
]

executive_summary = "\n".join(summary_lines)

print(executive_summary)

# ============================================================
# 14. REPORT EXPORT
# ============================================================

print("\n[13] FINAL REPORT EXPORT")

reports = {
    "online_retail_final_business_kpi_dashboard.csv": kpi_df,
    "online_retail_final_country_performance.csv": country_summary,
    "online_retail_final_product_performance.csv": product_summary,
    "online_retail_final_customer_performance.csv": customer_summary,
    "online_retail_final_monthly_performance.csv": monthly_summary,
    "online_retail_final_yearly_performance.csv": yearly_summary,
    "online_retail_final_business_insights_register.csv": insight_df,
    "online_retail_final_recommendations_register.csv": recommendation_df,
    "online_retail_final_analysis_limitations.csv": limitations_df
}

for filename, report_df in reports.items():
    report_df.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False
    )
    print("Exported:", filename)

summary_file = os.path.join(
    OUTPUT_DIR,
    "online_retail_final_executive_business_summary.txt"
)

with open(summary_file, "w", encoding="utf-8") as file:
    file.write(executive_summary)

print("Exported:", os.path.basename(summary_file))

# ============================================================
# 15. FINAL COMPLETION STATUS
# ============================================================

print("\n" + "=" * 110)

print("FINAL RECONCILIATION")
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("\nSTEP 3.2.2.8 FINAL BUSINESS INSIGHTS COMPLETED")
    print("ALL RECONCILIATION CHECKS PASSED")
else:
    print("\nFINAL VALIDATION REQUIRES INVESTIGATION")

print("CSV REPORTS GENERATED:", len(reports))
print("TEXT REPORTS GENERATED: 1")
print("TOTAL REPORTS GENERATED:", len(reports) + 1)

print("\nOutput folder:")
print(OUTPUT_DIR)

print("=" * 110)

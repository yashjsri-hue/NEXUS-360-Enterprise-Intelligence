
import os
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - ENTERPRISE KPI BASELINE CALCULATION AND RECONCILIATION")
print("=" * 110)

# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_DIR = os.path.join(
    ROOT, "02_Cleaned_Data", "Final_Cleaned_Data"
)

OUTPUT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 2. LOAD DATASETS
# ============================================================

print("\n[1] DATASET LOADING")

retail = pd.read_excel(
    os.path.join(INPUT_DIR, "online_retail_II_final_cleaned.xlsx")
)

dataco = pd.read_csv(
    os.path.join(INPUT_DIR, "dataco_final_cleaned.csv"),
    low_memory=False
)

fraud = pd.read_csv(
    os.path.join(INPUT_DIR, "creditcard_final_cleaned.csv"),
    low_memory=False
)

marketing = pd.read_csv(
    os.path.join(INPUT_DIR, "bank_marketing_final_cleaned.csv"),
    sep=";",
    low_memory=False
)

datasets = {
    "Online Retail II": retail,
    "DataCo Supply Chain": dataco,
    "Credit Card Fraud": fraud,
    "Bank Marketing": marketing
}

for name, df in datasets.items():
    print(
        name,
        "| Rows:", len(df),
        "| Columns:", len(df.columns)
    )

# ============================================================
# 3. KPI STORAGE AND VALIDATION STORAGE
# ============================================================

kpi_results = []
validation_results = []

def add_kpi(
    dataset,
    domain,
    kpi_id,
    name,
    value,
    unit,
    definition
):

    kpi_results.append({
        "Dataset": dataset,
        "Domain": domain,
        "KPI_ID": kpi_id,
        "KPI_Name": name,
        "KPI_Value": value,
        "Unit": unit,
        "Calculation_Grain": definition
    })


def add_check(
    check_id,
    dataset,
    description,
    expected,
    actual,
    status,
    remarks=""
):

    validation_results.append({
        "Check_ID": check_id,
        "Dataset": dataset,
        "Check_Description": description,
        "Expected_Value": expected,
        "Actual_Value": actual,
        "Status": status,
        "Remarks": remarks
    })


def safe_percentage(numerator, denominator):

    if denominator == 0:
        return np.nan

    return numerator / denominator * 100


# ============================================================
# 4. ONLINE RETAIL II KPI CALCULATION
# ============================================================

print("\n[2] ONLINE RETAIL II KPI CALCULATION")

retail["Quantity"] = pd.to_numeric(
    retail["Quantity"], errors="coerce"
)

retail["Price"] = pd.to_numeric(
    retail["Price"], errors="coerce"
)

retail["Line_Value"] = (
    retail["Quantity"] * retail["Price"]
)

positive_sales = retail.loc[
    retail["Line_Value"] > 0,
    "Line_Value"
].sum()

negative_adjustments = retail.loc[
    retail["Line_Value"] < 0,
    "Line_Value"
].sum()

net_revenue = retail["Line_Value"].sum()

positive_units = retail.loc[
    retail["Quantity"] > 0,
    "Quantity"
].sum()

weighted_average_price = (
    positive_sales / positive_units
    if positive_units else np.nan
)

total_invoices = retail["Invoice"].nunique()

# Invoice-level net value
invoice_values = (
    retail.groupby("Invoice")["Line_Value"]
    .sum()
)

positive_invoice_values = invoice_values[
    invoice_values > 0
]

average_positive_invoice_value = (
    positive_invoice_values.mean()
    if len(positive_invoice_values) else np.nan
)

identified_lines = retail["Customer ID"].notna().sum()

customer_identification_rate = safe_percentage(
    identified_lines,
    len(retail)
)

# Invoice-level cancellation calculation
cancellation_flags = (
    retail["Is_Cancellation"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

cancellation_by_invoice = (
    cancellation_flags
    .groupby(retail["Invoice"])
    .any()
)

cancellation_invoice_count = int(
    cancellation_by_invoice.sum()
)

cancellation_rate = safe_percentage(
    cancellation_invoice_count,
    total_invoices
)

add_kpi(
    "Online Retail II", "Sales", "RET001",
    "Total Positive Sales", positive_sales,
    "Currency", "Positive transaction lines"
)

add_kpi(
    "Online Retail II", "Sales", "RET002",
    "Total Negative Adjustments", negative_adjustments,
    "Currency", "Negative transaction lines"
)

add_kpi(
    "Online Retail II", "Sales", "RET003",
    "Net Revenue", net_revenue,
    "Currency", "All transaction lines"
)

add_kpi(
    "Online Retail II", "Sales", "RET004",
    "Positive Units Sold", positive_units,
    "Units", "Positive transaction quantities"
)

add_kpi(
    "Online Retail II", "Sales", "RET005",
    "Weighted Average Selling Price", weighted_average_price,
    "Currency per unit", "Positive sales divided by positive units"
)

add_kpi(
    "Online Retail II", "Transactions", "RET006",
    "Total Unique Invoices", total_invoices,
    "Invoices", "Distinct invoice identifiers"
)

add_kpi(
    "Online Retail II", "Transactions", "RET007",
    "Average Positive Invoice Value", average_positive_invoice_value,
    "Currency per invoice", "Average of positive invoice net values"
)

add_kpi(
    "Online Retail II", "Customers", "RET008",
    "Customer Identification Rate", customer_identification_rate,
    "Percentage", "Identified transaction lines divided by all lines"
)

add_kpi(
    "Online Retail II", "Returns and Cancellations", "RET009",
    "Cancellation Invoice Rate", cancellation_rate,
    "Percentage", "Distinct cancellation invoices divided by all invoices"
)

print("Positive sales:", round(positive_sales, 2))
print("Negative adjustments:", round(negative_adjustments, 2))
print("Net revenue:", round(net_revenue, 2))
print("Positive units:", int(positive_units))
print("Weighted average selling price:", round(weighted_average_price, 4))
print("Unique invoices:", total_invoices)
print("Average positive invoice value:", round(average_positive_invoice_value, 2))
print("Customer identification rate:", round(customer_identification_rate, 4))
print("Cancellation invoice rate:", round(cancellation_rate, 4))

# Retail reconciliations
add_check(
    "RET-CHK-01", "Online Retail II",
    "Positive sales + negative adjustments = net revenue",
    positive_sales + negative_adjustments,
    net_revenue,
    "PASS" if np.isclose(
        positive_sales + negative_adjustments,
        net_revenue
    ) else "FAIL"
)

add_check(
    "RET-CHK-02", "Online Retail II",
    "Invoice aggregation reconciles to transaction line revenue",
    net_revenue,
    invoice_values.sum(),
    "PASS" if np.isclose(
        net_revenue,
        invoice_values.sum()
    ) else "FAIL"
)

add_check(
    "RET-CHK-03", "Online Retail II",
    "Positive invoice count does not exceed total invoices",
    total_invoices,
    len(positive_invoice_values),
    "PASS" if len(positive_invoice_values) <= total_invoices else "FAIL"
)

# ============================================================
# 5. DATACO SUPPLY CHAIN KPI CALCULATION
# ============================================================

print("\n[3] DATACO SUPPLY CHAIN KPI CALCULATION")

dataco["Order Item Total"] = pd.to_numeric(
    dataco["Order Item Total"], errors="coerce"
)

dataco["Order Profit Per Order"] = pd.to_numeric(
    dataco["Order Profit Per Order"], errors="coerce"
)

dataco["Days for shipping (real)"] = pd.to_numeric(
    dataco["Days for shipping (real)"], errors="coerce"
)

dataco["Days for shipment (scheduled)"] = pd.to_numeric(
    dataco["Days for shipment (scheduled)"], errors="coerce"
)

order_item_revenue = dataco["Order Item Total"].sum()

unique_orders = dataco["Order Id"].nunique()

# ------------------------------------------------------------
# ORDER-LEVEL CONSISTENCY INVESTIGATION
# ------------------------------------------------------------

order_profit_group = dataco.groupby(
    "Order Id"
)["Order Profit Per Order"]

profit_unique_counts = order_profit_group.nunique(
    dropna=False
)

consistent_profit_orders = profit_unique_counts[
    profit_unique_counts == 1
].index

inconsistent_profit_orders = profit_unique_counts[
    profit_unique_counts > 1
].index

order_profit = (
    dataco.groupby("Order Id")["Order Profit Per Order"]
    .first()
)

valid_order_profit = order_profit.loc[
    consistent_profit_orders
].dropna()

total_order_profit = valid_order_profit.sum()

# Delivery status consistency
delivery_group = dataco.groupby("Order Id")["Delivery Status"]

delivery_unique_counts = delivery_group.nunique(
    dropna=False
)

consistent_delivery_orders = delivery_unique_counts[
    delivery_unique_counts == 1
].index

inconsistent_delivery_orders = delivery_unique_counts[
    delivery_unique_counts > 1
].index

order_delivery = (
    dataco.groupby("Order Id")["Delivery Status"]
    .first()
)

valid_delivery = order_delivery.loc[
    consistent_delivery_orders
].dropna()

late_orders = int(
    valid_delivery.astype(str)
    .str.strip()
    .str.lower()
    .eq("late delivery")
    .sum()
)

late_delivery_rate = safe_percentage(
    late_orders,
    len(valid_delivery)
)

# Shipping duration consistency
actual_group = dataco.groupby("Order Id")[
    "Days for shipping (real)"
]

scheduled_group = dataco.groupby("Order Id")[
    "Days for shipment (scheduled)"
]

actual_unique_counts = actual_group.nunique(
    dropna=False
)

scheduled_unique_counts = scheduled_group.nunique(
    dropna=False
)

actual_order_days = actual_group.first()
scheduled_order_days = scheduled_group.first()

consistent_shipping_orders = (
    (actual_unique_counts == 1)
    & (scheduled_unique_counts == 1)
    & actual_order_days.notna()
    & scheduled_order_days.notna()
)

valid_actual_days = actual_order_days[
    consistent_shipping_orders
]

valid_scheduled_days = scheduled_order_days[
    consistent_shipping_orders
]

average_shipping_days = valid_actual_days.mean()

average_shipping_delay = (
    valid_actual_days - valid_scheduled_days
).mean()

add_kpi(
    "DataCo Supply Chain", "Sales", "SC001",
    "Total Order Item Revenue", order_item_revenue,
    "Dataset currency unit", "Sum of order-item totals"
)

add_kpi(
    "DataCo Supply Chain", "Orders", "SC002",
    "Total Unique Orders", unique_orders,
    "Orders", "Distinct order identifiers"
)

add_kpi(
    "DataCo Supply Chain", "Profitability", "SC003",
    "Total Order Profit", total_order_profit,
    "Dataset currency unit", "One consistent profit value per order"
)

add_kpi(
    "DataCo Supply Chain", "Delivery", "SC004",
    "Late Delivery Rate", late_delivery_rate,
    "Percentage", "Consistent order-level delivery statuses"
)

add_kpi(
    "DataCo Supply Chain", "Delivery", "SC005",
    "Average Actual Shipping Days", average_shipping_days,
    "Days", "One consistent actual shipping duration per order"
)

add_kpi(
    "DataCo Supply Chain", "Delivery", "SC006",
    "Average Shipping Delay", average_shipping_delay,
    "Days", "Order-level actual minus scheduled shipping days"
)

print("Order-item revenue:", round(order_item_revenue, 2))
print("Unique orders:", unique_orders)
print("Total order profit:", round(total_order_profit, 2))
print("Late delivery rate:", round(late_delivery_rate, 4))
print("Average actual shipping days:", round(average_shipping_days, 4))
print("Average shipping delay:", round(average_shipping_delay, 4))
print("Inconsistent profit orders:", len(inconsistent_profit_orders))
print("Inconsistent delivery orders:", len(inconsistent_delivery_orders))
print(
    "Orders with consistent shipping values:",
    int(consistent_shipping_orders.sum())
)

add_check(
    "SC-CHK-01", "DataCo Supply Chain",
    "Order-item revenue reconciles to source column sum",
    dataco["Order Item Total"].sum(),
    order_item_revenue,
    "PASS" if np.isclose(
        dataco["Order Item Total"].sum(),
        order_item_revenue,
        equal_nan=True
    ) else "FAIL"
)

add_check(
    "SC-CHK-02", "DataCo Supply Chain",
    "Profit values are consistent within each order",
    0,
    len(inconsistent_profit_orders),
    "PASS" if len(inconsistent_profit_orders) == 0 else "REVIEW",
    "Inconsistent orders excluded from total order profit"
)

add_check(
    "SC-CHK-03", "DataCo Supply Chain",
    "Delivery statuses are consistent within each order",
    0,
    len(inconsistent_delivery_orders),
    "PASS" if len(inconsistent_delivery_orders) == 0 else "REVIEW",
    "Inconsistent orders excluded from delivery-rate denominator"
)

add_check(
    "SC-CHK-04", "DataCo Supply Chain",
    "Order-level shipping values are consistent",
    0,
    int((~consistent_shipping_orders).sum()),
    "PASS" if consistent_shipping_orders.all() else "REVIEW",
    "Only orders with consistent actual and scheduled days are included"
)

# ============================================================
# 6. CREDIT CARD FRAUD KPI CALCULATION
# ============================================================

print("\n[4] CREDIT CARD FRAUD KPI CALCULATION")

fraud["Amount"] = pd.to_numeric(
    fraud["Amount"], errors="coerce"
)

fraud["Class"] = pd.to_numeric(
    fraud["Class"], errors="coerce"
)

total_transactions = len(fraud)

fraud_transactions = int(
    (fraud["Class"] == 1).sum()
)

fraud_rate = safe_percentage(
    fraud_transactions,
    total_transactions
)

total_transaction_amount = fraud["Amount"].sum()

fraud_transaction_amount = fraud.loc[
    fraud["Class"] == 1,
    "Amount"
].sum()

average_transaction_amount = (
    total_transaction_amount / total_transactions
    if total_transactions else np.nan
)

add_kpi(
    "Credit Card Fraud", "Fraud Risk", "FR001",
    "Total Transactions", total_transactions,
    "Transactions", "Transaction row count"
)

add_kpi(
    "Credit Card Fraud", "Fraud Risk", "FR002",
    "Fraudulent Transactions", fraud_transactions,
    "Transactions", "Rows where Class equals 1"
)

add_kpi(
    "Credit Card Fraud", "Fraud Risk", "FR003",
    "Fraud Transaction Rate", fraud_rate,
    "Percentage", "Fraud transactions divided by all transactions"
)

add_kpi(
    "Credit Card Fraud", "Financial Exposure", "FR004",
    "Total Transaction Amount", total_transaction_amount,
    "Dataset currency unit", "Sum of all transaction amounts"
)

add_kpi(
    "Credit Card Fraud", "Financial Exposure", "FR005",
    "Fraud Transaction Amount", fraud_transaction_amount,
    "Dataset currency unit", "Sum of amounts for fraud-labelled transactions"
)

add_kpi(
    "Credit Card Fraud", "Financial Exposure", "FR006",
    "Average Transaction Amount", average_transaction_amount,
    "Dataset currency unit per transaction", "Total amount divided by transaction count"
)

print("Total transactions:", total_transactions)
print("Fraudulent transactions:", fraud_transactions)
print("Fraud transaction rate:", round(fraud_rate, 6))
print("Total transaction amount:", round(total_transaction_amount, 2))
print("Fraud transaction amount:", round(fraud_transaction_amount, 2))
print("Average transaction amount:", round(average_transaction_amount, 4))

add_check(
    "FR-CHK-01", "Credit Card Fraud",
    "Fraud transactions do not exceed total transactions",
    f"<= {total_transactions}",
    fraud_transactions,
    "PASS" if fraud_transactions <= total_transactions else "FAIL"
)

add_check(
    "FR-CHK-02", "Credit Card Fraud",
    "Fraud rate is within 0 to 100 percent",
    "0 to 100",
    fraud_rate,
    "PASS" if 0 <= fraud_rate <= 100 else "FAIL"
)

add_check(
    "FR-CHK-03", "Credit Card Fraud",
    "Fraud amount reconciles to Class = 1 transaction amounts",
    fraud_transaction_amount,
    fraud.loc[fraud["Class"] == 1, "Amount"].sum(),
    "PASS" if np.isclose(
        fraud_transaction_amount,
        fraud.loc[fraud["Class"] == 1, "Amount"].sum()
    ) else "FAIL"
)

# ============================================================
# 7. BANK MARKETING KPI CALCULATION
# ============================================================

print("\n[5] BANK MARKETING KPI CALCULATION")

marketing["campaign"] = pd.to_numeric(
    marketing["campaign"], errors="coerce"
)

marketing["pdays"] = pd.to_numeric(
    marketing["pdays"], errors="coerce"
)

total_campaign_records = len(marketing)

successful_responses = int(
    marketing["y"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("yes")
    .sum()
)

campaign_conversion_rate = safe_percentage(
    successful_responses,
    total_campaign_records
)

average_campaign_contacts = marketing["campaign"].mean()

previous_contact = marketing["pdays"] != -1

previous_contact_count = int(
    previous_contact.sum()
)

previous_contact_coverage = safe_percentage(
    previous_contact_count,
    total_campaign_records
)

# Use known previous outcomes only.
# Unknown and nonexistent outcomes are excluded.
poutcome = (
    marketing["poutcome"]
    .astype(str)
    .str.strip()
    .str.lower()
)

known_previous_outcome = (
    previous_contact
    & marketing["poutcome"].notna()
    & ~poutcome.isin(["unknown", "nonexistent", "nan", ""])
)

successful_previous_outcomes = int(
    (known_previous_outcome & (poutcome == "success")).sum()
)

known_previous_outcome_count = int(
    known_previous_outcome.sum()
)

previous_campaign_success_rate = safe_percentage(
    successful_previous_outcomes,
    known_previous_outcome_count
)

add_kpi(
    "Bank Marketing", "Campaign Performance", "MKT001",
    "Total Campaign Records", total_campaign_records,
    "Records", "Count of campaign records; unique customers not verified"
)

add_kpi(
    "Bank Marketing", "Campaign Performance", "MKT002",
    "Successful Campaign Responses", successful_responses,
    "Records", "Records where y equals yes"
)

add_kpi(
    "Bank Marketing", "Campaign Performance", "MKT003",
    "Campaign Conversion Rate", campaign_conversion_rate,
    "Percentage", "Positive response records divided by all records"
)

add_kpi(
    "Bank Marketing", "Campaign Performance", "MKT004",
    "Average Current Campaign Contacts", average_campaign_contacts,
    "Contacts per record", "Average campaign contact count"
)

add_kpi(
    "Bank Marketing", "Customer Response", "MKT005",
    "Previous Campaign Contact Coverage", previous_contact_coverage,
    "Percentage", "Records with pdays not equal to -1"
)

add_kpi(
    "Bank Marketing", "Customer Response", "MKT006",
    "Previous Campaign Success Rate", previous_campaign_success_rate,
    "Percentage", "Success among records with known previous outcomes"
)

print("Total campaign records:", total_campaign_records)
print("Successful responses:", successful_responses)
print("Campaign conversion rate:", round(campaign_conversion_rate, 4))
print("Average current campaign contacts:", round(average_campaign_contacts, 4))
print("Previous contact coverage:", round(previous_contact_coverage, 4))
print("Known previous outcomes:", known_previous_outcome_count)
print("Successful previous outcomes:", successful_previous_outcomes)
print("Previous campaign success rate:", round(previous_campaign_success_rate, 4))

add_check(
    "MKT-CHK-01", "Bank Marketing",
    "Successful responses do not exceed campaign records",
    f"<= {total_campaign_records}",
    successful_responses,
    "PASS" if successful_responses <= total_campaign_records else "FAIL"
)

add_check(
    "MKT-CHK-02", "Bank Marketing",
    "Campaign conversion rate is within 0 to 100 percent",
    "0 to 100",
    campaign_conversion_rate,
    "PASS" if 0 <= campaign_conversion_rate <= 100 else "FAIL"
)

add_check(
    "MKT-CHK-03", "Bank Marketing",
    "Previous successful outcomes do not exceed known outcomes",
    f"<= {known_previous_outcome_count}",
    successful_previous_outcomes,
    "PASS" if successful_previous_outcomes <= known_previous_outcome_count else "FAIL"
)

# ============================================================
# 8. FINAL KPI BASELINE
# ============================================================

print("\n[6] ENTERPRISE KPI BASELINE SUMMARY")

kpi_df = pd.DataFrame(kpi_results)

print("Total calculated KPIs:", len(kpi_df))

print("\nKPIs by dataset:")
print(
    kpi_df.groupby("Dataset").size().to_string()
)

print("\nKPI VALUES:")
print(
    kpi_df[
        ["Dataset", "KPI_ID", "KPI_Name", "KPI_Value", "Unit"]
    ].to_string(index=False)
)

# ============================================================
# 9. RECONCILIATION SUMMARY
# ============================================================

print("\n[7] RECONCILIATION SUMMARY")

validation_df = pd.DataFrame(validation_results)

print(validation_df.to_string(index=False))

passed = int(
    (validation_df["Status"] == "PASS").sum()
)

failed = int(
    (validation_df["Status"] == "FAIL").sum()
)

review = int(
    (validation_df["Status"] == "REVIEW").sum()
)

print("\nPassed:", passed)
print("Failed:", failed)
print("Review required:", review)
print("Total checks:", len(validation_df))

# ============================================================
# 10. DATASET-SPECIFIC DIAGNOSTIC REPORT
# ============================================================

print("\n[8] DATASET-SPECIFIC DIAGNOSTICS")

diagnostics = pd.DataFrame([
    {
        "Dataset": "Online Retail II",
        "Diagnostic": "Total transaction lines",
        "Value": len(retail)
    },
    {
        "Dataset": "Online Retail II",
        "Diagnostic": "Missing Customer IDs",
        "Value": int(retail["Customer ID"].isna().sum())
    },
    {
        "Dataset": "DataCo Supply Chain",
        "Diagnostic": "Inconsistent profit orders",
        "Value": len(inconsistent_profit_orders)
    },
    {
        "Dataset": "DataCo Supply Chain",
        "Diagnostic": "Inconsistent delivery orders",
        "Value": len(inconsistent_delivery_orders)
    },
    {
        "Dataset": "DataCo Supply Chain",
        "Diagnostic": "Orders excluded from shipping average",
        "Value": int((~consistent_shipping_orders).sum())
    },
    {
        "Dataset": "Credit Card Fraud",
        "Diagnostic": "Fraud class values",
        "Value": fraud["Class"].nunique()
    },
    {
        "Dataset": "Bank Marketing",
        "Diagnostic": "Previous outcome categories",
        "Value": ", ".join(
            sorted(marketing["poutcome"].dropna().astype(str).unique())
        )
    }
])

print(diagnostics.to_string(index=False))

# ============================================================
# 11. REPORT EXPORT
# ============================================================

print("\n[9] REPORT EXPORT")

reports = {
    "nexus_enterprise_kpi_baseline.csv": kpi_df,

    "nexus_enterprise_kpi_reconciliation.csv": validation_df,

    "nexus_enterprise_kpi_diagnostics.csv": diagnostics
}

for filename, report in reports.items():

    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

# ============================================================
# 12. COMPLETION STATUS
# ============================================================

print("\n" + "=" * 110)

print("ENTERPRISE KPI BASELINE CALCULATION COMPLETED")

print("Total KPIs calculated:", len(kpi_df))
print("Reconciliation checks:", len(validation_df))
print("Passed:", passed)
print("Failed:", failed)
print("Review required:", review)

if failed == 0 and review == 0 and len(kpi_df) == 27:
    print("STATUS: ALL KPI CALCULATIONS AND CHECKS PASSED")

elif failed == 0:
    print("STATUS: CALCULATIONS COMPLETED - REVIEW ITEMS REQUIRE INVESTIGATION")

else:
    print("STATUS: VALIDATION FAILURES REQUIRE INVESTIGATION")

print("\nOutput folder:")
print(OUTPUT_DIR)

print("=" * 110)

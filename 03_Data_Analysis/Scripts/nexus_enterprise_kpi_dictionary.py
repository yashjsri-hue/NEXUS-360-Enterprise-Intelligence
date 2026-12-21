
import os
import pandas as pd

print("=" * 110)
print("NEXUS 360 - ENTERPRISE KPI DICTIONARY AND CALCULATION FRAMEWORK")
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
# 2. ENTERPRISE KPI DICTIONARY
# ============================================================

kpis = [

    # --------------------------------------------------------
    # A. ONLINE RETAIL II
    # --------------------------------------------------------

    {
        "Dataset": "Online Retail II",
        "Domain": "Sales",
        "KPI_ID": "RET001",
        "KPI_Name": "Total Positive Sales",
        "Business_Objective": "Measure gross positive sales performance",
        "Formula": "SUM(Quantity * Price) where Quantity * Price > 0",
        "Numerator": "Sum of positive transaction line values",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Sum positive line values",
        "Unit": "Currency",
        "Interpretation": "Higher value indicates greater positive sales",
        "Caveat": "Excludes negative adjustments and zero-value lines"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Sales",
        "KPI_ID": "RET002",
        "KPI_Name": "Total Negative Adjustments",
        "Business_Objective": "Measure negative financial adjustments",
        "Formula": "SUM(Quantity * Price) where Quantity * Price < 0",
        "Numerator": "Sum of negative transaction line values",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Sum negative line values",
        "Unit": "Currency",
        "Interpretation": "More negative value indicates greater adjustment impact",
        "Caveat": "Negative values do not all represent physical product returns"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Sales",
        "KPI_ID": "RET003",
        "KPI_Name": "Net Revenue",
        "Business_Objective": "Measure revenue after negative adjustments",
        "Formula": "SUM(Quantity * Price)",
        "Numerator": "Positive sales plus negative adjustments",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Sum all line values",
        "Unit": "Currency",
        "Interpretation": "Overall net transaction value",
        "Caveat": "Preserve negative and zero-value transaction lines"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Sales",
        "KPI_ID": "RET004",
        "KPI_Name": "Positive Units Sold",
        "Business_Objective": "Measure positive sales volume",
        "Formula": "SUM(Quantity) where Quantity > 0",
        "Numerator": "Total positive quantity",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Sum positive quantities",
        "Unit": "Units",
        "Interpretation": "Total quantity sold through positive lines",
        "Caveat": "Does not subtract returned or negative quantities"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Sales",
        "KPI_ID": "RET005",
        "KPI_Name": "Weighted Average Selling Price",
        "Business_Objective": "Measure average realized positive unit price",
        "Formula": "Positive Sales / Positive Units Sold",
        "Numerator": "Total positive sales",
        "Denominator": "Total positive quantity",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Ratio of summed values",
        "Unit": "Currency per unit",
        "Interpretation": "Weighted average price per positive unit sold",
        "Caveat": "Not the simple average of individual Price values"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Transactions",
        "KPI_ID": "RET006",
        "KPI_Name": "Total Unique Invoices",
        "Business_Objective": "Measure transaction volume",
        "Formula": "COUNT DISTINCT Invoice",
        "Numerator": "Unique invoice identifiers",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Invoice",
        "Aggregation_Rule": "Distinct count",
        "Unit": "Invoices",
        "Interpretation": "Number of unique invoices",
        "Caveat": "Invoice count is not equivalent to transaction-line count"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Transactions",
        "KPI_ID": "RET007",
        "KPI_Name": "Average Positive Invoice Value",
        "Business_Objective": "Measure average value of positive invoices",
        "Formula": "Average invoice net value where invoice net value > 0",
        "Numerator": "Sum of positive invoice net values",
        "Denominator": "Count of positive-value invoices",
        "Measurement_Grain": "Invoice",
        "Aggregation_Rule": "Aggregate lines to invoice before averaging",
        "Unit": "Currency per invoice",
        "Interpretation": "Average net value of positive invoices",
        "Caveat": "Do not average transaction-line values"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Customers",
        "KPI_ID": "RET008",
        "KPI_Name": "Customer Identification Rate",
        "Business_Objective": "Measure customer identification coverage",
        "Formula": "Transaction lines with Customer ID / All transaction lines * 100",
        "Numerator": "Lines with non-missing Customer ID",
        "Denominator": "All transaction lines",
        "Measurement_Grain": "Transaction line",
        "Aggregation_Rule": "Count non-missing IDs divided by row count",
        "Unit": "Percentage",
        "Interpretation": "Higher rate indicates better customer identification coverage",
        "Caveat": "This is line-level coverage, not unique customer coverage"
    },

    {
        "Dataset": "Online Retail II",
        "Domain": "Returns and Cancellations",
        "KPI_ID": "RET009",
        "KPI_Name": "Cancellation Invoice Rate",
        "Business_Objective": "Measure invoice-level cancellation frequency",
        "Formula": "Distinct cancellation invoices / Total distinct invoices * 100",
        "Numerator": "Unique invoices identified as cancellations",
        "Denominator": "All unique invoices",
        "Measurement_Grain": "Invoice",
        "Aggregation_Rule": "Distinct invoice counts",
        "Unit": "Percentage",
        "Interpretation": "Higher rate indicates more cancellation activity",
        "Caveat": "Do not substitute negative-adjustment invoice count"
    },

    # --------------------------------------------------------
    # B. DATACO SUPPLY CHAIN
    # --------------------------------------------------------

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Sales",
        "KPI_ID": "SC001",
        "KPI_Name": "Total Order Item Revenue",
        "Business_Objective": "Measure order-item sales value",
        "Formula": "SUM(Order Item Total)",
        "Numerator": "Sum of order-item total values",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Order item",
        "Aggregation_Rule": "Sum at order-item level",
        "Unit": "Currency",
        "Interpretation": "Total recorded order-item value",
        "Caveat": "Do not add repeated order-level measures to this metric"
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Orders",
        "KPI_ID": "SC002",
        "KPI_Name": "Total Unique Orders",
        "Business_Objective": "Measure order volume",
        "Formula": "COUNT DISTINCT Order Id",
        "Numerator": "Unique order identifiers",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Order",
        "Aggregation_Rule": "Distinct count",
        "Unit": "Orders",
        "Interpretation": "Number of unique customer orders",
        "Caveat": "One order may contain multiple order items"
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Profitability",
        "KPI_ID": "SC003",
        "KPI_Name": "Total Order Profit",
        "Business_Objective": "Measure recorded order-level profit",
        "Formula": "SUM(Order Profit Per Order after deduplicating by Order Id)",
        "Numerator": "One validated profit value per unique order",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Order",
        "Aggregation_Rule": "Deduplicate at Order Id before summing",
        "Unit": "Currency",
        "Interpretation": "Total recorded profit across unique orders",
        "Caveat": "Never sum the repeated order-level value directly across order-item rows"
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Delivery",
        "KPI_ID": "SC004",
        "KPI_Name": "Late Delivery Rate",
        "Business_Objective": "Measure actual late delivery frequency",
        "Formula": "Late delivery orders / Orders with valid delivery status * 100",
        "Numerator": "Distinct orders with Delivery Status = Late delivery",
        "Denominator": "Distinct orders with a valid delivery status",
        "Measurement_Grain": "Order",
        "Aggregation_Rule": "Deduplicate by Order Id before calculating",
        "Unit": "Percentage",
        "Interpretation": "Higher rate indicates poorer delivery performance",
        "Caveat": "Validate status consistency across items belonging to the same order"
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Delivery",
        "KPI_ID": "SC005",
        "KPI_Name": "Average Actual Shipping Days",
        "Business_Objective": "Measure actual shipping duration",
        "Formula": "AVERAGE(Days for shipping (real))",
        "Numerator": "Sum of actual shipping days",
        "Denominator": "Valid shipping-duration observations",
        "Measurement_Grain": "Order item record",
        "Aggregation_Rule": "Average valid observations; check order-level consistency",
        "Unit": "Days",
        "Interpretation": "Average recorded shipping duration",
        "Caveat": "Repeated order records may affect weighting"
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Domain": "Delivery",
        "KPI_ID": "SC006",
        "KPI_Name": "Average Shipping Delay",
        "Business_Objective": "Measure deviation from scheduled shipping duration",
        "Formula": "AVERAGE(Actual Shipping Days - Scheduled Shipping Days)",
        "Numerator": "Sum of actual minus scheduled days",
        "Denominator": "Valid shipping-duration observations",
        "Measurement_Grain": "Order item record",
        "Aggregation_Rule": "Calculate row-level difference, then average",
        "Unit": "Days",
        "Interpretation": "Positive indicates slower than scheduled; negative indicates faster",
        "Caveat": "Check whether values are consistent across order items"
    },

    # --------------------------------------------------------
    # C. CREDIT CARD FRAUD
    # --------------------------------------------------------

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Fraud Risk",
        "KPI_ID": "FR001",
        "KPI_Name": "Total Transactions",
        "Business_Objective": "Measure transaction volume",
        "Formula": "COUNT(transaction rows)",
        "Numerator": "All transaction records",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Row count",
        "Unit": "Transactions",
        "Interpretation": "Total number of recorded transactions",
        "Caveat": "Each row represents one transaction"
    },

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Fraud Risk",
        "KPI_ID": "FR002",
        "KPI_Name": "Fraudulent Transactions",
        "Business_Objective": "Measure detected fraud transaction count",
        "Formula": "COUNT rows where Class = 1",
        "Numerator": "Transactions labelled as fraud",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Count Class = 1",
        "Unit": "Transactions",
        "Interpretation": "Number of fraud-labelled transactions",
        "Caveat": "Class is the dataset's existing label, not a new model prediction"
    },

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Fraud Risk",
        "KPI_ID": "FR003",
        "KPI_Name": "Fraud Transaction Rate",
        "Business_Objective": "Measure fraud prevalence",
        "Formula": "Fraud transactions / Total transactions * 100",
        "Numerator": "Count where Class = 1",
        "Denominator": "Total transaction count",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Count ratio",
        "Unit": "Percentage",
        "Interpretation": "Share of transactions labelled as fraud",
        "Caveat": "Not equivalent to fraud loss rate"
    },

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Financial Exposure",
        "KPI_ID": "FR004",
        "KPI_Name": "Total Transaction Amount",
        "Business_Objective": "Measure recorded transaction value",
        "Formula": "SUM(Amount)",
        "Numerator": "Sum of transaction amounts",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Sum all transaction amounts",
        "Unit": "Dataset currency unit",
        "Interpretation": "Total value represented by recorded transactions",
        "Caveat": "Currency denomination is not established by the anonymized dataset"
    },

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Financial Exposure",
        "KPI_ID": "FR005",
        "KPI_Name": "Fraud Transaction Amount",
        "Business_Objective": "Measure transaction value associated with fraud labels",
        "Formula": "SUM(Amount) where Class = 1",
        "Numerator": "Amount of fraud-labelled transactions",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Sum Amount for Class = 1",
        "Unit": "Dataset currency unit",
        "Interpretation": "Recorded amount associated with fraud-labelled transactions",
        "Caveat": "Not necessarily confirmed financial loss or recovered loss"
    },

    {
        "Dataset": "Credit Card Fraud",
        "Domain": "Financial Exposure",
        "KPI_ID": "FR006",
        "KPI_Name": "Average Transaction Amount",
        "Business_Objective": "Measure average transaction size",
        "Formula": "SUM(Amount) / COUNT(transactions)",
        "Numerator": "Total transaction amount",
        "Denominator": "Transaction count",
        "Measurement_Grain": "Transaction",
        "Aggregation_Rule": "Ratio of sum to count",
        "Unit": "Dataset currency unit per transaction",
        "Interpretation": "Average recorded transaction amount",
        "Caveat": "Can be influenced by extreme transaction amounts"
    },

    # --------------------------------------------------------
    # D. BANK MARKETING
    # --------------------------------------------------------

    {
        "Dataset": "Bank Marketing",
        "Domain": "Campaign Performance",
        "KPI_ID": "MKT001",
        "KPI_Name": "Total Contacted Customers",
        "Business_Objective": "Measure campaign record volume",
        "Formula": "COUNT(customer records)",
        "Numerator": "All campaign records",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Row count",
        "Unit": "Records",
        "Interpretation": "Number of campaign customer records",
        "Caveat": "Do not assume multiple rows represent unique people without an identifier"
    },

    {
        "Dataset": "Bank Marketing",
        "Domain": "Campaign Performance",
        "KPI_ID": "MKT002",
        "KPI_Name": "Successful Campaign Responses",
        "Business_Objective": "Measure positive campaign outcomes",
        "Formula": "COUNT rows where y = yes",
        "Numerator": "Records with y = yes",
        "Denominator": "Not applicable",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Count positive responses",
        "Unit": "Records",
        "Interpretation": "Number of recorded positive responses",
        "Caveat": "Represents recorded subscription outcome"
    },

    {
        "Dataset": "Bank Marketing",
        "Domain": "Campaign Performance",
        "KPI_ID": "MKT003",
        "KPI_Name": "Campaign Conversion Rate",
        "Business_Objective": "Measure positive campaign response share",
        "Formula": "Records with y = yes / All campaign records * 100",
        "Numerator": "Positive response records",
        "Denominator": "All campaign records",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Count ratio",
        "Unit": "Percentage",
        "Interpretation": "Share of records resulting in a positive response",
        "Caveat": "Does not establish causal campaign effectiveness"
    },

    {
        "Dataset": "Bank Marketing",
        "Domain": "Campaign Performance",
        "KPI_ID": "MKT004",
        "KPI_Name": "Average Current Campaign Contacts",
        "Business_Objective": "Measure contact frequency during current campaign",
        "Formula": "AVERAGE(campaign)",
        "Numerator": "Sum of current campaign contact counts",
        "Denominator": "Campaign record count",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Arithmetic average",
        "Unit": "Contacts per record",
        "Interpretation": "Average number of contacts during the current campaign",
        "Caveat": "campaign is not the total number of contacts across all campaigns"
    },

    {
        "Dataset": "Bank Marketing",
        "Domain": "Customer Response",
        "KPI_ID": "MKT005",
        "KPI_Name": "Previous Campaign Contact Coverage",
        "Business_Objective": "Measure records with previous campaign contact",
        "Formula": "Records with pdays != -1 / Total records * 100",
        "Numerator": "Records with evidence of a previous contact",
        "Denominator": "All campaign records",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Count ratio",
        "Unit": "Percentage",
        "Interpretation": "Share of records with previous contact history",
        "Caveat": "pdays = -1 indicates no previously recorded contact"
    },

    {
        "Dataset": "Bank Marketing",
        "Domain": "Customer Response",
        "KPI_ID": "MKT006",
        "KPI_Name": "Previous Campaign Success Rate",
        "Business_Objective": "Measure positive outcomes among records with known previous outcome",
        "Formula": "Previous outcomes marked success / Records with valid previous outcome * 100",
        "Numerator": "Records with poutcome = success",
        "Denominator": "Records with a valid previous campaign outcome",
        "Measurement_Grain": "Customer campaign record",
        "Aggregation_Rule": "Count ratio excluding unknown outcomes",
        "Unit": "Percentage",
        "Interpretation": "Share of known previous outcomes marked successful",
        "Caveat": "Do not treat unknown or nonexistent previous outcomes as failures"
    }
]

kpi_df = pd.DataFrame(kpis)

# ============================================================
# 3. SOURCE COLUMN AVAILABILITY VALIDATION
# ============================================================

print("\n[1] SOURCE COLUMN AVAILABILITY VALIDATION")

source_files = {
    "Online Retail II": "online_retail_II_final_cleaned.xlsx",
    "DataCo Supply Chain": "dataco_final_cleaned.csv",
    "Credit Card Fraud": "creditcard_final_cleaned.csv",
    "Bank Marketing": "bank_marketing_final_cleaned.csv"
}

source_columns = {}

for dataset, filename in source_files.items():

    path = os.path.join(INPUT_DIR, filename)

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    if filename.endswith(".xlsx"):
        df = pd.read_excel(path, nrows=5)

    else:
        delimiter = ";" if dataset == "Bank Marketing" else ","

        df = pd.read_csv(
            path,
            sep=delimiter,
            nrows=5
        )

    source_columns[dataset] = set(df.columns)

    print(
        dataset,
        "| Columns detected:",
        len(df.columns)
    )

# ============================================================
# 4. KPI DATASET VALIDATION
# ============================================================

print("\n[2] KPI FRAMEWORK SUMMARY")

print("Total KPIs:", len(kpi_df))

print("\nKPIs by dataset:")
print(
    kpi_df.groupby("Dataset").size().to_string()
)

print("\nKPIs by domain:")
print(
    kpi_df.groupby("Domain").size().to_string()
)

# ============================================================
# 5. KPI GOVERNANCE AND STANDARDIZATION RULES
# ============================================================

rules = [

    ["STD001", "Metric naming",
     "Use clear and consistent business KPI names."],

    ["STD002", "Calculation definition",
     "Document numerator, denominator and calculation formula."],

    ["STD003", "Aggregation grain",
     "Declare whether a KPI is transaction, order, order-item, customer or campaign-level."],

    ["STD004", "Distinct counting",
     "Use distinct identifiers for invoice and order counts."],

    ["STD005", "Financial aggregation",
     "Do not sum repeated order-level financial measures across order-item records."],

    ["STD006", "Percentage calculation",
     "Calculate percentages using clearly defined numerator and denominator populations."],

    ["STD007", "Missing values",
     "Document missing-value exclusions and their impact on denominators."],

    ["STD008", "Negative values",
     "Preserve valid negative financial adjustments where relevant."],

    ["STD009", "Fraud classification",
     "Use the supplied Class label and distinguish observed labels from model predictions."],

    ["STD010", "Campaign outcomes",
     "Treat y = yes as a recorded response, not proof of causal campaign impact."],

    ["STD011", "Unit standardization",
     "Record currency, days, units, records and percentages explicitly."],

    ["STD012", "Cross-dataset comparison",
     "Do not compare raw KPI magnitudes when business definitions or units differ."],

    ["STD013", "Time-based analysis",
     "Document date coverage and partial periods before comparing trends."],

    ["STD014", "Reproducibility",
     "Store formulas and calculation logic in documented scripts and reports."]
]

rules_df = pd.DataFrame(
    rules,
    columns=[
        "Rule_ID",
        "Standardization_Category",
        "Standardization_Rule"
    ]
)

# ============================================================
# 6. KPI SOURCE VALIDATION
# ============================================================

print("\n[3] KPI SOURCE VALIDATION")

# Explicit source-column requirements for every KPI.
required_columns = {

    "RET001": ["Quantity", "Price"],
    "RET002": ["Quantity", "Price"],
    "RET003": ["Quantity", "Price"],
    "RET004": ["Quantity"],
    "RET005": ["Quantity", "Price"],
    "RET006": ["Invoice"],
    "RET007": ["Invoice", "Quantity", "Price"],
    "RET008": ["Customer ID"],
    "RET009": ["Invoice", "Is_Cancellation"],

    "SC001": ["Order Item Total"],
    "SC002": ["Order Id"],
    "SC003": ["Order Id", "Order Profit Per Order"],
    "SC004": ["Order Id", "Delivery Status"],
    "SC005": ["Days for shipping (real)"],
    "SC006": [
        "Days for shipping (real)",
        "Days for shipment (scheduled)"
    ],

    "FR001": ["Amount"],
    "FR002": ["Class"],
    "FR003": ["Class"],
    "FR004": ["Amount"],
    "FR005": ["Amount", "Class"],
    "FR006": ["Amount"],

    "MKT001": ["age"],
    "MKT002": ["y"],
    "MKT003": ["y"],
    "MKT004": ["campaign"],
    "MKT005": ["pdays"],
    "MKT006": ["poutcome"]
}

validation_results = []

for _, row in kpi_df.iterrows():

    dataset = row["Dataset"]
    kpi_id = row["KPI_ID"]

    required = required_columns[kpi_id]

    available = source_columns[dataset]

    missing = [
        col for col in required
        if col not in available
    ]

    status = "PASS" if not missing else "FAIL"

    validation_results.append({
        "KPI_ID": kpi_id,
        "Dataset": dataset,
        "KPI_Name": row["KPI_Name"],
        "Required_Columns": ", ".join(required),
        "Missing_Columns": ", ".join(missing),
        "Validation_Status": status
    })

    print(
        kpi_id,
        "|",
        row["KPI_Name"],
        "|",
        status
    )

validation_df = pd.DataFrame(validation_results)

# ============================================================
# 7. FINAL VALIDATION
# ============================================================

print("\n[4] FINAL KPI FRAMEWORK VALIDATION")

total_kpis = len(validation_df)

passed = (
    validation_df["Validation_Status"] == "PASS"
).sum()

failed = total_kpis - passed

print("Total KPIs:", total_kpis)
print("Passed:", passed)
print("Failed:", failed)

print(
    "Validation rate:",
    round(passed / total_kpis * 100, 2),
    "%"
)

# ============================================================
# 8. REPORT EXPORT
# ============================================================

print("\n[5] REPORT EXPORT")

reports = {
    "nexus_enterprise_kpi_dictionary.csv": kpi_df,

    "nexus_kpi_source_column_validation.csv": validation_df,

    "nexus_kpi_standardization_rules.csv": rules_df
}

for filename, report in reports.items():

    path = os.path.join(OUTPUT_DIR, filename)

    report.to_csv(
        path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

# ============================================================
# 9. COMPLETION STATUS
# ============================================================

print("\n" + "=" * 110)

if failed == 0:

    print("ENTERPRISE KPI DICTIONARY COMPLETED SUCCESSFULLY")
    print("All KPI source-column validations passed.")

else:

    print("WARNING: SOME KPI SOURCE-COLUMN VALIDATIONS FAILED.")
    print("Review the validation report before proceeding.")

print("Datasets covered:", len(source_files))
print("Total KPIs defined:", total_kpis)
print("Standardization rules:", len(rules_df))
print("Reports generated:", len(reports))

print("\nOutput folder:")
print(OUTPUT_DIR)

print("=" * 110)

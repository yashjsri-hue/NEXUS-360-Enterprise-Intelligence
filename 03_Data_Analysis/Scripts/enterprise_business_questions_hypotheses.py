
import os
import pandas as pd

# ============================================================
# NEXUS 360 - BUSINESS QUESTIONS AND HYPOTHESIS FORMULATION
# STEP 3.1.3
# ============================================================

BASE_PATH = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

OUTPUT_PATH = os.path.join(
    BASE_PATH,
    "03_Data_Analysis",
    "Planning_Reports"
)

os.makedirs(OUTPUT_PATH, exist_ok=True)

# ------------------------------------------------------------
# 1. BUSINESS QUESTIONS AND HYPOTHESES
# ------------------------------------------------------------

records = [

# ONLINE RETAIL II
("OR01", "Online Retail II", "BO01",
 "Which products generate the highest revenue?",
 "A small group of products contributes a large share of total revenue.",
 "Revenue by product; product revenue contribution (%)",
 "StockCode, Description, Quantity, Price",
 "Product-level aggregation and Pareto analysis"),

("OR02", "Online Retail II", "BO01",
 "Which products have the weakest sales performance?",
 "Some products consistently contribute very little revenue.",
 "Revenue by product; quantity sold",
 "StockCode, Description, Quantity, Price",
 "Product ranking and contribution analysis"),

("OR03", "Online Retail II", "BO01",
 "How does revenue change over time?",
 "Revenue varies by month and season.",
 "Monthly revenue; month-over-month growth (%)",
 "InvoiceDate, Quantity, Price",
 "Monthly time-series analysis"),

("OR04", "Online Retail II", "BO01",
 "Which countries contribute most to revenue?",
 "A small number of countries account for a substantial share of revenue.",
 "Revenue by country; country revenue share (%)",
 "Country, Quantity, Price",
 "Geographic aggregation and ranking"),

("OR05", "Online Retail II", "BO03",
 "How concentrated is customer spending?",
 "A relatively small group of identified customers contributes a large share of revenue.",
 "Customer revenue; customer revenue contribution (%)",
 "Customer ID, Quantity, Price",
 "Customer-level aggregation and Pareto analysis"),

("OR06", "Online Retail II", "BO03",
 "How frequently do identified customers purchase?",
 "Repeat customers contribute meaningfully to overall revenue.",
 "Unique invoices per customer; repeat-customer rate (%)",
 "Customer ID, Invoice",
 "Purchase-frequency and repeat-customer analysis"),

("OR07", "Online Retail II", "BO01",
 "How significant are cancellations and returns?",
 "Cancellation and return activity affects the net sales picture.",
 "Cancellation count; negative-quantity records; gross and net sales",
 "Invoice, Quantity, Price",
 "Cancellation and return analysis; revenue reconciliation"),

# DATACO SUPPLY CHAIN
("DC01", "DataCo Supply Chain", "BO01",
 "Which product categories generate the most sales?",
 "Sales contribution differs substantially across product categories.",
 "Sales by category; category sales share (%)",
 "Category Name, Sales",
 "Category-level aggregation and ranking"),

("DC02", "DataCo Supply Chain", "BO02",
 "Which categories or products have weak profitability?",
 "High sales do not necessarily translate into high profit.",
 "Profit by category; profit margin (%)",
 "Category Name, Product Name, Sales, Order Profit Per Order",
 "Profitability analysis and margin comparison"),

("DC03", "DataCo Supply Chain", "BO01",
 "Which regions generate the most revenue?",
 "Revenue is concentrated in selected geographic regions.",
 "Sales by region; regional sales share (%)",
 "Order Region, Sales",
 "Regional aggregation and ranking"),

("DC04", "DataCo Supply Chain", "BO04",
 "Which shipping modes have the best delivery performance?",
 "Delivery performance varies by shipping mode.",
 "Average actual shipping days; late-delivery rate (%)",
 "Shipping Mode, Days for shipping (real), Late_delivery_risk",
 "Shipping-mode comparison"),

("DC05", "DataCo Supply Chain", "BO04",
 "Which regions experience delivery delays?",
 "Delivery delays are concentrated in particular regions or operational segments.",
 "Late-delivery rate by region; average shipping days",
 "Order Region, Delivery Status, Late_delivery_risk, Days for shipping (real)",
 "Regional delivery-risk analysis"),

("DC06", "DataCo Supply Chain", "BO02",
 "Are late deliveries associated with lower profitability?",
 "Late deliveries may be associated with weaker profit performance.",
 "Average profit for late and non-late orders; profit difference",
 "Late_delivery_risk, Order Profit Per Order",
 "Group comparison and association analysis"),

("DC07", "DataCo Supply Chain", "BO04",
 "Which order segments have the highest operational risk?",
 "Certain combinations of shipping mode, order status and region show elevated risk.",
 "Late-delivery rate by shipping mode, region and order status",
 "Shipping Mode, Order Region, Order Status, Late_delivery_risk",
 "Segment analysis and risk comparison"),

("DC08", "DataCo Supply Chain", "BO07",
 "Which operational improvements could produce the greatest improvement in supply-chain performance?",
 "Targeting high-delay and low-profit operational segments may improve overall supply-chain performance.",
 "Late-delivery rate; average profit; shipping cost; operational improvement potential",
 "Late_delivery_risk, Order Profit Per Order, Shipping Mode, Order Region",
 "Scenario analysis and decision optimization"),

# CREDIT CARD FRAUD
("CC01", "Credit Card Fraud", "BO06",
 "What proportion of transactions are fraudulent?",
 "Fraud represents a very small proportion of all transactions.",
 "Fraud count; fraud percentage",
 "Class",
 "Class distribution and imbalance analysis"),

("CC02", "Credit Card Fraud", "BO06",
 "Do fraudulent transactions differ in transaction amount?",
 "Fraud and legitimate transactions may have different amount distributions.",
 "Mean, median and distribution of Amount by Class",
 "Amount, Class",
 "Distribution comparison and statistical testing"),

("CC03", "Credit Card Fraud", "BO06",
 "Do fraudulent transactions show different time patterns?",
 "Fraud occurrence may vary across elapsed transaction-time intervals.",
 "Fraud count and rate by time interval",
 "Time, Class",
 "Time-bucket analysis"),

("CC04", "Credit Card Fraud", "BO06",
 "Which transaction characteristics help distinguish fraud?",
 "Some PCA-transformed features contain useful discriminatory information.",
 "Feature distributions; feature importance; model metrics",
 "V1-V28, Amount, Class",
 "Exploratory analysis and model-based feature assessment"),

("CC05", "Credit Card Fraud", "BO06",
 "Can machine learning identify suspicious transactions?",
 "A validated classification model can identify fraud better than a naive baseline.",
 "Precision, recall, F1-score, PR-AUC",
 "V1-V28, Time, Amount, Class",
 "Imbalance-aware classification and model validation"),

("CC06", "Credit Card Fraud", "BO06",
 "What is the trade-off between fraud detection and false alerts?",
 "Improving fraud recall may increase false positives.",
 "Recall, precision, false-positive rate, confusion matrix",
 "Class and model predictions",
 "Classification-threshold analysis"),

# BANK MARKETING
("BM01", "Bank Marketing", "BO05",
 "What is the overall campaign subscription rate?",
 "Positive subscription responses represent a minority of contacted customers.",
 "Subscription count; subscription rate (%)",
 "y",
 "Response distribution analysis"),

("BM02", "Bank Marketing", "BO03",
 "Which customer segments have higher response rates?",
 "Response rates differ across job, education and marital-status groups.",
 "Subscription rate by job, education and marital status",
 "job, education, marital, y",
 "Segment-level response-rate comparison"),

("BM03", "Bank Marketing", "BO05",
 "Does contact frequency relate to campaign response?",
 "Response rates vary with the number of campaign contacts.",
 "Subscription rate by campaign contact count",
 "campaign, y",
 "Contact-frequency analysis"),

("BM04", "Bank Marketing", "BO05",
 "Does previous campaign outcome relate to current response?",
 "Customers with a successful previous campaign outcome may show higher response rates.",
 "Subscription rate by previous campaign outcome",
 "poutcome, previous, y",
 "Historical campaign outcome comparison"),

("BM05", "Bank Marketing", "BO05",
 "Does contact channel relate to response?",
 "Response rates differ across contact methods.",
 "Subscription rate by contact method",
 "contact, y",
 "Contact-channel comparison"),

("BM06", "Bank Marketing", "BO05",
 "Can we predict customer subscription before contact?",
 "Customer and campaign-history attributes can provide predictive signal without using post-contact information.",
 "Recall, precision, F1-score, ROC-AUC, PR-AUC",
 "age, job, marital, education, default, balance, housing, loan, contact, day, month, campaign, pdays, previous, poutcome, y",
 "Classification with leakage prevention; exclude duration")
]

columns = [
    "Question_ID",
    "Dataset",
    "Business_Objective_ID",
    "Business_Question",
    "Hypothesis",
    "Required_Metrics",
    "Relevant_Columns",
    "Analysis_Method"
]

df = pd.DataFrame(records, columns=columns)

# ------------------------------------------------------------
# 2. DATASET AND HYPOTHESIS INVENTORY
# ------------------------------------------------------------

dataset_summary = (
    df.groupby("Dataset")
    .agg(
        Business_Questions=("Question_ID", "count"),
        Business_Objectives=("Business_Objective_ID", "nunique")
    )
    .reset_index()
)

# ------------------------------------------------------------
# 3. HYPOTHESIS TESTING ROADMAP
# ------------------------------------------------------------

roadmap_records = [
    ("Online Retail II", "OR01-OR02", "Revenue and product performance",
     "Descriptive, ranking and Pareto analysis", "Product contribution and revenue concentration"),

    ("Online Retail II", "OR03", "Revenue trends",
     "Time-series aggregation", "Monthly revenue patterns and growth"),

    ("Online Retail II", "OR04", "Geographic revenue",
     "Country-level aggregation", "Country contribution and concentration"),

    ("Online Retail II", "OR05-OR06", "Customer purchasing behaviour",
     "Customer aggregation and repeat-purchase analysis", "Customer spending and purchase frequency"),

    ("Online Retail II", "OR07", "Cancellation and returns",
     "Transaction classification and revenue reconciliation", "Cancellation and return impact"),

    ("DataCo Supply Chain", "DC01-DC03", "Sales and profitability",
     "Category, product and regional analysis", "Sales concentration and profit performance"),

    ("DataCo Supply Chain", "DC04-DC07", "Supply-chain operations",
     "Delivery comparison, segmentation and association analysis", "Delivery performance and operational risk"),

    ("Credit Card Fraud", "CC01-CC04", "Fraud exploration",
     "Class distribution, statistical and feature analysis", "Fraud patterns and distinguishing characteristics"),

    ("Credit Card Fraud", "CC05-CC06", "Fraud prediction",
     "Imbalance-aware classification and threshold analysis", "Fraud detection and false-alert trade-off"),

    ("Bank Marketing", "BM01-BM05", "Campaign response analysis",
     "Segment, frequency and channel comparisons", "Customer response drivers"),

    ("Bank Marketing", "BM06", "Subscription prediction",
     "Classification with leakage prevention", "Pre-contact subscription prediction")
]

roadmap = pd.DataFrame(
    roadmap_records,
    columns=[
        "Dataset",
        "Question_IDs",
        "Analysis_Area",
        "Planned_Method",
        "Expected_Analytical_Output"
    ]
)

# ------------------------------------------------------------
# 4. FRAMEWORK VALIDATION
# ------------------------------------------------------------

print("=" * 85)
print("NEXUS 360 - BUSINESS QUESTIONS AND HYPOTHESIS FORMULATION")
print("=" * 85)

print("\n[1] FRAMEWORK OVERVIEW")
print("Total business questions:", len(df))
print("Unique datasets:", df["Dataset"].nunique())
print("Unique business objectives:", df["Business_Objective_ID"].nunique())
print("Missing question IDs:", df["Question_ID"].isna().sum())
print("Duplicate question IDs:", df["Question_ID"].duplicated().sum())
print("Missing hypotheses:", df["Hypothesis"].isna().sum())
print("Missing analysis methods:", df["Analysis_Method"].isna().sum())

print("\n[2] DATASET-WISE QUESTION DISTRIBUTION")
print(dataset_summary.to_string(index=False))

print("\n[3] BUSINESS OBJECTIVE COVERAGE")
print(
    df.groupby("Business_Objective_ID")["Question_ID"]
    .count()
    .to_string()
)

print("\n[4] HYPOTHESIS VALIDATION")

checks = {
    "Exactly 27 business questions": len(df) == 27,
    "Four datasets included": df["Dataset"].nunique() == 4,
    "Question IDs are unique": df["Question_ID"].is_unique,
    "No missing hypotheses": df["Hypothesis"].notna().all(),
    "No missing business questions": df["Business_Question"].notna().all(),
    "No missing metrics": df["Required_Metrics"].notna().all(),
    "No missing analysis methods": df["Analysis_Method"].notna().all(),
    "All seven objectives covered": df["Business_Objective_ID"].nunique() == 7
}

for description, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " | " + description)

# ------------------------------------------------------------
# 5. EXPORT REPORTS
# ------------------------------------------------------------

df.to_csv(
    os.path.join(OUTPUT_PATH, "business_question_hypothesis_register.csv"),
    index=False,
    encoding="utf-8-sig"
)

dataset_summary.to_csv(
    os.path.join(OUTPUT_PATH, "hypothesis_dataset_summary.csv"),
    index=False,
    encoding="utf-8-sig"
)

roadmap.to_csv(
    os.path.join(OUTPUT_PATH, "hypothesis_testing_roadmap.csv"),
    index=False,
    encoding="utf-8-sig"
)

summary = pd.DataFrame({
    "Metric": [
        "Total Business Questions",
        "Total Datasets",
        "Total Business Objectives",
        "Total Analysis Roadmap Areas",
        "Validation Checks",
        "Validation Failures"
    ],
    "Value": [
        len(df),
        df["Dataset"].nunique(),
        df["Business_Objective_ID"].nunique(),
        len(roadmap),
        len(checks),
        sum(not result for result in checks.values())
    ]
})

summary.to_csv(
    os.path.join(OUTPUT_PATH, "hypothesis_framework_summary.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("\n[5] REPORT EXPORT")
print("Business question register exported.")
print("Dataset summary exported.")
print("Hypothesis testing roadmap exported.")
print("Framework summary exported.")

print("\nOutput folder:")
print(OUTPUT_PATH)

print("\n" + "=" * 85)
print("STEP 3.1.3 FRAMEWORK GENERATION COMPLETED")
print("=" * 85)

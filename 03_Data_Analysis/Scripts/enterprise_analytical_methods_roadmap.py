
import os
import pandas as pd

# ============================================================
# NEXUS 360 - ANALYTICAL METHODS AND EXECUTION ROADMAP
# STEP 3.1.5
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

print("=" * 100)
print("NEXUS 360 - ANALYTICAL METHODS AND EXECUTION ROADMAP")
print("=" * 100)

# ------------------------------------------------------------
# 1. ANALYTICAL METHODS REGISTER
# ------------------------------------------------------------

methods = [

    # ONLINE RETAIL II
    ("AM01", "Online Retail II", "Exploratory Data Analysis",
     "Descriptive", "Understand sales distribution, trends and patterns.",
     "Sales, Quantity, Price, InvoiceDate, Country",
     "Summary statistics, distributions and trend analysis",
     "Sales trend reports and descriptive statistics",
     "Validate cancellations, returns and zero-price records."),

    ("AM02", "Online Retail II", "Revenue Trend Analysis",
     "Time Series", "Identify monthly and seasonal revenue patterns.",
     "InvoiceDate, Quantity, Price",
     "Monthly and yearly revenue aggregation",
     "Monthly revenue trends and seasonal comparisons",
     "Use a consistent revenue definition and date range."),

    ("AM03", "Online Retail II", "Product Performance Analysis",
     "Descriptive", "Identify high-performing and underperforming products.",
     "StockCode, Description, Quantity, Price",
     "Product-level revenue, quantity and ranking",
     "Top products and low-performing products",
     "Handle missing product descriptions and returns carefully."),

    ("AM04", "Online Retail II", "Customer Segmentation",
     "Unsupervised Learning", "Identify customer groups based on purchasing behavior.",
     "Customer ID, Invoice, InvoiceDate, Quantity, Price",
     "RFM analysis and K-Means clustering",
     "Customer segments and segment profiles",
     "Exclude or separately report records without Customer ID."),

    ("AM05", "Online Retail II", "Customer Retention Analysis",
     "Cohort Analysis", "Understand repeat purchasing and customer retention.",
     "Customer ID, InvoiceDate, Invoice",
     "Monthly cohort grouping and retention calculation",
     "Cohort retention matrix",
     "Customer ID availability limits customer-level coverage."),

    # DATACO SUPPLY CHAIN
    ("AM06", "DataCo Supply Chain", "Supply Chain EDA",
     "Descriptive", "Understand order, product and shipping characteristics.",
     "Order Item Id, Order Id, Sales, Order Region, Shipping Mode",
     "Frequency analysis and summary statistics",
     "Supply chain overview report",
     "Respect order-item versus order-level aggregation."),

    ("AM07", "DataCo Supply Chain", "Delivery Performance Analysis",
     "Operational Analytics", "Identify delivery delays and delivery-risk patterns.",
     "Late_delivery_risk, Shipping Mode, Order Region, Delivery Status",
     "Delivery status distribution and delay-rate comparison",
     "Delivery performance dashboard dataset",
     "Distinguish late-delivery risk flag from actual delivery outcome."),

    ("AM08", "DataCo Supply Chain", "Shipping Bottleneck Analysis",
     "Comparative Analysis", "Identify shipping modes and regions associated with delays.",
     "Shipping Mode, Order Region, Days for shipping (real)",
     "Group comparison and delay-rate analysis",
     "Shipping bottleneck ranking",
     "Validate date and duration definitions before interpretation."),

    ("AM09", "DataCo Supply Chain", "Profitability Analysis",
     "Financial Analytics", "Identify profitable and loss-making products and segments.",
     "Sales, Order Profit Per Order, Order Item Profit Ratio, Category Name",
     "Profit aggregation, margin analysis and ranking",
     "Product and category profitability report",
     "Avoid summing order-level profit repeatedly across item rows."),

    ("AM10", "DataCo Supply Chain", "Scenario Analysis",
     "Decision Optimization", "Estimate operational and financial effects of proposed changes.",
     "Baseline delivery rates, profit measures, Shipping Mode, Order Region",
     "What-if analysis and scenario comparison",
     "Baseline versus scenario comparison",
     "Clearly label scenario results as modeled estimates."),

    # CREDIT CARD FRAUD
    ("AM11", "Credit Card Fraud", "Fraud EDA",
     "Descriptive", "Understand fraud distribution and transaction characteristics.",
     "Class, Time, Amount, V1-V28",
     "Class distribution, descriptive statistics and visual analysis",
     "Fraud overview and transaction profile",
     "Fraud class is highly imbalanced."),

    ("AM12", "Credit Card Fraud", "Fraud Pattern Analysis",
     "Statistical Analysis", "Identify characteristics associated with fraudulent transactions.",
     "Class, Amount, Time, V1-V28",
     "Distribution comparison and statistical testing",
     "Fraud versus legitimate transaction comparison",
     "PCA variables are transformed components, not original business features."),

    ("AM13", "Credit Card Fraud", "Fraud Detection Model",
     "Supervised Learning", "Classify potentially fraudulent transactions.",
     "Class, Amount, Time, V1-V28",
     "Logistic Regression and Random Forest",
     "Fraud classification model",
     "Use stratified splits and train-only preprocessing."),

    ("AM14", "Credit Card Fraud", "Fraud Model Evaluation",
     "Model Evaluation", "Evaluate the model's ability to detect fraud.",
     "Actual Class and predicted probabilities",
     "Precision, Recall, F1-score, PR-AUC and confusion matrix",
     "Fraud model evaluation report",
     "Accuracy alone is misleading under extreme class imbalance."),

    ("AM15", "Credit Card Fraud", "Anomaly Detection",
     "Unsupervised Learning", "Identify unusual transaction patterns.",
     "Amount, Time, V1-V28",
     "Isolation Forest",
     "Anomaly score and flagged transaction report",
     "Anomalies are not automatically confirmed fraud."),

    # BANK MARKETING
    ("AM16", "Bank Marketing", "Marketing EDA",
     "Descriptive", "Understand customer and campaign characteristics.",
     "Age, Job, Education, Balance, Campaign, y",
     "Frequency distributions and response-rate analysis",
     "Campaign performance overview",
     "Preserve unknown categories and distinguish missing information."),

    ("AM17", "Bank Marketing", "Campaign Response Analysis",
     "Comparative Analysis", "Identify factors associated with campaign subscription.",
     "Job, Marital, Education, Contact, Campaign, y",
     "Group-wise conversion rates and statistical comparisons",
     "Campaign response driver report",
     "Use consistent response-rate denominators."),

    ("AM18", "Bank Marketing", "Customer Response Prediction",
     "Supervised Learning", "Predict the likelihood of term-deposit subscription.",
     "Age, Job, Marital, Education, Balance, Campaign and other pre-call features",
     "Logistic Regression and Random Forest",
     "Customer response prediction model",
     "Exclude duration from pre-call prediction to prevent target leakage."),

    ("AM19", "Bank Marketing", "Marketing Model Evaluation",
     "Model Evaluation", "Assess prediction quality and campaign targeting usefulness.",
     "Actual y and predicted probabilities",
     "Precision, Recall, F1-score, ROC-AUC and PR-AUC",
     "Marketing model evaluation report",
     "Account for the minority subscription class."),

    ("AM20", "Bank Marketing", "Campaign Targeting Analysis",
     "Decision Analytics", "Identify customer groups for more efficient targeting.",
     "Predicted response probability and campaign cost assumptions",
     "Probability ranking and scenario-based targeting",
     "Target customer prioritization",
     "Predicted response is not proof of causal campaign impact."),

]

method_columns = [
    "Method_ID",
    "Dataset",
    "Analytical_Method",
    "Method_Category",
    "Business_Purpose",
    "Key_Fields",
    "Technique",
    "Expected_Output",
    "Limitations_and_Validation"
]

methods_df = pd.DataFrame(methods, columns=method_columns)

# ------------------------------------------------------------
# 2. DATASET-WISE EXECUTION ROADMAP
# ------------------------------------------------------------

roadmap = [

    ("ER01", 1, "Online Retail II", "Data loading and analytical validation",
     "Verify cleaned dataset, date ranges, missing identifiers and transaction structure.",
     "Validated analytical dataset"),

    ("ER02", 2, "Online Retail II", "Sales and revenue analysis",
     "Calculate revenue, monthly trends, country and product performance.",
     "Sales performance report"),

    ("ER03", 3, "Online Retail II", "Customer analytics",
     "Perform RFM, customer segmentation and cohort retention analysis.",
     "Customer segmentation and retention reports"),

    ("ER04", 4, "DataCo Supply Chain", "Operational performance analysis",
     "Analyze order volumes, shipping performance and delivery outcomes.",
     "Supply chain performance report"),

    ("ER05", 5, "DataCo Supply Chain", "Profitability and bottleneck analysis",
     "Compare profit, margins, shipping modes and regional delivery performance.",
     "Profitability and bottleneck reports"),

    ("ER06", 6, "DataCo Supply Chain", "Scenario analysis",
     "Evaluate hypothetical delivery and profitability improvement scenarios.",
     "Operational scenario comparison"),

    ("ER07", 7, "Credit Card Fraud", "Fraud pattern analysis",
     "Explore class imbalance, transaction distributions and fraud characteristics.",
     "Fraud analytical report"),

    ("ER08", 8, "Credit Card Fraud", "Fraud prediction and anomaly detection",
     "Train, compare and evaluate supervised and unsupervised approaches.",
     "Fraud detection model and evaluation report"),

    ("ER09", 9, "Bank Marketing", "Campaign performance analysis",
     "Analyze customer groups, campaign outcomes and response rates.",
     "Marketing campaign analysis"),

    ("ER10", 10, "Bank Marketing", "Response prediction and targeting",
     "Build a pre-call prediction model and evaluate targeting scenarios.",
     "Marketing prediction and targeting report"),

    ("ER11", 11, "Enterprise", "Cross-dataset synthesis",
     "Compare findings and identify enterprise-level patterns and trade-offs.",
     "Enterprise analytical synthesis"),

]

roadmap_columns = [
    "Execution_ID",
    "Execution_Order",
    "Dataset",
    "Analysis_Phase",
    "Execution_Description",
    "Expected_Deliverable"
]

roadmap_df = pd.DataFrame(roadmap, columns=roadmap_columns)

# ------------------------------------------------------------
# 3. METHOD CATEGORY SUMMARY
# ------------------------------------------------------------

category_summary = (
    methods_df.groupby("Method_Category")
    .size()
    .reset_index(name="Method_Count")
    .sort_values("Method_Category")
)

dataset_summary = (
    methods_df.groupby("Dataset")
    .agg(
        Total_Methods=("Method_ID", "count"),
        Unique_Method_Categories=("Method_Category", "nunique")
    )
    .reset_index()
)

# ------------------------------------------------------------
# 4. VALIDATION
# ------------------------------------------------------------

print("\n[1] ANALYTICAL METHODS OVERVIEW")

print("Total analytical methods:", len(methods_df))
print("Unique method IDs:", methods_df["Method_ID"].nunique())
print("Datasets covered:", methods_df["Dataset"].nunique())

print("\n[2] METHOD CATEGORY DISTRIBUTION")
print(category_summary.to_string(index=False))

print("\n[3] DATASET-WISE METHOD DISTRIBUTION")
print(dataset_summary.to_string(index=False))

print("\n[4] EXECUTION ROADMAP")
print("Total execution phases:", len(roadmap_df))
print(roadmap_df[
    ["Execution_Order", "Dataset", "Analysis_Phase"]
].to_string(index=False))

checks = {
    "Twenty analytical methods defined": len(methods_df) == 20,
    "All method IDs are unique": methods_df["Method_ID"].is_unique,
    "Four datasets covered": methods_df["Dataset"].nunique() == 4,
    "No missing method names": methods_df["Analytical_Method"].notna().all(),
    "No missing method categories": methods_df["Method_Category"].notna().all(),
    "No missing business purposes": methods_df["Business_Purpose"].notna().all(),
    "No missing techniques": methods_df["Technique"].notna().all(),
    "No missing expected outputs": methods_df["Expected_Output"].notna().all(),
    "No missing limitations": methods_df["Limitations_and_Validation"].notna().all(),
    "Eleven execution phases defined": len(roadmap_df) == 11,
    "All execution IDs are unique": roadmap_df["Execution_ID"].is_unique,
    "Execution order is complete": sorted(
        roadmap_df["Execution_Order"].tolist()
    ) == list(range(1, 12)),
    "No missing roadmap descriptions": roadmap_df["Execution_Description"].notna().all(),
    "No missing roadmap deliverables": roadmap_df["Expected_Deliverable"].notna().all(),
}

print("\n[5] VALIDATION CHECKLIST")

for name, passed in checks.items():
    print(
        ("PASS" if passed else "FAIL"),
        "|",
        name
    )

# ------------------------------------------------------------
# 5. REPORT EXPORT
# ------------------------------------------------------------

methods_df.to_csv(
    os.path.join(OUTPUT_PATH, "enterprise_analytical_methods_register.csv"),
    index=False,
    encoding="utf-8-sig"
)

roadmap_df.to_csv(
    os.path.join(OUTPUT_PATH, "enterprise_analytical_execution_roadmap.csv"),
    index=False,
    encoding="utf-8-sig"
)

category_summary.to_csv(
    os.path.join(OUTPUT_PATH, "analytical_method_category_summary.csv"),
    index=False,
    encoding="utf-8-sig"
)

dataset_summary.to_csv(
    os.path.join(OUTPUT_PATH, "analytical_method_dataset_summary.csv"),
    index=False,
    encoding="utf-8-sig"
)

validation_df = pd.DataFrame(
    [
        {"Validation_Check": name, "Status": "PASS" if passed else "FAIL"}
        for name, passed in checks.items()
    ]
)

validation_df.to_csv(
    os.path.join(OUTPUT_PATH, "analytical_methods_validation.csv"),
    index=False,
    encoding="utf-8-sig"
)

summary_df = pd.DataFrame([{
    "Total_Analytical_Methods": len(methods_df),
    "Unique_Method_IDs": methods_df["Method_ID"].nunique(),
    "Datasets_Covered": methods_df["Dataset"].nunique(),
    "Execution_Phases": len(roadmap_df),
    "Validation_Passed": sum(checks.values()),
    "Validation_Total": len(checks),
    "Overall_Status": "PASS" if all(checks.values()) else "FAIL"
}])

summary_df.to_csv(
    os.path.join(OUTPUT_PATH, "analytical_methods_framework_summary.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("\n[6] REPORT EXPORT")

reports = [
    "enterprise_analytical_methods_register.csv",
    "enterprise_analytical_execution_roadmap.csv",
    "analytical_method_category_summary.csv",
    "analytical_method_dataset_summary.csv",
    "analytical_methods_validation.csv",
    "analytical_methods_framework_summary.csv"
]

for index, report in enumerate(reports, start=1):
    print(str(index) + ".", report)

print("\nOutput folder:")
print(OUTPUT_PATH)

passed_count = sum(checks.values())

print("\nValidation passed:", passed_count, "/", len(checks))

if all(checks.values()):
    print("\n" + "=" * 90)
    print("STEP 3.1.5 ANALYTICAL METHODS ROADMAP COMPLETED")
    print("=" * 90)
else:
    print("\nVALIDATION FAILED - REVIEW THE CHECKLIST")

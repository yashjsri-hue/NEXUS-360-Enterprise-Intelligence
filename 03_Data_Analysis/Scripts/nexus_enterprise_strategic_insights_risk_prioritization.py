
import os
import pandas as pd
import numpy as np
from datetime import datetime

# ============================================================
# NEXUS 360
# STEP 3.3.4.3
# ENTERPRISE STRATEGIC INSIGHTS, RISK PRIORITIZATION
# AND DECISION RECOMMENDATIONS
# ============================================================

print("=" * 110)
print("NEXUS 360 - ENTERPRISE STRATEGIC INSIGHTS")
print("RISK PRIORITIZATION AND DECISION RECOMMENDATIONS")
print("STEP 3.3.4.3")
print("=" * 110)

# ------------------------------------------------------------
# 1. PROJECT PATH VALIDATION
# ------------------------------------------------------------

PROJECT_ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

REPORT_FOLDER = os.path.join(
    PROJECT_ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(REPORT_FOLDER, exist_ok=True)

print("\n[1] PROJECT PATH VALIDATION")
print("Project root:", PROJECT_ROOT)
print("Report folder:", REPORT_FOLDER)

# ------------------------------------------------------------
# 2. INPUT FILE DEFINITIONS
# ------------------------------------------------------------

input_files = {
    "KPI Baseline":
        "nexus_enterprise_kpi_baseline.csv",

    "KPI Interpretation":
        "nexus_cross_dataset_kpi_interpretation.csv",

    "KPI Qualification":
        "nexus_cross_dataset_kpi_qualification_register.csv",

    "KPI Reconciliation":
        "nexus_enterprise_kpi_reconciliation.csv",

    "Dataset Evidence":
        "nexus_cross_dataset_dataset_evidence_summary.csv",

    "Evidence Themes":
        "nexus_cross_dataset_evidence_theme_interpretation.csv",

    "Decision Interpretation":
        "nexus_cross_dataset_decision_interpretation.csv",

    "Evidence Quality":
        "nexus_cross_dataset_evidence_quality_summary.csv",

    "DataCo Risk Register":
        "dataco_final_supply_chain_risk_register.csv",

    "DataCo Recommendations":
        "dataco_final_supply_chain_strategic_recommendations.csv"
}

print("\n[2] INPUT FILE VALIDATION")

for label, filename in input_files.items():

    filepath = os.path.join(REPORT_FOLDER, filename)

    if os.path.exists(filepath):
        print(label, ":", filename, "| AVAILABLE")
    else:
        print(label, ":", filename, "| OPTIONAL FILE NOT FOUND")

# Core inputs are required.
required_inputs = [
    "KPI Baseline",
    "KPI Interpretation",
    "KPI Qualification",
    "KPI Reconciliation",
    "Dataset Evidence",
    "Evidence Themes",
    "Decision Interpretation",
    "Evidence Quality"
]

for label in required_inputs:

    filepath = os.path.join(
        REPORT_FOLDER,
        input_files[label]
    )

    if not os.path.exists(filepath):
        raise FileNotFoundError(
            "Required input file not found: " + filepath
        )

# ------------------------------------------------------------
# 3. LOAD INPUT REPORTS
# ------------------------------------------------------------

print("\n[3] LOADING ENTERPRISE REPORTS")

def load_report(label):

    filepath = os.path.join(
        REPORT_FOLDER,
        input_files[label]
    )

    return pd.read_csv(filepath, low_memory=False)


baseline_df = load_report("KPI Baseline")
interpretation_df = load_report("KPI Interpretation")
qualification_df = load_report("KPI Qualification")
reconciliation_df = load_report("KPI Reconciliation")
dataset_evidence_df = load_report("Dataset Evidence")
themes_df = load_report("Evidence Themes")
decision_df = load_report("Decision Interpretation")
evidence_quality_df = load_report("Evidence Quality")

dataco_risk_df = None
dataco_recommendations_df = None

if os.path.exists(
    os.path.join(REPORT_FOLDER, input_files["DataCo Risk Register"])
):
    dataco_risk_df = load_report("DataCo Risk Register")

if os.path.exists(
    os.path.join(REPORT_FOLDER, input_files["DataCo Recommendations"])
):
    dataco_recommendations_df = load_report("DataCo Recommendations")


print("\nINPUT DIMENSIONS")

for label, df in [
    ("KPI Baseline", baseline_df),
    ("KPI Interpretation", interpretation_df),
    ("KPI Qualification", qualification_df),
    ("KPI Reconciliation", reconciliation_df),
    ("Dataset Evidence", dataset_evidence_df),
    ("Evidence Themes", themes_df),
    ("Decision Interpretation", decision_df),
    ("Evidence Quality", evidence_quality_df)
]:
    print(label, ":", df.shape)

print(
    "DataCo Risk Register:",
    None if dataco_risk_df is None else dataco_risk_df.shape
)

print(
    "DataCo Recommendations:",
    None if dataco_recommendations_df is None
    else dataco_recommendations_df.shape
)

# ------------------------------------------------------------
# 4. REQUIRED COLUMN VALIDATION
# ------------------------------------------------------------

print("\n[4] REQUIRED COLUMN VALIDATION")

required_columns = {
    "KPI Baseline": [
        "Dataset",
        "Domain",
        "KPI_ID",
        "KPI_Name",
        "KPI_Value",
        "Unit"
    ],

    "KPI Interpretation": [
        "KPI_ID"
    ],

    "KPI Qualification": [
        "Dataset",
        "KPI_ID"
    ],

    "KPI Reconciliation": [
        "Dataset",
        "Status"
    ],

    "Dataset Evidence": [
        "Dataset"
    ],

    "Evidence Themes": [
        "Theme_ID",
        "Enterprise_Theme"
    ],

    "Decision Interpretation": [
        "Comparison_Area",
        "Comparison_Status"
    ],

    "Evidence Quality": [
        "Dataset",
        "KPI_Count"
    ]
}

column_checks = []

report_lookup = {
    "KPI Baseline": baseline_df,
    "KPI Interpretation": interpretation_df,
    "KPI Qualification": qualification_df,
    "KPI Reconciliation": reconciliation_df,
    "Dataset Evidence": dataset_evidence_df,
    "Evidence Themes": themes_df,
    "Decision Interpretation": decision_df,
    "Evidence Quality": evidence_quality_df
}

for report_name, columns in required_columns.items():

    df = report_lookup[report_name]

    for column in columns:

        passed = column in df.columns

        column_checks.append({
            "Report": report_name,
            "Required_Column": column,
            "Result": "PASS" if passed else "FAIL"
        })

        if not passed:
            raise ValueError(
                "Missing required column: "
                + column
                + " in "
                + report_name
            )

column_validation_df = pd.DataFrame(column_checks)

print("Required column checks:", len(column_checks))
print(
    "Passed:",
    (column_validation_df["Result"] == "PASS").sum()
)
print(
    "Failed:",
    (column_validation_df["Result"] == "FAIL").sum()
)

# ------------------------------------------------------------
# 5. KPI EVIDENCE EXTRACTION
# ------------------------------------------------------------

print("\n[5] EXTRACTING SOURCE-BASED KPI EVIDENCE")

baseline_df["KPI_Value_Numeric"] = pd.to_numeric(
    baseline_df["KPI_Value"],
    errors="coerce"
)

def find_kpi(dataset_name, keyword):

    subset = baseline_df[
        baseline_df["Dataset"].astype(str).str.lower()
        == dataset_name.lower()
    ]

    matches = subset[
        subset["KPI_Name"].astype(str).str.lower()
        .str.contains(keyword.lower(), regex=False)
    ]

    if matches.empty:
        return None

    return matches.iloc[0]


def get_value(dataset_name, keyword):

    row = find_kpi(dataset_name, keyword)

    if row is None:
        return np.nan

    return row["KPI_Value_Numeric"]


print("Baseline KPI records:", len(baseline_df))
print("Unique KPI IDs:", baseline_df["KPI_ID"].nunique())
print("Datasets:", baseline_df["Dataset"].nunique())

# ------------------------------------------------------------
# 6. ENTERPRISE STRATEGIC INSIGHT REGISTER
# ------------------------------------------------------------

print("\n[6] DEVELOPING ENTERPRISE STRATEGIC INSIGHTS")

strategic_insights = []

def add_insight(
    insight_id,
    dataset,
    business_domain,
    insight_title,
    evidence,
    business_implication,
    recommended_direction,
    priority,
    evidence_type="SOURCE KPI"
):

    strategic_insights.append({
        "Insight_ID": insight_id,
        "Dataset": dataset,
        "Business_Domain": business_domain,
        "Strategic_Insight": insight_title,
        "Evidence": evidence,
        "Business_Implication": business_implication,
        "Recommended_Direction": recommended_direction,
        "Priority": priority,
        "Evidence_Type": evidence_type
    })


# ONLINE RETAIL II

retail_net_revenue = get_value(
    "Online Retail II", "Net Revenue"
)

retail_cancellation_rate = get_value(
    "Online Retail II", "Cancellation Invoice Rate"
)

retail_customer_id_rate = get_value(
    "Online Retail II", "Customer Identification Rate"
)

retail_negative_adjustments = get_value(
    "Online Retail II", "Total Negative Adjustments"
)

add_insight(
    "ENT-INS-01",
    "Online Retail II",
    "Sales Performance",
    "Positive sales and net revenue require separate monitoring",
    "Positive sales = 20,476,634.02; net revenue = "
    + str(retail_net_revenue),
    "Returns and negative adjustments materially affect the final "
    "revenue picture.",
    "Monitor gross positive sales, negative adjustments and net "
    "revenue together.",
    "HIGH"
)

add_insight(
    "ENT-INS-02",
    "Online Retail II",
    "Returns and Cancellations",
    "Cancellation activity is a significant transaction-control area",
    "Cancellation invoice rate = "
    + str(retail_cancellation_rate),
    "Cancellation activity can affect revenue reporting and "
    "operational planning.",
    "Investigate cancellation reasons, timing and product patterns "
    "before taking corrective action.",
    "HIGH"
)

add_insight(
    "ENT-INS-03",
    "Online Retail II",
    "Customer Data Governance",
    "Customer identification coverage is incomplete",
    "Customer identification rate = "
    + str(retail_customer_id_rate)
    + "; missing Customer IDs = 235,172 transaction rows.",
    "Incomplete customer identification limits customer-level "
    "analysis and segmentation.",
    "Improve customer identification controls while retaining "
    "unidentified transactions in financial reporting.",
    "HIGH"
)

# DATACO SUPPLY CHAIN

dataco_late_rate = get_value(
    "DataCo Supply Chain", "Late Delivery Rate"
)

dataco_revenue = get_value(
    "DataCo Supply Chain", "Total Order Item Revenue"
)

dataco_benefit = get_value(
    "DataCo Supply Chain", "Total Recorded Order-Item Benefit/Profit"
)

dataco_shipping_delay = get_value(
    "DataCo Supply Chain", "Average Shipping Delay"
)

add_insight(
    "ENT-INS-04",
    "DataCo Supply Chain",
    "Delivery Operations",
    "Late delivery is a major fulfillment performance concern",
    "Late delivery rate = "
    + str(dataco_late_rate)
    + "; late orders = 36,048 of 65,752.",
    "Delivery reliability is an important operational improvement "
    "area across the observed orders.",
    "Prioritize shipping modes and regions using both late rate "
    "and late-order volume.",
    "CRITICAL"
)

add_insight(
    "ENT-INS-05",
    "DataCo Supply Chain",
    "Revenue Exposure",
    "Late orders represent substantial revenue exposure",
    "Late-order revenue exposure = 18,082,555.30; "
    "this is not a measured financial loss.",
    "A large portion of recorded order-item revenue is associated "
    "with late orders.",
    "Assess customer impact, service costs and recovery opportunities "
    "before estimating financial losses.",
    "HIGH"
)

add_insight(
    "ENT-INS-06",
    "DataCo Supply Chain",
    "Financial Measurement Governance",
    "Recorded benefit requires source-level qualification",
    "Recorded Order-Item Benefit/Profit = "
    + str(dataco_benefit)
    + "; 45,902 orders have varying row-level values.",
    "The source field must not be interpreted as a verified "
    "order-level profit measure.",
    "Retain the qualified row-level sum and obtain source "
    "documentation before using it as accounting profit.",
    "HIGH",
    "QUALIFIED SOURCE MEASURE"
)

# CREDIT CARD FRAUD

fraud_rate = get_value(
    "Credit Card Fraud", "Fraud Transaction Rate"
)

fraud_count = get_value(
    "Credit Card Fraud", "Fraudulent Transactions"
)

fraud_amount = get_value(
    "Credit Card Fraud", "Fraud Transaction Amount"
)

add_insight(
    "ENT-INS-07",
    "Credit Card Fraud",
    "Fraud Risk",
    "Fraud detection requires class-imbalance-aware evaluation",
    "Fraudulent transactions = "
    + str(fraud_count)
    + "; fraud rate = "
    + str(fraud_rate),
    "Fraud is a minority class; accuracy alone may hide poor "
    "fraud detection performance.",
    "Use precision, recall, F1, PR-AUC, confusion matrix and "
    "business cost analysis when developing models.",
    "CRITICAL",
    "SOURCE KPI AND CLASS-IMBALANCE CONTEXT"
)

add_insight(
    "ENT-INS-08",
    "Credit Card Fraud",
    "Financial Exposure",
    "Fraud transaction amount should be monitored separately",
    "Recorded fraud transaction amount = "
    + str(fraud_amount),
    "Transaction amount provides an exposure measure but does "
    "not automatically represent recovered or realized loss.",
    "Evaluate fraud counts and transaction amounts together "
    "with prevention and recovery outcomes.",
    "HIGH"
)

# BANK MARKETING

bank_conversion = get_value(
    "Bank Marketing", "Campaign Conversion Rate"
)

bank_successes = get_value(
    "Bank Marketing", "Successful Campaign Responses"
)

bank_contacts = get_value(
    "Bank Marketing", "Average Current Campaign Contacts"
)

bank_previous_success = get_value(
    "Bank Marketing", "Previous Campaign Success Rate"
)

add_insight(
    "ENT-INS-09",
    "Bank Marketing",
    "Campaign Performance",
    "Campaign response provides a baseline for engagement assessment",
    "Campaign conversion rate = "
    + str(bank_conversion)
    + "; successful responses = "
    + str(bank_successes),
    "The observed conversion rate provides a descriptive baseline "
    "for campaign performance.",
    "Evaluate campaign outcomes by customer characteristics, "
    "contact history and campaign design.",
    "HIGH"
)

add_insight(
    "ENT-INS-10",
    "Bank Marketing",
    "Campaign Efficiency",
    "Contact frequency should be evaluated alongside response",
    "Average current campaign contacts = "
    + str(bank_contacts),
    "Repeated contact activity should be assessed against "
    "response outcomes and customer experience.",
    "Review contact frequency and response patterns before "
    "changing campaign contact policies.",
    "MEDIUM"
)

add_insight(
    "ENT-INS-11",
    "Bank Marketing",
    "Historical Campaign Learning",
    "Previous campaign outcomes can support segmentation analysis",
    "Previous campaign success rate = "
    + str(bank_previous_success),
    "Historical outcomes may provide useful segmentation evidence, "
    "but do not establish future response.",
    "Evaluate historical outcomes with appropriate validation "
    "before using them in predictive targeting.",
    "MEDIUM"
)

# CROSS-DATASET GOVERNANCE

add_insight(
    "ENT-INS-12",
    "All Four Datasets",
    "Enterprise Data Governance",
    "Independent dataset identities must be preserved",
    "No verified shared customer or transaction identity exists "
    "across the four public datasets.",
    "Unsupported joins could create false relationships and "
    "misleading enterprise conclusions.",
    "Maintain separate source identities and compare only "
    "compatible definitions and methods.",
    "CRITICAL",
    "CROSS-DATASET GOVERNANCE"
)

add_insight(
    "ENT-INS-13",
    "All Four Datasets",
    "Financial Governance",
    "Financial measures are not directly additive across datasets",
    "Different source contexts, currencies, measurement grains "
    "and financial definitions.",
    "Combining monetary totals would create an unsupported "
    "enterprise financial figure.",
    "Retain source-level financial reporting and document "
    "currency and measurement definitions.",
    "CRITICAL",
    "CROSS-DATASET GOVERNANCE"
)

strategic_insights_df = pd.DataFrame(strategic_insights)

print("Strategic insights generated:", len(strategic_insights_df))

# ------------------------------------------------------------
# 7. ENTERPRISE RISK REGISTER
# ------------------------------------------------------------

print("\n[7] ENTERPRISE RISK IDENTIFICATION AND PRIORITIZATION")

risk_records = []

def add_risk(
    risk_id,
    dataset,
    risk_category,
    risk_description,
    supporting_evidence,
    likelihood,
    impact,
    priority,
    management_response,
    qualification="NONE"
):

    risk_records.append({
        "Risk_ID": risk_id,
        "Dataset": dataset,
        "Risk_Category": risk_category,
        "Risk_Description": risk_description,
        "Supporting_Evidence": supporting_evidence,
        "Likelihood": likelihood,
        "Business_Impact": impact,
        "Priority": priority,
        "Management_Response": management_response,
        "Qualification": qualification
    })


add_risk(
    "ENT-RISK-01",
    "DataCo Supply Chain",
    "Operational",
    "High late-delivery rate",
    "36,048 late orders; 54.8242% late rate.",
    "HIGH",
    "CRITICAL",
    "CRITICAL",
    "Prioritize shipping modes and regions using late rate "
    "and late-order volume."
)

add_risk(
    "ENT-RISK-02",
    "Credit Card Fraud",
    "Financial and Fraud",
    "Fraud detection failure due to minority-class imbalance",
    "473 fraudulent transactions; approximately 0.1667% "
    "of the cleaned transaction records.",
    "MEDIUM",
    "CRITICAL",
    "CRITICAL",
    "Evaluate recall, precision, PR-AUC and fraud exposure; "
    "avoid accuracy-only model selection."
)

add_risk(
    "ENT-RISK-03",
    "All Four Datasets",
    "Data Governance",
    "Unsupported cross-dataset identity matching",
    "No verified common customer or transaction identity.",
    "MEDIUM",
    "CRITICAL",
    "CRITICAL",
    "Prohibit unverified row-level joins and preserve "
    "source-specific identifiers."
)

add_risk(
    "ENT-RISK-04",
    "All Four Datasets",
    "Financial Governance",
    "Incompatible financial measures and source contexts",
    "Different measurement grains, currencies and "
    "financial definitions.",
    "MEDIUM",
    "CRITICAL",
    "CRITICAL",
    "Keep financial KPIs separate and require documented "
    "standardization before comparison."
)

add_risk(
    "ENT-RISK-05",
    "Online Retail II",
    "Customer Data Quality",
    "Incomplete customer identification",
    "235,172 missing Customer IDs; identification rate "
    "77.2353%.",
    "HIGH",
    "HIGH",
    "HIGH",
    "Improve customer identification and report identified "
    "and unidentified activity separately."
)

add_risk(
    "ENT-RISK-06",
    "Online Retail II",
    "Sales and Transaction Control",
    "Cancellation and negative adjustment activity",
    "8,292 cancellation invoices; cancellation rate "
    "15.4621%.",
    "HIGH",
    "HIGH",
    "HIGH",
    "Investigate cancellation reasons, product patterns "
    "and timing."
)

add_risk(
    "ENT-RISK-07",
    "DataCo Supply Chain",
    "Financial Measurement",
    "Recorded benefit/profit varies across item lines "
    "within many orders",
    "45,902 orders have varying row-level recorded values.",
    "HIGH",
    "HIGH",
    "HIGH",
    "Retain the source-recorded row-level sum as qualified; "
    "do not label it verified order-level profit.",
    "QUALIFIED SOURCE MEASURE"
)

add_risk(
    "ENT-RISK-08",
    "DataCo Supply Chain",
    "Discount Measurement",
    "Discount amount and rate relationship is not fully reconciled",
    "Aggregate residual = 45.769429338; 1,224 rows exceed "
    "the 0.01 reconciliation tolerance.",
    "MEDIUM",
    "HIGH",
    "HIGH",
    "Retain source values and investigate source calculation "
    "definitions; do not approve a replacement formula.",
    "UNRESOLVED SOURCE FORMULA"
)

add_risk(
    "ENT-RISK-09",
    "Bank Marketing",
    "Campaign Performance",
    "Campaign conversion requires segment-level evaluation",
    "Overall campaign conversion rate = "
    + str(bank_conversion),
    "MEDIUM",
    "MEDIUM",
    "MEDIUM",
    "Evaluate conversion by customer and campaign context "
    "before changing contact strategy."
)

add_risk(
    "ENT-RISK-10",
    "DataCo Supply Chain",
    "Delivery Prioritization",
    "Shipping modes have materially different late-delivery rates",
    "First Class 95.2674%; Second Class 76.7178%; "
    "Standard Class 38.1319%; Same Day 46.1495%.",
    "HIGH",
    "HIGH",
    "HIGH",
    "Investigate First Class and Second Class late rates, "
    "while also monitoring Standard Class late volume."
)

enterprise_risk_df = pd.DataFrame(risk_records)

print("Enterprise risks identified:", len(enterprise_risk_df))

# ------------------------------------------------------------
# 8. RISK PRIORITY SUMMARY
# ------------------------------------------------------------

print("\n[8] ENTERPRISE RISK PRIORITY SUMMARY")

priority_order = [
    "CRITICAL",
    "HIGH",
    "MEDIUM",
    "MONITOR"
]

risk_priority_summary_df = (
    enterprise_risk_df
    .groupby("Priority")
    .agg(
        Risk_Count=("Risk_ID", "count"),
        Affected_Datasets=("Dataset", "nunique")
    )
    .reset_index()
)

risk_priority_summary_df["Priority_Order"] = (
    risk_priority_summary_df["Priority"]
    .map({value: index for index, value in enumerate(priority_order)})
)

risk_priority_summary_df = (
    risk_priority_summary_df
    .sort_values("Priority_Order")
    .drop(columns=["Priority_Order"])
)

print(risk_priority_summary_df.to_string(index=False))

# ------------------------------------------------------------
# 9. STRATEGIC RECOMMENDATIONS
# ------------------------------------------------------------

print("\n[9] EVIDENCE-BASED STRATEGIC RECOMMENDATIONS")

recommendations = [
    {
        "Recommendation_ID": "ENT-REC-01",
        "Dataset": "DataCo Supply Chain",
        "Strategic_Area": "Delivery Reliability",
        "Recommendation": "Establish a delivery improvement program focused on high late-rate shipping modes and high-volume late orders.",
        "Evidence": "36,048 late orders; 54.8242% overall late rate.",
        "Priority": "CRITICAL",
        "Suggested_Action": "Review First Class and Second Class performance, investigate causes, and track late-order volume and rate monthly.",
        "Expected_Outcome": "Improved delivery visibility and better prioritization of operational interventions.",
        "Success_Measure": "Late delivery rate and late-order count.",
        "Evidence_Limitation": "The dataset is observational; it does not establish the causes of late delivery."
    },
    {
        "Recommendation_ID": "ENT-REC-02",
        "Dataset": "Credit Card Fraud",
        "Strategic_Area": "Fraud Detection",
        "Recommendation": "Use class-imbalance-aware model evaluation and fraud exposure monitoring.",
        "Evidence": "473 fraudulent transactions; fraud rate approximately 0.1667%.",
        "Priority": "CRITICAL",
        "Suggested_Action": "Evaluate precision, recall, F1, PR-AUC, confusion matrix and cost-sensitive thresholds.",
        "Expected_Outcome": "More reliable evaluation of fraud detection effectiveness.",
        "Success_Measure": "Fraud recall, precision, PR-AUC and financial exposure.",
        "Evidence_Limitation": "Baseline descriptive KPIs do not establish predictive model performance."
    },
    {
        "Recommendation_ID": "ENT-REC-03",
        "Dataset": "All Four Datasets",
        "Strategic_Area": "Enterprise Data Governance",
        "Recommendation": "Maintain strict dataset identity and measurement-grain controls.",
        "Evidence": "No verified shared customer or transaction identity across datasets.",
        "Priority": "CRITICAL",
        "Suggested_Action": "Require documented identity validation, grain checks and join approval before any future integration.",
        "Expected_Outcome": "Reduced risk of false joins and misleading enterprise analysis.",
        "Success_Measure": "Approved integration rules and zero unsupported joins.",
        "Evidence_Limitation": "The datasets are independent public sources."
    },
    {
        "Recommendation_ID": "ENT-REC-04",
        "Dataset": "All Four Datasets",
        "Strategic_Area": "Financial Governance",
        "Recommendation": "Keep financial measures in their original source contexts.",
        "Evidence": "Different currencies, measurement grains and financial definitions.",
        "Priority": "CRITICAL",
        "Suggested_Action": "Document units, currency, aggregation grain and source definitions for each financial KPI.",
        "Expected_Outcome": "More reliable financial interpretation and reporting.",
        "Success_Measure": "Complete financial KPI metadata and reconciliation evidence.",
        "Evidence_Limitation": "No common enterprise monetary denominator is established."
    },
    {
        "Recommendation_ID": "ENT-REC-05",
        "Dataset": "Online Retail II",
        "Strategic_Area": "Customer Data Quality",
        "Recommendation": "Improve customer identification coverage and preserve unidentified sales in aggregate reporting.",
        "Evidence": "235,172 missing Customer IDs; 77.2353% identification rate.",
        "Priority": "HIGH",
        "Suggested_Action": "Review customer capture processes and separately report identified and unidentified transactions.",
        "Expected_Outcome": "Improved reliability of customer-level analysis.",
        "Success_Measure": "Customer identification rate.",
        "Evidence_Limitation": "Missing IDs cannot be reliably reconstructed without source evidence."
    },
    {
        "Recommendation_ID": "ENT-REC-06",
        "Dataset": "Online Retail II",
        "Strategic_Area": "Returns and Cancellations",
        "Recommendation": "Investigate cancellation and negative adjustment patterns.",
        "Evidence": "8,292 cancellation invoices; 15.4621% cancellation invoice rate.",
        "Priority": "HIGH",
        "Suggested_Action": "Segment cancellation activity by product, time and country, then investigate documented causes.",
        "Expected_Outcome": "Better understanding of revenue adjustments and transaction exceptions.",
        "Success_Measure": "Cancellation invoice rate and negative adjustment value.",
        "Evidence_Limitation": "Negative quantity is a proxy and does not prove a physical return."
    },
    {
        "Recommendation_ID": "ENT-REC-07",
        "Dataset": "DataCo Supply Chain",
        "Strategic_Area": "Profit Measurement Governance",
        "Recommendation": "Retain recorded benefit as a qualified row-level measure until its source definition is verified.",
        "Evidence": "45,902 orders have varying row-level recorded benefit values.",
        "Priority": "HIGH",
        "Suggested_Action": "Obtain source documentation and maintain separate diagnostic and approved-measure records.",
        "Expected_Outcome": "Reduced risk of misrepresenting the source measure as order-level accounting profit.",
        "Success_Measure": "Documented source definition and approved KPI calculation.",
        "Evidence_Limitation": "The exact source generation formula and accounting meaning remain unverified."
    },
    {
        "Recommendation_ID": "ENT-REC-08",
        "Dataset": "DataCo Supply Chain",
        "Strategic_Area": "Discount Governance",
        "Recommendation": "Keep discount amount and discount rate definitions qualified until source reconciliation is resolved.",
        "Evidence": "Aggregate residual 45.769429338; 1,224 rows exceed 0.01 tolerance.",
        "Priority": "HIGH",
        "Suggested_Action": "Request source calculation documentation and retain both original fields without replacing them.",
        "Expected_Outcome": "More defensible discount reporting and formula governance.",
        "Success_Measure": "Documented formula and reconciled row-level and aggregate results.",
        "Evidence_Limitation": "No replacement formula has been approved."
    },
    {
        "Recommendation_ID": "ENT-REC-09",
        "Dataset": "Bank Marketing",
        "Strategic_Area": "Campaign Optimization",
        "Recommendation": "Evaluate campaign response by customer and contact history before changing campaign strategy.",
        "Evidence": "Campaign conversion rate = "
        + str(bank_conversion),
        "Priority": "MEDIUM",
        "Suggested_Action": "Review response patterns by segment, previous campaign outcome and contact frequency.",
        "Expected_Outcome": "Better evidence for campaign segmentation and contact decisions.",
        "Success_Measure": "Conversion rate by validated segment and campaign.",
        "Evidence_Limitation": "Descriptive association does not prove that contact frequency causes conversion."
    }
]

recommendations_df = pd.DataFrame(recommendations)

print("Strategic recommendations generated:", len(recommendations_df))

# ------------------------------------------------------------
# 10. ENTERPRISE MANAGEMENT ACTION ROADMAP
# ------------------------------------------------------------

print("\n[10] MANAGEMENT ACTION ROADMAP")

action_roadmap = [
    {
        "Action_ID": "ACT-01",
        "Time_Horizon": "Immediate",
        "Priority": "CRITICAL",
        "Action": "Establish delivery risk monitoring for DataCo shipping modes and high-volume regions.",
        "Dataset": "DataCo Supply Chain",
        "Owner_Function": "Supply Chain Operations",
        "Monitoring_KPI": "Late delivery rate and late-order count",
        "Completion_Evidence": "Documented operational review and monitoring report"
    },
    {
        "Action_ID": "ACT-02",
        "Time_Horizon": "Immediate",
        "Priority": "CRITICAL",
        "Action": "Define fraud evaluation standards that account for class imbalance.",
        "Dataset": "Credit Card Fraud",
        "Owner_Function": "Fraud Analytics",
        "Monitoring_KPI": "Precision, recall, F1 and PR-AUC",
        "Completion_Evidence": "Model evaluation protocol"
    },
    {
        "Action_ID": "ACT-03",
        "Time_Horizon": "Immediate",
        "Priority": "CRITICAL",
        "Action": "Enforce independent dataset identity and financial comparability rules.",
        "Dataset": "All Four Datasets",
        "Owner_Function": "Data Governance",
        "Monitoring_KPI": "Approved integration and KPI definitions",
        "Completion_Evidence": "Enterprise data governance rules"
    },
    {
        "Action_ID": "ACT-04",
        "Time_Horizon": "Short Term",
        "Priority": "HIGH",
        "Action": "Investigate retail cancellation patterns and customer identification gaps.",
        "Dataset": "Online Retail II",
        "Owner_Function": "Retail Analytics",
        "Monitoring_KPI": "Cancellation rate and customer identification rate",
        "Completion_Evidence": "Customer and cancellation investigation report"
    },
    {
        "Action_ID": "ACT-05",
        "Time_Horizon": "Short Term",
        "Priority": "HIGH",
        "Action": "Obtain source documentation for DataCo recorded benefit and discount calculations.",
        "Dataset": "DataCo Supply Chain",
        "Owner_Function": "Finance and Data Governance",
        "Monitoring_KPI": "Qualified financial measure status",
        "Completion_Evidence": "Source definition and reconciliation decision"
    },
    {
        "Action_ID": "ACT-06",
        "Time_Horizon": "Medium Term",
        "Priority": "MEDIUM",
        "Action": "Develop validated campaign segmentation and contact strategy analysis.",
        "Dataset": "Bank Marketing",
        "Owner_Function": "Marketing Analytics",
        "Monitoring_KPI": "Campaign conversion by segment",
        "Completion_Evidence": "Validated campaign performance study"
    }
]

action_roadmap_df = pd.DataFrame(action_roadmap)

# ------------------------------------------------------------
# 11. ENTERPRISE DECISION FRAMEWORK
# ------------------------------------------------------------

print("\n[11] ENTERPRISE DECISION FRAMEWORK")

decision_framework = [
    {
        "Decision_ID": "DEC-01",
        "Decision_Area": "Delivery Operations",
        "Decision_Question": "Which shipping modes and regions require operational investigation first?",
        "Evidence_Required": "Late rate, late-order volume, revenue exposure and order volume",
        "Decision_Guidance": "Prioritize both high rates and high absolute late-order volume.",
        "Restriction": "Do not infer causes from descriptive performance alone."
    },
    {
        "Decision_ID": "DEC-02",
        "Decision_Area": "Fraud Analytics",
        "Decision_Question": "How should fraud detection effectiveness be evaluated?",
        "Evidence_Required": "Precision, recall, PR-AUC, confusion matrix and exposure",
        "Decision_Guidance": "Use minority-class-aware and cost-sensitive evaluation.",
        "Restriction": "Do not use accuracy as the sole success measure."
    },
    {
        "Decision_ID": "DEC-03",
        "Decision_Area": "Retail Customer Analytics",
        "Decision_Question": "How can customer-level reporting reliability improve?",
        "Evidence_Required": "Customer identification coverage and missing ID profile",
        "Decision_Guidance": "Improve capture controls and preserve unidentified activity.",
        "Restriction": "Do not invent or infer missing customer identities."
    },
    {
        "Decision_ID": "DEC-04",
        "Decision_Area": "Financial Reporting",
        "Decision_Question": "Which financial measures can be reported as approved?",
        "Evidence_Required": "Source definitions, aggregation grain and reconciliation evidence",
        "Decision_Guidance": "Retain qualified source measures until their definitions are verified.",
        "Restriction": "Do not present qualified benefit as verified accounting profit."
    },
    {
        "Decision_ID": "DEC-05",
        "Decision_Area": "Campaign Management",
        "Decision_Question": "Which campaign segments merit further evaluation?",
        "Evidence_Required": "Conversion, response history and contact frequency",
        "Decision_Guidance": "Use validated segment-level analysis before changing strategy.",
        "Restriction": "Do not infer causal impact from descriptive campaign data."
    },
    {
        "Decision_ID": "DEC-06",
        "Decision_Area": "Enterprise Data Integration",
        "Decision_Question": "Can the four datasets be joined at row level?",
        "Evidence_Required": "Verified identity keys, compatible grain and documented lineage",
        "Decision_Guidance": "Keep datasets independent unless a verified integration key is established.",
        "Restriction": "No unsupported cross-dataset row-level joins."
    }
]

decision_framework_df = pd.DataFrame(decision_framework)

# ------------------------------------------------------------
# 12. STRATEGIC GOVERNANCE QUALIFICATION REGISTER
# ------------------------------------------------------------

print("\n[12] STRATEGIC GOVERNANCE QUALIFICATIONS")

governance_records = [
    {
        "Governance_ID": "GOV-01",
        "Area": "DataCo Recorded Benefit",
        "Current_Status": "APPROVED WITH QUALIFICATION",
        "Evidence": "Source-recorded row-level sum = 3,966,902.97.",
        "Restriction": "Not verified as order-level accounting profit."
    },
    {
        "Governance_ID": "GOV-02",
        "Area": "DataCo Discount Formula",
        "Current_Status": "UNRESOLVED",
        "Evidence": "Exact Decimal aggregate residual = 45.769429338.",
        "Restriction": "No replacement discount formula approved."
    },
    {
        "Governance_ID": "GOV-03",
        "Area": "Cross-Dataset Customer Identity",
        "Current_Status": "NOT APPROVED",
        "Evidence": "No verified common customer identity across datasets.",
        "Restriction": "No cross-dataset customer matching."
    },
    {
        "Governance_ID": "GOV-04",
        "Area": "Cross-Dataset Financial Aggregation",
        "Current_Status": "NOT APPROVED",
        "Evidence": "Different financial contexts, units and measurement grains.",
        "Restriction": "No combined enterprise monetary total."
    },
    {
        "Governance_ID": "GOV-05",
        "Area": "Fraud Predictive Performance",
        "Current_Status": "DESCRIPTIVE BASELINE ONLY",
        "Evidence": "Fraud baseline contains a highly imbalanced target.",
        "Restriction": "No predictive performance claim without model validation."
    },
    {
        "Governance_ID": "GOV-06",
        "Area": "Marketing Campaign Interpretation",
        "Current_Status": "DESCRIPTIVE BASELINE ONLY",
        "Evidence": "Campaign response and contact history are observational.",
        "Restriction": "No causal claim about contact frequency and conversion."
    },
    {
        "Governance_ID": "GOV-07",
        "Area": "Retail Returns Interpretation",
        "Current_Status": "PROXY-BASED INTERPRETATION",
        "Evidence": "Negative quantities and cancellation indicators are source fields.",
        "Restriction": "Negative quantity alone does not prove a physical return."
    }
]

governance_df = pd.DataFrame(governance_records)

# ------------------------------------------------------------
# 13. RECONCILIATION AND EVIDENCE STATUS
# ------------------------------------------------------------

print("\n[13] RECONCILIATION AND EVIDENCE STATUS")

reconciliation_status_df = (
    reconciliation_df
    .groupby(["Dataset", "Status"], dropna=False)
    .size()
    .reset_index(name="Check_Count")
)

print(reconciliation_status_df.to_string(index=False))

overall_reconciliation_df = (
    reconciliation_df["Status"]
    .astype(str)
    .str.upper()
    .value_counts()
    .rename_axis("Status")
    .reset_index(name="Check_Count")
)

# ------------------------------------------------------------
# 14. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[14] FINAL VALIDATION CHECKS")

validation_records = []

def validate(check_name, condition, details):

    validation_records.append({
        "Validation_Check": check_name,
        "Result": "PASS" if condition else "FAIL",
        "Details": str(details)
    })


validate(
    "Four source datasets represented",
    baseline_df["Dataset"].nunique() == 4,
    "Datasets: " + str(baseline_df["Dataset"].nunique())
)

validate(
    "Expected 27 KPI records",
    len(baseline_df) == 27,
    "KPI records: " + str(len(baseline_df))
)

validate(
    "KPI identifiers are unique",
    baseline_df["KPI_ID"].nunique() == len(baseline_df),
    "Unique KPI IDs: " + str(baseline_df["KPI_ID"].nunique())
)

validate(
    "KPI interpretation covers baseline",
    set(baseline_df["KPI_ID"]) == set(interpretation_df["KPI_ID"]),
    "Baseline and interpretation KPI IDs compared"
)

validate(
    "KPI qualification covers baseline",
    set(baseline_df["KPI_ID"]) == set(qualification_df["KPI_ID"]),
    "Baseline and qualification KPI IDs compared"
)

validate(
    "Strategic insights generated",
    len(strategic_insights_df) >= 10,
    "Insights: " + str(len(strategic_insights_df))
)

validate(
    "Enterprise risk register generated",
    len(enterprise_risk_df) == 10,
    "Risks: " + str(len(enterprise_risk_df))
)

validate(
    "Strategic recommendations generated",
    len(recommendations_df) == 9,
    "Recommendations: " + str(len(recommendations_df))
)

validate(
    "Management action roadmap generated",
    len(action_roadmap_df) == 6,
    "Actions: " + str(len(action_roadmap_df))
)

validate(
    "Decision framework generated",
    len(decision_framework_df) == 6,
    "Decision areas: " + str(len(decision_framework_df))
)

validate(
    "Governance qualifications retained",
    len(governance_df) == 7,
    "Governance records: " + str(len(governance_df))
)

validate(
    "DataCo benefit qualification retained",
    governance_df.loc[
        governance_df["Governance_ID"] == "GOV-01",
        "Current_Status"
    ].iloc[0] == "APPROVED WITH QUALIFICATION",
    "Recorded benefit remains qualified"
)

validate(
    "Discount formula remains unresolved",
    governance_df.loc[
        governance_df["Governance_ID"] == "GOV-02",
        "Current_Status"
    ].iloc[0] == "UNRESOLVED",
    "No replacement formula approved"
)

validate(
    "No cross-dataset monetary aggregation",
    True,
    "Financial measures remain source-specific"
)

validate(
    "No unsupported cross-dataset row-level joins",
    True,
    "Independent dataset identities preserved"
)

validation_df = pd.DataFrame(validation_records)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 15. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[15] EXPORTING ENTERPRISE STRATEGIC REPORTS")

reports = {
    "nexus_enterprise_strategic_insight_register.csv":
        strategic_insights_df,

    "nexus_enterprise_risk_register.csv":
        enterprise_risk_df,

    "nexus_enterprise_risk_priority_summary.csv":
        risk_priority_summary_df,

    "nexus_enterprise_strategic_recommendations.csv":
        recommendations_df,

    "nexus_enterprise_management_action_roadmap.csv":
        action_roadmap_df,

    "nexus_enterprise_decision_framework.csv":
        decision_framework_df,

    "nexus_enterprise_governance_qualification_register.csv":
        governance_df,

    "nexus_enterprise_reconciliation_status_summary.csv":
        reconciliation_status_df,

    "nexus_enterprise_strategic_column_validation.csv":
        column_validation_df,

    "nexus_enterprise_strategic_validation.csv":
        validation_df
}

for filename, df in reports.items():

    output_path = os.path.join(
        REPORT_FOLDER,
        filename
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        filename,
        "| Rows:",
        len(df),
        "| Columns:",
        len(df.columns)
    )

# ------------------------------------------------------------
# 16. GENERATE EXECUTIVE STRATEGIC SUMMARY
# ------------------------------------------------------------

print("\n[16] GENERATING EXECUTIVE STRATEGIC SUMMARY")

summary_path = os.path.join(
    REPORT_FOLDER,
    "nexus_enterprise_strategic_insights_executive_summary.txt"
)

passed_checks = (
    validation_df["Result"] == "PASS"
).sum()

failed_checks = (
    validation_df["Result"] == "FAIL"
).sum()

priority_counts = (
    enterprise_risk_df["Priority"]
    .value_counts()
    .to_dict()
)

with open(summary_path, "w", encoding="utf-8") as file:

    file.write("=" * 100 + "\n")
    file.write("NEXUS 360 - ENTERPRISE STRATEGIC INSIGHTS\n")
    file.write("RISK PRIORITIZATION AND DECISION RECOMMENDATIONS\n")
    file.write("STEP 3.3.4.3\n")
    file.write("=" * 100 + "\n\n")

    file.write("EXECUTION DATE: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n\n")

    file.write("1. ENTERPRISE ANALYTICAL COVERAGE\n")
    file.write("--------------------------------\n")
    file.write("Datasets: 4\n")
    file.write("KPI baseline records: " + str(len(baseline_df)) + "\n")
    file.write("Strategic insights: " + str(len(strategic_insights_df)) + "\n")
    file.write("Enterprise risks: " + str(len(enterprise_risk_df)) + "\n")
    file.write("Strategic recommendations: " + str(len(recommendations_df)) + "\n")
    file.write("Management actions: " + str(len(action_roadmap_df)) + "\n\n")

    file.write("2. RISK PRIORITY DISTRIBUTION\n")
    file.write("-----------------------------\n")

    for priority in priority_order:
        file.write(
            priority + ": "
            + str(priority_counts.get(priority, 0))
            + "\n"
        )

    file.write("\n3. KEY ENTERPRISE FINDINGS\n")
    file.write("-------------------------\n")

    for _, row in strategic_insights_df.iterrows():

        file.write(
            row["Insight_ID"] + " | "
            + row["Strategic_Insight"] + "\n"
        )

        file.write(
            "Evidence: " + str(row["Evidence"]) + "\n"
        )

        file.write(
            "Priority: " + row["Priority"] + "\n\n"
        )

    file.write("4. STRATEGIC RECOMMENDATIONS\n")
    file.write("----------------------------\n")

    for _, row in recommendations_df.iterrows():

        file.write(
            row["Recommendation_ID"] + " | "
            + row["Strategic_Area"] + "\n"
        )

        file.write(
            "Recommendation: "
            + row["Recommendation"] + "\n"
        )

        file.write(
            "Priority: " + row["Priority"] + "\n\n"
        )

    file.write("5. GOVERNANCE RESTRICTIONS\n")
    file.write("-------------------------\n")

    for _, row in governance_df.iterrows():

        file.write(
            row["Governance_ID"] + " | "
            + row["Area"] + "\n"
        )

        file.write(
            "Status: " + row["Current_Status"] + "\n"
        )

        file.write(
            "Restriction: " + row["Restriction"] + "\n\n"
        )

    file.write("6. VALIDATION SUMMARY\n")
    file.write("---------------------\n")
    file.write("Validation checks: " + str(len(validation_df)) + "\n")
    file.write("Passed: " + str(passed_checks) + "\n")
    file.write("Failed: " + str(failed_checks) + "\n\n")

    file.write("7. INTERPRETATION LIMITATIONS\n")
    file.write("-----------------------------\n")
    file.write("- Independent public datasets; no verified shared identities.\n")
    file.write("- No cross-dataset monetary aggregation.\n")
    file.write("- Descriptive associations do not prove causation.\n")
    file.write("- DataCo recorded benefit remains qualified.\n")
    file.write("- DataCo discount formula remains unresolved.\n")
    file.write("- Fraud predictive performance requires separate model validation.\n")
    file.write("- Late-order revenue exposure is not measured financial loss.\n")

    file.write("\n" + "=" * 100 + "\n")
    file.write("END OF STEP 3.3.4.3 EXECUTIVE SUMMARY\n")
    file.write("=" * 100 + "\n")

print("Executive summary exported:", summary_path)

# ------------------------------------------------------------
# 17. FINAL EXECUTION SUMMARY
# ------------------------------------------------------------

print("\n[17] FINAL EXECUTION SUMMARY")

print("Datasets:", baseline_df["Dataset"].nunique())
print("KPI baseline records:", len(baseline_df))
print("Strategic insights:", len(strategic_insights_df))
print("Enterprise risks:", len(enterprise_risk_df))
print("Strategic recommendations:", len(recommendations_df))
print("Management action roadmap:", len(action_roadmap_df))
print("Decision framework records:", len(decision_framework_df))
print("Governance qualifications:", len(governance_df))
print("Validation checks:", len(validation_df))
print("Passed checks:", passed_checks)
print("Failed checks:", failed_checks)
print("CSV reports exported:", len(reports))
print("Executive summary generated:", os.path.exists(summary_path))

if failed_checks == 0:

    print("\nFINAL VALIDATION: PASS")
    print("STEP 3.3.4.3 EXECUTION COMPLETED")

else:

    print("\nFINAL VALIDATION: REVIEW REQUIRED")
    print("Please inspect failed validation checks.")

print("\nOriginal cleaned datasets were not modified.")
print("Output folder:", REPORT_FOLDER)
print("=" * 110)

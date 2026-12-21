
import os
import pandas as pd
from datetime import datetime

# ================================================================
# NEXUS 360 - ENTERPRISE DECISION PRIORITIZATION
# STEP 3.3.4.4
# ================================================================

print("=" * 110)
print("NEXUS 360 - ENTERPRISE DECISION PRIORITIZATION")
print("STRATEGIC ACTION ROADMAP AND MANAGEMENT DECISION FRAMEWORK")
print("STEP 3.3.4.4")
print("=" * 110)

# ------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------

ROOT = (
    r"D:\Real_Life_Problems"
    r"\NEXUS_360_Enterprise_Intelligence"
)

REPORT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(REPORT_DIR, exist_ok=True)

print("\n[1] PROJECT PATH VALIDATION")
print("Project root:", ROOT)
print("Report folder:", REPORT_DIR)

if not os.path.isdir(ROOT):
    raise FileNotFoundError("NEXUS 360 project folder not found.")

# ------------------------------------------------
# 2. INPUT FILE VALIDATION
# ------------------------------------------------

input_files = {
    "KPI Baseline":
        "nexus_enterprise_kpi_baseline.csv",

    "Strategic Insights":
        "nexus_enterprise_strategic_insight_register.csv",

    "Enterprise Risk Register":
        "nexus_enterprise_risk_register.csv",

    "Strategic Recommendations":
        "nexus_enterprise_strategic_recommendations.csv",

    "Management Action Roadmap":
        "nexus_enterprise_management_action_roadmap.csv",

    "Governance Qualifications":
        "nexus_enterprise_governance_qualification_register.csv"
}

print("\n[2] INPUT FILE VALIDATION")

input_data = {}
input_validation = []

for name, filename in input_files.items():

    path = os.path.join(REPORT_DIR, filename)

    exists = os.path.isfile(path)

    print(
        name,
        "|",
        filename,
        "|",
        "AVAILABLE" if exists else "MISSING"
    )

    input_validation.append({
        "Input_Name": name,
        "File_Name": filename,
        "Availability": "PASS" if exists else "FAIL"
    })

    if not exists:
        raise FileNotFoundError(
            "Required input file missing: " + path
        )

# ------------------------------------------------
# 3. LOAD SOURCE REPORTS
# ------------------------------------------------

print("\n[3] LOADING ENTERPRISE SOURCE REPORTS")

for name, filename in input_files.items():

    path = os.path.join(REPORT_DIR, filename)

    df = pd.read_csv(path, encoding="utf-8-sig")

    input_data[name] = df

    print(
        name,
        ":",
        df.shape
    )

baseline_df = input_data["KPI Baseline"]
insights_df = input_data["Strategic Insights"]
risk_df = input_data["Enterprise Risk Register"]
recommendations_df = input_data["Strategic Recommendations"]
existing_roadmap_df = input_data["Management Action Roadmap"]
governance_df = input_data["Governance Qualifications"]

# ------------------------------------------------
# 4. SOURCE STRUCTURE VALIDATION
# ------------------------------------------------

print("\n[4] SOURCE STRUCTURE VALIDATION")

required_columns = {
    "KPI Baseline": ["KPI_ID"],
}

column_validation = []

for name, columns in required_columns.items():

    df = input_data[name]

    for column in columns:

        passed = column in df.columns

        column_validation.append({
            "Source_Report": name,
            "Required_Column": column,
            "Result": "PASS" if passed else "FAIL"
        })

        if not passed:
            raise ValueError(
                "Required column missing: "
                + column
                + " in "
                + name
            )

print("KPI baseline required columns validated.")
print("All six source reports loaded.")

# ------------------------------------------------
# 5. DECISION PRIORITIZATION FRAMEWORK
# ------------------------------------------------

print("\n[5] DEFINING DECISION PRIORITIZATION FRAMEWORK")

# All scores are management judgments on a 1-5 scale.
# They are not predictive probabilities.

# Weighted score:
# Business Impact       = 35%
# Urgency               = 30%
# Implementation Ease  = 20%
# Governance Readiness  = 15%

WEIGHTS = {
    "Impact": 0.35,
    "Urgency": 0.30,
    "Feasibility": 0.20,
    "Readiness": 0.15
}

def calculate_score(impact, urgency, feasibility, readiness):

    score = (
        impact * WEIGHTS["Impact"]
        + urgency * WEIGHTS["Urgency"]
        + feasibility * WEIGHTS["Feasibility"]
        + readiness * WEIGHTS["Readiness"]
    )

    return round(score, 2)


def classify_priority(score):

    if score >= 4.00:
        return "CRITICAL"

    elif score >= 3.50:
        return "HIGH"

    elif score >= 3.00:
        return "MEDIUM"

    else:
        return "MONITOR"


# ------------------------------------------------
# 6. ENTERPRISE DECISION ACTION REGISTER
# ------------------------------------------------

print("\n[6] BUILDING ENTERPRISE DECISION ACTION REGISTER")

actions = [

    {
        "Action_ID": "NDA-01",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Delivery Operations",
        "Decision_Area": "Reduce late delivery exposure",
        "Business_Problem":
            "36,048 orders are classified as late, representing 54.8242% of orders.",
        "Evidence":
            "36,048 late orders; late-order revenue exposure 18,082,555.30.",
        "Recommended_Action":
            "Investigate fulfillment bottlenecks, carrier performance, warehouse processing and delivery commitments.",
        "Impact": 5,
        "Urgency": 5,
        "Feasibility": 3,
        "Readiness": 4,
        "Time_Horizon": "Short-term",
        "Owner": "Supply Chain Operations Manager",
        "Resources": "Delivery operations team, carrier data, warehouse reports",
        "Dependency": "Order-level fulfillment and shipping-mode analysis",
        "Success_Metric":
            "Reduce late delivery rate from the 54.8242% baseline.",
        "Baseline": "54.8242% late orders",
        "Target_Type": "Management target to be approved",
        "Governance":
            "Revenue exposure is not equivalent to financial loss."
    },

    {
        "Action_ID": "NDA-02",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Shipping Mode",
        "Decision_Area": "Review First and Second Class delivery performance",
        "Business_Problem":
            "First and Second Class have particularly high late delivery rates.",
        "Evidence":
            "First Class 95.2674%; Second Class 76.7178% late.",
        "Recommended_Action":
            "Review carrier service commitments, dispatch cutoffs, transit planning and shipping-mode allocation.",
        "Impact": 5,
        "Urgency": 5,
        "Feasibility": 4,
        "Readiness": 4,
        "Time_Horizon": "Short-term",
        "Owner": "Logistics and Carrier Manager",
        "Resources": "Carrier performance data, dispatch records, operations team",
        "Dependency": "NDA-01",
        "Success_Metric":
            "Reduce First Class and Second Class late delivery rates.",
        "Baseline": "First Class 95.2674%; Second Class 76.7178%",
        "Target_Type": "Mode-specific targets to be approved",
        "Governance":
            "Delivery status and numeric shipping delay are distinct measures."
    },

    {
        "Action_ID": "NDA-03",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Product Operations",
        "Decision_Area": "Prioritize high-revenue late-delivery products",
        "Business_Problem":
            "Several high-revenue products also have substantial late-order exposure.",
        "Evidence":
            "Perfect Fitness Perfect Rip Deck: 11,211 late order-product combinations.",
        "Recommended_Action":
            "Review inventory availability, replenishment, picking, packing and fulfillment capacity for high-exposure products.",
        "Impact": 5,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 4,
        "Time_Horizon": "Short-term",
        "Owner": "Product and Inventory Manager",
        "Resources": "Inventory records, product demand reports, warehouse team",
        "Dependency": "NDA-01",
        "Success_Metric":
            "Reduce late order-product combinations for prioritized products.",
        "Baseline": "Perfect Rip Deck: 11,211 late combinations",
        "Target_Type": "Product-level targets to be approved",
        "Governance":
            "Product-level delivery counts represent order-product combinations."
    },

    {
        "Action_ID": "NDA-04",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Regional Operations",
        "Decision_Area": "Investigate high-volume regional delivery risk",
        "Business_Problem":
            "Some high-volume regions show late delivery rates above the overall benchmark.",
        "Evidence":
            "Western Europe and Central America are important high-volume areas.",
        "Recommended_Action":
            "Investigate regional carrier capacity, fulfillment routing, delivery infrastructure and service-level commitments.",
        "Impact": 4,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 3,
        "Time_Horizon": "Medium-term",
        "Owner": "Regional Operations Manager",
        "Resources": "Regional logistics data, carrier partners, operations analysts",
        "Dependency": "NDA-01",
        "Success_Metric":
            "Reduce late delivery rate in selected high-volume regions.",
        "Baseline": "Overall late rate 54.8242%",
        "Target_Type": "Region-specific targets to be approved",
        "Governance":
            "Regional differences are descriptive; causation has not been established."
    },

    {
        "Action_ID": "NDA-05",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Financial Data Governance",
        "Decision_Area": "Resolve discount calculation and reconciliation differences",
        "Business_Problem":
            "Discount amount and sales-to-item-total differences are not fully reconciled.",
        "Evidence":
            "Aggregate residual 45.769429; 1,224 rows exceed 0.01 absolute difference.",
        "Recommended_Action":
            "Obtain source calculation specifications and document the authoritative discount calculation.",
        "Impact": 4,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 2,
        "Time_Horizon": "Medium-term",
        "Owner": "Finance Data Governance Lead",
        "Resources": "Source documentation, finance team, data engineering",
        "Dependency": "Source-system formula documentation",
        "Success_Metric":
            "Document and validate an approved source calculation or retain an explicit unresolved status.",
        "Baseline": "Residual 45.769429",
        "Target_Type": "Documented reconciliation outcome",
        "Governance":
            "No replacement discount formula is currently approved."
    },

    {
        "Action_ID": "NDA-06",
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Profit Measurement",
        "Decision_Area": "Strengthen recorded benefit and profit governance",
        "Business_Problem":
            "Recorded benefit varies across transaction lines within many orders.",
        "Evidence":
            "45,902 orders have varying row-level recorded profit values.",
        "Recommended_Action":
            "Obtain source field definitions and accounting rules; preserve the qualified row-level sum until clarified.",
        "Impact": 4,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 2,
        "Time_Horizon": "Medium-term",
        "Owner": "Finance Controller and Data Governance Lead",
        "Resources": "Source data dictionary, finance documentation, data engineering",
        "Dependency": "Source accounting definitions",
        "Success_Metric":
            "Approved business definition and documented calculation grain.",
        "Baseline": "3,966,902.97 source-recorded row-level sum",
        "Target_Type": "Definition and reconciliation approval",
        "Governance":
            "Recorded benefit is not verified order-level accounting profit."
    },

    {
        "Action_ID": "NDA-07",
        "Dataset": "Online Retail II",
        "Business_Domain": "Customer Data Quality",
        "Decision_Area": "Improve customer identification coverage",
        "Business_Problem":
            "A substantial share of retail transaction records has missing Customer IDs.",
        "Evidence":
            "235,172 missing Customer IDs; identification rate 77.2353%.",
        "Recommended_Action":
            "Review customer capture processes and improve customer identification at transaction entry.",
        "Impact": 4,
        "Urgency": 3,
        "Feasibility": 3,
        "Readiness": 3,
        "Time_Horizon": "Medium-term",
        "Owner": "Retail CRM and Data Quality Manager",
        "Resources": "POS processes, CRM systems, data quality team",
        "Dependency": "Customer identification process review",
        "Success_Metric":
            "Improve customer identification coverage in future transactions.",
        "Baseline": "77.2353% identification rate",
        "Target_Type": "Coverage target to be approved",
        "Governance":
            "Do not infer missing customer identities or force unsupported customer matches."
    },

    {
        "Action_ID": "NDA-08",
        "Dataset": "Online Retail II",
        "Business_Domain": "Returns and Cancellations",
        "Decision_Area": "Investigate cancellations and negative adjustments",
        "Business_Problem":
            "Cancellations and negative adjustments materially affect net sales.",
        "Evidence":
            "8,292 cancellation invoices; negative adjustments total -1,621,100.32.",
        "Recommended_Action":
            "Review cancellation reasons, return workflows, product issues and order processing exceptions.",
        "Impact": 4,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 3,
        "Time_Horizon": "Medium-term",
        "Owner": "Retail Operations Manager",
        "Resources": "Order records, customer service records, returns team",
        "Dependency": "Cancellation reason data availability",
        "Success_Metric":
            "Establish cancellation reason coverage and monitor cancellation rate.",
        "Baseline": "15.4621% cancellation invoice rate",
        "Target_Type": "Reason-specific improvement targets",
        "Governance":
            "Negative quantity is a return-like proxy, not proof of physical returns."
    },

    {
        "Action_ID": "NDA-09",
        "Dataset": "Credit Card Fraud",
        "Business_Domain": "Fraud Risk Monitoring",
        "Decision_Area": "Improve fraud detection evaluation",
        "Business_Problem":
            "Fraudulent transactions represent a very small proportion of observations.",
        "Evidence":
            "473 fraud transactions; fraud rate approximately 0.1667%.",
        "Recommended_Action":
            "Evaluate detection approaches using precision, recall, PR-AUC, false-negative cost and time-based validation.",
        "Impact": 5,
        "Urgency": 4,
        "Feasibility": 3,
        "Readiness": 3,
        "Time_Horizon": "Medium-term",
        "Owner": "Fraud Analytics Manager",
        "Resources": "Fraud analysts, model development, validation data",
        "Dependency": "Class-imbalance-aware evaluation framework",
        "Success_Metric":
            "Demonstrate validated fraud detection performance using suitable imbalance-aware metrics.",
        "Baseline": "473 fraud observations; 0.1667% fraud rate",
        "Target_Type": "Model performance targets to be approved",
        "Governance":
            "Do not use accuracy alone; no predictive performance is established by the baseline."
    },

    {
        "Action_ID": "NDA-10",
        "Dataset": "Bank Marketing",
        "Business_Domain": "Campaign Performance",
        "Decision_Area": "Improve campaign response measurement",
        "Business_Problem":
            "Observed campaign conversion provides a baseline but does not explain causal campaign effectiveness.",
        "Evidence":
            "5,289 successful responses; 11.6985% observed conversion.",
        "Recommended_Action":
            "Analyze campaign response by customer characteristics, contact frequency and previous campaign outcome.",
        "Impact": 3,
        "Urgency": 3,
        "Feasibility": 4,
        "Readiness": 4,
        "Time_Horizon": "Medium-term",
        "Owner": "Marketing Analytics Manager",
        "Resources": "Campaign records, customer segmentation, marketing team",
        "Dependency": "Campaign measurement and segmentation definitions",
        "Success_Metric":
            "Improve campaign response measurement and identify actionable segments.",
        "Baseline": "11.6985% observed conversion",
        "Target_Type": "Campaign-specific targets to be approved",
        "Governance":
            "Historical response patterns do not establish causal campaign uplift."
    }
]

decision_records = []

for action in actions:

    score = calculate_score(
        action["Impact"],
        action["Urgency"],
        action["Feasibility"],
        action["Readiness"]
    )

    record = action.copy()

    record["Decision_Score"] = score
    record["Priority"] = classify_priority(score)

    decision_records.append(record)

decision_df = pd.DataFrame(decision_records)

print("Decision action records:", len(decision_df))

# ------------------------------------------------
# 7. DECISION PRIORITY RANKING
# ------------------------------------------------

print("\n[7] ENTERPRISE DECISION PRIORITY RANKING")

decision_df = decision_df.sort_values(
    by=["Decision_Score", "Impact", "Urgency"],
    ascending=[False, False, False]
).reset_index(drop=True)

decision_df["Priority_Rank"] = (
    decision_df.index + 1
)

priority_columns = [
    "Priority_Rank",
    "Action_ID",
    "Decision_Area",
    "Dataset",
    "Decision_Score",
    "Priority",
    "Time_Horizon"
]

priority_df = decision_df[priority_columns].copy()

print(priority_df.to_string(index=False))

# ------------------------------------------------
# 8. PRIORITY SUMMARY
# ------------------------------------------------

print("\n[8] PRIORITY SUMMARY")

priority_summary_df = (
    decision_df
    .groupby("Priority")
    .agg(
        Action_Count=("Action_ID", "count"),
        Average_Score=("Decision_Score", "mean")
    )
    .reset_index()
)

priority_order = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "MONITOR": 4
}

priority_summary_df["Sort_Order"] = (
    priority_summary_df["Priority"]
    .map(priority_order)
)

priority_summary_df = (
    priority_summary_df
    .sort_values("Sort_Order")
    .drop(columns="Sort_Order")
)

print(priority_summary_df.to_string(index=False))

# ------------------------------------------------
# 9. IMPLEMENTATION ROADMAP
# ------------------------------------------------

print("\n[9] BUILDING IMPLEMENTATION ROADMAP")

roadmap_df = decision_df[
    [
        "Action_ID",
        "Decision_Area",
        "Dataset",
        "Priority",
        "Time_Horizon",
        "Owner",
        "Recommended_Action",
        "Resources",
        "Dependency",
        "Success_Metric",
        "Baseline",
        "Target_Type"
    ]
].copy()

roadmap_df["Implementation_Status"] = "PROPOSED"
roadmap_df["Approval_Status"] = "PENDING MANAGEMENT APPROVAL"

# ------------------------------------------------
# 10. ACTION DEPENDENCY REGISTER
# ------------------------------------------------

print("\n[10] BUILDING ACTION DEPENDENCY REGISTER")

dependency_df = decision_df[
    [
        "Action_ID",
        "Decision_Area",
        "Dependency",
        "Time_Horizon",
        "Priority"
    ]
].copy()

dependency_df["Dependency_Status"] = "TO BE VALIDATED"
dependency_df["Dependency_Type"] = "Operational or information dependency"

# ------------------------------------------------
# 11. SUCCESS INDICATOR REGISTER
# ------------------------------------------------

print("\n[11] BUILDING SUCCESS INDICATOR REGISTER")

success_df = decision_df[
    [
        "Action_ID",
        "Dataset",
        "Decision_Area",
        "Success_Metric",
        "Baseline",
        "Target_Type",
        "Owner"
    ]
].copy()

success_df["Measurement_Frequency"] = "To be defined by management"
success_df["Target_Approval"] = "PENDING"

# ------------------------------------------------
# 12. DATASET-SPECIFIC DECISION SUMMARY
# ------------------------------------------------

print("\n[12] DATASET-SPECIFIC DECISION SUMMARY")

dataset_summary_df = (
    decision_df
    .groupby("Dataset")
    .agg(
        Decision_Count=("Action_ID", "count"),
        Average_Decision_Score=("Decision_Score", "mean"),
        Highest_Decision_Score=("Decision_Score", "max")
    )
    .reset_index()
)

dataset_summary_df["Average_Decision_Score"] = (
    dataset_summary_df["Average_Decision_Score"].round(2)
)

print(dataset_summary_df.to_string(index=False))

# ------------------------------------------------
# 13. TIME HORIZON SUMMARY
# ------------------------------------------------

print("\n[13] TIME HORIZON SUMMARY")

horizon_df = (
    decision_df
    .groupby("Time_Horizon")
    .agg(
        Action_Count=("Action_ID", "count"),
        Average_Score=("Decision_Score", "mean")
    )
    .reset_index()
)

horizon_order = {
    "Short-term": 1,
    "Medium-term": 2,
    "Long-term": 3
}

horizon_df["Sort_Order"] = (
    horizon_df["Time_Horizon"]
    .map(horizon_order)
)

horizon_df = (
    horizon_df
    .sort_values("Sort_Order")
    .drop(columns="Sort_Order")
)

horizon_df["Average_Score"] = (
    horizon_df["Average_Score"].round(2)
)

print(horizon_df.to_string(index=False))

# ------------------------------------------------
# 14. GOVERNANCE AND DECISION QUALIFICATIONS
# ------------------------------------------------

print("\n[14] GOVERNANCE AND DECISION QUALIFICATIONS")

governance_records = [

    {
        "Qualification_ID": "DQ-01",
        "Area": "Cross-dataset identity",
        "Qualification":
            "No unsupported customer or transaction joins.",
        "Decision_Requirement":
            "Keep source datasets independent."
    },

    {
        "Qualification_ID": "DQ-02",
        "Area": "Financial comparability",
        "Qualification":
            "Monetary measures have different source contexts.",
        "Decision_Requirement":
            "Do not aggregate monetary totals across datasets."
    },

    {
        "Qualification_ID": "DQ-03",
        "Area": "DataCo recorded benefit",
        "Qualification":
            "Recorded benefit is a qualified row-level sum.",
        "Decision_Requirement":
            "Do not present it as verified order-level profit."
    },

    {
        "Qualification_ID": "DQ-04",
        "Area": "Discount formula",
        "Qualification":
            "Discount source calculation remains unresolved.",
        "Decision_Requirement":
            "Do not replace source values with an unapproved formula."
    },

    {
        "Qualification_ID": "DQ-05",
        "Area": "Fraud detection",
        "Qualification":
            "Fraud data is highly imbalanced.",
        "Decision_Requirement":
            "Use appropriate class-imbalance evaluation metrics."
    },

    {
        "Qualification_ID": "DQ-06",
        "Area": "Customer identification",
        "Qualification":
            "Online Retail II contains missing Customer IDs.",
        "Decision_Requirement":
            "Do not infer missing identities."
    },

    {
        "Qualification_ID": "DQ-07",
        "Area": "Causal interpretation",
        "Qualification":
            "Observed associations do not establish causality.",
        "Decision_Requirement":
            "Validate business interventions before claiming impact."
    }
]

governance_decision_df = pd.DataFrame(
    governance_records
)

print(
    "Governance qualifications:",
    len(governance_decision_df)
)

# ------------------------------------------------
# 15. DECISION VALIDATION
# ------------------------------------------------

print("\n[15] FINAL DECISION VALIDATION")

validation_records = []

def validate(name, condition, details):

    validation_records.append({
        "Validation_Check": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": details
    })


validate(
    "Six source reports loaded",
    len(input_data) == 6,
    "Loaded reports: " + str(len(input_data))
)

validate(
    "Expected KPI baseline available",
    len(baseline_df) == 27,
    "KPI records: " + str(len(baseline_df))
)

validate(
    "Strategic insight source available",
    len(insights_df) == 13,
    "Insights: " + str(len(insights_df))
)

validate(
    "Enterprise risk source available",
    len(risk_df) == 10,
    "Risks: " + str(len(risk_df))
)

validate(
    "Strategic recommendation source available",
    len(recommendations_df) == 9,
    "Recommendations: " + str(len(recommendations_df))
)

validate(
    "Existing management roadmap available",
    len(existing_roadmap_df) == 6,
    "Existing actions: " + str(len(existing_roadmap_df))
)

validate(
    "Governance source available",
    len(governance_df) == 7,
    "Governance records: " + str(len(governance_df))
)

validate(
    "Ten enterprise decision actions generated",
    len(decision_df) == 10,
    "Actions: " + str(len(decision_df))
)

validate(
    "Decision action identifiers unique",
    decision_df["Action_ID"].is_unique,
    "Unique action IDs: " + str(decision_df["Action_ID"].nunique())
)

validate(
    "Decision scores within 1-5",
    decision_df["Decision_Score"].between(1, 5).all(),
    "Scores use a 1-5 scale"
)

validate(
    "Priority classifications populated",
    decision_df["Priority"].notna().all(),
    "Priority categories assigned"
)

validate(
    "All four datasets represented",
    decision_df["Dataset"].nunique() == 4,
    "Datasets: " + str(decision_df["Dataset"].nunique())
)

validate(
    "Roadmap covers all decision actions",
    len(roadmap_df) == len(decision_df),
    "Roadmap records: " + str(len(roadmap_df))
)

validate(
    "Dependency register covers all actions",
    len(dependency_df) == len(decision_df),
    "Dependency records: " + str(len(dependency_df))
)

validate(
    "Success indicator register covers all actions",
    len(success_df) == len(decision_df),
    "Success indicators: " + str(len(success_df))
)

validate(
    "Governance qualifications retained",
    len(governance_decision_df) == 7,
    "Qualifications: " + str(len(governance_decision_df))
)

validate(
    "Management targets not falsely approved",
    (success_df["Target_Approval"] == "PENDING").all(),
    "All targets require management approval"
)

validate(
    "Decision scores use documented weights",
    abs(sum(WEIGHTS.values()) - 1.0) < 0.000001,
    "Total score weight: " + str(sum(WEIGHTS.values()))
)

validation_df = pd.DataFrame(validation_records)

print(validation_df.to_string(index=False))

passed = (
    validation_df["Result"] == "PASS"
).sum()

failed = (
    validation_df["Result"] == "FAIL"
).sum()

# ------------------------------------------------
# 16. EXPORT REPORTS
# ------------------------------------------------

print("\n[16] EXPORTING ENTERPRISE DECISION REPORTS")

reports = {
    "nexus_enterprise_decision_priority_register.csv":
        decision_df,

    "nexus_enterprise_decision_priority_ranking.csv":
        priority_df,

    "nexus_enterprise_decision_priority_summary.csv":
        priority_summary_df,

    "nexus_enterprise_strategic_action_roadmap.csv":
        roadmap_df,

    "nexus_enterprise_action_dependency_register.csv":
        dependency_df,

    "nexus_enterprise_success_indicator_register.csv":
        success_df,

    "nexus_enterprise_dataset_decision_summary.csv":
        dataset_summary_df,

    "nexus_enterprise_decision_time_horizon_summary.csv":
        horizon_df,

    "nexus_enterprise_decision_governance_qualifications.csv":
        governance_decision_df,

    "nexus_enterprise_decision_input_validation.csv":
        pd.DataFrame(input_validation),

    "nexus_enterprise_decision_column_validation.csv":
        pd.DataFrame(column_validation),

    "nexus_enterprise_decision_validation.csv":
        validation_df
}

for filename, df in reports.items():

    path = os.path.join(REPORT_DIR, filename)

    df.to_csv(
        path,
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

# ------------------------------------------------
# 17. EXECUTIVE DECISION SUMMARY
# ------------------------------------------------

print("\n[17] GENERATING EXECUTIVE DECISION SUMMARY")

summary_path = os.path.join(
    REPORT_DIR,
    "nexus_enterprise_decision_prioritization_executive_summary.txt"
)

with open(
    summary_path,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "NEXUS 360 - ENTERPRISE DECISION PRIORITIZATION\n"
    )

    file.write(
        "STEP 3.3.4.4 - EXECUTIVE DECISION ROADMAP\n"
    )

    file.write("=" * 85 + "\n\n")

    file.write("PROJECT OVERVIEW\n")
    file.write("-" * 85 + "\n")

    file.write("Independent source datasets: 4\n")
    file.write("Enterprise KPI baseline records: 27\n")
    file.write("Strategic insights reviewed: 13\n")
    file.write("Enterprise risks reviewed: 10\n")
    file.write("Strategic recommendations reviewed: 9\n\n")

    file.write("DECISION PRIORITIZATION METHOD\n")
    file.write("-" * 85 + "\n")

    file.write("Business Impact: 35%\n")
    file.write("Urgency: 30%\n")
    file.write("Implementation Feasibility: 20%\n")
    file.write("Governance Readiness: 15%\n\n")

    file.write(
        "Scores are management prioritization judgments, "
        "not statistical predictions.\n\n"
    )

    file.write("PRIORITIZED DECISION REGISTER\n")
    file.write("-" * 85 + "\n")

    file.write(
        priority_df.to_string(index=False)
    )

    file.write("\n\nPRIORITY SUMMARY\n")
    file.write("-" * 85 + "\n")

    file.write(
        priority_summary_df.to_string(index=False)
    )

    file.write("\n\nTIME HORIZON SUMMARY\n")
    file.write("-" * 85 + "\n")

    file.write(
        horizon_df.to_string(index=False)
    )

    file.write("\n\nGOVERNANCE QUALIFICATIONS\n")
    file.write("-" * 85 + "\n")

    file.write(
        governance_decision_df.to_string(index=False)
    )

    file.write("\n\nVALIDATION\n")
    file.write("-" * 85 + "\n")

    file.write("Passed checks: " + str(passed) + "\n")
    file.write("Failed checks: " + str(failed) + "\n")

    file.write(
        "\nDecision targets remain pending management approval.\n"
    )

    file.write(
        "Original cleaned datasets were not modified.\n"
    )

print("Executive summary exported:", summary_path)

# ------------------------------------------------
# 18. FINAL EXECUTION SUMMARY
# ------------------------------------------------

print("\n[18] FINAL EXECUTION SUMMARY")

print("Source datasets:", 4)
print("KPI baseline records:", len(baseline_df))
print("Strategic insights:", len(insights_df))
print("Enterprise risks:", len(risk_df))
print("Strategic recommendations:", len(recommendations_df))
print("Decision actions:", len(decision_df))
print("Roadmap records:", len(roadmap_df))
print("Dependency records:", len(dependency_df))
print("Success indicators:", len(success_df))
print("Governance qualifications:", len(governance_decision_df))
print("Validation checks:", len(validation_df))
print("Passed checks:", passed)
print("Failed checks:", failed)
print("CSV reports exported:", len(reports))
print("Executive summary generated:", os.path.isfile(summary_path))

if failed == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")

print("STEP 3.3.4.4 EXECUTION COMPLETED")
print("Original cleaned datasets were not modified.")
print("Output folder:", REPORT_DIR)
print("=" * 110)

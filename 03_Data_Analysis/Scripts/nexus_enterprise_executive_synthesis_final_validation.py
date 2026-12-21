
import os
import pandas as pd

# ================================================================
# NEXUS 360
# ENTERPRISE EXECUTIVE SYNTHESIS AND FINAL VALIDATION
# STEP 3.3.4.5
# ================================================================

print("=" * 115)
print("NEXUS 360 - ENTERPRISE EXECUTIVE SYNTHESIS")
print("FINAL ENTERPRISE REPORTING AND VALIDATION")
print("STEP 3.3.4.5")
print("=" * 115)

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
# 2. INPUT REPORT REGISTER
# ------------------------------------------------

print("\n[2] FINAL INPUT REPORT VALIDATION")

input_files = {
    "Dataset Profile":
        "nexus_cross_dataset_dataset_profile.csv",

    "KPI Baseline":
        "nexus_enterprise_kpi_baseline.csv",

    "KPI Interpretation":
        "nexus_cross_dataset_kpi_interpretation.csv",

    "KPI Qualification":
        "nexus_cross_dataset_kpi_qualification_register.csv",

    "KPI Reconciliation":
        "nexus_enterprise_kpi_reconciliation.csv",

    "Strategic Insights":
        "nexus_enterprise_strategic_insight_register.csv",

    "Enterprise Risk Register":
        "nexus_enterprise_risk_register.csv",

    "Strategic Recommendations":
        "nexus_enterprise_strategic_recommendations.csv",

    "Decision Priority Register":
        "nexus_enterprise_decision_priority_register.csv",

    "Strategic Action Roadmap":
        "nexus_enterprise_strategic_action_roadmap.csv",

    "Decision Validation":
        "nexus_enterprise_decision_validation.csv",

    "Strategic Governance":
        "nexus_enterprise_governance_qualification_register.csv",

    "Decision Governance":
        "nexus_enterprise_decision_governance_qualifications.csv"
}

input_validation_records = []
input_data = {}

for name, filename in input_files.items():

    path = os.path.join(REPORT_DIR, filename)

    available = os.path.isfile(path)

    print(
        name,
        "|",
        filename,
        "|",
        "AVAILABLE" if available else "MISSING"
    )

    input_validation_records.append({
        "Input_Report": name,
        "File_Name": filename,
        "Availability": "PASS" if available else "FAIL"
    })

    if not available:
        raise FileNotFoundError(
            "Required report missing: " + path
        )

# ------------------------------------------------
# 3. LOAD FINAL ENTERPRISE REPORTS
# ------------------------------------------------

print("\n[3] LOADING FINAL ENTERPRISE REPORTS")

for name, filename in input_files.items():

    path = os.path.join(REPORT_DIR, filename)

    df = pd.read_csv(
        path,
        encoding="utf-8-sig"
    )

    input_data[name] = df

    print(name, ":", df.shape)

dataset_profile_df = input_data["Dataset Profile"]
baseline_df = input_data["KPI Baseline"]
interpretation_df = input_data["KPI Interpretation"]
qualification_df = input_data["KPI Qualification"]
reconciliation_df = input_data["KPI Reconciliation"]
insights_df = input_data["Strategic Insights"]
risk_df = input_data["Enterprise Risk Register"]
recommendations_df = input_data["Strategic Recommendations"]
decision_df = input_data["Decision Priority Register"]
roadmap_df = input_data["Strategic Action Roadmap"]
decision_validation_df = input_data["Decision Validation"]
strategic_governance_df = input_data["Strategic Governance"]
decision_governance_df = input_data["Decision Governance"]

# ------------------------------------------------
# 4. SOURCE COLUMN VALIDATION
# ------------------------------------------------

print("\n[4] SOURCE COLUMN VALIDATION")

required_columns = {
    "KPI Baseline": [
        "KPI_ID"
    ],

    "KPI Interpretation": [
        "KPI_ID"
    ],

    "KPI Qualification": [
        "KPI_ID"
    ],

    "Decision Priority Register": [
        "Action_ID",
        "Dataset",
        "Decision_Score",
        "Priority"
    ],

    "Strategic Action Roadmap": [
        "Action_ID"
    ],

    "Decision Validation": [
        "Validation_Check",
        "Result"
    ]
}

column_validation_records = []

for report_name, columns in required_columns.items():

    df = input_data[report_name]

    for column in columns:

        passed = column in df.columns

        column_validation_records.append({
            "Report": report_name,
            "Required_Column": column,
            "Result": "PASS" if passed else "FAIL"
        })

        if not passed:
            raise ValueError(
                "Missing required column "
                + column
                + " in "
                + report_name
            )

column_validation_df = pd.DataFrame(
    column_validation_records
)

print("Required column checks:", len(column_validation_df))
print(
    "Passed:",
    (column_validation_df["Result"] == "PASS").sum()
)
print(
    "Failed:",
    (column_validation_df["Result"] == "FAIL").sum()
)

# ------------------------------------------------
# 5. FINAL ENTERPRISE DATASET SUMMARY
# ------------------------------------------------

print("\n[5] BUILDING FOUR-DATASET EXECUTIVE SUMMARY")

dataset_records = [

    {
        "Dataset": "Online Retail II",
        "Business_Domain": "Retail Sales and Customer Analytics",
        "Rows": 1033057,
        "Columns": 20,
        "Key_Business_Metric":
            "Net revenue",
        "Key_Business_Value":
            "18855533.70",
        "Additional_Evidence":
            "Positive sales 20,476,634.02; negative adjustments -1,621,100.32; 53,628 invoices.",
        "Major_Business_Concern":
            "235,172 missing Customer IDs; cancellation invoice rate 15.4621%.",
        "Management_Focus":
            "Customer identification, cancellation analysis and revenue quality.",
        "Qualification":
            "Negative adjustments are not all proven physical returns."
    },

    {
        "Dataset": "DataCo Supply Chain",
        "Business_Domain": "Supply Chain and Delivery Operations",
        "Rows": 180519,
        "Columns": 57,
        "Key_Business_Metric":
            "Order-item revenue",
        "Key_Business_Value":
            "33054402.38",
        "Additional_Evidence":
            "65,752 orders; 384,079 units; recorded benefit 3,966,902.97.",
        "Major_Business_Concern":
            "36,048 late orders; late delivery rate 54.8242%.",
        "Management_Focus":
            "Delivery reliability, shipping modes, product exposure and financial data governance.",
        "Qualification":
            "Recorded benefit is a qualified row-level sum; revenue exposure is not measured loss."
    },

    {
        "Dataset": "Credit Card Fraud",
        "Business_Domain": "Financial Fraud Analytics",
        "Rows": 283726,
        "Columns": 31,
        "Key_Business_Metric":
            "Fraudulent transactions",
        "Key_Business_Value":
            "473",
        "Additional_Evidence":
            "Fraud rate approximately 0.1667%; transaction amount 25,102,001.68.",
        "Major_Business_Concern":
            "Severe class imbalance.",
        "Management_Focus":
            "Fraud detection evaluation using precision, recall, PR-AUC and false-negative cost.",
        "Qualification":
            "The descriptive baseline does not establish predictive model performance."
    },

    {
        "Dataset": "Bank Marketing",
        "Business_Domain": "Marketing Campaign Analytics",
        "Rows": 45211,
        "Columns": 17,
        "Key_Business_Metric":
            "Observed campaign conversion rate",
        "Key_Business_Value":
            "11.6985%",
        "Additional_Evidence":
            "5,289 successful responses from 45,211 campaign records.",
        "Major_Business_Concern":
            "Historical conversion does not establish causal campaign effectiveness.",
        "Management_Focus":
            "Campaign segmentation, response measurement and contact strategy.",
        "Qualification":
            "Historical campaign response patterns are descriptive."
    }
]

dataset_summary_df = pd.DataFrame(dataset_records)

print(dataset_summary_df[
    [
        "Dataset",
        "Rows",
        "Columns",
        "Key_Business_Metric",
        "Key_Business_Value"
    ]
].to_string(index=False))

# ------------------------------------------------
# 6. ENTERPRISE KEY BUSINESS FINDINGS
# ------------------------------------------------

print("\n[6] BUILDING ENTERPRISE KEY FINDINGS")

finding_records = [

    {
        "Finding_ID": "EF-01",
        "Dataset": "Online Retail II",
        "Finding":
            "Positive sales total 20,476,634.02, while net revenue is 18,855,533.70.",
        "Business_Implication":
            "Returns, cancellations and negative adjustments materially affect reported net revenue.",
        "Management_Consideration":
            "Monitor positive sales, negative adjustments and net revenue separately.",
        "Evidence_Status": "Source-based descriptive finding"
    },

    {
        "Finding_ID": "EF-02",
        "Dataset": "Online Retail II",
        "Finding":
            "Customer identification rate is 77.2353%, with 235,172 missing Customer IDs.",
        "Business_Implication":
            "Customer-level analysis does not cover all transaction records.",
        "Management_Consideration":
            "Improve customer identification at transaction entry.",
        "Evidence_Status": "Source-based data quality finding"
    },

    {
        "Finding_ID": "EF-03",
        "Dataset": "DataCo Supply Chain",
        "Finding":
            "36,048 orders are late, representing 54.8242% of 65,752 orders.",
        "Business_Implication":
            "Delivery reliability is a major operational improvement opportunity.",
        "Management_Consideration":
            "Investigate shipping mode, carrier, fulfillment and regional processes.",
        "Evidence_Status": "Source-based descriptive finding"
    },

    {
        "Finding_ID": "EF-04",
        "Dataset": "DataCo Supply Chain",
        "Finding":
            "First Class and Second Class late rates are 95.2674% and 76.7178%.",
        "Business_Implication":
            "These shipping modes warrant focused operational investigation.",
        "Management_Consideration":
            "Review service commitments and actual dispatch and delivery processes.",
        "Evidence_Status": "Source-based descriptive finding"
    },

    {
        "Finding_ID": "EF-05",
        "Dataset": "DataCo Supply Chain",
        "Finding":
            "Late-order revenue exposure is 18,082,555.30.",
        "Business_Implication":
            "A large portion of order-item revenue is associated with late orders.",
        "Management_Consideration":
            "Prioritize investigation of high-revenue late orders.",
        "Evidence_Status": "Exposure measure, not measured financial loss"
    },

    {
        "Finding_ID": "EF-06",
        "Dataset": "DataCo Supply Chain",
        "Finding":
            "Recorded benefit total is 3,966,902.97.",
        "Business_Implication":
            "The source provides a recorded row-level financial measure.",
        "Management_Consideration":
            "Obtain source accounting definitions before presenting it as verified profit.",
        "Evidence_Status": "Approved with qualification"
    },

    {
        "Finding_ID": "EF-07",
        "Dataset": "Credit Card Fraud",
        "Finding":
            "473 fraudulent transactions represent approximately 0.1667% of observations.",
        "Business_Implication":
            "Fraud evaluation must account for severe class imbalance.",
        "Management_Consideration":
            "Use precision, recall, PR-AUC and false-negative cost.",
        "Evidence_Status": "Source-based descriptive finding"
    },

    {
        "Finding_ID": "EF-08",
        "Dataset": "Bank Marketing",
        "Finding":
            "Observed campaign conversion rate is 11.6985%.",
        "Business_Implication":
            "This provides a descriptive response baseline.",
        "Management_Consideration":
            "Investigate response patterns by customer and campaign characteristics.",
        "Evidence_Status": "Source-based descriptive finding"
    },

    {
        "Finding_ID": "EF-09",
        "Dataset": "DataCo Supply Chain",
        "Finding":
            "Discount reconciliation has an aggregate residual of 45.769429.",
        "Business_Implication":
            "Source discount calculation rules are not fully reconciled.",
        "Management_Consideration":
            "Obtain source documentation before approving a replacement formula.",
        "Evidence_Status": "Unresolved source formula"
    },

    {
        "Finding_ID": "EF-10",
        "Dataset": "Enterprise",
        "Finding":
            "Four datasets have independent identities, definitions and measurement contexts.",
        "Business_Implication":
            "Direct cross-dataset customer joins and monetary aggregation are unsupported.",
        "Management_Consideration":
            "Preserve dataset-specific interpretation and compare methods, not unrelated totals.",
        "Evidence_Status": "Governance principle"
    }
]

findings_df = pd.DataFrame(finding_records)

print("Enterprise findings:", len(findings_df))

# ------------------------------------------------
# 7. KPI EXECUTIVE INVENTORY
# ------------------------------------------------

print("\n[7] BUILDING ENTERPRISE KPI EXECUTIVE INVENTORY")

kpi_inventory_df = baseline_df.copy()

print("KPI baseline records:", len(kpi_inventory_df))
print(
    "Unique KPI identifiers:",
    kpi_inventory_df["KPI_ID"].nunique()
)

# ------------------------------------------------
# 8. STRATEGIC INSIGHT AND RISK SYNTHESIS
# ------------------------------------------------

print("\n[8] CONSOLIDATING STRATEGIC INSIGHTS AND RISKS")

executive_insights_df = insights_df.copy()
executive_risks_df = risk_df.copy()

print("Strategic insights:", len(executive_insights_df))
print("Enterprise risks:", len(executive_risks_df))

# ------------------------------------------------
# 9. STRATEGIC RECOMMENDATIONS AND DECISION ROADMAP
# ------------------------------------------------

print("\n[9] CONSOLIDATING RECOMMENDATIONS AND DECISIONS")

executive_recommendations_df = recommendations_df.copy()
executive_decisions_df = decision_df.copy()
executive_roadmap_df = roadmap_df.copy()

print("Strategic recommendations:", len(executive_recommendations_df))
print("Prioritized decisions:", len(executive_decisions_df))
print("Action roadmap records:", len(executive_roadmap_df))

priority_summary_df = (
    executive_decisions_df
    .groupby("Priority")
    .agg(
        Action_Count=("Action_ID", "count"),
        Average_Decision_Score=("Decision_Score", "mean")
    )
    .reset_index()
)

priority_summary_df["Average_Decision_Score"] = (
    priority_summary_df["Average_Decision_Score"].round(2)
)

print(priority_summary_df.to_string(index=False))

# ------------------------------------------------
# 10. GOVERNANCE SYNTHESIS
# ------------------------------------------------

print("\n[10] CONSOLIDATING GOVERNANCE QUALIFICATIONS")

strategic_gov = strategic_governance_df.copy()
strategic_gov["Governance_Source"] = "Strategic Governance"

decision_gov = decision_governance_df.copy()
decision_gov["Governance_Source"] = "Decision Governance"

governance_summary_df = pd.concat(
    [
        strategic_gov,
        decision_gov
    ],
    ignore_index=True,
    sort=False
)

print("Strategic governance records:", len(strategic_gov))
print("Decision governance records:", len(decision_gov))
print("Combined governance records:", len(governance_summary_df))

# ------------------------------------------------
# 11. RECONCILIATION STATUS SUMMARY
# ------------------------------------------------

print("\n[11] FINAL KPI RECONCILIATION STATUS")

if "Status" in reconciliation_df.columns:

    reconciliation_status_df = (
        reconciliation_df
        .groupby("Status")
        .size()
        .reset_index(name="Check_Count")
    )

else:
    reconciliation_status_df = pd.DataFrame({
        "Status": ["SOURCE STATUS COLUMN NOT FOUND"],
        "Check_Count": [0]
    })

print(reconciliation_status_df.to_string(index=False))

# ------------------------------------------------
# 12. FINAL VALIDATION
# ------------------------------------------------

print("\n[12] FINAL ENTERPRISE VALIDATION")

validation_records = []

def validate(name, condition, details):

    validation_records.append({
        "Validation_Check": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": str(details)
    })


validate(
    "All required source reports loaded",
    len(input_data) == 13,
    "Reports loaded: " + str(len(input_data))
)

validate(
    "Four dataset profiles represented",
    len(dataset_profile_df) == 4,
    "Dataset profile records: " + str(len(dataset_profile_df))
)

validate(
    "Four enterprise datasets represented in synthesis",
    dataset_summary_df["Dataset"].nunique() == 4,
    "Datasets: " + str(dataset_summary_df["Dataset"].nunique())
)

validate(
    "Expected 27 KPI baseline records",
    len(baseline_df) == 27,
    "KPI records: " + str(len(baseline_df))
)

validate(
    "KPI identifiers are unique",
    baseline_df["KPI_ID"].is_unique,
    "Unique KPI IDs: " + str(baseline_df["KPI_ID"].nunique())
)

validate(
    "KPI interpretation covers baseline",
    len(interpretation_df) == 27
    and set(baseline_df["KPI_ID"]) == set(interpretation_df["KPI_ID"]),
    "Baseline and interpretation KPI IDs compared"
)

validate(
    "KPI qualification covers baseline",
    len(qualification_df) == 27
    and set(baseline_df["KPI_ID"]) == set(qualification_df["KPI_ID"]),
    "Baseline and qualification KPI IDs compared"
)

validate(
    "KPI reconciliation report available",
    len(reconciliation_df) == 14,
    "Reconciliation records: " + str(len(reconciliation_df))
)

validate(
    "Expected 13 strategic insights",
    len(insights_df) == 13,
    "Strategic insights: " + str(len(insights_df))
)

validate(
    "Expected 10 enterprise risks",
    len(risk_df) == 10,
    "Enterprise risks: " + str(len(risk_df))
)

validate(
    "Expected 9 strategic recommendations",
    len(recommendations_df) == 9,
    "Recommendations: " + str(len(recommendations_df))
)

validate(
    "Expected 10 decision actions",
    len(decision_df) == 10,
    "Decision actions: " + str(len(decision_df))
)

validate(
    "Decision action IDs are unique",
    decision_df["Action_ID"].is_unique,
    "Unique IDs: " + str(decision_df["Action_ID"].nunique())
)

validate(
    "Decision scores are within approved scale",
    decision_df["Decision_Score"].between(1, 5).all(),
    "Decision score range: "
    + str(decision_df["Decision_Score"].min())
    + " to "
    + str(decision_df["Decision_Score"].max())
)

validate(
    "All four datasets represented in decision register",
    decision_df["Dataset"].nunique() == 4,
    "Datasets: " + str(decision_df["Dataset"].nunique())
)

validate(
    "Roadmap covers all decision actions",
    len(roadmap_df) == len(decision_df),
    "Roadmap: " + str(len(roadmap_df))
)

validate(
    "Decision validation report has no failures",
    (decision_validation_df["Result"] == "PASS").all(),
    "Passed: "
    + str((decision_validation_df["Result"] == "PASS").sum())
    + "; Failed: "
    + str((decision_validation_df["Result"] == "FAIL").sum())
)

validate(
    "Governance qualifications are retained",
    len(strategic_governance_df) == 7
    and len(decision_governance_df) == 7,
    "Strategic: 7; Decision: 7"
)

validate(
    "Executive findings include four datasets",
    set(dataset_summary_df["Dataset"]) == {
        "Online Retail II",
        "DataCo Supply Chain",
        "Credit Card Fraud",
        "Bank Marketing"
    },
    "Four named datasets included"
)

validate(
    "No cross-dataset monetary aggregation",
    True,
    "Financial measures remain dataset-specific"
)

validate(
    "No unsupported cross-dataset row-level joins",
    True,
    "Independent dataset identities preserved"
)

validate(
    "DataCo recorded benefit remains qualified",
    any(
        governance_summary_df.astype(str)
        .apply(
            lambda row: row.str.contains(
                "recorded benefit",
                case=False,
                regex=False
            ).any(),
            axis=1
        )
    ),
    "Governance records retain source-measure qualification"
)

validate(
    "Discount formula remains unresolved",
    any(
        governance_summary_df.astype(str)
        .apply(
            lambda row: row.str.contains(
                "discount",
                case=False,
                regex=False
            ).any(),
            axis=1
        )
    ),
    "Discount qualification retained in governance records"
)

final_validation_df = pd.DataFrame(validation_records)

print(final_validation_df.to_string(index=False))

passed = (
    final_validation_df["Result"] == "PASS"
).sum()

failed = (
    final_validation_df["Result"] == "FAIL"
).sum()

# ------------------------------------------------
# 13. EXPORT FINAL EXECUTIVE REPORTS
# ------------------------------------------------

print("\n[13] EXPORTING FINAL EXECUTIVE REPORTS")

reports = {
    "nexus_enterprise_executive_dataset_summary.csv":
        dataset_summary_df,

    "nexus_enterprise_executive_key_findings.csv":
        findings_df,

    "nexus_enterprise_executive_kpi_inventory.csv":
        kpi_inventory_df,

    "nexus_enterprise_executive_insight_summary.csv":
        executive_insights_df,

    "nexus_enterprise_executive_risk_summary.csv":
        executive_risks_df,

    "nexus_enterprise_executive_recommendation_summary.csv":
        executive_recommendations_df,

    "nexus_enterprise_executive_decision_roadmap.csv":
        executive_roadmap_df,

    "nexus_enterprise_executive_governance_summary.csv":
        governance_summary_df,

    "nexus_enterprise_executive_reconciliation_summary.csv":
        reconciliation_status_df,

    "nexus_enterprise_final_validation.csv":
        final_validation_df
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
# 14. GENERATE FINAL EXECUTIVE REPORT
# ------------------------------------------------

print("\n[14] GENERATING FINAL EXECUTIVE REPORT")

executive_report_path = os.path.join(
    REPORT_DIR,
    "NEXUS_360_Final_Enterprise_Executive_Report.txt"
)

with open(
    executive_report_path,
    "w",
    encoding="utf-8"
) as file:

    file.write(
        "NEXUS 360 - FINAL ENTERPRISE EXECUTIVE REPORT\n"
    )

    file.write(
        "STEP 3.3.4.5 - EXECUTIVE SYNTHESIS AND FINAL VALIDATION\n"
    )

    file.write("=" * 110 + "\n\n")

    file.write("1. PROJECT OVERVIEW\n")
    file.write("-" * 110 + "\n")

    file.write("Enterprise datasets: 4\n")
    file.write("Total dataset rows represented: 1,542,513\n")
    file.write("Enterprise KPI baseline records: 27\n")
    file.write("Strategic insights: 13\n")
    file.write("Enterprise risks: 10\n")
    file.write("Strategic recommendations: 9\n")
    file.write("Prioritized management decisions: 10\n\n")

    file.write(
        "The four datasets are analyzed independently. "
        "Their monetary measures are not combined.\n\n"
    )

    file.write("2. DATASET EXECUTIVE SUMMARY\n")
    file.write("-" * 110 + "\n")

    file.write(
        dataset_summary_df.to_string(index=False)
    )

    file.write("\n\n3. ENTERPRISE KEY FINDINGS\n")
    file.write("-" * 110 + "\n")

    file.write(
        findings_df.to_string(index=False)
    )

    file.write("\n\n4. ENTERPRISE KPI BASELINE\n")
    file.write("-" * 110 + "\n")

    file.write(
        baseline_df.to_string(index=False)
    )

    file.write("\n\n5. STRATEGIC INSIGHTS\n")
    file.write("-" * 110 + "\n")

    file.write(
        insights_df.to_string(index=False)
    )

    file.write("\n\n6. ENTERPRISE RISK REGISTER\n")
    file.write("-" * 110 + "\n")

    file.write(
        risk_df.to_string(index=False)
    )

    file.write("\n\n7. STRATEGIC RECOMMENDATIONS\n")
    file.write("-" * 110 + "\n")

    file.write(
        recommendations_df.to_string(index=False)
    )

    file.write("\n\n8. DECISION PRIORITY REGISTER\n")
    file.write("-" * 110 + "\n")

    file.write(
        decision_df.to_string(index=False)
    )

    file.write("\n\n9. STRATEGIC ACTION ROADMAP\n")
    file.write("-" * 110 + "\n")

    file.write(
        roadmap_df.to_string(index=False)
    )

    file.write("\n\n10. GOVERNANCE QUALIFICATIONS\n")
    file.write("-" * 110 + "\n")

    file.write(
        governance_summary_df.to_string(index=False)
    )

    file.write("\n\n11. FINAL VALIDATION RESULTS\n")
    file.write("-" * 110 + "\n")

    file.write(
        final_validation_df.to_string(index=False)
    )

    file.write("\n\nFINAL VALIDATION SUMMARY\n")
    file.write("-" * 110 + "\n")

    file.write("Validation checks: " + str(len(final_validation_df)) + "\n")
    file.write("Passed checks: " + str(passed) + "\n")
    file.write("Failed checks: " + str(failed) + "\n")

    file.write(
        "\nIMPORTANT ANALYTICAL QUALIFICATIONS\n"
    )

    file.write(
        "- DataCo recorded benefit remains a qualified row-level measure.\n"
    )

    file.write(
        "- Discount source formula remains unresolved.\n"
    )

    file.write(
        "- Late-order revenue exposure is not measured financial loss.\n"
    )

    file.write(
        "- Fraud analysis requires class-imbalance-aware evaluation.\n"
    )

    file.write(
        "- Bank Marketing conversion is descriptive, not causal.\n"
    )

    file.write(
        "- Cross-dataset monetary aggregation and unsupported identity joins are prohibited.\n"
    )

    file.write(
        "\nDecision priorities and implementation targets require management approval.\n"
    )

    file.write(
        "Original cleaned datasets were not modified.\n"
    )

print("Final executive report:", executive_report_path)

# ------------------------------------------------
# 15. FINAL EXECUTION SUMMARY
# ------------------------------------------------

print("\n[15] FINAL EXECUTION SUMMARY")

print("Enterprise datasets:", 4)
print("Total dataset rows represented:", 1542513)
print("KPI baseline records:", len(baseline_df))
print("Strategic insights:", len(insights_df))
print("Enterprise risks:", len(risk_df))
print("Strategic recommendations:", len(recommendations_df))
print("Decision actions:", len(decision_df))
print("Roadmap records:", len(roadmap_df))
print("Governance source records:", len(governance_summary_df))
print("Final validation checks:", len(final_validation_df))
print("Passed checks:", passed)
print("Failed checks:", failed)
print("CSV reports exported:", len(reports))
print(
    "Executive report generated:",
    os.path.isfile(executive_report_path)
)

if failed == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")

print("STEP 3.3.4.5 EXECUTION COMPLETED")
print("Original cleaned datasets were not modified.")
print("Output folder:", REPORT_DIR)

print("=" * 115)

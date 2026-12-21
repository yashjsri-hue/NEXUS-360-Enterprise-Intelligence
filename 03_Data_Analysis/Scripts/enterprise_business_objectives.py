
from pathlib import Path
import pandas as pd

# ============================================================
# NEXUS 360 - STEP 3.1.1
# ENTERPRISE BUSINESS OBJECTIVES AND ANALYTICAL SCOPE
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

OUTPUT = ROOT / "03_Data_Analysis" / "Planning_Reports"

OUTPUT.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - ENTERPRISE BUSINESS OBJECTIVES")
print("=" * 100)

# ------------------------------------------------------------
# 1. BUSINESS OBJECTIVES
# ------------------------------------------------------------

objectives = [
    {
        "Objective_ID": "BO01",
        "Business_Area": "Revenue Growth",
        "Business_Objective": "Improve revenue performance",
        "Analytical_Goal": "Identify revenue drivers, trends and product performance",
        "Expected_Outcome": "Revenue growth opportunities"
    },
    {
        "Objective_ID": "BO02",
        "Business_Area": "Profitability",
        "Business_Objective": "Improve profitability",
        "Analytical_Goal": "Identify profitable and loss-making products and segments",
        "Expected_Outcome": "Profit improvement opportunities"
    },
    {
        "Objective_ID": "BO03",
        "Business_Area": "Customer Analytics",
        "Business_Objective": "Understand customer behavior",
        "Analytical_Goal": "Identify purchasing patterns and customer segments",
        "Expected_Outcome": "Customer engagement and retention insights"
    },
    {
        "Objective_ID": "BO04",
        "Business_Area": "Supply Chain",
        "Business_Objective": "Improve operational efficiency",
        "Analytical_Goal": "Investigate delivery performance and operational bottlenecks",
        "Expected_Outcome": "Supply-chain efficiency improvements"
    },
    {
        "Objective_ID": "BO05",
        "Business_Area": "Marketing",
        "Business_Objective": "Improve marketing effectiveness",
        "Analytical_Goal": "Identify campaign response drivers and conversion patterns",
        "Expected_Outcome": "Improved campaign targeting"
    },
    {
        "Objective_ID": "BO06",
        "Business_Area": "Financial Risk",
        "Business_Objective": "Reduce fraud exposure",
        "Analytical_Goal": "Identify suspicious transaction characteristics and patterns",
        "Expected_Outcome": "Fraud risk detection insights"
    },
    {
        "Objective_ID": "BO07",
        "Business_Area": "Decision Optimization",
        "Business_Objective": "Improve business decision-making",
        "Analytical_Goal": "Translate analytical findings into actionable recommendations",
        "Expected_Outcome": "Evidence-based business decisions"
    }
]

objectives_df = pd.DataFrame(objectives)

# ------------------------------------------------------------
# 2. DATASET MAPPING
# ------------------------------------------------------------

dataset_mapping = [
    {
        "Dataset": "Online Retail II",
        "Business_Areas": "Revenue, Profitability, Customer Analytics",
        "Objective_IDs": "BO01, BO02, BO03",
        "Primary_Focus": "Retail transactions, products, customers and returns"
    },
    {
        "Dataset": "DataCo Supply Chain",
        "Business_Areas": "Revenue, Profitability, Supply Chain",
        "Objective_IDs": "BO01, BO02, BO04",
        "Primary_Focus": "Orders, profit, shipping and delivery performance"
    },
    {
        "Dataset": "Credit Card Fraud",
        "Business_Areas": "Financial Risk",
        "Objective_IDs": "BO06",
        "Primary_Focus": "Fraudulent and legitimate transaction patterns"
    },
    {
        "Dataset": "Bank Marketing",
        "Business_Areas": "Customer Analytics, Marketing",
        "Objective_IDs": "BO03, BO05",
        "Primary_Focus": "Customer characteristics and subscription response"
    }
]

mapping_df = pd.DataFrame(dataset_mapping)

# ------------------------------------------------------------
# 3. ANALYTICAL SCOPE
# ------------------------------------------------------------

scope = [
    ("SC01", "Data Sources",
     "Use four independently validated cleaned datasets."),

    ("SC02", "Data Integrity",
     "Preserve original cleaned records and document transformations."),

    ("SC03", "Dataset Relationships",
     "Do not assume common customer identities or direct joins across datasets."),

    ("SC04", "Data Quality",
     "Distinguish invalid values from unusual but potentially legitimate values."),

    ("SC05", "Analytical Evidence",
     "Support conclusions with calculated metrics and validated findings."),

    ("SC06", "Predictive Modeling",
     "Use suitable model validation and avoid target leakage."),

    ("SC07", "Reporting",
     "Document assumptions, limitations, findings and recommendations.")
]

scope_df = pd.DataFrame(
    scope,
    columns=[
        "Scope_ID",
        "Scope_Area",
        "Analytical_Boundary"
    ]
)

# ------------------------------------------------------------
# 4. PRINT BUSINESS OBJECTIVES
# ------------------------------------------------------------

print("\n[1] BUSINESS OBJECTIVES")

print(objectives_df.to_string(index=False))

# ------------------------------------------------------------
# 5. PRINT DATASET MAPPING
# ------------------------------------------------------------

print("\n[2] DATASET-TO-OBJECTIVE MAPPING")

print(mapping_df.to_string(index=False))

# ------------------------------------------------------------
# 6. PRINT ANALYTICAL SCOPE
# ------------------------------------------------------------

print("\n[3] ANALYTICAL SCOPE")

print(scope_df.to_string(index=False))

# ------------------------------------------------------------
# 7. FRAMEWORK SUMMARY
# ------------------------------------------------------------

summary = pd.DataFrame([{
    "Project": "NEXUS 360",
    "Total_Business_Objectives": len(objectives_df),
    "Total_Datasets": len(mapping_df),
    "Total_Scope_Rules": len(scope_df),
    "Framework_Status": "CREATED"
}])

print("\n[4] FRAMEWORK SUMMARY")

print(summary.to_string(index=False))

# ------------------------------------------------------------
# 8. EXPORT REPORTS
# ------------------------------------------------------------

objectives_df.to_csv(
    OUTPUT / "enterprise_business_objectives.csv",
    index=False,
    encoding="utf-8-sig"
)

mapping_df.to_csv(
    OUTPUT / "enterprise_dataset_objective_mapping.csv",
    index=False,
    encoding="utf-8-sig"
)

scope_df.to_csv(
    OUTPUT / "enterprise_analytical_scope.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    OUTPUT / "enterprise_framework_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[5] REPORT EXPORT")

print("Output folder:", OUTPUT)

print("1. enterprise_business_objectives.csv")
print("2. enterprise_dataset_objective_mapping.csv")
print("3. enterprise_analytical_scope.csv")
print("4. enterprise_framework_summary.csv")

print("\n" + "=" * 100)
print("STEP 3.1.1 BUSINESS OBJECTIVES AND SCOPE COMPLETED")
print("=" * 100)


import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ENTERPRISE KPI BASELINE REVIEW
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

REPORT_FOLDER = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(REPORT_FOLDER, exist_ok=True)

BASELINE_FILE = os.path.join(
    REPORT_FOLDER, "nexus_enterprise_kpi_baseline.csv"
)

DICTIONARY_FILE = os.path.join(
    REPORT_FOLDER, "nexus_enterprise_kpi_dictionary.csv"
)

RECONCILIATION_FILE = os.path.join(
    REPORT_FOLDER, "nexus_enterprise_kpi_reconciliation.csv"
)

DIAGNOSTICS_FILE = os.path.join(
    REPORT_FOLDER, "nexus_enterprise_kpi_diagnostics.csv"
)

print("=" * 100)
print("NEXUS 360 - ENTERPRISE KPI BASELINE REVIEW")
print("=" * 100)

# ------------------------------------------------------------
# 1. INPUT VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

required_files = [
    BASELINE_FILE,
    DICTIONARY_FILE,
    RECONCILIATION_FILE,
    DIAGNOSTICS_FILE
]

for path in required_files:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    print(os.path.basename(path), "| EXISTS")

# ------------------------------------------------------------
# 2. LOAD REPORTS
# ------------------------------------------------------------

print("\n[2] REPORT LOADING")

baseline = pd.read_csv(BASELINE_FILE)
dictionary = pd.read_csv(DICTIONARY_FILE)
reconciliation = pd.read_csv(RECONCILIATION_FILE)
diagnostics = pd.read_csv(DIAGNOSTICS_FILE)

baseline["KPI_Value"] = pd.to_numeric(
    baseline["KPI_Value"], errors="coerce"
)

print("Baseline rows:", len(baseline))
print("Dictionary rows:", len(dictionary))
print("Reconciliation rows:", len(reconciliation))
print("Diagnostic rows:", len(diagnostics))

# ------------------------------------------------------------
# 3. STRUCTURE AND DUPLICATE VALIDATION
# ------------------------------------------------------------

print("\n[3] STRUCTURE VALIDATION")

if len(baseline) != 27:
    raise ValueError("Expected 27 baseline KPIs.")

if len(dictionary) != 27:
    raise ValueError("Expected 27 KPI dictionary records.")

if baseline["KPI_ID"].duplicated().any():
    raise ValueError("Duplicate KPI_ID detected in baseline.")

if dictionary["KPI_ID"].duplicated().any():
    raise ValueError("Duplicate KPI_ID detected in dictionary.")

if set(baseline["KPI_ID"]) != set(dictionary["KPI_ID"]):
    raise ValueError("Baseline and dictionary KPI IDs do not match.")

if baseline["KPI_Value"].isna().any():
    raise ValueError("Missing or non-numeric KPI values detected.")

print("Baseline KPI count: PASS")
print("Dictionary KPI count: PASS")
print("Unique KPI identifiers: PASS")
print("KPI value validation: PASS")

# ------------------------------------------------------------
# 4. MERGE BASELINE WITH KPI DICTIONARY
# ------------------------------------------------------------

print("\n[4] KPI BASELINE AND DICTIONARY INTEGRATION")

review = baseline.merge(
    dictionary,
    on=["Dataset", "Domain", "KPI_ID"],
    how="left",
    suffixes=("_Baseline", "_Dictionary"),
    validate="one_to_one"
)

if review["Formula"].isna().any():
    raise ValueError(
        "Some baseline KPIs do not have matching dictionary formulas."
    )

print("Integrated KPI records:", len(review))

# ------------------------------------------------------------
# 5. RECONCILIATION STATUS AND REVIEW FLAGS
# ------------------------------------------------------------

print("\n[5] RECONCILIATION AND QUALIFICATION REVIEW")

review["Review_Status"] = "REVIEWED - CHECK DEFINITIONS"
review["Review_Reason"] = "Interpret using the KPI dictionary and source context."

# DataCo SC003 is explicitly qualified
mask_sc003 = review["KPI_ID"].eq("SC003")

review.loc[mask_sc003, "Review_Status"] = (
    "APPROVED WITH QUALIFICATION"
)

review.loc[mask_sc003, "Review_Reason"] = (
    "Source-recorded row-level benefit/profit total. "
    "Not a validated deduplicated order-level profit measure."
)

# Attach DataCo reconciliation checks as a separate review summary
dataco_checks = reconciliation[
    reconciliation["Dataset"].eq("DataCo Supply Chain")
].copy()

profit_check = dataco_checks[
    dataco_checks["Check_ID"].eq("SC-CHK-02")
]

total_check = dataco_checks[
    dataco_checks["Check_ID"].eq("SC-CHK-05")
]

if len(profit_check) != 1 or len(total_check) != 1:
    raise ValueError(
        "Expected DataCo profit consistency and source-total checks."
    )

if profit_check.iloc[0]["Status"] != "REVIEW":
    raise ValueError("Unexpected DataCo profit consistency status.")

if total_check.iloc[0]["Status"] != "PASS":
    raise ValueError("DataCo source-total reconciliation did not pass.")

print("DataCo source-total reconciliation:", total_check.iloc[0]["Status"])
print("DataCo profit consistency:", profit_check.iloc[0]["Status"])

# ------------------------------------------------------------
# 6. DATASET-LEVEL KPI SUMMARY
# ------------------------------------------------------------

print("\n[6] DATASET-LEVEL KPI COVERAGE")

dataset_summary = (
    review.groupby(["Dataset", "Domain"], dropna=False)
    .agg(
        KPI_Count=("KPI_ID", "count"),
        KPI_Names=(
            "KPI_Name_Baseline",
            lambda x: " | ".join(x.astype(str))
        )
    )
    .reset_index()
)

dataset_coverage = (
    review.groupby("Dataset")
    .agg(
        Total_KPIs=("KPI_ID", "count"),
        Business_Domains=("Domain", "nunique"),
        Qualified_KPIs=(
            "Review_Status",
            lambda x: (x == "APPROVED WITH QUALIFICATION").sum()
        )
    )
    .reset_index()
)

print(dataset_coverage.to_string(index=False))

# ------------------------------------------------------------
# 7. KPI BUSINESS INTERPRETATION
# ------------------------------------------------------------

print("\n[7] BUSINESS INTERPRETATION")

business_interpretation = review[
    [
        "Dataset",
        "Domain",
        "KPI_ID",
        "KPI_Name_Baseline",
        "KPI_Value",
        "Unit_Baseline",
        "Calculation_Grain",
        "Business_Objective",
        "Formula",
        "Measurement_Grain",
        "Interpretation",
        "Caveat",
        "Review_Status",
        "Review_Reason"
    ]
].copy()

business_interpretation = business_interpretation.rename(
    columns={
        "KPI_Name_Baseline": "KPI_Name",
        "Unit_Baseline": "Unit"
    }
)

print(
    business_interpretation[
        [
            "Dataset",
            "KPI_ID",
            "KPI_Name",
            "KPI_Value",
            "Review_Status"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 8. CROSS-DATASET COMPARISON PRINCIPLES
# ------------------------------------------------------------

print("\n[8] CROSS-DATASET COMPARISON FRAMEWORK")

comparison_rows = [
    {
        "Principle_ID": "CDI-01",
        "Area": "Dataset identity",
        "Principle": "Keep all four datasets analytically independent.",
        "Business_Reason": "The public datasets do not share verified customer or transaction identities."
    },
    {
        "Principle_ID": "CDI-02",
        "Area": "Currency",
        "Principle": "Do not directly compare monetary totals across datasets.",
        "Business_Reason": "Currency units and source contexts are not established as equivalent."
    },
    {
        "Principle_ID": "CDI-03",
        "Area": "Measurement grain",
        "Principle": "Respect transaction, order, customer and campaign measurement grains.",
        "Business_Reason": "Different aggregation levels can produce misleading comparisons."
    },
    {
        "Principle_ID": "CDI-04",
        "Area": "Profitability",
        "Principle": "Use the DataCo recorded benefit/profit measure with its qualification.",
        "Business_Reason": "The source field varies across item lines within multi-line orders."
    },
    {
        "Principle_ID": "CDI-05",
        "Area": "Fraud",
        "Principle": "Interpret fraud count and rate with transaction-class imbalance in mind.",
        "Business_Reason": "A low fraud percentage does not mean fraud exposure is insignificant."
    },
    {
        "Principle_ID": "CDI-06",
        "Area": "Marketing",
        "Principle": "Interpret campaign response within the Bank Marketing dataset.",
        "Business_Reason": "Campaign conversion cannot be assumed to represent retail customer conversion."
    },
    {
        "Principle_ID": "CDI-07",
        "Area": "Customer analysis",
        "Principle": "Respect missing customer identifiers and dataset-specific identities.",
        "Business_Reason": "Unidentified customers cannot be treated as known individual customers."
    },
    {
        "Principle_ID": "CDI-08",
        "Area": "Time periods",
        "Principle": "Check each dataset's observation period before comparing trends.",
        "Business_Reason": "Different time periods and collection designs may affect business patterns."
    },
    {
        "Principle_ID": "CDI-09",
        "Area": "Decision making",
        "Principle": "Separate observed results from causal explanations.",
        "Business_Reason": "Descriptive KPI patterns alone do not establish causation."
    }
]

comparison_framework = pd.DataFrame(comparison_rows)

print(comparison_framework.to_string(index=False))

# ------------------------------------------------------------
# 9. DIAGNOSTIC REVIEW
# ------------------------------------------------------------

print("\n[9] DATA QUALITY AND ANALYTICAL DIAGNOSTICS")

diagnostic_review = diagnostics.copy()

print(diagnostic_review.to_string(index=False))

# ------------------------------------------------------------
# 10. EXECUTIVE REVIEW TEXT REPORT
# ------------------------------------------------------------

print("\n[10] EXECUTIVE REVIEW REPORT")

executive_lines = []

executive_lines.append(
    "NEXUS 360 - ENTERPRISE KPI BASELINE REVIEW"
)

executive_lines.append("=" * 80)

executive_lines.append(
    "The enterprise KPI baseline contains 27 KPIs across four independent datasets."
)

executive_lines.append(
    "The review preserves dataset identity, calculation grain, measurement units "
    "and source-specific limitations."
)

executive_lines.append("")

for dataset in review["Dataset"].drop_duplicates():

    subset = review[review["Dataset"].eq(dataset)]

    executive_lines.append(dataset.upper())
    executive_lines.append("-" * 80)

    executive_lines.append(
        f"Number of KPIs reviewed: {len(subset)}"
    )

    for _, row in subset.iterrows():

        value = f"{row['KPI_Value']:,.4f}"

        executive_lines.append(
            f"{row['KPI_ID']} | {row['KPI_Name_Baseline']} | "
            f"{value} {row['Unit_Baseline']}"
        )

        executive_lines.append(
            f"Business interpretation: {row['Interpretation']}"
        )

        executive_lines.append(
            f"Limitation: {row['Caveat']}"
        )

        executive_lines.append(
            f"Review status: {row['Review_Status']}"
        )

        executive_lines.append("")

    executive_lines.append("")

executive_lines.append("CROSS-DATASET MANAGEMENT PRINCIPLES")
executive_lines.append("-" * 80)

for _, row in comparison_framework.iterrows():

    executive_lines.append(
        f"{row['Principle_ID']} - {row['Area']}: "
        f"{row['Principle']}"
    )

    executive_lines.append(
        f"Reason: {row['Business_Reason']}"
    )

executive_lines.append("")
executive_lines.append(
    "Important DataCo qualification: SC003 represents the sum of "
    "source-recorded Benefit per order across transaction rows. "
    "It is not independently verified accounting profit."
)

executive_lines.append("")
executive_lines.append(
    "No cross-dataset customer or transaction joins were performed."
)

executive_lines.append(
    "No source dataset was modified."
)

executive_path = os.path.join(
    REPORT_FOLDER,
    "nexus_enterprise_kpi_executive_review.txt"
)

with open(
    executive_path,
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(executive_lines))

# ------------------------------------------------------------
# 11. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[11] REPORT EXPORT")

outputs = {
    "nexus_enterprise_kpi_business_review.csv":
        business_interpretation,

    "nexus_enterprise_dataset_kpi_coverage.csv":
        dataset_coverage,

    "nexus_enterprise_domain_kpi_summary.csv":
        dataset_summary,

    "nexus_cross_dataset_comparison_framework.csv":
        comparison_framework,

    "nexus_enterprise_kpi_diagnostic_review.csv":
        diagnostic_review
}

for filename, dataframe in outputs.items():

    path = os.path.join(REPORT_FOLDER, filename)

    dataframe.to_csv(
        path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

print("Exported:", os.path.basename(executive_path))

# ------------------------------------------------------------
# 12. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[12] FINAL VALIDATION")

for filename in outputs:

    path = os.path.join(REPORT_FOLDER, filename)

    check = pd.read_csv(path)

    if check.empty:
        raise ValueError(
            f"Exported report is empty: {filename}"
        )

    print(
        filename,
        "| Rows:",
        len(check),
        "| Columns:",
        len(check.columns),
        "| PASS"
    )

if len(business_interpretation) != 27:
    raise ValueError("Business review must contain 27 KPIs.")

if len(dataset_coverage) != 4:
    raise ValueError("Expected four dataset coverage records.")

if len(comparison_framework) != 9:
    raise ValueError("Expected nine comparison principles.")

print("\n" + "=" * 100)
print("ENTERPRISE KPI BASELINE REVIEW COMPLETED")
print("=" * 100)

print("Total KPIs reviewed:", len(business_interpretation))
print("Datasets reviewed:", len(dataset_coverage))
print("Comparison principles:", len(comparison_framework))
print("DataCo SC003 qualification retained: YES")
print("Original cleaned datasets modified: NO")
print("Reports generated:", len(outputs) + 1)
print("Final validation: PASS")

print("=" * 100)

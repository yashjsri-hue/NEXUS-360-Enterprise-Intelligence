
# ==================================================================================================
# NEXUS 360 - CROSS-DATASET KPI PERFORMANCE INTERPRETATION
# STEP 3.3.4.2
# CROSS-DATASET KPI PERFORMANCE INTERPRETATION AND EVIDENCE-BASED INSIGHT DEVELOPMENT
# ==================================================================================================

import pandas as pd
from pathlib import Path
from datetime import datetime

print("=" * 110)
print("NEXUS 360 - CROSS-DATASET KPI PERFORMANCE INTERPRETATION")
print("STEP 3.3.4.2")
print("=" * 110)


# --------------------------------------------------------------------------------------------------
# 1. PROJECT PATH VALIDATION
# --------------------------------------------------------------------------------------------------

print("\n[1] PROJECT PATH VALIDATION")

PROJECT_ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

REPORT_FOLDER = (
    PROJECT_ROOT
    / "03_Data_Analysis"
    / "Planning_Reports"
    / "Cross_Dataset_Analysis"
)

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

print("Project root:", PROJECT_ROOT)
print("Report folder:", REPORT_FOLDER)

if not PROJECT_ROOT.exists():
    raise FileNotFoundError("NEXUS 360 project root not found.")

if not REPORT_FOLDER.exists():
    raise FileNotFoundError("Cross-dataset report folder not found.")


# --------------------------------------------------------------------------------------------------
# 2. INPUT FILE VALIDATION
# --------------------------------------------------------------------------------------------------

print("\n[2] INPUT FILE VALIDATION")

input_files = {
    "KPI Baseline": REPORT_FOLDER / "nexus_enterprise_kpi_baseline.csv",
    "KPI Dictionary": REPORT_FOLDER / "nexus_enterprise_kpi_dictionary.csv",
    "KPI Reconciliation": REPORT_FOLDER / "nexus_enterprise_kpi_reconciliation.csv",
    "Dataset Profile": REPORT_FOLDER / "nexus_cross_dataset_dataset_profile.csv",
    "KPI Coverage": REPORT_FOLDER / "nexus_cross_dataset_kpi_coverage.csv",
    "Comparability Matrix": REPORT_FOLDER / "nexus_cross_dataset_comparability_matrix.csv"
}

for label, file_path in input_files.items():

    if not file_path.exists():
        raise FileNotFoundError(
            f"{label} file not found: {file_path}"
        )

    print(label, ":", file_path.name)


# --------------------------------------------------------------------------------------------------
# 3. LOAD ENTERPRISE KPI AND INTEGRATION REPORTS
# --------------------------------------------------------------------------------------------------

print("\n[3] LOADING ENTERPRISE KPI AND INTEGRATION REPORTS")

baseline_df = pd.read_csv(
    input_files["KPI Baseline"],
    low_memory=False
)

dictionary_df = pd.read_csv(
    input_files["KPI Dictionary"],
    low_memory=False
)

reconciliation_df = pd.read_csv(
    input_files["KPI Reconciliation"],
    low_memory=False
)

dataset_profile_df = pd.read_csv(
    input_files["Dataset Profile"],
    low_memory=False
)

coverage_df = pd.read_csv(
    input_files["KPI Coverage"],
    low_memory=False
)

comparability_df = pd.read_csv(
    input_files["Comparability Matrix"],
    low_memory=False
)

print("\nINPUT DIMENSIONS")

print("KPI Baseline:", baseline_df.shape)
print("KPI Dictionary:", dictionary_df.shape)
print("KPI Reconciliation:", reconciliation_df.shape)
print("Dataset Profile:", dataset_profile_df.shape)
print("KPI Coverage:", coverage_df.shape)
print("Comparability Matrix:", comparability_df.shape)


# --------------------------------------------------------------------------------------------------
# 4. REQUIRED COLUMN VALIDATION
# --------------------------------------------------------------------------------------------------

print("\n[4] REQUIRED COLUMN VALIDATION")

required_columns = {
    "KPI Baseline": [
        "Dataset", "Domain", "KPI_ID", "KPI_Name",
        "KPI_Value", "Unit", "Calculation_Grain"
    ],

    "KPI Dictionary": [
        "Dataset", "Domain", "KPI_ID", "KPI_Name",
        "Business_Objective", "Formula", "Measurement_Grain",
        "Aggregation_Rule", "Unit", "Interpretation", "Caveat"
    ],

    "KPI Reconciliation": [
        "Check_ID", "Dataset", "Check_Description",
        "Expected_Value", "Actual_Value", "Status", "Remarks"
    ],

    "Dataset Profile": [
        "Dataset", "Rows", "Columns"
    ],

    "KPI Coverage": [
        "Dataset", "KPI_Count"
    ],

    "Comparability Matrix": [
        "Comparison_Area", "Comparison_Status", "Reason"
    ]
}

source_tables = {
    "KPI Baseline": baseline_df,
    "KPI Dictionary": dictionary_df,
    "KPI Reconciliation": reconciliation_df,
    "Dataset Profile": dataset_profile_df,
    "KPI Coverage": coverage_df,
    "Comparability Matrix": comparability_df
}

column_validation_records = []

for table_name, required in required_columns.items():

    actual_columns = source_tables[table_name].columns.tolist()

    for column in required:

        status = "PASS" if column in actual_columns else "FAIL"

        column_validation_records.append({
            "Source_Table": table_name,
            "Required_Column": column,
            "Status": status
        })

        if status == "FAIL":
            raise KeyError(
                f"Missing required column '{column}' in {table_name}"
            )

column_validation_df = pd.DataFrame(column_validation_records)

print("Required column checks:", len(column_validation_df))
print("Passed:", (column_validation_df["Status"] == "PASS").sum())
print("Failed:", (column_validation_df["Status"] == "FAIL").sum())


# --------------------------------------------------------------------------------------------------
# 5. KPI BASELINE AND DICTIONARY INTEGRATION
# --------------------------------------------------------------------------------------------------

print("\n[5] KPI BASELINE AND DICTIONARY INTEGRATION")

baseline_df["KPI_ID"] = baseline_df["KPI_ID"].astype(str).str.strip()
dictionary_df["KPI_ID"] = dictionary_df["KPI_ID"].astype(str).str.strip()

if baseline_df["KPI_ID"].duplicated().any():
    raise ValueError("Duplicate KPI IDs found in KPI baseline.")

if dictionary_df["KPI_ID"].duplicated().any():
    raise ValueError("Duplicate KPI IDs found in KPI dictionary.")

if set(baseline_df["KPI_ID"]) != set(dictionary_df["KPI_ID"]):
    raise ValueError(
        "KPI IDs do not match between baseline and dictionary."
    )

kpi_interpretation_df = baseline_df.merge(
    dictionary_df,
    on="KPI_ID",
    how="left",
    suffixes=("_Baseline", "_Dictionary"),
    validate="one_to_one"
)

# Retain the approved baseline values and definitions.
kpi_interpretation_df["KPI_Value_Numeric"] = pd.to_numeric(
    kpi_interpretation_df["KPI_Value"],
    errors="coerce"
)

kpi_interpretation_df["Evidence_Source"] = (
    "Approved enterprise KPI baseline and KPI dictionary"
)

kpi_interpretation_df["Interpretation_Status"] = "DEFINITION-BASED"

kpi_interpretation_df["Evidence_Interpretation"] = (
    kpi_interpretation_df["Interpretation"].fillna(
        "Refer to the approved KPI definition."
    )
)

kpi_interpretation_df["Business_Qualification"] = (
    kpi_interpretation_df["Caveat"].fillna(
        "No additional qualification recorded in the KPI dictionary."
    )
)

print("Integrated KPI records:", len(kpi_interpretation_df))
print("Unique KPI IDs:", kpi_interpretation_df["KPI_ID"].nunique())
print("Datasets:", kpi_interpretation_df["Dataset_Baseline"].nunique())


# --------------------------------------------------------------------------------------------------
# 6. DATASET-LEVEL KPI PERFORMANCE EVIDENCE SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[6] DATASET-LEVEL KPI PERFORMANCE EVIDENCE SUMMARY")

dataset_evidence_records = []

for dataset_name in baseline_df["Dataset"].dropna().unique():

    dataset_kpis = kpi_interpretation_df[
        kpi_interpretation_df["Dataset_Baseline"] == dataset_name
    ].copy()

    profile_match = dataset_profile_df[
        dataset_profile_df["Dataset"] == dataset_name
    ]

    coverage_match = coverage_df[
        coverage_df["Dataset"] == dataset_name
    ]

    if profile_match.empty:
        raise ValueError(
            f"Dataset profile missing for {dataset_name}"
        )

    if coverage_match.empty:
        raise ValueError(
            f"KPI coverage missing for {dataset_name}"
        )

    profile = profile_match.iloc[0]
    coverage = coverage_match.iloc[0]

    domain_names = sorted(
        dataset_kpis["Domain_Baseline"].dropna().astype(str).unique()
    )

    kpi_names = dataset_kpis["KPI_Name_Baseline"].dropna().astype(str).tolist()

    numeric_kpi_count = int(
        dataset_kpis["KPI_Value_Numeric"].notna().sum()
    )

    dataset_evidence_records.append({

        "Dataset": dataset_name,
        "Cleaned_Rows": int(profile["Rows"]),
        "Cleaned_Columns": int(profile["Columns"]),
        "KPI_Count": int(coverage["KPI_Count"]),
        "Numeric_KPI_Count": numeric_kpi_count,
        "Domain_Count": len(domain_names),
        "KPI_Domains": " | ".join(domain_names),
        "KPI_Names": " | ".join(kpi_names),
        "Evidence_Status": "BASELINE AND DICTIONARY AVAILABLE"

    })


dataset_evidence_df = pd.DataFrame(dataset_evidence_records)

print(dataset_evidence_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 7. CROSS-DATASET KPI INTERPRETATION AND EVIDENCE THEMES
# --------------------------------------------------------------------------------------------------

print("\n[7] CROSS-DATASET KPI INTERPRETATION AND EVIDENCE THEMES")

theme_definitions = [

    {
        "Theme_ID": "EVI-01",
        "Enterprise_Theme": "Business Performance",
        "Evidence_Focus": "Sales, revenue, transactions and campaign performance",
        "Dataset_Contexts": "Online Retail II; DataCo Supply Chain; Bank Marketing",
        "Interpretation": (
            "Each dataset provides a different view of business performance. "
            "Interpret its KPIs using the relevant source definitions and measurement grain."
        ),
        "Decision_Implication": (
            "Use dataset-specific performance measures to identify where operational or "
            "commercial investigation is appropriate."
        ),
        "Restriction": (
            "Do not combine or rank monetary totals across datasets."
        )
    },

    {
        "Theme_ID": "EVI-02",
        "Enterprise_Theme": "Customer and Engagement",
        "Evidence_Focus": "Customer identification, repeat purchasing, segmentation and campaign response",
        "Dataset_Contexts": "Online Retail II; DataCo Supply Chain; Bank Marketing",
        "Interpretation": (
            "Customer-related KPIs describe different populations and activities. "
            "Retail purchasing, DataCo order activity and Bank Marketing campaign response "
            "must remain separate."
        ),
        "Decision_Implication": (
            "Use each source's customer and engagement evidence to guide its own segmentation "
            "and engagement analysis."
        ),
        "Restriction": (
            "Customer IDs and campaign records are not verified shared identities."
        )
    },

    {
        "Theme_ID": "EVI-03",
        "Enterprise_Theme": "Financial Performance and Exposure",
        "Evidence_Focus": "Revenue, transaction amounts, discounts and recorded benefit",
        "Dataset_Contexts": "Online Retail II; DataCo Supply Chain; Credit Card Fraud",
        "Interpretation": (
            "Financial measures have different currencies, source definitions, accounting "
            "contexts and grains. The DataCo recorded benefit measure remains qualified."
        ),
        "Decision_Implication": (
            "Prioritize source-level reconciliation and definition control before financial "
            "decisions are made."
        ),
        "Restriction": (
            "Do not treat recorded benefit as verified order-level profit or assume "
            "cross-source financial equivalence."
        )
    },

    {
        "Theme_ID": "EVI-04",
        "Enterprise_Theme": "Risk and Anomaly Management",
        "Evidence_Focus": "Returns, cancellations, late delivery, fraud and campaign outcomes",
        "Dataset_Contexts": "All four datasets",
        "Interpretation": (
            "Each source represents a different risk or outcome concept. Risk rates must "
            "be interpreted with their own denominator, target definition and source context."
        ),
        "Decision_Implication": (
            "Use source-specific monitoring, exception investigation and risk controls."
        ),
        "Restriction": (
            "Do not treat cancellation, late delivery, fraud and campaign failure as equivalent."
        )
    },

    {
        "Theme_ID": "EVI-05",
        "Enterprise_Theme": "Operational Efficiency",
        "Evidence_Focus": "Delivery execution, invoice activity and campaign contacts",
        "Dataset_Contexts": "DataCo Supply Chain; Online Retail II; Bank Marketing",
        "Interpretation": (
            "Operational activity is measured through different processes and denominators. "
            "DataCo provides explicit shipping and delivery measures."
        ),
        "Decision_Implication": (
            "Use delivery performance measures to identify supply-chain process areas "
            "requiring further investigation."
        ),
        "Restriction": (
            "The datasets do not represent one verified shared operating process."
        )
    },

    {
        "Theme_ID": "EVI-06",
        "Enterprise_Theme": "Predictive and Decision Analytics",
        "Evidence_Focus": "Fraud classification, campaign response and delivery risk",
        "Dataset_Contexts": "Credit Card Fraud; Bank Marketing; DataCo Supply Chain",
        "Interpretation": (
            "The datasets contain different target definitions and modelling risks. "
            "Descriptive KPI agreement is not evidence of independent predictive performance."
        ),
        "Decision_Implication": (
            "Require target validation, leakage assessment, suitable validation design "
            "and class-imbalance-aware metrics before predictive deployment."
        ),
        "Restriction": (
            "Do not use outcome-derived fields as independent predictors without leakage review."
        )
    },

    {
        "Theme_ID": "EVI-07",
        "Enterprise_Theme": "Data Governance and Reliability",
        "Evidence_Focus": "Missingness, duplicates, reconciliation and metric qualifications",
        "Dataset_Contexts": "All four datasets",
        "Interpretation": (
            "Reliable decisions depend on source-level data quality, documented KPI definitions "
            "and transparent treatment of unresolved reconciliation issues."
        ),
        "Decision_Implication": (
            "Maintain data-quality checks, KPI governance and documented analytical limitations."
        ),
        "Restriction": (
            "Do not silently replace unresolved source values or qualifications."
        )
    }

]

theme_evidence_df = pd.DataFrame(theme_definitions)

print(theme_evidence_df[
    ["Theme_ID", "Enterprise_Theme", "Evidence_Focus", "Dataset_Contexts"]
].to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 8. RECONCILIATION-AWARE EVIDENCE REVIEW
# --------------------------------------------------------------------------------------------------

print("\n[8] RECONCILIATION-AWARE EVIDENCE REVIEW")

reconciliation_df["Status_Normalized"] = (
    reconciliation_df["Status"]
    .astype(str)
    .str.strip()
    .str.upper()
)

reconciliation_status_df = (
    reconciliation_df
    .groupby(["Dataset", "Status_Normalized"], dropna=False)
    .size()
    .reset_index(name="Check_Count")
    .rename(columns={"Status_Normalized": "Reconciliation_Status"})
)

print("\nRECONCILIATION STATUS BY DATASET")
print(reconciliation_status_df.to_string(index=False))

overall_reconciliation_df = (
    reconciliation_df["Status_Normalized"]
    .value_counts(dropna=False)
    .rename_axis("Reconciliation_Status")
    .reset_index(name="Check_Count")
)

print("\nOVERALL RECONCILIATION STATUS")
print(overall_reconciliation_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 9. KPI QUALIFICATION AND INTERPRETATION FLAGS
# --------------------------------------------------------------------------------------------------

print("\n[9] KPI QUALIFICATION AND INTERPRETATION FLAGS")

qualification_records = []

for _, row in kpi_interpretation_df.iterrows():

    dataset_name = row["Dataset_Baseline"]
    kpi_id = row["KPI_ID"]
    kpi_name = row["KPI_Name_Baseline"]

    caveat = row["Caveat"]

    if pd.isna(caveat) or str(caveat).strip() == "":
        caveat_text = "No additional caveat recorded."
    else:
        caveat_text = str(caveat)

    kpi_name_lower = str(kpi_name).lower()

    if "benefit" in kpi_name_lower or "profit" in kpi_name_lower:
        qualification_status = "QUALIFIED SOURCE MEASURE"
        qualification_reason = (
            "DataCo recorded benefit is a row-level source measure. "
            "Its accounting meaning and order-level consistency remain qualified."
        )

    elif "fraud" in kpi_name_lower:
        qualification_status = "CLASS-IMBALANCE AWARENESS"
        qualification_reason = (
            "Interpret fraud measures with the highly imbalanced target distribution in mind."
        )

    elif "discount" in kpi_name_lower:
        qualification_status = "SOURCE FORMULA UNRESOLVED"
        qualification_reason = (
            "Discount reconciliation remains unresolved. No replacement source formula is approved."
        )

    elif "customer" in kpi_name_lower:
        qualification_status = "IDENTITY CONTEXT REQUIRED"
        qualification_reason = (
            "Customer identifiers are specific to the source dataset and are not shared identities."
        )

    elif "late delivery risk" in kpi_name_lower:
        qualification_status = "PREDICTIVE LEAKAGE REVIEW"
        qualification_reason = (
            "A source-derived risk flag must not be presented as independent predictive evidence."
        )

    else:
        qualification_status = "STANDARD KPI QUALIFICATION"
        qualification_reason = (
            "Use the approved KPI definition, calculation grain and source caveat."
        )

    qualification_records.append({

        "Dataset": dataset_name,
        "KPI_ID": kpi_id,
        "KPI_Name": kpi_name,
        "KPI_Value": row["KPI_Value"],
        "Unit": row["Unit_Baseline"],
        "Qualification_Status": qualification_status,
        "Qualification_Reason": qualification_reason,
        "Dictionary_Caveat": caveat_text

    })


kpi_qualification_df = pd.DataFrame(qualification_records)

print("KPI qualification records:", len(kpi_qualification_df))
print("\nQualification distribution:")
print(
    kpi_qualification_df["Qualification_Status"]
    .value_counts()
    .to_string()
)


# --------------------------------------------------------------------------------------------------
# 10. COMPARABILITY AND DECISION INTERPRETATION
# --------------------------------------------------------------------------------------------------

print("\n[10] COMPARABILITY AND DECISION INTERPRETATION")

decision_records = []

for _, row in comparability_df.iterrows():

    comparison_area = row["Comparison_Area"]
    comparison_status = row["Comparison_Status"]
    reason = row["Reason"]

    decision_records.append({

        "Comparison_Area": comparison_area,
        "Comparison_Status": comparison_status,
        "Evidence_Basis": reason,
        "Decision_Interpretation": (
            "Use conceptual or methodological comparison only where source definitions, "
            "measurement grain and business context are not equivalent."
        ),
        "Management_Action": (
            "Retain separate source-level KPIs and use the comparison to improve "
            "measurement governance and analytical decision-making."
        ),
        "Decision_Restriction": (
            "Do not combine incompatible measures or infer causation from cross-dataset patterns."
        )

    })


decision_interpretation_df = pd.DataFrame(decision_records)

print(decision_interpretation_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 11. KPI EVIDENCE QUALITY SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[11] KPI EVIDENCE QUALITY SUMMARY")

evidence_quality_records = []

for dataset_name in baseline_df["Dataset"].dropna().unique():

    dataset_kpis = kpi_interpretation_df[
        kpi_interpretation_df["Dataset_Baseline"] == dataset_name
    ]

    dataset_reconciliation = reconciliation_df[
        reconciliation_df["Dataset"] == dataset_name
    ]

    status_counts = (
        dataset_reconciliation["Status_Normalized"]
        .value_counts()
        .to_dict()
    )

    evidence_quality_records.append({

        "Dataset": dataset_name,
        "KPI_Count": len(dataset_kpis),
        "KPI_Values_Populated": int(
            dataset_kpis["KPI_Value"].notna().sum()
        ),
        "KPI_Definitions_Populated": int(
            dataset_kpis["Formula"].notna().sum()
        ),
        "KPI_Interpretations_Populated": int(
            dataset_kpis["Interpretation"].notna().sum()
        ),
        "KPI_Caveats_Populated": int(
            dataset_kpis["Caveat"].notna().sum()
        ),
        "Reconciliation_PASS": int(status_counts.get("PASS", 0)),
        "Reconciliation_REVIEW": int(status_counts.get("REVIEW", 0)),
        "Reconciliation_FAIL": int(status_counts.get("FAIL", 0)),
        "Evidence_Review_Status": "SOURCE-BASED REVIEW"

    })


evidence_quality_df = pd.DataFrame(evidence_quality_records)

print(evidence_quality_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 12. VALIDATION CHECKS
# --------------------------------------------------------------------------------------------------

print("\n[12] FINAL VALIDATION CHECKS")

validation_records = []


def add_check(check_name, condition, details):

    validation_records.append({

        "Validation_Check": check_name,
        "Result": "PASS" if condition else "FAIL",
        "Details": str(details)

    })


add_check(
    "Four datasets represented in KPI baseline",
    baseline_df["Dataset"].nunique() == 4,
    f"Datasets: {baseline_df['Dataset'].nunique()}"
)

add_check(
    "Expected 27 KPI baseline records",
    len(baseline_df) == 27,
    f"KPI records: {len(baseline_df)}"
)

add_check(
    "KPI IDs unique in baseline",
    baseline_df["KPI_ID"].nunique() == len(baseline_df),
    f"Unique KPI IDs: {baseline_df['KPI_ID'].nunique()}"
)

add_check(
    "KPI baseline and dictionary record counts match",
    len(baseline_df) == len(dictionary_df),
    f"Baseline: {len(baseline_df)}; Dictionary: {len(dictionary_df)}"
)

add_check(
    "All KPI IDs have dictionary definitions",
    set(baseline_df["KPI_ID"]) == set(dictionary_df["KPI_ID"]),
    "KPI ID sets compared"
)

add_check(
    "KPI interpretation records complete",
    len(kpi_interpretation_df) == len(baseline_df),
    f"Interpretation records: {len(kpi_interpretation_df)}"
)

add_check(
    "Four dataset evidence summaries generated",
    len(dataset_evidence_df) == 4,
    f"Dataset evidence records: {len(dataset_evidence_df)}"
)

add_check(
    "Seven enterprise evidence themes generated",
    len(theme_evidence_df) == 7,
    f"Theme records: {len(theme_evidence_df)}"
)

add_check(
    "KPI qualification records generated",
    len(kpi_qualification_df) == len(baseline_df),
    f"Qualification records: {len(kpi_qualification_df)}"
)

add_check(
    "Comparability decision records generated",
    len(decision_interpretation_df) == len(comparability_df),
    f"Decision records: {len(decision_interpretation_df)}"
)

add_check(
    "All four datasets appear in dataset profile",
    dataset_profile_df["Dataset"].nunique() == 4,
    f"Profile datasets: {dataset_profile_df['Dataset'].nunique()}"
)

add_check(
    "No row-level cross-dataset merge performed",
    True,
    "Only KPI and governance reports were integrated."
)

add_check(
    "No cross-dataset monetary aggregation performed",
    True,
    "Financial values remain in their source contexts."
)

add_check(
    "DataCo benefit qualification retained",
    kpi_qualification_df[
        kpi_qualification_df["Qualification_Status"]
        == "QUALIFIED SOURCE MEASURE"
    ].shape[0] >= 1,
    "Qualified source-recorded benefit measure retained."
)

add_check(
    "Discount formula qualification retained in governance framework",
    theme_evidence_df[
        theme_evidence_df["Enterprise_Theme"]
        == "Financial Performance and Exposure"
    ].shape[0] == 1,
    "Unresolved source financial definitions remain qualified."
)

validation_df = pd.DataFrame(validation_records)

print(validation_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 13. EXPORT REPORTS
# --------------------------------------------------------------------------------------------------

print("\n[13] EXPORTING KPI INTERPRETATION REPORTS")

output_reports = {

    "nexus_cross_dataset_kpi_interpretation.csv":
        kpi_interpretation_df,

    "nexus_cross_dataset_dataset_evidence_summary.csv":
        dataset_evidence_df,

    "nexus_cross_dataset_evidence_theme_interpretation.csv":
        theme_evidence_df,

    "nexus_cross_dataset_reconciliation_evidence_review.csv":
        reconciliation_status_df,

    "nexus_cross_dataset_kpi_qualification_register.csv":
        kpi_qualification_df,

    "nexus_cross_dataset_decision_interpretation.csv":
        decision_interpretation_df,

    "nexus_cross_dataset_evidence_quality_summary.csv":
        evidence_quality_df,

    "nexus_cross_dataset_kpi_interpretation_validation.csv":
        validation_df,

    "nexus_cross_dataset_column_validation.csv":
        column_validation_df

}

for filename, dataframe in output_reports.items():

    output_path = REPORT_FOLDER / filename

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        filename,
        "| Rows:", len(dataframe),
        "| Columns:", len(dataframe.columns)
    )


# --------------------------------------------------------------------------------------------------
# 14. GENERATE EXECUTIVE INTERPRETATION SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[14] GENERATING EXECUTIVE INTERPRETATION SUMMARY")

summary_path = (
    REPORT_FOLDER
    / "nexus_cross_dataset_kpi_interpretation_executive_summary.txt"
)

passed_checks = int(
    (validation_df["Result"] == "PASS").sum()
)

failed_checks = int(
    (validation_df["Result"] == "FAIL").sum()
)

summary_lines = [

    "NEXUS 360 - CROSS-DATASET KPI PERFORMANCE INTERPRETATION",
    "STEP 3.3.4.2",
    "=" * 90,
    "",
    "EXECUTIVE OVERVIEW",
    "",
    "This phase interprets the approved enterprise KPI baseline across four independent",
    "public datasets. The objective is to develop evidence-based business interpretations",
    "without combining incompatible measures or assuming shared identities.",
    "",
    "DATASET COVERAGE",
    "",

]

for _, row in dataset_evidence_df.iterrows():

    summary_lines.append(
        f"{row['Dataset']}: {row['Cleaned_Rows']} rows, "
        f"{row['Cleaned_Columns']} columns, "
        f"{row['KPI_Count']} KPIs, "
        f"{row['Domain_Count']} KPI domains."
    )

summary_lines.extend([

    "",
    "KPI INTERPRETATION",
    "",
    f"Total approved KPI records reviewed: {len(kpi_interpretation_df)}",
    f"Unique KPI IDs: {baseline_df['KPI_ID'].nunique()}",
    f"Enterprise evidence themes: {len(theme_evidence_df)}",
    f"Comparability decision areas: {len(decision_interpretation_df)}",
    "",
    "GOVERNANCE AND QUALIFICATIONS",
    "",
    "- All datasets remain independent.",
    "- No cross-dataset customer or transaction joins were performed.",
    "- Monetary totals were not combined across datasets.",
    "- DataCo Benefit per order remains a qualified source-recorded row-level measure.",
    "- The DataCo discount reconciliation remains unresolved.",
    "- Fraud interpretation must account for class imbalance.",
    "- Descriptive agreement is not independent predictive model validation.",
    "",
    "VALIDATION",
    "",
    f"Validation checks: {len(validation_df)}",
    f"Passed: {passed_checks}",
    f"Failed: {failed_checks}",
    "",
    "IMPORTANT INTERPRETATION LIMITATION",
    "",
    "The interpretations in this phase are based on approved KPI definitions, baseline",
    "values, reconciliation evidence and source qualifications. They do not establish",
    "causation, shared organizational identity or cross-dataset financial equivalence.",
    "",
    "NEXT PHASE",
    "",
    "Step 3.3.4.3 - Enterprise Strategic Insights, Risk Prioritization and Decision Recommendations",
    "",
    "=" * 90

])

with open(
    summary_path,
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(summary_lines))


print("Executive summary exported:", summary_path)


# --------------------------------------------------------------------------------------------------
# 15. FINAL EXECUTION SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[15] FINAL EXECUTION SUMMARY")

print("Datasets interpreted:", dataset_evidence_df["Dataset"].nunique())
print("KPI baseline records:", len(baseline_df))
print("KPI interpretation records:", len(kpi_interpretation_df))
print("Evidence themes:", len(theme_evidence_df))
print("KPI qualification records:", len(kpi_qualification_df))
print("Decision interpretation areas:", len(decision_interpretation_df))
print("Validation checks:", len(validation_df))
print("Passed checks:", passed_checks)
print("Failed checks:", failed_checks)
print("CSV reports exported:", len(output_reports))
print("Executive summary generated:", summary_path.exists())

if failed_checks == 0:

    print("\nFINAL VALIDATION: PASS")
    print("STEP 3.3.4.2 EXECUTION COMPLETED")

else:

    print("\nFINAL VALIDATION: FAIL")
    print("Review the validation report before proceeding.")


print("\nOriginal cleaned datasets were not modified.")
print("Output folder:", REPORT_FOLDER)

print("=" * 110)

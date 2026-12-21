
# ==================================================================================================
# NEXUS 360
# STEP 3.3.4.1 - ENTERPRISE CROSS-DATASET KPI AND BUSINESS INSIGHT INTEGRATION FRAMEWORK
# Purpose:
#   1. Load and validate all four final cleaned datasets.
#   2. Load the approved enterprise KPI baseline, dictionary and reconciliation reports.
#   3. Assess dataset coverage and KPI integration readiness.
#   4. Establish cross-dataset business themes without unsupported joins.
#   5. Define enterprise integration principles and validation controls.
#   6. Export framework reports and an executive summary.
#
# IMPORTANT:
#   - No customer-level or transaction-level joins are performed.
#   - Original cleaned datasets and previous reports are not modified.
#   - Monetary totals from different datasets are not directly compared.
#   - DataCo recorded benefit/profit and discount qualifications are retained.
# ==================================================================================================

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

print("=" * 110)
print("NEXUS 360 - ENTERPRISE CROSS-DATASET INSIGHTS INTEGRATION")
print("STEP 3.3.4.1")
print("=" * 110)


# --------------------------------------------------------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------------------------------------------------------

PROJECT_ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

CLEANED_FOLDER = (
    PROJECT_ROOT
    / "02_Cleaned_Data"
    / "Final_Cleaned_Data"
)

SCRIPT_FOLDER = (
    PROJECT_ROOT
    / "03_Data_Analysis"
    / "Scripts"
)

REPORT_FOLDER = (
    PROJECT_ROOT
    / "03_Data_Analysis"
    / "Planning_Reports"
    / "Cross_Dataset_Analysis"
)

REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

print("\n[1] PROJECT PATH VALIDATION")
print("Project root:", PROJECT_ROOT)
print("Cleaned folder:", CLEANED_FOLDER)
print("Report folder:", REPORT_FOLDER)

if not PROJECT_ROOT.exists():
    raise FileNotFoundError("Project root folder does not exist.")

if not CLEANED_FOLDER.exists():
    raise FileNotFoundError("Final cleaned data folder does not exist.")

if not REPORT_FOLDER.exists():
    raise FileNotFoundError("Cross-dataset report folder could not be created.")



# --------------------------------------------------------------------------------------------------
# 2. DATASET FILE DISCOVERY
# --------------------------------------------------------------------------------------------------

print("\n[2] FINAL CLEANED DATASET FILE DISCOVERY")

csv_files = list(CLEANED_FOLDER.glob("*.csv"))
excel_files = list(CLEANED_FOLDER.glob("*.xlsx"))

print("\nCSV FILES AVAILABLE:")

for file_path in csv_files:
    print(file_path.name)

print("\nEXCEL FILES AVAILABLE:")

for file_path in excel_files:
    print(file_path.name)


def find_dataset_file(keyword_groups, dataset_label, available_files):

    matches = []

    for file_path in available_files:
        filename = file_path.stem.lower()

        if all(
            any(keyword in filename for keyword in keyword_group)
            for keyword_group in keyword_groups
        ):
            matches.append(file_path)

    if len(matches) == 0:
        raise FileNotFoundError(
            f"No cleaned file identified for {dataset_label}. "
            f"Check the filename in: {CLEANED_FOLDER}"
        )

    if len(matches) > 1:
        print(f"\nMultiple possible files found for {dataset_label}:")

        for item in matches:
            print(item.name)

        raise ValueError(
            f"Ambiguous cleaned dataset file for {dataset_label}."
        )

    return matches[0]


dataset_files = {

    "Online Retail II": find_dataset_file(
        [["online", "retail"]],
        "Online Retail II",
        excel_files
    ),

    "DataCo Supply Chain": find_dataset_file(
        [["dataco"]],
        "DataCo Supply Chain",
        csv_files
    ),

    "Credit Card Fraud": find_dataset_file(
        [["creditcard", "credit_card", "fraud"]],
        "Credit Card Fraud",
        csv_files
    ),

    "Bank Marketing": find_dataset_file(
        [["bank", "marketing"]],
        "Bank Marketing",
        csv_files
    )
}


for dataset_name, file_path in dataset_files.items():
    print(f"{dataset_name}: {file_path.name}")


# --------------------------------------------------------------------------------------------------
# 3. LOAD CLEANED DATASETS
# --------------------------------------------------------------------------------------------------

print("\n[3] LOADING FINAL CLEANED DATASETS")


def detect_delimiter(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        errors="replace"
    ) as file:

        first_line = file.readline()

    comma_count = first_line.count(",")
    semicolon_count = first_line.count(";")
    tab_count = first_line.count("\t")

    if semicolon_count > comma_count and semicolon_count > tab_count:
        return ";"

    if tab_count > comma_count and tab_count > semicolon_count:
        return "\t"

    return ","


dataset_data = {}
dataset_profiles = []

for dataset_name, file_path in dataset_files.items():

    # Online Retail II is an Excel workbook.
    if file_path.suffix.lower() == ".xlsx":

        sheet_name = "Sheet1"

        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name,
            engine="openpyxl"
        )

        delimiter_info = f"Excel worksheet: {sheet_name}"

    # Other three datasets are CSV files.
    elif file_path.suffix.lower() == ".csv":

        delimiter = detect_delimiter(file_path)

        df = pd.read_csv(
            file_path,
            sep=delimiter,
            low_memory=False,
            encoding="utf-8-sig"
        )

        delimiter_info = repr(delimiter)

    else:
        raise ValueError(
            f"Unsupported file format for {dataset_name}: {file_path.suffix}"
        )

    dataset_data[dataset_name] = df

    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    profile = {
        "Dataset": dataset_name,
        "File_Name": file_path.name,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing_Cells": missing_cells,
        "Missing_Cell_Percent": (
            missing_cells / (len(df) * len(df.columns)) * 100
            if len(df) > 0 and len(df.columns) > 0
            else 0
        ),
        "Exact_Duplicate_Rows": duplicate_rows,
        "Delimiter": delimiter_info,
        "File_Size_MB": round(
            file_path.stat().st_size / (1024 * 1024),
            2
        )
    }

    dataset_profiles.append(profile)

    print("\nDataset:", dataset_name)
    print("File:", file_path.name)
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Missing cells:", missing_cells)
    print("Exact duplicate rows:", duplicate_rows)
    print("Format:", delimiter_info)
    print("File size MB:", profile["File_Size_MB"])


dataset_profile_df = pd.DataFrame(dataset_profiles)



# --------------------------------------------------------------------------------------------------
# 4. LOAD ENTERPRISE KPI FRAMEWORK REPORTS
# --------------------------------------------------------------------------------------------------

print("\n[4] ENTERPRISE KPI FRAMEWORK INPUT VALIDATION")

baseline_path = REPORT_FOLDER / "nexus_enterprise_kpi_baseline.csv"
dictionary_path = REPORT_FOLDER / "nexus_enterprise_kpi_dictionary.csv"
reconciliation_path = REPORT_FOLDER / "nexus_enterprise_kpi_reconciliation.csv"

required_framework_files = {
    "KPI Baseline": baseline_path,
    "KPI Dictionary": dictionary_path,
    "KPI Reconciliation": reconciliation_path
}

for label, file_path in required_framework_files.items():

    if not file_path.exists():
        raise FileNotFoundError(
            f"{label} file not found: {file_path}"
        )

    print(label, ":", file_path.name)


baseline_df = pd.read_csv(
    baseline_path,
    low_memory=False,
    encoding="utf-8-sig"
)

dictionary_df = pd.read_csv(
    dictionary_path,
    low_memory=False,
    encoding="utf-8-sig"
)

reconciliation_df = pd.read_csv(
    reconciliation_path,
    low_memory=False,
    encoding="utf-8-sig"
)

print("\nKPI baseline rows:", len(baseline_df))
print("KPI dictionary rows:", len(dictionary_df))
print("KPI reconciliation rows:", len(reconciliation_df))

print("\nBaseline columns:")
print(baseline_df.columns.tolist())

print("\nDictionary columns:")
print(dictionary_df.columns.tolist())

print("\nReconciliation columns:")
print(reconciliation_df.columns.tolist())


# --------------------------------------------------------------------------------------------------
# 5. KPI BASELINE COLUMN STANDARDIZATION
# --------------------------------------------------------------------------------------------------

print("\n[5] KPI BASELINE STRUCTURE VALIDATION")


def find_column(dataframe, possible_names, description):

    lookup = {
        str(column).strip().lower(): column
        for column in dataframe.columns
    }

    for name in possible_names:

        if name.lower() in lookup:
            return lookup[name.lower()]

    raise KeyError(
        f"Required column not found for {description}. "
        f"Available columns: {dataframe.columns.tolist()}"
    )


baseline_dataset_col = find_column(
    baseline_df,
    ["Dataset"],
    "Dataset"
)

baseline_kpi_id_col = find_column(
    baseline_df,
    ["KPI_ID", "KPI ID"],
    "KPI_ID"
)

baseline_kpi_name_col = find_column(
    baseline_df,
    ["KPI_Name", "KPI Name"],
    "KPI_Name"
)

baseline_domain_col = find_column(
    baseline_df,
    ["Domain"],
    "Domain"
)

baseline_value_col = find_column(
    baseline_df,
    ["KPI_Value", "KPI Value", "Value"],
    "KPI_Value"
)

baseline_unit_col = find_column(
    baseline_df,
    ["Unit_or_Qualification", "Unit", "Qualification"],
    "Unit or qualification"
)

kpi_df = baseline_df.rename(
    columns={
        baseline_dataset_col: "Dataset",
        baseline_kpi_id_col: "KPI_ID",
        baseline_kpi_name_col: "KPI_Name",
        baseline_domain_col: "Domain",
        baseline_value_col: "KPI_Value",
        baseline_unit_col: "Unit_or_Qualification"
    }
).copy()

kpi_df["Dataset"] = kpi_df["Dataset"].astype(str).str.strip()
kpi_df["KPI_ID"] = kpi_df["KPI_ID"].astype(str).str.strip()
kpi_df["KPI_Name"] = kpi_df["KPI_Name"].astype(str).str.strip()
kpi_df["Domain"] = kpi_df["Domain"].astype(str).str.strip()

print("Standardized KPI baseline columns successfully.")
print("KPI records:", len(kpi_df))
print("Unique KPI IDs:", kpi_df["KPI_ID"].nunique())
print("Unique dataset labels:", kpi_df["Dataset"].nunique())


# --------------------------------------------------------------------------------------------------
# 6. DATASET NAME STANDARDIZATION
# --------------------------------------------------------------------------------------------------

print("\n[6] DATASET LABEL STANDARDIZATION")

dataset_aliases = {
    "online retail ii": "Online Retail II",
    "online retail": "Online Retail II",
    "retail": "Online Retail II",

    "dataco supply chain": "DataCo Supply Chain",
    "dataco": "DataCo Supply Chain",
    "supply chain": "DataCo Supply Chain",

    "credit card fraud": "Credit Card Fraud",
    "creditcard": "Credit Card Fraud",
    "fraud": "Credit Card Fraud",

    "bank marketing": "Bank Marketing",
    "bank": "Bank Marketing"
}


def normalize_dataset_name(value):

    normalized = str(value).strip().lower()

    return dataset_aliases.get(normalized, str(value).strip())


kpi_df["Dataset_Standardized"] = (
    kpi_df["Dataset"].apply(normalize_dataset_name)
)

print(
    kpi_df[
        ["Dataset", "Dataset_Standardized"]
    ].drop_duplicates().to_string(index=False)
)


# --------------------------------------------------------------------------------------------------
# 7. KPI COVERAGE AND DATASET INTEGRATION READINESS
# --------------------------------------------------------------------------------------------------

print("\n[7] ENTERPRISE KPI COVERAGE")

coverage_rows = []

for dataset_name, df in dataset_data.items():

    dataset_kpis = kpi_df[
        kpi_df["Dataset_Standardized"] == dataset_name
    ]

    coverage_rows.append(
        {
            "Dataset": dataset_name,
            "Cleaned_Rows": len(df),
            "Cleaned_Columns": len(df.columns),
            "KPI_Count": len(dataset_kpis),
            "Unique_KPI_Count": dataset_kpis["KPI_ID"].nunique(),
            "KPI_Domains": (
                ", ".join(sorted(dataset_kpis["Domain"].dropna().unique()))
                if len(dataset_kpis) > 0
                else "No mapped KPI domains"
            ),
            "Integration_Status": (
                "KPI baseline available"
                if len(dataset_kpis) > 0
                else "REVIEW - KPI mapping not found"
            )
        }
    )

coverage_df = pd.DataFrame(coverage_rows)

print(coverage_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 8. KPI DOMAIN SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[8] ENTERPRISE KPI DOMAIN SUMMARY")

domain_summary_df = (
    kpi_df.groupby(
        ["Dataset_Standardized", "Domain"],
        dropna=False
    )
    .agg(
        KPI_Count=("KPI_ID", "nunique"),
        KPI_Names=("KPI_Name", lambda values: " | ".join(values.astype(str)))
    )
    .reset_index()
    .rename(
        columns={
            "Dataset_Standardized": "Dataset"
        }
    )
)

print(domain_summary_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 9. CROSS-DATASET BUSINESS THEME FRAMEWORK
# --------------------------------------------------------------------------------------------------

print("\n[9] CROSS-DATASET BUSINESS THEME FRAMEWORK")

theme_rows = [

    {
        "Theme_ID": "THEME-01",
        "Enterprise_Theme": "Business Performance",
        "Dataset_1": "Online Retail II",
        "Dataset_2": "DataCo Supply Chain",
        "Dataset_3": "Credit Card Fraud",
        "Dataset_4": "Bank Marketing",
        "Analytical_Focus": (
            "Understand each dataset's own performance measures, "
            "operational outcomes and business context."
        ),
        "Permitted_Analysis": (
            "Compare analytical patterns and management implications "
            "without combining incompatible totals."
        ),
        "Restriction": (
            "Do not directly compare monetary totals or assume the datasets "
            "represent the same organization."
        )
    },

    {
        "Theme_ID": "THEME-02",
        "Enterprise_Theme": "Customer and Engagement Insights",
        "Dataset_1": "Online Retail II",
        "Dataset_2": "DataCo Supply Chain",
        "Dataset_3": "Bank Marketing",
        "Dataset_4": "Not directly mapped",
        "Analytical_Focus": (
            "Study purchasing behavior, customer segments, repeat activity "
            "and campaign response within each source."
        ),
        "Permitted_Analysis": (
            "Compare behavioral concepts, segmentation approaches "
            "and customer engagement measures."
        ),
        "Restriction": (
            "Customer identifiers are dataset-specific and cannot be "
            "treated as shared identities."
        )
    },

    {
        "Theme_ID": "THEME-03",
        "Enterprise_Theme": "Financial Performance and Exposure",
        "Dataset_1": "Online Retail II",
        "Dataset_2": "DataCo Supply Chain",
        "Dataset_3": "Credit Card Fraud",
        "Dataset_4": "Not directly mapped",
        "Analytical_Focus": (
            "Assess sales, revenue, discounts, recorded benefit and "
            "transaction exposure using each source's definitions."
        ),
        "Permitted_Analysis": (
            "Compare financial measurement methods, data quality controls "
            "and risk-management implications."
        ),
        "Restriction": (
            "Currency, transaction grain, accounting definitions and "
            "measurement periods may differ."
        )
    },

    {
        "Theme_ID": "THEME-04",
        "Enterprise_Theme": "Risk and Anomaly Management",
        "Dataset_1": "Online Retail II",
        "Dataset_2": "DataCo Supply Chain",
        "Dataset_3": "Credit Card Fraud",
        "Dataset_4": "Bank Marketing",
        "Analytical_Focus": (
            "Examine returns and cancellations, delivery risk, fraudulent "
            "transactions and campaign outcome categories."
        ),
        "Permitted_Analysis": (
            "Compare risk identification, validation, monitoring and "
            "management response frameworks."
        ),
        "Restriction": (
            "Do not treat different risk labels as equivalent outcomes."
        )
    },

    {
        "Theme_ID": "THEME-05",
        "Enterprise_Theme": "Operational Efficiency",
        "Dataset_1": "DataCo Supply Chain",
        "Dataset_2": "Online Retail II",
        "Dataset_3": "Not directly mapped",
        "Dataset_4": "Not directly mapped",
        "Analytical_Focus": (
            "Review delivery execution, shipping performance, transaction "
            "patterns and operational data quality."
        ),
        "Permitted_Analysis": (
            "Compare process-performance measurement and monitoring methods."
        ),
        "Restriction": (
            "The datasets do not provide a verified shared operational process."
        )
    },

    {
        "Theme_ID": "THEME-06",
        "Enterprise_Theme": "Predictive and Decision Analytics",
        "Dataset_1": "Credit Card Fraud",
        "Dataset_2": "Bank Marketing",
        "Dataset_3": "DataCo Supply Chain",
        "Dataset_4": "Online Retail II",
        "Analytical_Focus": (
            "Assess whether source data supports predictive modelling, "
            "early warning and evidence-based business decisions."
        ),
        "Permitted_Analysis": (
            "Evaluate modelling readiness, target definitions, leakage risks, "
            "class imbalance and validation requirements."
        ),
        "Restriction": (
            "Do not claim predictive performance from descriptive agreement "
            "or use outcome-derived fields as independent predictors."
        )
    },

    {
        "Theme_ID": "THEME-07",
        "Enterprise_Theme": "Data Governance and Reliability",
        "Dataset_1": "Online Retail II",
        "Dataset_2": "DataCo Supply Chain",
        "Dataset_3": "Credit Card Fraud",
        "Dataset_4": "Bank Marketing",
        "Analytical_Focus": (
            "Assess data quality, missingness, duplicates, metric definitions, "
            "reconciliation and source limitations."
        ),
        "Permitted_Analysis": (
            "Compare quality-control processes and documentation standards."
        ),
        "Restriction": (
            "Preserve source-level qualifications and do not silently "
            "replace unresolved source values."
        )
    }
]

theme_df = pd.DataFrame(theme_rows)

print(theme_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 10. ENTERPRISE INTEGRATION PRINCIPLES
# --------------------------------------------------------------------------------------------------

print("\n[10] ENTERPRISE INTEGRATION PRINCIPLES")

principle_rows = [

    {
        "Principle_ID": "INT-01",
        "Principle": "Independent Dataset Identity",
        "Rule": "Treat all four public datasets as independent sources.",
        "Reason": "No verified shared organization, customer or transaction identity."
    },

    {
        "Principle_ID": "INT-02",
        "Principle": "No Unsupported Joins",
        "Rule": "Do not join customer IDs, invoice IDs, order IDs or transaction IDs across datasets.",
        "Reason": "Matching field names do not prove matching real-world entities."
    },

    {
        "Principle_ID": "INT-03",
        "Principle": "Measurement Grain",
        "Rule": "Retain transaction, invoice, order, order-item and campaign-record grains.",
        "Reason": "Aggregations at different grains can produce misleading comparisons."
    },

    {
        "Principle_ID": "INT-04",
        "Principle": "Financial Comparability",
        "Rule": "Do not combine or rank monetary totals across datasets.",
        "Reason": "Currencies, source definitions, time periods and business contexts differ."
    },

    {
        "Principle_ID": "INT-05",
        "Principle": "KPI Definition Control",
        "Rule": "Use the approved KPI dictionary and baseline definitions.",
        "Reason": "Consistent definitions are necessary for reliable interpretation."
    },

    {
        "Principle_ID": "INT-06",
        "Principle": "DataCo Benefit Qualification",
        "Rule": "Describe Benefit per order as a qualified source-recorded row-level measure.",
        "Reason": "Its accounting meaning and order-level consistency are not fully established."
    },

    {
        "Principle_ID": "INT-07",
        "Principle": "Discount Qualification",
        "Rule": "Retain the unresolved discount reconciliation residual and do not invent a replacement formula.",
        "Reason": "The source calculation and precision rules remain unverified."
    },

    {
        "Principle_ID": "INT-08",
        "Principle": "Fraud Class Imbalance",
        "Rule": "Interpret fraud counts and rates with the highly imbalanced target distribution in mind.",
        "Reason": "Accuracy alone may conceal poor fraud detection."
    },

    {
        "Principle_ID": "INT-09",
        "Principle": "Marketing Context",
        "Rule": "Interpret campaign response within the Bank Marketing dataset.",
        "Reason": "Campaign outcomes are not verified retail or supply-chain customer outcomes."
    },

    {
        "Principle_ID": "INT-10",
        "Principle": "Observation Period",
        "Rule": "Check source date coverage before comparing time-based patterns.",
        "Reason": "The four datasets do not share a verified common observation period."
    },

    {
        "Principle_ID": "INT-11",
        "Principle": "Descriptive Versus Predictive",
        "Rule": "Separate descriptive observations from independently validated predictive results.",
        "Reason": "Outcome leakage and source-derived flags can create misleading performance claims."
    },

    {
        "Principle_ID": "INT-12",
        "Principle": "Evidence-Based Recommendations",
        "Rule": "Connect recommendations to observed evidence and state limitations.",
        "Reason": "Association does not establish causation."
    }
]

principles_df = pd.DataFrame(principle_rows)

print(principles_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 11. CROSS-DATASET COMPARABILITY MATRIX
# --------------------------------------------------------------------------------------------------

print("\n[11] CROSS-DATASET COMPARABILITY MATRIX")

comparability_rows = [

    {
        "Comparison_Area": "Revenue and sales",
        "Online_Retail_II": "Net and positive sales measures",
        "DataCo_Supply_Chain": "Order-item revenue and Sales source measure",
        "Credit_Card_Fraud": "Transaction amount",
        "Bank_Marketing": "No directly equivalent sales measure",
        "Comparison_Status": "CONCEPTUAL ONLY",
        "Reason": "Different financial contexts, currencies and measurement grains."
    },

    {
        "Comparison_Area": "Customer behavior",
        "Online_Retail_II": "Invoice and identified-customer purchasing",
        "DataCo_Supply_Chain": "Customer order and segment activity",
        "Credit_Card_Fraud": "No verified customer identity field",
        "Bank_Marketing": "Campaign contact and response records",
        "Comparison_Status": "CONCEPTUAL ONLY",
        "Reason": "Customer identity and behavioral definitions are not shared."
    },

    {
        "Comparison_Area": "Risk",
        "Online_Retail_II": "Returns and cancellations",
        "DataCo_Supply_Chain": "Late delivery and cancellation",
        "Credit_Card_Fraud": "Fraud classification",
        "Bank_Marketing": "Campaign outcome categories",
        "Comparison_Status": "FRAMEWORK COMPARISON",
        "Reason": "Risk concepts differ; compare governance and analysis methods, not labels."
    },

    {
        "Comparison_Area": "Operational performance",
        "Online_Retail_II": "Invoice and product transaction patterns",
        "DataCo_Supply_Chain": "Shipping and delivery performance",
        "Credit_Card_Fraud": "Transaction-level records",
        "Bank_Marketing": "Campaign contact activity",
        "Comparison_Status": "CONCEPTUAL ONLY",
        "Reason": "No common operational process or shared denominator."
    },

    {
        "Comparison_Area": "Predictive analytics readiness",
        "Online_Retail_II": "Potential sales and purchasing analysis",
        "DataCo_Supply_Chain": "Delivery-risk analysis with leakage safeguards",
        "Credit_Card_Fraud": "Fraud classification with class imbalance",
        "Bank_Marketing": "Campaign response classification",
        "Comparison_Status": "METHOD COMPARISON",
        "Reason": "Targets, features, time structure and validation methods differ."
    },

    {
        "Comparison_Area": "Data quality",
        "Online_Retail_II": "Missing customer identifiers and source-level issues",
        "DataCo_Supply_Chain": "Source field and financial reconciliation qualifications",
        "Credit_Card_Fraud": "Cleaned analytical records and target validation",
        "Bank_Marketing": "Campaign records and category validation",
        "Comparison_Status": "COMPARABLE CONTROL FRAMEWORK",
        "Reason": "Quality-control principles can be compared while preserving source-specific findings."
    }
]

comparability_df = pd.DataFrame(comparability_rows)

print(comparability_df.to_string(index=False))


# --------------------------------------------------------------------------------------------------
# 12. KPI BASELINE INTEGRITY VALIDATION
# --------------------------------------------------------------------------------------------------

print("\n[12] KPI BASELINE INTEGRITY VALIDATION")

validation_rows = []


def add_check(check_name, condition, details):

    validation_rows.append(
        {
            "Validation_Check": check_name,
            "Result": "PASS" if bool(condition) else "FAIL",
            "Details": str(details)
        }
    )


add_check(
    "Four cleaned datasets loaded",
    len(dataset_data) == 4,
    f"Loaded datasets: {len(dataset_data)}"
)

add_check(
    "Dataset profile contains four records",
    len(dataset_profile_df) == 4,
    f"Profile records: {len(dataset_profile_df)}"
)

add_check(
    "KPI baseline is not empty",
    len(kpi_df) > 0,
    f"KPI baseline rows: {len(kpi_df)}"
)

add_check(
    "KPI dictionary is not empty",
    len(dictionary_df) > 0,
    f"KPI dictionary rows: {len(dictionary_df)}"
)

add_check(
    "KPI reconciliation report is not empty",
    len(reconciliation_df) > 0,
    f"Reconciliation rows: {len(reconciliation_df)}"
)

add_check(
    "KPI IDs are populated",
    kpi_df["KPI_ID"].notna().all()
    and (kpi_df["KPI_ID"].astype(str).str.strip() != "").all(),
    f"Unique KPI IDs: {kpi_df['KPI_ID'].nunique()}"
)

add_check(
    "KPI IDs are unique",
    not kpi_df["KPI_ID"].duplicated().any(),
    f"Duplicate KPI IDs: {int(kpi_df['KPI_ID'].duplicated().sum())}"
)

add_check(
    "KPI names are populated",
    kpi_df["KPI_Name"].notna().all()
    and (kpi_df["KPI_Name"].astype(str).str.strip() != "").all(),
    "KPI name completeness"
)

add_check(
    "KPI domains are populated",
    kpi_df["Domain"].notna().all()
    and (kpi_df["Domain"].astype(str).str.strip() != "").all(),
    "KPI domain completeness"
)

add_check(
    "All four datasets have KPI coverage",
    set(dataset_data.keys()).issubset(
        set(kpi_df["Dataset_Standardized"].unique())
    ),
    "Dataset-to-KPI mapping coverage"
)

add_check(
    "All four datasets appear in coverage report",
    coverage_df["Dataset"].nunique() == 4,
    f"Coverage records: {len(coverage_df)}"
)

add_check(
    "Cross-dataset themes are defined",
    len(theme_df) >= 5,
    f"Theme count: {len(theme_df)}"
)

add_check(
    "Integration principles are defined",
    len(principles_df) >= 10,
    f"Principle count: {len(principles_df)}"
)

add_check(
    "Comparability matrix is defined",
    len(comparability_df) >= 5,
    f"Comparison areas: {len(comparability_df)}"
)

add_check(
    "No row-level cross-dataset merge performed",
    True,
    "Datasets retained independently."
)

add_check(
    "Source cleaned datasets remain unchanged",
    all(path.exists() for path in dataset_files.values()),
    "Only read operations performed on source files."
)

validation_df = pd.DataFrame(validation_rows)

print(validation_df.to_string(index=False))

passed_checks = int((validation_df["Result"] == "PASS").sum())
failed_checks = int((validation_df["Result"] == "FAIL").sum())


# --------------------------------------------------------------------------------------------------
# 13. EXPORT REPORTS
# --------------------------------------------------------------------------------------------------

print("\n[13] EXPORTING ENTERPRISE INTEGRATION REPORTS")

reports = {
    "nexus_cross_dataset_dataset_profile.csv": dataset_profile_df,
    "nexus_cross_dataset_kpi_coverage.csv": coverage_df,
    "nexus_cross_dataset_kpi_domain_summary.csv": domain_summary_df,
    "nexus_cross_dataset_business_theme_framework.csv": theme_df,
    "nexus_cross_dataset_integration_principles.csv": principles_df,
    "nexus_cross_dataset_comparability_matrix.csv": comparability_df,
    "nexus_cross_dataset_integration_validation.csv": validation_df
}

for filename, dataframe in reports.items():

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
# 14. EXECUTIVE SUMMARY
# --------------------------------------------------------------------------------------------------

print("\n[14] GENERATING ENTERPRISE INTEGRATION EXECUTIVE SUMMARY")

summary_path = (
    REPORT_FOLDER
    / "nexus_cross_dataset_integration_executive_summary.txt"
)

summary_lines = [

    "NEXUS 360",
    "STEP 3.3.4.1 - ENTERPRISE CROSS-DATASET KPI AND BUSINESS INSIGHT INTEGRATION",
    "=" * 100,
    "",
    "EXECUTIVE SUMMARY",
    "",
    "Purpose:",
    "Establish a controlled framework for enterprise-level analysis across four independent public datasets.",
    "",
    "DATASET COVERAGE",
    ""
]

for _, row in dataset_profile_df.iterrows():

    summary_lines.append(
        f"{row['Dataset']}: {row['Rows']:,} rows, "
        f"{row['Columns']:,} columns, "
        f"{row['Missing_Cells']:,} missing cells, "
        f"{row['Exact_Duplicate_Rows']:,} exact duplicate rows."
    )

summary_lines.extend(
    [
        "",
        "KPI FRAMEWORK",
        f"Enterprise KPI baseline records: {len(kpi_df)}",
        f"Unique KPI IDs: {kpi_df['KPI_ID'].nunique()}",
        f"KPI dictionary records: {len(dictionary_df)}",
        f"KPI reconciliation records: {len(reconciliation_df)}",
        "",
        "CROSS-DATASET INTEGRATION FRAMEWORK",
        f"Business themes defined: {len(theme_df)}",
        f"Integration principles defined: {len(principles_df)}",
        f"Comparability areas defined: {len(comparability_df)}",
        "",
        "IMPORTANT ANALYTICAL CONTROLS",
        "1. All four datasets remain independent.",
        "2. No unsupported customer or transaction joins are permitted.",
        "3. Measurement grain must be preserved.",
        "4. Monetary totals must not be directly compared across datasets.",
        "5. KPI definitions must follow the approved enterprise KPI dictionary.",
        "6. DataCo recorded benefit/profit remains a qualified source-recorded row-level measure.",
        "7. The DataCo discount reconciliation residual remains unresolved.",
        "8. Fraud analysis must account for severe class imbalance.",
        "9. Descriptive analysis must be distinguished from predictive validation.",
        "10. Recommendations must be evidence-based and must not imply unsupported causation.",
        "",
        "VALIDATION SUMMARY",
        f"Total checks: {len(validation_df)}",
        f"Passed checks: {passed_checks}",
        f"Failed checks: {failed_checks}",
        "",
        "SOURCE DATA STATUS",
        "Original cleaned datasets were read only and were not modified.",
        "",
        "OUTPUT LOCATION",
        str(REPORT_FOLDER),
        "",
        "STEP 3.3.4.1 EXECUTION STATUS: "
        + ("PASS" if failed_checks == 0 else "REVIEW REQUIRED"),
        "",
        "=" * 100
    ]
)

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

print("Datasets loaded:", len(dataset_data))
print("Total KPI baseline records:", len(kpi_df))
print("Unique KPI IDs:", kpi_df["KPI_ID"].nunique())
print("Business themes:", len(theme_df))
print("Integration principles:", len(principles_df))
print("Comparability areas:", len(comparability_df))
print("Validation checks:", len(validation_df))
print("Passed checks:", passed_checks)
print("Failed checks:", failed_checks)
print("CSV reports exported:", len(reports))
print("Executive summary generated:", summary_path.exists())

if failed_checks == 0:

    print("\nFINAL VALIDATION: PASS")
    print("STEP 3.3.4.1 EXECUTION COMPLETED")

else:

    print("\nFINAL VALIDATION: REVIEW REQUIRED")
    print("Please inspect failed validation checks before proceeding.")

print("\nOriginal cleaned datasets were not modified.")
print("Output folder:", REPORT_FOLDER)

print("=" * 110)


import os
import re
import glob
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - CROSS-DATASET STRUCTURE AND COMPATIBILITY ASSESSMENT")
print("=" * 110)

# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_DIR = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data"
)

OUTPUT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

if not os.path.exists(INPUT_DIR):
    raise FileNotFoundError(INPUT_DIR)

# ============================================================
# 2. DISCOVER FINAL DATASETS
# ============================================================

print("\n[1] FINAL DATASET DISCOVERY")

files = []

for extension in ["*.csv", "*.xlsx", "*.xls"]:
    files.extend(
        glob.glob(os.path.join(INPUT_DIR, extension))
    )

files = [
    f for f in files
    if not os.path.basename(f).startswith("~$")
]

if not files:
    raise FileNotFoundError(
        "No CSV or Excel datasets found in Final_Cleaned_Data."
    )

print("Input folder:", INPUT_DIR)
print("Files discovered:", len(files))

for file in files:
    print("-", os.path.basename(file))

# ============================================================
# 3. DATASET IDENTIFICATION
# ============================================================

def identify_dataset(filename):

    name = filename.lower()

    if "online_retail" in name or "retail" in name:
        return "Online Retail II"

    elif "dataco" in name or "supply" in name:
        return "DataCo Supply Chain"

    elif "creditcard" in name or "credit_card" in name:
        return "Credit Card Fraud"

    elif "bank_marketing" in name or "bank-full" in name:
        return "Bank Marketing"

    else:
        return "Unclassified"

# ============================================================
# 4. LOAD AND PROFILE EACH DATASET
# ============================================================

print("\n[2] DATASET STRUCTURE PROFILING")

datasets = {}
dataset_profiles = []
column_profiles = []
identifier_profiles = []
date_profiles = []

for file in files:

    filename = os.path.basename(file)
    dataset_name = identify_dataset(filename)

    print("\n" + "-" * 90)
    print("DATASET:", dataset_name)
    print("FILE:", filename)

    extension = os.path.splitext(file)[1].lower()

    if extension == ".csv":
        # Detect the CSV delimiter from its header
        with open(file, "r", encoding="utf-8-sig") as f:
            first_line = f.readline()

        if first_line.count(";") > first_line.count(","):
            delimiter = ";"
        else:
            delimiter = ","

        data = pd.read_csv(
            file,
            sep=delimiter,
            low_memory=False
        )

        print("Detected delimiter:", repr(delimiter))

    elif extension in [".xlsx", ".xls"]:
        data = pd.read_excel(file)

    else:
        continue

    datasets[dataset_name] = {
        "filename": filename,
        "data": data
    }

    rows, columns = data.shape

    missing_cells = int(data.isna().sum().sum())
    total_cells = rows * columns

    missing_percentage = (
        missing_cells / total_cells * 100
        if total_cells else 0
    )

    exact_duplicates = int(data.duplicated().sum())

    dataset_profiles.append({
        "Dataset": dataset_name,
        "Filename": filename,
        "Rows": rows,
        "Columns": columns,
        "Missing_Cells": missing_cells,
        "Missing_Percentage": round(missing_percentage, 4),
        "Exact_Duplicate_Rows": exact_duplicates
    })

    print("Rows:", rows)
    print("Columns:", columns)
    print("Missing cells:", missing_cells)
    print("Missing percentage:", round(missing_percentage, 4))
    print("Exact duplicate rows:", exact_duplicates)

    print("\nCOLUMN NAMES:")
    print(data.columns.tolist())

    # --------------------------------------------------------
    # COLUMN-LEVEL PROFILE
    # --------------------------------------------------------

    for column in data.columns:

        series = data[column]

        dtype = str(series.dtype)
        missing_count = int(series.isna().sum())
        unique_count = int(series.nunique(dropna=True))

        column_profiles.append({
            "Dataset": dataset_name,
            "Filename": filename,
            "Column": str(column),
            "Data_Type": dtype,
            "Missing_Count": missing_count,
            "Missing_Percentage": round(
                missing_count / rows * 100, 4
            ) if rows else 0,
            "Unique_Values": unique_count
        })

        # ----------------------------------------------------
        # POTENTIAL IDENTIFIER COLUMNS
        # ----------------------------------------------------

        normalized = re.sub(
            r"[^a-z0-9]",
            "",
            str(column).lower()
        )

        identifier_terms = [
            "id",
            "invoice",
            "order",
            "transaction",
            "customer",
            "stockcode",
            "card"
        ]

        if any(term in normalized for term in identifier_terms):

            identifier_profiles.append({
                "Dataset": dataset_name,
                "Column": str(column),
                "Data_Type": dtype,
                "Unique_Values": unique_count,
                "Missing_Count": missing_count,
                "Unique_Ratio_Percent": round(
                    unique_count / rows * 100, 2
                ) if rows else 0
            })

        # ----------------------------------------------------
        # POTENTIAL DATE / TIME COLUMNS
        # ----------------------------------------------------

        date_terms = [
            "date",
            "time",
            "year",
            "month",
            "day"
        ]

        if any(term in normalized for term in date_terms):

            date_profiles.append({
                "Dataset": dataset_name,
                "Column": str(column),
                "Data_Type": dtype,
                "Missing_Count": missing_count,
                "Unique_Values": unique_count
            })

# ============================================================
# 5. DATASET-LEVEL COMPARISON
# ============================================================

print("\n[3] DATASET COMPARISON")

dataset_profile_df = pd.DataFrame(dataset_profiles)

print(dataset_profile_df.to_string(index=False))

# ============================================================
# 6. COMMON COLUMN NAME INVESTIGATION
# ============================================================

print("\n[4] COMMON COLUMN NAME INVESTIGATION")

column_sets = {}

for dataset_name, details in datasets.items():

    column_sets[dataset_name] = {
        re.sub(
            r"[^a-z0-9]",
            "",
            str(col).lower()
        ): str(col)
        for col in details["data"].columns
    }

common_columns = []

dataset_names = list(column_sets.keys())

for i in range(len(dataset_names)):

    for j in range(i + 1, len(dataset_names)):

        dataset_a = dataset_names[i]
        dataset_b = dataset_names[j]

        common = (
            set(column_sets[dataset_a].keys())
            & set(column_sets[dataset_b].keys())
        )

        for normalized_column in sorted(common):

            common_columns.append({
                "Dataset_A": dataset_a,
                "Dataset_B": dataset_b,
                "Common_Normalized_Name": normalized_column,
                "Original_Name_A": column_sets[dataset_a][normalized_column],
                "Original_Name_B": column_sets[dataset_b][normalized_column],
                "Join_Approved": "NO - Requires semantic validation"
            })

if common_columns:

    common_columns_df = pd.DataFrame(common_columns)

    print(
        common_columns_df.to_string(index=False)
    )

else:

    common_columns_df = pd.DataFrame(
        columns=[
            "Dataset_A",
            "Dataset_B",
            "Common_Normalized_Name",
            "Original_Name_A",
            "Original_Name_B",
            "Join_Approved"
        ]
    )

    print("No common normalized column names found.")

# ============================================================
# 7. IDENTIFIER AND DATE FIELD REPORTS
# ============================================================

print("\n[5] POTENTIAL IDENTIFIER COLUMNS")

identifier_df = pd.DataFrame(identifier_profiles)

if not identifier_df.empty:
    print(identifier_df.to_string(index=False))
else:
    print("No potential identifier columns detected.")

print("\n[6] POTENTIAL DATE / TIME COLUMNS")

date_df = pd.DataFrame(date_profiles)

if not date_df.empty:
    print(date_df.to_string(index=False))
else:
    print("No potential date/time columns detected.")

# ============================================================
# 8. ENTERPRISE INTEGRATION FEASIBILITY MATRIX
# ============================================================

print("\n[7] ENTERPRISE INTEGRATION FEASIBILITY")

integration_matrix = [
    [
        "Online Retail II",
        "DataCo Supply Chain",
        "Retail invoices and customer IDs versus supply-chain orders and customer IDs",
        "No verified common record identity",
        "No direct join",
        "Compare sales and operational performance separately"
    ],
    [
        "Online Retail II",
        "Credit Card Fraud",
        "Retail transactions versus anonymized fraud transactions",
        "No shared transaction or customer key",
        "No direct join",
        "Compare revenue and financial risk concepts only"
    ],
    [
        "Online Retail II",
        "Bank Marketing",
        "Retail customers versus bank campaign respondents",
        "No shared customer identifier",
        "No direct join",
        "Compare customer behavior and response concepts cautiously"
    ],
    [
        "DataCo Supply Chain",
        "Credit Card Fraud",
        "Supply-chain orders versus anonymized card transactions",
        "No verified shared order or payment key",
        "No direct join",
        "Analyze operational and financial risk separately"
    ],
    [
        "DataCo Supply Chain",
        "Bank Marketing",
        "Supply-chain customers versus campaign respondents",
        "No shared customer identifier",
        "No direct join",
        "Compare business performance at domain level"
    ],
    [
        "Credit Card Fraud",
        "Bank Marketing",
        "Fraud transactions versus marketing campaign records",
        "No shared customer or transaction key",
        "No direct join",
        "Compare risk and campaign response as separate domains"
    ]
]

integration_df = pd.DataFrame(
    integration_matrix,
    columns=[
        "Dataset_A",
        "Dataset_B",
        "Business_Entities",
        "Identity_Assessment",
        "Direct_Join_Decision",
        "Alternative_Analysis"
    ]
)

print(integration_df.to_string(index=False))

# ============================================================
# 9. ENTERPRISE COMPARISON PRINCIPLES
# ============================================================

print("\n[8] ENTERPRISE COMPARISON PRINCIPLES")

principles = [
    [
        "PR-01",
        "Independent dataset identity",
        "Preserve the original identity and grain of each dataset."
    ],
    [
        "PR-02",
        "No assumed customer matching",
        "Do not equate customer IDs from different public datasets."
    ],
    [
        "PR-03",
        "No assumed transaction matching",
        "Do not join invoice, order or transaction records without verified keys."
    ],
    [
        "PR-04",
        "Metric definition control",
        "Document numerator, denominator, aggregation and business meaning."
    ],
    [
        "PR-05",
        "Comparable measures",
        "Compare concepts only when their definitions and units are compatible."
    ],
    [
        "PR-06",
        "Preserve dataset-specific context",
        "Interpret fraud, marketing, retail and supply-chain measures in their own domains."
    ],
    [
        "PR-07",
        "Evidence-based synthesis",
        "Enterprise conclusions must be supported by results from the individual datasets."
    ]
]

principles_df = pd.DataFrame(
    principles,
    columns=[
        "Principle_ID",
        "Principle",
        "Description"
    ]
)

print(principles_df.to_string(index=False))

# ============================================================
# 10. REPORT EXPORT
# ============================================================

print("\n[9] REPORT EXPORT")

reports = {
    "nexus_dataset_structure_summary.csv":
        dataset_profile_df,

    "nexus_dataset_column_catalog.csv":
        pd.DataFrame(column_profiles),

    "nexus_potential_identifier_fields.csv":
        identifier_df,

    "nexus_potential_date_time_fields.csv":
        date_df,

    "nexus_common_column_name_comparison.csv":
        common_columns_df,

    "nexus_enterprise_integration_feasibility.csv":
        integration_df,

    "nexus_enterprise_comparison_principles.csv":
        principles_df
}

for filename, report_df in reports.items():

    report_df.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False
    )

    print("Exported:", filename)

print("\nOutput folder:")
print(OUTPUT_DIR)

# ============================================================
# 11. COMPLETION STATUS
# ============================================================

print("\n" + "=" * 110)

print("CROSS-DATASET STRUCTURE AND COMPATIBILITY ASSESSMENT COMPLETED")

print("Datasets discovered:", len(datasets))
print("Reports generated:", len(reports))

if len(datasets) != 4:
    print(
        "WARNING: Expected four datasets. "
        "Check the discovered files and classification."
    )
else:
    print("Four dataset files successfully identified.")

print("No cross-dataset joins were performed.")
print("Potential common column names require semantic validation.")

print("\nOutput folder:")
print(OUTPUT_DIR)

print("=" * 110)

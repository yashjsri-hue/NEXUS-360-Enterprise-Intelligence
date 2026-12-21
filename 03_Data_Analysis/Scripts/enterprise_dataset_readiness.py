
from pathlib import Path
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - STEP 3.1.2
# DATASET INVENTORY AND ANALYTICAL READINESS
# INSPECTION ONLY - NO SOURCE DATA MODIFICATIONS
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

OUTPUT = ROOT / "03_Data_Analysis" / "Planning_Reports"
OUTPUT.mkdir(parents=True, exist_ok=True)

DATASETS = [
    {
        "name": "Online Retail II",
        "path": ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
                / "online_retail_II_final_cleaned.xlsx",
        "format": "excel",
        "expected_rows": 1033057,
        "expected_columns": 20
    },
    {
        "name": "DataCo Supply Chain",
        "path": ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
                / "dataco_final_cleaned.csv",
        "format": "csv",
        "expected_rows": 180519,
        "expected_columns": 57
    },
    {
        "name": "Credit Card Fraud",
        "path": ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
                / "creditcard_final_cleaned.csv",
        "format": "csv",
        "expected_rows": 283726,
        "expected_columns": 31
    },
    {
        "name": "Bank Marketing",
        "path": ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
                / "bank_marketing_final_cleaned.csv",
        "format": "csv_semicolon",
        "expected_rows": 45211,
        "expected_columns": 17
    }
]

print("=" * 100)
print("NEXUS 360 - DATASET INVENTORY AND ANALYTICAL READINESS")
print("=" * 100)

inventory_records = []
column_records = []
readiness_records = []

# ------------------------------------------------------------
# 1. INSPECT EACH DATASET
# ------------------------------------------------------------

for item in DATASETS:

    name = item["name"]
    path = item["path"]

    print("\n" + "=" * 100)
    print("DATASET:", name)
    print("=" * 100)

    exists = path.exists()

    print("\n[1] FILE INFORMATION")
    print("File:", path.name)
    print("Exists:", exists)

    if not exists:
        print("ERROR: Dataset file not found.")

        inventory_records.append({
            "Dataset": name,
            "File_Name": path.name,
            "File_Exists": False,
            "File_Size_MB": np.nan,
            "Actual_Rows": np.nan,
            "Actual_Columns": np.nan,
            "Expected_Rows": item["expected_rows"],
            "Expected_Columns": item["expected_columns"],
            "Missing_Cells": np.nan,
            "Duplicate_Rows": np.nan,
            "Numeric_Columns": np.nan,
            "Categorical_Columns": np.nan,
            "Load_Status": "FAILED"
        })

        readiness_records.append({
            "Dataset": name,
            "File_Exists": False,
            "Dimensions_Match": False,
            "Load_Success": False,
            "Missing_Values_Reviewed": False,
            "Duplicate_Records_Reviewed": False,
            "Readiness_Status": "NOT READY"
        })

        continue

    size_mb = round(path.stat().st_size / (1024 * 1024), 3)

    print("File size (MB):", size_mb)

    # --------------------------------------------------------
    # 2. LOAD DATASET
    # --------------------------------------------------------

    try:

        if item["format"] == "excel":
            df = pd.read_excel(path, engine="openpyxl")

        elif item["format"] == "csv_semicolon":
            df = pd.read_csv(
                path,
                sep=";",
                low_memory=False
            )

        else:
            df = pd.read_csv(
                path,
                low_memory=False
            )

        load_status = True

    except Exception as error:

        print("LOAD ERROR:", error)

        inventory_records.append({
            "Dataset": name,
            "File_Name": path.name,
            "File_Exists": True,
            "File_Size_MB": size_mb,
            "Actual_Rows": np.nan,
            "Actual_Columns": np.nan,
            "Expected_Rows": item["expected_rows"],
            "Expected_Columns": item["expected_columns"],
            "Missing_Cells": np.nan,
            "Duplicate_Rows": np.nan,
            "Numeric_Columns": np.nan,
            "Categorical_Columns": np.nan,
            "Load_Status": "FAILED"
        })

        readiness_records.append({
            "Dataset": name,
            "File_Exists": True,
            "Dimensions_Match": False,
            "Load_Success": False,
            "Missing_Values_Reviewed": False,
            "Duplicate_Records_Reviewed": False,
            "Readiness_Status": "NOT READY"
        })

        continue

    # --------------------------------------------------------
    # 3. DATASET OVERVIEW
    # --------------------------------------------------------

    rows, columns = df.shape

    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    numeric_count = len(
        df.select_dtypes(include=[np.number]).columns
    )

    categorical_count = len(
        df.select_dtypes(
            include=["object", "category", "string"]
        ).columns
    )

    dimensions_match = (
        rows == item["expected_rows"]
        and columns == item["expected_columns"]
    )

    print("\n[2] DATASET OVERVIEW")
    print("Actual rows:", rows)
    print("Actual columns:", columns)
    print("Expected rows:", item["expected_rows"])
    print("Expected columns:", item["expected_columns"])
    print("Dimensions match:", dimensions_match)
    print("Missing cells:", missing_cells)
    print("Exact duplicate rows:", duplicate_rows)
    print("Numeric columns:", numeric_count)
    print("Categorical columns:", categorical_count)

    # --------------------------------------------------------
    # 4. COLUMN INVENTORY
    # --------------------------------------------------------

    print("\n[3] COLUMN INVENTORY")

    for col in df.columns:

        dtype = str(df[col].dtype)
        missing = int(df[col].isna().sum())
        missing_pct = round(
            (missing / rows) * 100, 4
        ) if rows else 0

        unique_values = int(df[col].nunique(dropna=True))

        column_records.append({
            "Dataset": name,
            "Column_Name": col,
            "Data_Type": dtype,
            "Missing_Count": missing,
            "Missing_Percentage": missing_pct,
            "Unique_Values": unique_values
        })

        print(
            f"{col:<35} "
            f"Type: {dtype:<12} "
            f"Missing: {missing:<8} "
            f"Unique: {unique_values}"
        )

    # --------------------------------------------------------
    # 5. MISSING VALUE SUMMARY
    # --------------------------------------------------------

    print("\n[4] MISSING VALUE SUMMARY")

    missing_by_column = df.isna().sum()
    missing_columns = missing_by_column[
        missing_by_column > 0
    ]

    if len(missing_columns) == 0:
        print("No missing values detected.")

    else:
        print(missing_columns.to_string())

    # --------------------------------------------------------
    # 6. DUPLICATE SUMMARY
    # --------------------------------------------------------

    print("\n[5] DUPLICATE VALIDATION")
    print("Exact duplicate rows:", duplicate_rows)

    # --------------------------------------------------------
    # 7. READINESS STATUS
    # --------------------------------------------------------

    # Missing values are documented, not automatically
    # treated as a failure. Some are expected and legitimate.

    ready = (
        dimensions_match
        and load_status
    )

    status = "READY FOR ANALYSIS" if ready else "REVIEW REQUIRED"

    print("\n[6] ANALYTICAL READINESS")
    print("Readiness status:", status)

    inventory_records.append({
        "Dataset": name,
        "File_Name": path.name,
        "File_Exists": exists,
        "File_Size_MB": size_mb,
        "Actual_Rows": rows,
        "Actual_Columns": columns,
        "Expected_Rows": item["expected_rows"],
        "Expected_Columns": item["expected_columns"],
        "Missing_Cells": missing_cells,
        "Duplicate_Rows": duplicate_rows,
        "Numeric_Columns": numeric_count,
        "Categorical_Columns": categorical_count,
        "Load_Status": "SUCCESS"
    })

    readiness_records.append({
        "Dataset": name,
        "File_Exists": exists,
        "Dimensions_Match": dimensions_match,
        "Load_Success": load_status,
        "Missing_Values_Reviewed": True,
        "Duplicate_Records_Reviewed": True,
        "Readiness_Status": status
    })

# ------------------------------------------------------------
# 8. FINAL INVENTORY REPORT
# ------------------------------------------------------------

inventory_df = pd.DataFrame(inventory_records)
columns_df = pd.DataFrame(column_records)
readiness_df = pd.DataFrame(readiness_records)

print("\n" + "=" * 100)
print("[7] CONSOLIDATED DATASET INVENTORY")
print("=" * 100)

print(inventory_df.to_string(index=False))

print("\n" + "=" * 100)
print("[8] ANALYTICAL READINESS CHECKLIST")
print("=" * 100)

print(readiness_df.to_string(index=False))

# ------------------------------------------------------------
# 9. TOTAL DATASET STATISTICS
# ------------------------------------------------------------

successful = inventory_df[
    inventory_df["Load_Status"] == "SUCCESS"
]

print("\n[9] OVERALL DATASET STATISTICS")

print("Datasets configured:", len(DATASETS))
print("Datasets successfully loaded:", len(successful))

if len(successful) > 0:

    print(
        "Total records across datasets:",
        int(successful["Actual_Rows"].sum())
    )

    print(
        "Total columns across datasets:",
        int(successful["Actual_Columns"].sum())
    )

# ------------------------------------------------------------
# 10. EXPORT REPORTS
# ------------------------------------------------------------

inventory_df.to_csv(
    OUTPUT / "enterprise_dataset_inventory.csv",
    index=False,
    encoding="utf-8-sig"
)

columns_df.to_csv(
    OUTPUT / "enterprise_dataset_column_inventory.csv",
    index=False,
    encoding="utf-8-sig"
)

readiness_df.to_csv(
    OUTPUT / "enterprise_dataset_readiness_checklist.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[10] REPORT EXPORT")

print("Output folder:", OUTPUT)

print("1. enterprise_dataset_inventory.csv")
print("2. enterprise_dataset_column_inventory.csv")
print("3. enterprise_dataset_readiness_checklist.csv")

print("\n" + "=" * 100)
print("STEP 3.1.2 DATASET INVENTORY COMPLETED")
print("=" * 100)

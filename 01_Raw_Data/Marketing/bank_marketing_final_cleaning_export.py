
import pandas as pd
from pathlib import Path

# ============================================================
# NEXUS 360 - BANK MARKETING
# STEP 2.6.2 - FINAL CLEANED DATASET EXPORT
# ============================================================

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "bank_marketing_standardized.csv"
)

AUDIT = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
    / "bank_marketing_final_cleaning_audit.csv"
)

OUTPUT_DIR = (
    ROOT / "02_Cleaned_Data" / "Final_Cleaned_Data"
)

REPORTS = (
    ROOT / "02_Cleaned_Data" / "Profiling_Reports"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

OUTPUT = OUTPUT_DIR / "bank_marketing_final_cleaned.csv"

print("=" * 100)
print("NEXUS 360 - BANK MARKETING FINAL CLEANING EXPORT")
print("=" * 100)

# ------------------------------------------------------------
# 1. LOAD STANDARDIZED DATASET AND AUDIT
# ------------------------------------------------------------

df = pd.read_csv(
    INPUT,
    sep=";",
    low_memory=False
)

audit = pd.read_csv(AUDIT)

print("\n[1] INPUT DATASET")

print("Rows:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 2. AUDIT APPROVAL CHECK
# ------------------------------------------------------------

print("\n[2] AUDIT APPROVAL")

if audit.loc[0, "Final_Audit_Status"] != "PASSED":
    raise ValueError("Final cleaning audit has not passed.")

if audit.loc[0, "Final_Rows"] != len(df):
    raise ValueError("Audit and input record counts do not match.")

print("Final audit status: PASSED")
print("Audit record count:", audit.loc[0, "Final_Rows"])

# ------------------------------------------------------------
# 3. VERIFY COLUMN STRUCTURE
# ------------------------------------------------------------

expected_columns = [
    "age",
    "job",
    "marital",
    "education",
    "default",
    "balance",
    "housing",
    "loan",
    "contact",
    "day",
    "month",
    "duration",
    "campaign",
    "pdays",
    "previous",
    "poutcome",
    "y"
]

print("\n[3] COLUMN STRUCTURE VALIDATION")

if list(df.columns) != expected_columns:
    raise ValueError("Unexpected column structure.")

print("Expected columns:", len(expected_columns))
print("Actual columns:", len(df.columns))
print("Column structure: PASSED")

# ------------------------------------------------------------
# 4. EXPORT FINAL CLEANED DATASET
# ------------------------------------------------------------

print("\n[4] FINAL DATASET EXPORT")

df.to_csv(
    OUTPUT,
    sep=";",
    index=False,
    encoding="utf-8"
)

print("Export path:", OUTPUT)
print("Exported records:", len(df))
print("Exported columns:", len(df.columns))

# ------------------------------------------------------------
# 5. FILE SIZE
# ------------------------------------------------------------

file_size_mb = OUTPUT.stat().st_size / (1024 * 1024)

print("\n[5] EXPORT FILE INFORMATION")

print("File name:", OUTPUT.name)
print("File size (MB):", round(file_size_mb, 3))
print("Encoding: UTF-8")
print("Delimiter: Semicolon")
print("Index exported: No")

# ------------------------------------------------------------
# 6. EXPORT SUMMARY
# ------------------------------------------------------------

summary = pd.DataFrame([{
    "Dataset": "Bank Marketing",
    "Input_Rows": len(df),
    "Exported_Rows": len(df),
    "Input_Columns": len(df.columns),
    "Exported_Columns": len(df.columns),
    "File_Name": OUTPUT.name,
    "File_Size_MB": round(file_size_mb, 3),
    "Encoding": "UTF-8",
    "Delimiter": "Semicolon",
    "Export_Status": "SUCCESS"
}])

summary.to_csv(
    REPORTS / "bank_marketing_final_export_summary.csv",
    index=False
)

print("\n[6] EXPORT SUMMARY")
print(summary.to_string(index=False))

print("\n" + "=" * 100)
print("STEP 2.6.2 FINAL CLEANED DATASET EXPORT COMPLETED")
print("=" * 100)


import os
import pandas as pd

# ==========================================================
# NEXUS 360 - ONLINE RETAIL II DATA QUALITY PROFILING
# STEP 2.1
# ==========================================================

base_path = os.path.dirname(os.path.abspath(__file__))

file_path = os.path.join(
    base_path,
    "online_retail_II.xlsx"
)

project_path = os.path.dirname(
    os.path.dirname(base_path)
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

print("=" * 75)
print("NEXUS 360 - ONLINE RETAIL II QUALITY PROFILING")
print("=" * 75)

if not os.path.exists(file_path):
    print("ERROR: Original Excel file not found!")
    raise SystemExit

excel_file = pd.ExcelFile(file_path)

summary_results = []

# ----------------------------------------------------------
# PROCESS EACH WORKSHEET INDEPENDENTLY
# ----------------------------------------------------------

for sheet_name in excel_file.sheet_names:

    print("\n" + "=" * 75)
    print("WORKSHEET:", sheet_name)
    print("=" * 75)

    df = pd.read_excel(
        excel_file,
        sheet_name=sheet_name
    )

    rows, columns = df.shape

    print("\n[1] DATASET STRUCTURE")
    print("Total Records:", rows)
    print("Total Columns:", columns)

    # ------------------------------------------------------
    # [2] DATA TYPES
    # ------------------------------------------------------

    print("\n[2] COLUMN DATA TYPES")
    print(df.dtypes.to_string())

    # ------------------------------------------------------
    # [3] MISSING VALUE PROFILING
    # ------------------------------------------------------

    print("\n[3] MISSING VALUE PROFILING")

    missing = df.isnull().sum()

    print(missing[missing > 0].to_string())

    print("Total Missing Values:", int(missing.sum()))

    # ------------------------------------------------------
    # [4] DUPLICATE PROFILING
    # ------------------------------------------------------

    print("\n[4] DUPLICATE PROFILING")

    duplicate_rows = int(df.duplicated().sum())

    print("Exact Duplicate Rows:", duplicate_rows)

    # ------------------------------------------------------
    # [5] QUANTITY AND PRICE INVESTIGATION
    # ------------------------------------------------------

    print("\n[5] QUANTITY AND PRICE INVESTIGATION")

    print(
        "Negative Quantity:",
        int((df["Quantity"] < 0).sum())
    )

    print(
        "Zero Quantity:",
        int((df["Quantity"] == 0).sum())
    )

    print(
        "Negative Price:",
        int((df["Price"] < 0).sum())
    )

    print(
        "Zero Price:",
        int((df["Price"] == 0).sum())
    )

    # ------------------------------------------------------
    # [6] INVOICE INVESTIGATION
    # ------------------------------------------------------

    print("\n[6] INVOICE INVESTIGATION")

    invoice_values = df["Invoice"].astype("string")

    cancelled_rows = invoice_values.str.startswith(
        "C",
        na=False
    )

    print(
        "Rows with Cancellation Invoice Prefix:",
        int(cancelled_rows.sum())
    )

    print(
        "Unique Invoice Numbers:",
        df["Invoice"].nunique()
    )

    # ------------------------------------------------------
    # [7] CUSTOMER AND PRODUCT INVESTIGATION
    # ------------------------------------------------------

    print("\n[7] CUSTOMER AND PRODUCT INVESTIGATION")

    print(
        "Missing Customer IDs:",
        int(df["Customer ID"].isnull().sum())
    )

    print(
        "Missing Descriptions:",
        int(df["Description"].isnull().sum())
    )

    print(
        "Unique Stock Codes:",
        df["StockCode"].nunique()
    )

    # ------------------------------------------------------
    # [8] DATE PROFILING
    # ------------------------------------------------------

    print("\n[8] DATE PROFILING")

    dates = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    print("Earliest Date:", dates.min())
    print("Latest Date:", dates.max())

    print(
        "Unparseable Dates:",
        int(dates.isnull().sum())
    )

    # ------------------------------------------------------
    # [9] NUMERICAL SUMMARY
    # ------------------------------------------------------

    print("\n[9] NUMERICAL SUMMARY")

    print(
        df[["Quantity", "Price"]].describe().to_string()
    )

    # ------------------------------------------------------
    # [10] COLUMN-WISE QUALITY REPORT
    # ------------------------------------------------------

    profile = pd.DataFrame({
        "Column": df.columns,
        "Data_Type": [
            str(df[column].dtype)
            for column in df.columns
        ],
        "Missing_Count": [
            int(df[column].isnull().sum())
            for column in df.columns
        ],
        "Missing_Percentage": [
            round(
                df[column].isnull().mean() * 100,
                2
            )
            for column in df.columns
        ],
        "Unique_Values": [
            int(df[column].nunique())
            for column in df.columns
        ]
    })

    safe_sheet_name = (
        sheet_name.replace(" ", "_")
        .replace("-", "_")
    )

    report_path = os.path.join(
        report_folder,
        safe_sheet_name + "_column_profile.csv"
    )

    profile.to_csv(
        report_path,
        index=False
    )

    # ------------------------------------------------------
    # [11] SUMMARY
    # ------------------------------------------------------

    summary_results.append({
        "Worksheet": sheet_name,
        "Records": rows,
        "Columns": columns,
        "Missing_Values": int(missing.sum()),
        "Duplicate_Rows": duplicate_rows,
        "Negative_Quantity": int((df["Quantity"] < 0).sum()),
        "Zero_Quantity": int((df["Quantity"] == 0).sum()),
        "Negative_Price": int((df["Price"] < 0).sum()),
        "Zero_Price": int((df["Price"] == 0).sum()),
        "Cancellation_Rows": int(cancelled_rows.sum()),
        "Missing_Customer_ID": int(df["Customer ID"].isnull().sum()),
        "Missing_Description": int(df["Description"].isnull().sum()),
        "Unparseable_Dates": int(dates.isnull().sum())
    })

    print("\nColumn profile saved:", report_path)

    del df

# ----------------------------------------------------------
# FINAL SUMMARY REPORT
# ----------------------------------------------------------

summary = pd.DataFrame(summary_results)

summary_path = os.path.join(
    report_folder,
    "online_retail_II_quality_summary.csv"
)

summary.to_csv(
    summary_path,
    index=False
)

print("\n" + "=" * 75)
print("FINAL QUALITY PROFILING SUMMARY")
print("=" * 75)

print(summary.to_string(index=False))

print("\nSummary saved:", summary_path)

print("\nORIGINAL EXCEL WORKBOOK HAS NOT BEEN MODIFIED.")

print("=" * 75)
print("STEP 2.1 PROFILING COMPLETED")
print("=" * 75)

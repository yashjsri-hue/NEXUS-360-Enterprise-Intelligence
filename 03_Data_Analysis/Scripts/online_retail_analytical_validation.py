
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - ONLINE RETAIL II ANALYTICAL VALIDATION
# STEP 3.2.1
# ============================================================

BASE_PATH = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    BASE_PATH,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "online_retail_II_final_cleaned.xlsx"
)

OUTPUT_PATH = os.path.join(
    BASE_PATH,
    "03_Data_Analysis",
    "Planning_Reports"
)

os.makedirs(OUTPUT_PATH, exist_ok=True)

print("=" * 100)
print("NEXUS 360 - ONLINE RETAIL II ANALYTICAL DATASET VALIDATION")
print("=" * 100)

# ------------------------------------------------------------
# 1. FILE VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

file_exists = os.path.exists(INPUT_FILE)

print("Input file:", INPUT_FILE)
print("File exists:", file_exists)

if not file_exists:
    raise FileNotFoundError(
        "Final cleaned Online Retail II dataset was not found."
    )

file_size_mb = os.path.getsize(INPUT_FILE) / (1024 * 1024)

print("File size (MB):", round(file_size_mb, 3))

# ------------------------------------------------------------
# 2. DATASET LOADING
# ------------------------------------------------------------

print("\n[2] DATASET LOADING")

df = pd.read_excel(INPUT_FILE)

print("Dataset loaded successfully.")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 3. STRUCTURAL VALIDATION
# ------------------------------------------------------------

print("\n[3] STRUCTURAL VALIDATION")

expected_columns = [
    "Source_Worksheet",
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
    "Customer_ID_Missing_Flag",
    "Description_Recovery_Status",
    "Is_Cancellation",
    "Negative_Quantity_Flag",
    "Zero_Quantity_Flag",
    "Negative_Price_Flag",
    "Zero_Price_Flag",
    "Financial_Adjustment_Flag",
    "Exceptional_Cancellation_Flag",
    "Negative_Quantity_NonCancellation_Flag",
    "Zero_Price_Investigation_Flag"
]

actual_columns = list(df.columns)

missing_columns = [
    column for column in expected_columns
    if column not in actual_columns
]

extra_columns = [
    column for column in actual_columns
    if column not in expected_columns
]

print("Expected columns:", len(expected_columns))
print("Actual columns:", len(actual_columns))
print("Missing columns:", missing_columns)
print("Extra columns:", extra_columns)

# ------------------------------------------------------------
# 4. DATA TYPE VALIDATION
# ------------------------------------------------------------

print("\n[4] DATA TYPE VALIDATION")

dtype_report = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": df.dtypes.astype(str).values,
    "Non_Null_Count": df.notna().sum().values,
    "Missing_Count": df.isna().sum().values,
    "Unique_Values": df.nunique(dropna=True).values
})

print(dtype_report.to_string(index=False))

# ------------------------------------------------------------
# 5. MISSING VALUE ANALYSIS
# ------------------------------------------------------------

print("\n[5] MISSING VALUE ANALYSIS")

missing_report = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": df.isna().sum().values,
    "Missing_Percentage": (
        df.isna().mean().values * 100
    ).round(4)
})

missing_report = missing_report.sort_values(
    "Missing_Count",
    ascending=False
)

print(missing_report.to_string(index=False))

total_missing = int(df.isna().sum().sum())

print("Total missing cells:", total_missing)

# ------------------------------------------------------------
# 6. DUPLICATE VALIDATION
# ------------------------------------------------------------

print("\n[6] EXACT DUPLICATE VALIDATION")

duplicate_count = int(df.duplicated().sum())

print("Exact duplicate rows:", duplicate_count)

# ------------------------------------------------------------
# 7. DATE VALIDATION
# ------------------------------------------------------------

print("\n[7] DATE VALIDATION")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

invalid_dates = int(df["InvoiceDate"].isna().sum())

valid_dates = df["InvoiceDate"].dropna()

if len(valid_dates) > 0:
    min_date = valid_dates.min()
    max_date = valid_dates.max()
else:
    min_date = pd.NaT
    max_date = pd.NaT

print("Invalid dates:", invalid_dates)
print("Minimum date:", min_date)
print("Maximum date:", max_date)

# ------------------------------------------------------------
# 8. NUMERIC DOMAIN VALIDATION
# ------------------------------------------------------------

print("\n[8] NUMERIC DOMAIN VALIDATION")

numeric_columns = [
    "Quantity",
    "Price",
    "Net_Revenue"
]

numeric_report = []

for column in numeric_columns:

    if column not in df.columns:
        continue

    values = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    numeric_report.append({

        "Column": column,

        "Minimum": values.min(),

        "Maximum": values.max(),

        "Mean": round(values.mean(), 4),

        "Missing": int(values.isna().sum()),

        "Negative_Count": int((values < 0).sum()),

        "Zero_Count": int((values == 0).sum()),

        "Positive_Count": int((values > 0).sum())

    })

numeric_df = pd.DataFrame(numeric_report)

print(numeric_df.to_string(index=False))

# ------------------------------------------------------------
# 9. IDENTIFIER QUALITY VALIDATION
# ------------------------------------------------------------

print("\n[9] IDENTIFIER QUALITY VALIDATION")

identifier_columns = [
    "Invoice",
    "StockCode",
    "Customer ID"
]

identifier_report = []

for column in identifier_columns:

    if column not in df.columns:
        continue

    identifier_report.append({

        "Identifier": column,

        "Missing_Count": int(df[column].isna().sum()),

        "Unique_Values": int(df[column].nunique()),

        "Duplicate_Value_Rows": int(
            df[column].duplicated(keep=False).sum()
        )

    })

identifier_df = pd.DataFrame(identifier_report)

print(identifier_df.to_string(index=False))

# ------------------------------------------------------------
# 10. BUSINESS FLAG VALIDATION
# ------------------------------------------------------------

print("\n[10] BUSINESS FLAG VALIDATION")

flag_columns = [
    "Is_Cancellation",
    "Customer_ID_Missing_Flag",
    "Negative_Quantity_Flag",
    "Zero_Quantity_Flag",
    "Negative_Price_Flag",
    "Zero_Price_Flag",
    "Financial_Adjustment_Flag",
    "Exceptional_Cancellation_Flag",
    "Negative_Quantity_NonCancellation_Flag",
    "Zero_Price_Investigation_Flag"
]

flag_report = []

for column in flag_columns:

    if column not in df.columns:
        continue

    flag_values = df[column]

    flag_report.append({

        "Flag": column,

        "True_Count": int(
            flag_values.astype(str).str.lower().isin(
                ["true", "1"]
            ).sum()
        ),

        "False_Count": int(
            flag_values.astype(str).str.lower().isin(
                ["false", "0"]
            ).sum()
        ),

        "Missing_Count": int(flag_values.isna().sum())

    })

flag_df = pd.DataFrame(flag_report)

print(flag_df.to_string(index=False))

# ------------------------------------------------------------
# 11. REVENUE CALCULATION READINESS
# ------------------------------------------------------------

print("\n[11] REVENUE CALCULATION READINESS")

revenue_check_available = all(
    column in df.columns
    for column in ["Quantity", "Price"]
)

if revenue_check_available:

    quantity_values = pd.to_numeric(
        df["Quantity"],
        errors="coerce"
    )

    price_values = pd.to_numeric(
        df["Price"],
        errors="coerce"
    )

    calculated_line_value = (
        quantity_values * price_values
    )

    invalid_line_values = int(
        (
            calculated_line_value.isna()
            | ~np.isfinite(calculated_line_value)
        ).sum()
    )

    positive_sales_value = calculated_line_value[
        calculated_line_value > 0
    ].sum()

    negative_adjustment_value = calculated_line_value[
        calculated_line_value < 0
    ].sum()

    signed_net_value = calculated_line_value.sum()

    print("Revenue formula: Quantity * Price")
    print("Invalid calculated values:", invalid_line_values)

    print(
        "Positive transaction value:",
        round(positive_sales_value, 2)
    )

    print(
        "Negative transaction adjustments:",
        round(negative_adjustment_value, 2)
    )

    print(
        "Signed transaction-line value:",
        round(signed_net_value, 2)
    )

    revenue_calculation_valid = (
        invalid_line_values == 0
    )

else:

    invalid_line_values = -1
    revenue_calculation_valid = False

    print("Required numeric columns are unavailable.")

# ------------------------------------------------------------
# 12. ANALYTICAL READINESS CHECKLIST
# ------------------------------------------------------------

print("\n[12] ANALYTICAL READINESS CHECKLIST")

checks = {

    "Input file exists": file_exists,

    "Dataset contains 1,033,057 rows": len(df) == 1033057,

    "Dataset contains 20 columns": len(df.columns) == 20,

    "All expected columns are present": len(missing_columns) == 0,

    "No unexpected columns": len(extra_columns) == 0,

    "No exact duplicate rows": duplicate_count == 0,

    "InvoiceDate has no invalid dates": invalid_dates == 0,

    "Invoice identifiers are available": (
        df["Invoice"].notna().all()
    ),

    "StockCode identifiers are available": (
        df["StockCode"].notna().all()
    ),

    "Line value calculation is valid": (
        revenue_calculation_valid
    ),

    "Quantity and Price are numeric": (
        pd.api.types.is_numeric_dtype(df["Quantity"])
        and pd.api.types.is_numeric_dtype(df["Price"])
    )

}

validation_df = pd.DataFrame([
    {
        "Validation_Check": name,
        "Status": "PASS" if passed else "FAIL"
    }
    for name, passed in checks.items()
])

for _, row in validation_df.iterrows():

    print(
        row["Status"],
        "|",
        row["Validation_Check"]
    )

passed_count = int(
    (validation_df["Status"] == "PASS").sum()
)

failed_count = int(
    (validation_df["Status"] == "FAIL").sum()
)

# ------------------------------------------------------------
# 13. REPORT EXPORT
# ------------------------------------------------------------

print("\n[13] REPORT EXPORT")

dtype_report.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_dtype_profile.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

missing_report.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_missing_profile.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

numeric_df.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_numeric_profile.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

identifier_df.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_identifier_profile.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

flag_df.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_flag_profile.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

validation_df.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_validation.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

summary_df = pd.DataFrame([{

    "Dataset": "Online Retail II",

    "Total_Rows": len(df),

    "Total_Columns": len(df.columns),

    "Total_Missing_Cells": total_missing,

    "Exact_Duplicates": duplicate_count,

    "Invalid_Dates": invalid_dates,

    "Invalid_Calculated_Line_Values": invalid_line_values,

    "Validation_Passed": passed_count,

    "Validation_Failed": failed_count,

    "Total_Checks": len(checks),

    "Analytical_Readiness": (
        "READY FOR ANALYSIS"
        if failed_count == 0
        else "REVIEW REQUIRED"
    )

}])

summary_df.to_csv(
    os.path.join(
        OUTPUT_PATH,
        "online_retail_analytical_validation_summary.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

reports = [
    "online_retail_analytical_dtype_profile.csv",
    "online_retail_analytical_missing_profile.csv",
    "online_retail_analytical_numeric_profile.csv",
    "online_retail_analytical_identifier_profile.csv",
    "online_retail_analytical_flag_profile.csv",
    "online_retail_analytical_validation.csv",
    "online_retail_analytical_validation_summary.csv"
]

for number, filename in enumerate(reports, start=1):
    print(str(number) + ".", filename)

print("\nOutput folder:")
print(OUTPUT_PATH)

print("\nValidation passed:", passed_count, "/", len(checks))
print("Validation failed:", failed_count)

if failed_count == 0:

    print("\n" + "=" * 100)
    print("STEP 3.2.1 ANALYTICAL DATASET VALIDATION COMPLETED")
    print("DATASET READY FOR ANALYSIS")
    print("=" * 100)

else:

    print("\n" + "=" * 100)
    print("VALIDATION REQUIRES REVIEW")
    print("DO NOT PROCEED UNTIL FAILED CHECKS ARE INVESTIGATED")
    print("=" * 100)

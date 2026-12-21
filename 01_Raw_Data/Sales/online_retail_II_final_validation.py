
import os
import pandas as pd

# --------------------------------------------------
# PATHS
# --------------------------------------------------

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

input_file = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Working_Files",
    "online_retail_II_standardized.xlsx"
)

final_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Final_Cleaned_Data"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(final_folder, exist_ok=True)
os.makedirs(report_folder, exist_ok=True)

df = pd.read_excel(input_file)

# --------------------------------------------------
# 1. STRUCTURAL VALIDATION
# --------------------------------------------------

print("=" * 75)
print("NEXUS 360 - ONLINE RETAIL II FINAL VALIDATION")
print("=" * 75)

print("\n[1] DATASET STRUCTURE")

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Column names:", df.columns.tolist())

# --------------------------------------------------
# 2. MISSING VALUE VALIDATION
# --------------------------------------------------

print("\n[2] MISSING VALUE VALIDATION")

missing_summary = df.isna().sum()

for column, count in missing_summary.items():
    print(f"{column}: {int(count)}")

print("\nTotal missing cells:", int(missing_summary.sum()))

# --------------------------------------------------
# 3. DATA TYPE VALIDATION
# --------------------------------------------------

print("\n[3] DATA TYPE VALIDATION")

for column in df.columns:
    print(column, ":", df[column].dtype)

# --------------------------------------------------
# 4. DUPLICATE VALIDATION
# --------------------------------------------------

print("\n[4] DUPLICATE VALIDATION")

business_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

exact_duplicates = int(
    df.duplicated(subset=business_columns).sum()
)

print("Exact duplicate business records:", exact_duplicates)

# --------------------------------------------------
# 5. INVALID VALUE VALIDATION
# --------------------------------------------------

print("\n[5] INVALID VALUE VALIDATION")

checks = {
    "Negative Quantity": df["Quantity"] < 0,
    "Zero Quantity": df["Quantity"] == 0,
    "Negative Price": df["Price"] < 0,
    "Zero Price": df["Price"] == 0,
    "Cancellation Invoice": (
        df["Invoice"].astype("string").str.startswith("C", na=False)
    )
}

for name, condition in checks.items():
    print(name + ":", int(condition.sum()))

# --------------------------------------------------
# 6. FLAG CONSISTENCY VALIDATION
# --------------------------------------------------

print("\n[6] FLAG CONSISTENCY VALIDATION")

flag_checks = {
    "Customer ID Missing Flag":
        df["Customer_ID_Missing_Flag"].eq(
            df["Customer ID"].isna().astype(int)
        ),

    "Negative Quantity Flag":
        df["Negative_Quantity_Flag"].eq(
            (df["Quantity"] < 0).astype(int)
        ),

    "Zero Quantity Flag":
        df["Zero_Quantity_Flag"].eq(
            (df["Quantity"] == 0).astype(int)
        ),

    "Negative Price Flag":
        df["Negative_Price_Flag"].eq(
            (df["Price"] < 0).astype(int)
        ),

    "Zero Price Flag":
        df["Zero_Price_Flag"].eq(
            (df["Price"] == 0).astype(int)
        ),

    "Cancellation Flag":
        df["Is_Cancellation"].eq(
            df["Invoice"].astype("string")
            .str.startswith("C", na=False)
        ),

    "Exceptional Cancellation Flag":
        df["Exceptional_Cancellation_Flag"].eq(
            (
                df["Is_Cancellation"] &
                (df["Quantity"] > 0)
            ).astype(int)
        ),

    "Negative Quantity Non-Cancellation Flag":
        df["Negative_Quantity_NonCancellation_Flag"].eq(
            (
                (df["Quantity"] < 0) &
                (~df["Is_Cancellation"])
            ).astype(int)
        ),

    "Zero Price Investigation Flag":
        df["Zero_Price_Investigation_Flag"].eq(
            (df["Price"] == 0).astype(int)
        )
}

flag_results = {}

for name, condition in flag_checks.items():
    passed = bool(condition.all())
    flag_results[name] = passed

    print(name + ":", "PASS" if passed else "FAIL")

# --------------------------------------------------
# 7. DESCRIPTION RECOVERY STATUS
# --------------------------------------------------

print("\n[7] DESCRIPTION RECOVERY STATUS")

print(
    df["Description_Recovery_Status"]
    .value_counts(dropna=False)
    .to_string()
)

print(
    "Missing descriptions:",
    int(df["Description"].isna().sum())
)

# --------------------------------------------------
# 8. DATE AND NUMERIC VALIDATION
# --------------------------------------------------

print("\n[8] DATE AND NUMERIC VALIDATION")

parsed_dates = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

print("Unparseable dates:", int(parsed_dates.isna().sum()))
print("Earliest date:", parsed_dates.min())
print("Latest date:", parsed_dates.max())

print("Quantity non-numeric:",
      int(pd.to_numeric(df["Quantity"], errors="coerce").isna().sum()))

print("Price non-numeric:",
      int(pd.to_numeric(df["Price"], errors="coerce").isna().sum()))

# --------------------------------------------------
# 9. RECORD COUNT RECONCILIATION
# --------------------------------------------------

print("\n[9] RECORD COUNT RECONCILIATION")

original_records = 1067371
within_sheet_duplicates = 12133
cross_sheet_duplicates = 22181

expected_records = (
    original_records
    - within_sheet_duplicates
    - cross_sheet_duplicates
)

print("Original raw records:", original_records)
print("Within-sheet duplicates removed:", within_sheet_duplicates)
print("Cross-sheet duplicates removed:", cross_sheet_duplicates)
print("Expected final records:", expected_records)
print("Actual final records:", len(df))

record_count_pass = len(df) == expected_records

print(
    "Record count reconciliation:",
    "PASS" if record_count_pass else "FAIL"
)

# --------------------------------------------------
# 10. FINAL VALIDATION STATUS
# --------------------------------------------------

critical_checks = (
    all(flag_results.values())
    and record_count_pass
    and parsed_dates.notna().all()
    and len(df.columns) == 20
)

print("\n" + "=" * 75)
print("FINAL VALIDATION STATUS")
print("=" * 75)

print("Flag consistency:", all(flag_results.values()))
print("Record count reconciliation:", record_count_pass)
print("Date validation:", parsed_dates.notna().all())
print("Expected column count:", len(df.columns) == 20)
print("Exact business duplicates:", exact_duplicates)

if critical_checks:
    print("\nCRITICAL VALIDATIONS PASSED.")
else:
    print("\nVALIDATION ISSUES FOUND. REVIEW BEFORE FINAL EXPORT.")

if exact_duplicates > 0:
    print(
        "WARNING: Duplicate business records detected. "
        "Do not delete them automatically."
    )

# --------------------------------------------------
# 11. EXPORT FINAL DATASET
# --------------------------------------------------

if critical_checks:

    final_file = os.path.join(
        final_folder,
        "online_retail_II_final_cleaned.xlsx"
    )

    report_file = os.path.join(
        report_folder,
        "online_retail_II_final_validation_summary.csv"
    )

    df.to_excel(final_file, index=False)

    # --------------------------------------------------
    # 12. INDEPENDENT RE-READ VALIDATION
    # --------------------------------------------------

    final_df = pd.read_excel(final_file)

    print("\n[10] EXPORTED FILE VALIDATION")

    print("Exported records:", len(final_df))
    print("Exported columns:", len(final_df.columns))
    print("Exported missing Customer IDs:",
          int(final_df["Customer ID"].isna().sum()))

    export_pass = (
        len(final_df) == len(df)
        and list(final_df.columns) == list(df.columns)
        and int(final_df["Customer ID"].isna().sum())
        == int(df["Customer ID"].isna().sum())
    )

    print(
        "Export validation:",
        "PASS" if export_pass else "FAIL"
    )

    if export_pass:

        summary = pd.DataFrame({
            "Validation": [
                "Original Records",
                "Final Records",
                "Columns",
                "Exact Business Duplicates",
                "Missing Customer IDs",
                "Missing Descriptions",
                "Negative Quantities",
                "Negative Prices",
                "Zero Prices",
                "Cancellation Records",
                "Invalid Dates",
                "Flag Consistency",
                "Record Count Reconciliation",
                "Export Validation"
            ],
            "Result": [
                original_records,
                len(final_df),
                len(final_df.columns),
                exact_duplicates,
                int(final_df["Customer ID"].isna().sum()),
                int(final_df["Description"].isna().sum()),
                int((final_df["Quantity"] < 0).sum()),
                int((final_df["Price"] < 0).sum()),
                int((final_df["Price"] == 0).sum()),
                int(final_df["Is_Cancellation"].sum()),
                int(pd.to_datetime(
                    final_df["InvoiceDate"],
                    errors="coerce"
                ).isna().sum()),
                all(flag_results.values()),
                record_count_pass,
                export_pass
            ]
        })

        summary.to_csv(report_file, index=False)

        print("\nFINAL CLEANED DATASET:")
        print(final_file)

        print("\nFINAL VALIDATION REPORT:")
        print(report_file)

        print("\nONLINE RETAIL II FINAL EXPORT COMPLETED.")

    else:
        print("\nEXPORT RE-READ VALIDATION FAILED.")

else:
    print("\nFINAL EXPORT NOT CREATED.")
    print("Resolve validation issues before proceeding.")

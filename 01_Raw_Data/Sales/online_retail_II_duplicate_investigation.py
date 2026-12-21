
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
    "online_retail_II_missing_treated.xlsx"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

excel_file = pd.ExcelFile(input_file)

all_sheets = {}
summary_results = []
duplicate_samples = []

# --------------------------------------------------
# PROCESS EACH WORKSHEET
# --------------------------------------------------

for sheet_name in excel_file.sheet_names:

    print("\n" + "=" * 70)
    print("DUPLICATE INVESTIGATION:", sheet_name)
    print("=" * 70)

    df = pd.read_excel(excel_file, sheet_name=sheet_name)

    all_sheets[sheet_name] = df

    total_rows = len(df)

    # 1. EXACT DUPLICATE ROWS
    exact_duplicate_mask = df.duplicated(keep="first")
    exact_duplicate_rows = int(exact_duplicate_mask.sum())

    print("\n[1] EXACT DUPLICATES")
    print("Total Rows:", total_rows)
    print("Exact Duplicate Rows:", exact_duplicate_rows)
    print("Unique Rows:", total_rows - exact_duplicate_rows)

    # 2. DUPLICATE INVOICE NUMBERS
    invoice_duplicate_mask = df.duplicated(
        subset=["Invoice"],
        keep=False
    )

    duplicated_invoice_rows = int(invoice_duplicate_mask.sum())
    unique_duplicated_invoices = int(
        df.loc[invoice_duplicate_mask, "Invoice"].nunique()
    )

    print("\n[2] INVOICE DUPLICATES")
    print("Rows Belonging to Repeated Invoices:",
          duplicated_invoice_rows)
    print("Unique Repeated Invoice Numbers:",
          unique_duplicated_invoices)

    # 3. DUPLICATE INVOICE + STOCKCODE COMBINATIONS
    invoice_stock_mask = df.duplicated(
        subset=["Invoice", "StockCode"],
        keep=False
    )

    repeated_invoice_stock_rows = int(invoice_stock_mask.sum())

    repeated_invoice_stock_groups = int(
        df.loc[invoice_stock_mask]
        .groupby(["Invoice", "StockCode"], dropna=False)
        .ngroups
    )

    print("\n[3] INVOICE + STOCKCODE DUPLICATES")
    print("Rows in Repeated Combinations:",
          repeated_invoice_stock_rows)
    print("Repeated Combination Groups:",
          repeated_invoice_stock_groups)

    # 4. DUPLICATE INVOICE + STOCKCODE + ALL BUSINESS VALUES
    business_columns = [
        "Invoice", "StockCode", "Description",
        "Quantity", "InvoiceDate", "Price",
        "Customer ID", "Country"
    ]

    business_duplicate_mask = df.duplicated(
        subset=business_columns,
        keep=False
    )

    print("\n[4] REPEATED BUSINESS RECORDS")
    print("Rows in Repeated Business Records:",
          int(business_duplicate_mask.sum()))

    # 5. DIFFERENT RECORDS UNDER SAME INVOICE + STOCKCODE
    repeated_groups = df.loc[invoice_stock_mask].copy()

    if not repeated_groups.empty:

        variation_counts = (
            repeated_groups.groupby(
                ["Invoice", "StockCode"],
                dropna=False
            )[business_columns]
            .apply(lambda x: len(x.drop_duplicates()))
        )

        different_value_groups = int(
            (variation_counts > 1).sum()
        )

    else:
        different_value_groups = 0

    print("\n[5] REPEATED KEYS WITH DIFFERENT VALUES")
    print("Groups with Different Business Records:",
          different_value_groups)

    # 6. COLLECT SAMPLE DUPLICATES
    sample = df.loc[exact_duplicate_mask].head(10).copy()

    if not sample.empty:
        sample.insert(0, "Worksheet", sheet_name)
        duplicate_samples.append(sample)

    # 7. SAVE SUMMARY
    summary_results.append({
        "Worksheet": sheet_name,
        "Total_Rows": total_rows,
        "Exact_Duplicate_Rows": exact_duplicate_rows,
        "Unique_Rows": total_rows - exact_duplicate_rows,
        "Rows_In_Repeated_Invoices": duplicated_invoice_rows,
        "Unique_Repeated_Invoices": unique_duplicated_invoices,
        "Rows_In_Repeated_Invoice_StockCode": repeated_invoice_stock_rows,
        "Repeated_Invoice_StockCode_Groups": repeated_invoice_stock_groups,
        "Rows_In_Repeated_Business_Records": int(
            business_duplicate_mask.sum()
        ),
        "Groups_With_Different_Business_Values": different_value_groups
    })

# --------------------------------------------------
# CROSS-WORKSHEET DUPLICATE INVESTIGATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("CROSS-WORKSHEET DUPLICATE INVESTIGATION")
print("=" * 70)

df_2009 = all_sheets["Year 2009-2010"].copy()
df_2010 = all_sheets["Year 2010-2011"].copy()

business_columns = [
    "Invoice", "StockCode", "Description",
    "Quantity", "InvoiceDate", "Price",
    "Customer ID", "Country"
]

# Compare original business columns only.
# Treatment flags are excluded from comparison.

left = df_2009[business_columns].copy()
right = df_2010[business_columns].copy()

cross_merge = left.merge(
    right,
    on=business_columns,
    how="inner"
)

cross_exact_matches = len(cross_merge)

print("Exact Matching Business Records Across Worksheets:",
      cross_exact_matches)

# Invoice number overlap
invoice_overlap = set(df_2009["Invoice"].dropna()) & set(
    df_2010["Invoice"].dropna()
)

print("Common Invoice Numbers Across Worksheets:",
      len(invoice_overlap))

# Exact duplicates across worksheets are saved for inspection.
cross_output = os.path.join(
    report_folder,
    "online_retail_II_cross_sheet_duplicate_records.csv"
)

cross_merge.to_csv(cross_output, index=False)

# --------------------------------------------------
# SAVE REPORTS
# --------------------------------------------------

summary = pd.DataFrame(summary_results)

summary_path = os.path.join(
    report_folder,
    "online_retail_II_duplicate_investigation_summary.csv"
)

summary.to_csv(summary_path, index=False)

if duplicate_samples:
    samples = pd.concat(duplicate_samples, ignore_index=True)

    sample_path = os.path.join(
        report_folder,
        "online_retail_II_exact_duplicate_samples.csv"
    )

    samples.to_csv(sample_path, index=False)

print("\n" + "=" * 70)
print("FINAL DUPLICATE INVESTIGATION SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

print("\nCross-sheet matching records:", cross_exact_matches)
print("Common invoices:", len(invoice_overlap))

print("\nSummary saved:", summary_path)
print("Cross-sheet matches saved:", cross_output)

if duplicate_samples:
    print("Duplicate samples saved:", sample_path)

print("\nNO RECORDS DELETED OR MODIFIED.")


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

output_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Working_Files"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(output_folder, exist_ok=True)
os.makedirs(report_folder, exist_ok=True)

output_file = os.path.join(
    output_folder,
    "online_retail_II_deduplicated.xlsx"
)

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

# --------------------------------------------------
# LOAD BOTH WORKSHEETS
# --------------------------------------------------

excel_file = pd.ExcelFile(input_file)

cleaned_sheets = {}
summary = []
removed_records = []

for sheet_name in excel_file.sheet_names:

    print("\n" + "=" * 65)
    print("WITHIN-WORKSHEET DUPLICATE TREATMENT:", sheet_name)
    print("=" * 65)

    df = pd.read_excel(
        excel_file,
        sheet_name=sheet_name
    )

    original_count = len(df)

    # Identify duplicate business records
    duplicate_mask = df.duplicated(
        subset=business_columns,
        keep="first"
    )

    duplicates = df.loc[duplicate_mask].copy()

    if not duplicates.empty:
        duplicates.insert(0, "Source_Worksheet", sheet_name)
        duplicates.insert(
            1,
            "Removal_Reason",
            "Within_Worksheet_Exact_Duplicate"
        )
        removed_records.append(duplicates)

    # Remove excess exact duplicates
    df_clean = df.drop_duplicates(
        subset=business_columns,
        keep="first"
    ).copy()

    removed_count = original_count - len(df_clean)

    cleaned_sheets[sheet_name] = df_clean

    print("Original Rows:", original_count)
    print("Exact Duplicate Rows Removed:", removed_count)
    print("Rows After Treatment:", len(df_clean))

    summary.append({
        "Stage": "Within_Worksheet",
        "Worksheet": sheet_name,
        "Rows_Before": original_count,
        "Rows_Removed": removed_count,
        "Rows_After": len(df_clean)
    })

# --------------------------------------------------
# COMBINE WORKSHEETS
# --------------------------------------------------

print("\n" + "=" * 65)
print("CROSS-WORKSHEET DUPLICATE TREATMENT")
print("=" * 65)

combined_parts = []

for sheet_name, df in cleaned_sheets.items():

    part = df.copy()
    part.insert(0, "Source_Worksheet", sheet_name)

    combined_parts.append(part)

combined = pd.concat(
    combined_parts,
    ignore_index=True
)

before_cross_sheet = len(combined)

# Identify shared records.
# The first worksheet is retained because it is appended first.

cross_duplicate_mask = combined.duplicated(
    subset=business_columns,
    keep="first"
)

cross_duplicates = combined.loc[
    cross_duplicate_mask
].copy()

if not cross_duplicates.empty:

    cross_duplicates["Removal_Reason"] = (
        "Cross_Worksheet_Overlap"
    )

    removed_records.append(cross_duplicates)

# Remove overlapping records
final_df = combined.loc[
    ~cross_duplicate_mask
].copy()

cross_removed = before_cross_sheet - len(final_df)

print("Combined Rows Before Cross-Sheet Treatment:",
      before_cross_sheet)

print("Cross-Sheet Duplicate Rows Removed:",
      cross_removed)

print("Final Consolidated Rows:", len(final_df))

summary.append({
    "Stage": "Cross_Worksheet",
    "Worksheet": "Combined",
    "Rows_Before": before_cross_sheet,
    "Rows_Removed": cross_removed,
    "Rows_After": len(final_df)
})

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("\n" + "=" * 65)
print("FINAL DUPLICATE VALIDATION")
print("=" * 65)

remaining_exact_duplicates = int(
    final_df.duplicated(
        subset=business_columns
    ).sum()
)

print("Final Rows:", len(final_df))
print("Remaining Exact Business Duplicates:",
      remaining_exact_duplicates)

print("Repeated Invoice + StockCode Groups:",
      int(
          final_df.duplicated(
              subset=["Invoice", "StockCode"],
              keep=False
          ).sum()
      ))

print("Customer ID Missing:",
      int(final_df["Customer ID"].isna().sum()))

print("Description Missing:",
      int(final_df["Description"].isna().sum()))

# --------------------------------------------------
# EXPORT WORKBOOK
# --------------------------------------------------

with pd.ExcelWriter(
    output_file,
    engine="openpyxl"
) as writer:

    # Preserve separately cleaned worksheets
    for sheet_name, df in cleaned_sheets.items():

        df.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

    # Consolidated analytical dataset
    final_df.to_excel(
        writer,
        sheet_name="Combined_Deduplicated",
        index=False
    )

# --------------------------------------------------
# EXPORT REPORTS
# --------------------------------------------------

summary_df = pd.DataFrame(summary)

summary_path = os.path.join(
    report_folder,
    "online_retail_II_duplicate_treatment_summary.csv"
)

summary_df.to_csv(
    summary_path,
    index=False
)

if removed_records:

    removed_df = pd.concat(
        removed_records,
        ignore_index=True
    )

    removed_path = os.path.join(
        report_folder,
        "online_retail_II_removed_duplicate_records.csv"
    )

    removed_df.to_csv(
        removed_path,
        index=False
    )

    print("\nRemoved-record audit saved:", removed_path)

print("\n" + "=" * 65)
print("DUPLICATE TREATMENT COMPLETED")
print("=" * 65)

print(summary_df.to_string(index=False))

print("\nDeduplicated workbook:", output_file)
print("Treatment summary:", summary_path)

print("\nOriginal workbook NOT modified.")

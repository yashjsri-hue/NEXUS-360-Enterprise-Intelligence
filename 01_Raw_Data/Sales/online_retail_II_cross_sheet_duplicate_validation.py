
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

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

df_2009 = pd.read_excel(
    input_file,
    sheet_name="Year 2009-2010"
)

df_2010 = pd.read_excel(
    input_file,
    sheet_name="Year 2010-2011"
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

left = df_2009[business_columns].copy()
right = df_2010[business_columns].copy()

# --------------------------------------------------
# COUNT EACH DISTINCT BUSINESS RECORD
# --------------------------------------------------

left_counts = (
    left.groupby(
        business_columns,
        dropna=False
    )
    .size()
    .reset_index(name="Count_2009_2010")
)

right_counts = (
    right.groupby(
        business_columns,
        dropna=False
    )
    .size()
    .reset_index(name="Count_2010_2011")
)

# --------------------------------------------------
# COMPARE FREQUENCIES
# --------------------------------------------------

comparison = left_counts.merge(
    right_counts,
    on=business_columns,
    how="outer",
    validate="one_to_one"
)

comparison["Count_2009_2010"] = (
    comparison["Count_2009_2010"].fillna(0).astype(int)
)

comparison["Count_2010_2011"] = (
    comparison["Count_2010_2011"].fillna(0).astype(int)
)

comparison["Matching_Occurrences"] = comparison[
    ["Count_2009_2010", "Count_2010_2011"]
].min(axis=1)

comparison["Cross_Sheet_Status"] = "Worksheet_Only"

comparison.loc[
    (comparison["Count_2009_2010"] > 0) &
    (comparison["Count_2010_2011"] > 0),
    "Cross_Sheet_Status"
] = "Present_In_Both"

comparison["Extra_Occurrences_2009_2010"] = (
    comparison["Count_2009_2010"] -
    comparison["Matching_Occurrences"]
)

comparison["Extra_Occurrences_2010_2011"] = (
    comparison["Count_2010_2011"] -
    comparison["Matching_Occurrences"]
)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

shared = comparison[
    comparison["Cross_Sheet_Status"] == "Present_In_Both"
]

print("\n" + "=" * 70)
print("CROSS-WORKSHEET DUPLICATE VALIDATION")
print("=" * 70)

print("Distinct Business Record Combinations in 2009-2010:",
      len(left_counts))

print("Distinct Business Record Combinations in 2010-2011:",
      len(right_counts))

print("Distinct Business Records Present in Both:",
      len(shared))

print("Matching Occurrences Across Worksheets:",
      int(shared["Matching_Occurrences"].sum()))

print("Total Extra Occurrences in 2009-2010:",
      int(comparison["Extra_Occurrences_2009_2010"].sum()))

print("Total Extra Occurrences in 2010-2011:",
      int(comparison["Extra_Occurrences_2010_2011"].sum()))

# --------------------------------------------------
# DATE OVERLAP
# --------------------------------------------------

df_2009["InvoiceDate"] = pd.to_datetime(
    df_2009["InvoiceDate"],
    errors="coerce"
)

df_2010["InvoiceDate"] = pd.to_datetime(
    df_2010["InvoiceDate"],
    errors="coerce"
)

print("\nDATE COVERAGE")

print("2009-2010:",
      df_2009["InvoiceDate"].min(),
      "to",
      df_2009["InvoiceDate"].max())

print("2010-2011:",
      df_2010["InvoiceDate"].min(),
      "to",
      df_2010["InvoiceDate"].max())

# --------------------------------------------------
# SAVE REPORT
# --------------------------------------------------

output_file = os.path.join(
    report_folder,
    "online_retail_II_cross_sheet_frequency_validation.csv"
)

comparison.to_csv(output_file, index=False)

print("\nDetailed comparison saved:", output_file)
print("NO RECORDS DELETED OR MODIFIED.")


import os
import pandas as pd

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

input_file = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports",
    "online_retail_II_cross_sheet_frequency_validation.csv"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

df = pd.read_csv(input_file)

# Keep records present in both worksheets
shared = df[
    df["Cross_Sheet_Status"] == "Present_In_Both"
].copy()

shared["InvoiceDate"] = pd.to_datetime(
    shared["InvoiceDate"],
    errors="coerce"
)

# Date-overlap boundaries
overlap_start = pd.Timestamp("2010-12-01")
overlap_end = pd.Timestamp("2010-12-09 23:59:59")

shared["Within_Date_Overlap"] = (
    shared["InvoiceDate"].between(
        overlap_start,
        overlap_end
    )
)

# Frequency comparison
shared["Frequency_Difference"] = (
    shared["Count_2009_2010"] -
    shared["Count_2010_2011"]
)

# Summary
print("\n" + "=" * 65)
print("SHARED RECORD DATE VALIDATION")
print("=" * 65)

print("Distinct Shared Records:", len(shared))

print("Matching Occurrences:",
      int(shared["Matching_Occurrences"].sum()))

print("Earliest Shared Record:",
      shared["InvoiceDate"].min())

print("Latest Shared Record:",
      shared["InvoiceDate"].max())

print("Records Within Date Overlap:",
      int(shared["Within_Date_Overlap"].sum()))

print("Records Outside Date Overlap:",
      int((~shared["Within_Date_Overlap"]).sum()))

print("Records with Equal Frequencies:",
      int((shared["Frequency_Difference"] == 0).sum()))

print("Records with Higher Frequency in 2009-2010:",
      int((shared["Frequency_Difference"] > 0).sum()))

print("Records with Higher Frequency in 2010-2011:",
      int((shared["Frequency_Difference"] < 0).sum()))

# Date-wise summary
date_summary = (
    shared.groupby(
        shared["InvoiceDate"].dt.date
    )
    .agg(
        Distinct_Shared_Records=("InvoiceDate", "size"),
        Matching_Occurrences=("Matching_Occurrences", "sum")
    )
    .reset_index()
)

date_summary.rename(
    columns={"InvoiceDate": "Transaction_Date"},
    inplace=True
)

date_output = os.path.join(
    report_folder,
    "online_retail_II_shared_records_by_date.csv"
)

date_summary.to_csv(date_output, index=False)

# Save detailed shared records
detail_output = os.path.join(
    report_folder,
    "online_retail_II_shared_record_date_validation.csv"
)

shared.to_csv(detail_output, index=False)

print("\nDate-wise report saved:", date_output)
print("Detailed report saved:", detail_output)

print("\nNO RECORDS DELETED OR MODIFIED.")

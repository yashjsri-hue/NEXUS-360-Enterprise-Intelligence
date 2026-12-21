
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
    "online_retail_II_deduplicated.xlsx"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

df = pd.read_excel(
    input_file,
    sheet_name="Combined_Deduplicated"
)

# --------------------------------------------------
# IDENTIFY INVALID / SPECIAL RECORDS
# --------------------------------------------------

invoice_text = df["Invoice"].astype("string")

df["Is_Cancellation"] = (
    invoice_text.str.startswith("C", na=False)
)

conditions = {
    "Negative_Quantity": df["Quantity"] < 0,
    "Zero_Quantity": df["Quantity"] == 0,
    "Negative_Price": df["Price"] < 0,
    "Zero_Price": df["Price"] == 0,
    "Cancellation_Invoice": df["Is_Cancellation"]
}

print("\n" + "=" * 70)
print("NEXUS 360 - INVALID VALUE INVESTIGATION")
print("=" * 70)

print("Total Records:", len(df))

for name, mask in conditions.items():
    print(name + ":", int(mask.sum()))

# --------------------------------------------------
# COMBINATION ANALYSIS
# --------------------------------------------------

print("\n" + "=" * 70)
print("QUANTITY AND PRICE COMBINATIONS")
print("=" * 70)

print("Negative Quantity + Zero Price:",
      int(((df["Quantity"] < 0) & (df["Price"] == 0)).sum()))

print("Negative Quantity + Positive Price:",
      int(((df["Quantity"] < 0) & (df["Price"] > 0)).sum()))

print("Positive Quantity + Zero Price:",
      int(((df["Quantity"] > 0) & (df["Price"] == 0)).sum()))

print("Positive Quantity + Negative Price:",
      int(((df["Quantity"] > 0) & (df["Price"] < 0)).sum()))

print("Negative Quantity + Cancellation:",
      int(((df["Quantity"] < 0) & df["Is_Cancellation"]).sum()))

print("Negative Quantity + Non-Cancellation:",
      int(((df["Quantity"] < 0) & ~df["Is_Cancellation"]).sum()))

print("Cancellation + Positive Quantity:",
      int(((df["Quantity"] > 0) & df["Is_Cancellation"]).sum()))

# --------------------------------------------------
# CANCELLATION ANALYSIS
# --------------------------------------------------

print("\n" + "=" * 70)
print("CANCELLATION INVESTIGATION")
print("=" * 70)

print("Cancellation Records:",
      int(df["Is_Cancellation"].sum()))

print("Cancellation Invoices:",
      df.loc[df["Is_Cancellation"], "Invoice"].nunique())

print("Non-Cancellation Records:",
      int((~df["Is_Cancellation"]).sum()))

# --------------------------------------------------
# COUNTRY BREAKDOWN
# --------------------------------------------------

print("\n" + "=" * 70)
print("NEGATIVE QUANTITY BY COUNTRY - TOP 10")
print("=" * 70)

negative_country = (
    df[df["Quantity"] < 0]
    .groupby("Country")
    .size()
    .sort_values(ascending=False)
    .head(10)
)

print(negative_country.to_string())

# --------------------------------------------------
# SAMPLE RECORDS
# --------------------------------------------------

sample_columns = [
    "Invoice", "StockCode", "Description",
    "Quantity", "InvoiceDate", "Price",
    "Customer ID", "Country"
]

for name, mask in conditions.items():

    print("\n" + "-" * 65)
    print("SAMPLE:", name)
    print("-" * 65)

    sample = df.loc[mask, sample_columns].head(10)

    if sample.empty:
        print("No records found.")
    else:
        print(sample.to_string(index=False))

# --------------------------------------------------
# SAVE DETAILED INVESTIGATION REPORT
# --------------------------------------------------

report = df.copy()

report["Negative_Quantity_Flag"] = (
    report["Quantity"] < 0
).astype(int)

report["Zero_Price_Flag"] = (
    report["Price"] == 0
).astype(int)

report["Negative_Price_Flag"] = (
    report["Price"] < 0
).astype(int)

report["Zero_Quantity_Flag"] = (
    report["Quantity"] == 0
).astype(int)

output_file = os.path.join(
    report_folder,
    "online_retail_II_invalid_value_investigation.csv"
)

report.to_csv(output_file, index=False)

print("\nDetailed investigation saved:", output_file)
print("NO VALUES CORRECTED OR DELETED.")

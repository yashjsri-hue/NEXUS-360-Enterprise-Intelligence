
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

df = pd.read_excel(
    input_file,
    sheet_name="Combined_Deduplicated"
)

original_rows = len(df)

# --------------------------------------------------
# CLASSIFICATION FLAGS
# --------------------------------------------------

invoice_text = df["Invoice"].astype("string")

df["Is_Cancellation"] = (
    invoice_text.str.startswith("C", na=False)
)

df["Negative_Quantity_Flag"] = (
    df["Quantity"] < 0
).astype(int)

df["Zero_Quantity_Flag"] = (
    df["Quantity"] == 0
).astype(int)

df["Negative_Price_Flag"] = (
    df["Price"] < 0
).astype(int)

df["Zero_Price_Flag"] = (
    df["Price"] == 0
).astype(int)

df["Financial_Adjustment_Flag"] = (
    (df["StockCode"].astype("string") == "B") &
    (df["Description"].astype("string").str.lower()
     == "adjust bad debt") &
    (df["Price"] < 0)
).astype(int)

df["Exceptional_Cancellation_Flag"] = (
    df["Is_Cancellation"] &
    (df["Quantity"] > 0)
).astype(int)

df["Negative_Quantity_NonCancellation_Flag"] = (
    (df["Quantity"] < 0) &
    (~df["Is_Cancellation"])
).astype(int)

df["Zero_Price_Investigation_Flag"] = (
    (df["Price"] == 0)
).astype(int)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("=" * 70)
print("NEXUS 360 - INVALID VALUE TREATMENT SUMMARY")
print("=" * 70)

print("Original Records:", original_rows)
print("Final Records:", len(df))
print("Records Removed:", original_rows - len(df))

flag_columns = [
    "Negative_Quantity_Flag",
    "Zero_Quantity_Flag",
    "Negative_Price_Flag",
    "Zero_Price_Flag",
    "Financial_Adjustment_Flag",
    "Is_Cancellation",
    "Exceptional_Cancellation_Flag",
    "Negative_Quantity_NonCancellation_Flag",
    "Zero_Price_Investigation_Flag"
]

print("\nFLAG COUNTS")

for column in flag_columns:
    print(column + ":", int(df[column].sum()))

print("\nDATA PRESERVATION CHECK")

print("Negative quantities retained:",
      int((df["Quantity"] < 0).sum()))

print("Negative prices retained:",
      int((df["Price"] < 0).sum()))

print("Zero prices retained:",
      int((df["Price"] == 0).sum()))

print("Missing Customer IDs:",
      int(df["Customer ID"].isna().sum()))

print("Missing Descriptions:",
      int(df["Description"].isna().sum()))

# --------------------------------------------------
# EXPORT
# --------------------------------------------------

output_file = os.path.join(
    output_folder,
    "online_retail_II_invalid_treated.xlsx"
)

report_file = os.path.join(
    report_folder,
    "online_retail_II_invalid_treatment_summary.csv"
)

df.to_excel(output_file, index=False)

summary = pd.DataFrame({
    "Metric": [
        "Original Records",
        "Final Records",
        "Records Removed",
        "Negative Quantity",
        "Negative Price",
        "Zero Price",
        "Cancellation Records",
        "Financial Adjustments",
        "Exceptional Cancellations",
        "Negative Quantity Non-Cancellations",
        "Missing Customer IDs",
        "Missing Descriptions"
    ],
    "Count": [
        original_rows,
        len(df),
        original_rows - len(df),
        int((df["Quantity"] < 0).sum()),
        int((df["Price"] < 0).sum()),
        int((df["Price"] == 0).sum()),
        int(df["Is_Cancellation"].sum()),
        int(df["Financial_Adjustment_Flag"].sum()),
        int(df["Exceptional_Cancellation_Flag"].sum()),
        int(df["Negative_Quantity_NonCancellation_Flag"].sum()),
        int(df["Customer ID"].isna().sum()),
        int(df["Description"].isna().sum())
    ]
})

summary.to_csv(report_file, index=False)

print("\nOUTPUT FILES")
print("Cleaned dataset:", output_file)
print("Treatment summary:", report_file)

print("\nNO BUSINESS VALUES MODIFIED.")
print("NO RECORDS DELETED.")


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
    "online_retail_II_invalid_treated.xlsx"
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

df = pd.read_excel(input_file)

original_rows = len(df)

# --------------------------------------------------
# 1. IDENTIFIER STANDARDIZATION
# --------------------------------------------------

df["Invoice"] = df["Invoice"].astype("string").str.strip()

df["StockCode"] = df["StockCode"].astype("string").str.strip()

# --------------------------------------------------
# 2. DESCRIPTION STANDARDIZATION
# --------------------------------------------------

df["Description"] = (
    df["Description"]
    .astype("string")
    .str.strip()
)

# Convert empty strings to proper missing values.
df["Description"] = df["Description"].replace("", pd.NA)

# --------------------------------------------------
# 3. CUSTOMER ID STANDARDIZATION
# --------------------------------------------------

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="raise"
).astype("Int64")

# --------------------------------------------------
# 4. NUMERIC STANDARDIZATION
# --------------------------------------------------

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="raise"
).astype("int64")

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="raise"
).astype("float64")

# --------------------------------------------------
# 5. DATE STANDARDIZATION
# --------------------------------------------------

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="raise"
)

# --------------------------------------------------
# 6. COUNTRY STANDARDIZATION
# --------------------------------------------------

df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
)

# --------------------------------------------------
# 7. FLAG STANDARDIZATION
# --------------------------------------------------

integer_flag_columns = [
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

for column in integer_flag_columns:
    df[column] = df[column].astype("int8")

df["Is_Cancellation"] = df["Is_Cancellation"].astype(bool)

# --------------------------------------------------
# 8. VALIDATION
# --------------------------------------------------

print("=" * 75)
print("NEXUS 360 - DATA STANDARDIZATION SUMMARY")
print("=" * 75)

print("Original Records:", original_rows)
print("Final Records:", len(df))
print("Records Removed:", original_rows - len(df))

print("\nSTANDARDIZED DATA TYPES")

for column in df.columns:
    print(column, ":", df[column].dtype)

print("\nTEXT STANDARDIZATION CHECK")

for column in ["Invoice", "StockCode", "Description", "Country"]:

    values = df[column].dropna().astype("string")

    spaces = int((values != values.str.strip()).sum())

    print(column, "- Remaining surrounding spaces:", spaces)

print("\nCUSTOMER ID VALIDATION")

print("Missing Customer IDs:", int(df["Customer ID"].isna().sum()))
print("Customer ID dtype:", df["Customer ID"].dtype)

print("\nDATE VALIDATION")

print("Missing dates:", int(df["InvoiceDate"].isna().sum()))
print("Earliest:", df["InvoiceDate"].min())
print("Latest:", df["InvoiceDate"].max())

print("\nBUSINESS VALUE VALIDATION")

print("Negative quantities:", int((df["Quantity"] < 0).sum()))
print("Negative prices:", int((df["Price"] < 0).sum()))
print("Zero prices:", int((df["Price"] == 0).sum()))

# --------------------------------------------------
# 9. EXPORT STANDARDIZED DATASET
# --------------------------------------------------

output_file = os.path.join(
    output_folder,
    "online_retail_II_standardized.xlsx"
)

report_file = os.path.join(
    report_folder,
    "online_retail_II_standardization_summary.csv"
)

df.to_excel(output_file, index=False)

summary = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Missing_Values": [
        int(df[col].isna().sum()) for col in df.columns
    ],
    "Unique_Values": [
        int(df[col].nunique(dropna=True)) for col in df.columns
    ]
})

summary.to_csv(report_file, index=False)

print("\nOUTPUT FILES")
print("Standardized dataset:", output_file)
print("Standardization report:", report_file)

print("\nNO RECORDS DELETED.")
print("NO BUSINESS QUANTITIES OR PRICES MODIFIED.")

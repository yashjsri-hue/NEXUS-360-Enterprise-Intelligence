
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

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

df = pd.read_excel(input_file)

print("=" * 75)
print("NEXUS 360 - DATA TYPE AND FORMAT AUDIT")
print("=" * 75)

print("\n[1] DATASET DIMENSIONS")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# --------------------------------------------------
# DATA TYPES
# --------------------------------------------------

print("\n[2] COLUMN DATA TYPES")

for column in df.columns:
    print(
        f"{column:<45} "
        f"{str(df[column].dtype):<15} "
        f"Missing: {df[column].isna().sum()}"
    )

# --------------------------------------------------
# DATE VALIDATION
# --------------------------------------------------

print("\n[3] INVOICE DATE VALIDATION")

parsed_dates = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

print("Unparseable dates:", int(parsed_dates.isna().sum()))
print("Earliest date:", parsed_dates.min())
print("Latest date:", parsed_dates.max())

# --------------------------------------------------
# NUMERIC VALIDATION
# --------------------------------------------------

print("\n[4] NUMERIC COLUMN VALIDATION")

numeric_columns = ["Quantity", "Price", "Customer ID"]

for column in numeric_columns:

    converted = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    invalid_count = (
        df[column].notna() & converted.isna()
    ).sum()

    print("\nColumn:", column)
    print("Current dtype:", df[column].dtype)
    print("Non-numeric values:", int(invalid_count))
    print("Minimum:", converted.min())
    print("Maximum:", converted.max())

# --------------------------------------------------
# TEXT STANDARDIZATION AUDIT
# --------------------------------------------------

print("\n[5] TEXT STANDARDIZATION AUDIT")

text_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Country"
]

for column in text_columns:

    values = df[column].dropna().astype(str)

    leading_trailing_spaces = (
        values != values.str.strip()
    ).sum()

    print("\nColumn:", column)
    print("Unique values:", values.nunique())
    print("Leading/trailing spaces:", int(leading_trailing_spaces))

# --------------------------------------------------
# COUNTRY AUDIT
# --------------------------------------------------

print("\n[6] COUNTRY VALUE AUDIT")

countries = (
    df["Country"]
    .dropna()
    .astype(str)
    .value_counts()
)

print("Unique countries:", len(countries))
print("\nTop 15 countries:")
print(countries.head(15).to_string())

print("\nCountry names with surrounding spaces:")

country_values = df["Country"].dropna().astype(str)

print(
    country_values[
        country_values != country_values.str.strip()
    ].unique()
)

# --------------------------------------------------
# IDENTIFIER AUDIT
# --------------------------------------------------

print("\n[7] IDENTIFIER AUDIT")

for column in ["Invoice", "StockCode"]:

    print("\nColumn:", column)
    print("Sample values:")
    print(df[column].dropna().astype(str).head(10).to_list())

# --------------------------------------------------
# FLAG VALIDATION
# --------------------------------------------------

print("\n[8] FLAG COLUMN VALIDATION")

flag_columns = [
    "Customer_ID_Missing_Flag",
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

for column in flag_columns:

    if column in df.columns:
        print(
            column,
            "| dtype:", df[column].dtype,
            "| unique values:", df[column].dropna().unique()[:10]
        )

# --------------------------------------------------
# EXPORT AUDIT REPORT
# --------------------------------------------------

audit = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": [str(df[col].dtype) for col in df.columns],
    "Missing_Values": [int(df[col].isna().sum()) for col in df.columns],
    "Unique_Values": [int(df[col].nunique(dropna=True)) for col in df.columns]
})

output_file = os.path.join(
    report_folder,
    "online_retail_II_datatype_audit.csv"
)

audit.to_csv(output_file, index=False)

print("\nAudit report saved:", output_file)
print("\nAUDIT ONLY - NO DATA MODIFIED.")

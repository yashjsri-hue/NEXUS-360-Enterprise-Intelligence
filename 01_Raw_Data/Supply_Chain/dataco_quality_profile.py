
import os
import pandas as pd
import numpy as np

# ==========================================================
# NEXUS 360 - DATACO SMART SUPPLY CHAIN
# STEP 2.1: DATA QUALITY PROFILING
# ==========================================================

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

raw_folder = os.path.join(
    project_path, "01_Raw_Data", "Supply_Chain"
)

report_folder = os.path.join(
    project_path, "02_Cleaned_Data", "Profiling_Reports"
)

os.makedirs(report_folder, exist_ok=True)

data_file = os.path.join(
    raw_folder, "DataCoSupplyChainDataset.csv"
)

dictionary_file = os.path.join(
    raw_folder, "DescriptionDataCoSupplyChain.csv"
)

print("=" * 75)
print("NEXUS 360 - DATACO DATA QUALITY PROFILING")
print("=" * 75)

# ==========================================================
# 1. LOAD ORIGINAL DATA
# ==========================================================

print("\n[1] LOADING ORIGINAL DATA")

df = pd.read_csv(
    data_file,
    encoding="latin1",
    low_memory=False
)

print("Dataset loaded successfully.")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# ==========================================================
# 2. STRUCTURAL PROFILE
# ==========================================================

print("\n[2] STRUCTURAL PROFILE")

print("\nColumn names:")

for i, column in enumerate(df.columns, start=1):
    print(i, column)

print("\nDataset shape:", df.shape)
print("Memory usage (MB):",
      round(df.memory_usage(deep=True).sum() / (1024 ** 2), 2))

print("\nData types:")
print(df.dtypes.to_string())

# ==========================================================
# 3. MISSING VALUE PROFILE
# ==========================================================

print("\n[3] MISSING VALUE PROFILE")

missing_count = df.isna().sum()
missing_percent = (missing_count / len(df)) * 100

missing_profile = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": missing_count.values,
    "Missing_Percentage": missing_percent.values,
    "Non_Missing_Count": (len(df) - missing_count).values
})

missing_profile = missing_profile.sort_values(
    "Missing_Count", ascending=False
)

print(missing_profile.to_string(index=False))

print("\nTotal missing cells:", int(missing_count.sum()))
print("Columns with missing values:",
      int((missing_count > 0).sum()))

# ==========================================================
# 4. EXACT DUPLICATE PROFILE
# ==========================================================

print("\n[4] EXACT DUPLICATE PROFILE")

exact_duplicates = int(df.duplicated().sum())

print("Exact duplicate rows:", exact_duplicates)
print("Unique rows:", len(df) - exact_duplicates)

# ==========================================================
# 5. COLUMN-LEVEL PROFILE
# ==========================================================

print("\n[5] COLUMN-LEVEL PROFILE")

column_results = []

sensitive_keywords = [
    "email", "password", "name", "address",
    "street", "phone", "zipcode"
]

for column in df.columns:

    series = df[column]

    non_null = series.dropna()

    column_name_lower = column.lower()

    sensitive_column = any(
        keyword in column_name_lower
        for keyword in sensitive_keywords
    )

    result = {
        "Column": column,
        "Data_Type": str(series.dtype),
        "Total_Rows": len(series),
        "Non_Missing": int(series.notna().sum()),
        "Missing": int(series.isna().sum()),
        "Unique_Values": int(series.nunique(dropna=True)),
        "Duplicate_Values": int(
            series.notna().sum() - series.nunique(dropna=True)
        ),
        "Whitespace_Values": 0,
        "Top_Values": "Not displayed"
    }

    if pd.api.types.is_object_dtype(series):

        whitespace_count = int(
            series.dropna().astype(str).ne(
                series.dropna().astype(str).str.strip()
            ).sum()
        )

        result["Whitespace_Values"] = whitespace_count

        # Display frequency labels only for safe,
        # low-cardinality categorical columns.
        if (
            not sensitive_column
            and series.nunique(dropna=True) <= 50
        ):
            top_values = (
                series.value_counts(dropna=True)
                .head(10)
            )

            result["Top_Values"] = " | ".join(
                f"{str(value)[:40]} ({count})"
                for value, count in top_values.items()
            )

    column_results.append(result)

column_profile = pd.DataFrame(column_results)

print("\nColumn profile created.")
print(column_profile[
    ["Column", "Data_Type", "Missing", "Unique_Values"]
].to_string(index=False))

# ==========================================================
# 6. NUMERIC PROFILE
# ==========================================================

print("\n[6] NUMERIC PROFILE")

numeric_columns = df.select_dtypes(
    include=[np.number]
).columns.tolist()

numeric_results = []

for column in numeric_columns:

    series = df[column]

    numeric_results.append({
        "Column": column,
        "Minimum": series.min(),
        "Maximum": series.max(),
        "Mean": series.mean(),
        "Median": series.median(),
        "Standard_Deviation": series.std(),
        "Negative_Count": int((series < 0).sum()),
        "Zero_Count": int((series == 0).sum()),
        "Positive_Count": int((series > 0).sum()),
        "Missing_Count": int(series.isna().sum())
    })

numeric_profile = pd.DataFrame(numeric_results)

print("Numeric columns:", len(numeric_columns))

if not numeric_profile.empty:
    print(numeric_profile.to_string(index=False))

# ==========================================================
# 7. DATE PROFILE
# ==========================================================

print("\n[7] DATE PROFILE")

date_columns = [
    column for column in df.columns
    if "date" in column.lower()
]

date_results = []

for column in date_columns:

    converted = pd.to_datetime(
        df[column],
        errors="coerce"
    )

    invalid_count = int(
        (df[column].notna() & converted.isna()).sum()
    )

    date_results.append({
        "Column": column,
        "Original_Data_Type": str(df[column].dtype),
        "Non_Missing_Values": int(df[column].notna().sum()),
        "Invalid_Date_Values": invalid_count,
        "Earliest_Date": converted.min(),
        "Latest_Date": converted.max()
    })

    print("\nColumn:", column)
    print("Invalid dates:", invalid_count)
    print("Earliest date:", converted.min())
    print("Latest date:", converted.max())

date_profile = pd.DataFrame(date_results)

print("\nDate columns detected:", len(date_columns))

# ==========================================================
# 8. POTENTIAL KEY PROFILE
# ==========================================================

print("\n[8] POTENTIAL KEY PROFILE")

candidate_keywords = [
    "order id",
    "order item id",
    "customer id",
    "product card id",
    "product category id"
]

key_results = []

for column in df.columns:

    if any(
        keyword in column.lower()
        for keyword in candidate_keywords
    ):

        key_results.append({
            "Column": column,
            "Total_Rows": len(df),
            "Missing": int(df[column].isna().sum()),
            "Unique_Values": int(df[column].nunique()),
            "Duplicate_Values": int(
                df[column].notna().sum()
                - df[column].nunique()
            )
        })

        print(
            column,
            "| Unique:", df[column].nunique(),
            "| Missing:", df[column].isna().sum()
        )

key_profile = pd.DataFrame(key_results)

# ==========================================================
# 9. DATA DICTIONARY AUDIT
# ==========================================================

print("\n[9] DATA DICTIONARY AUDIT")

dictionary = pd.read_csv(
    dictionary_file,
    encoding="latin1",
    low_memory=False
)

print("Dictionary rows:", len(dictionary))
print("Dictionary columns:", len(dictionary.columns))
print("Dictionary column names:", dictionary.columns.tolist())

# Identify the field-name column where possible.
possible_field_columns = [
    column for column in dictionary.columns
    if any(
        word in column.lower()
        for word in ["variable", "field", "column", "attribute", "name"]
    )
]

if possible_field_columns:
    dictionary_field_column = possible_field_columns[0]
else:
    dictionary_field_column = dictionary.columns[0]

dictionary_fields = (
    dictionary[dictionary_field_column]
    .dropna()
    .astype(str)
    .str.strip()
)

dictionary_fields = set(dictionary_fields)

dataset_fields = set(df.columns)

matched_fields = dataset_fields.intersection(dictionary_fields)
missing_from_dictionary = dataset_fields - dictionary_fields
extra_dictionary_fields = dictionary_fields - dataset_fields

print("\nDictionary field-name column:",
      dictionary_field_column)

print("Matched fields:", len(matched_fields))

print("\nDataset columns missing from dictionary:")
for field in sorted(missing_from_dictionary):
    print("-", field)

print("\nDictionary fields absent from dataset:")
for field in sorted(extra_dictionary_fields):
    print("-", field)

dictionary_audit = pd.DataFrame({
    "Dataset_Column": df.columns,
    "Present_In_Dictionary": [
        column in dictionary_fields
        for column in df.columns
    ]
})

# ==========================================================
# 10. SUMMARY
# ==========================================================

print("\n[10] FINAL PROFILING SUMMARY")

summary = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Total Columns",
        "Total Missing Cells",
        "Columns With Missing Values",
        "Exact Duplicate Rows",
        "Numeric Columns",
        "Date Columns",
        "Columns Present In Dictionary",
        "Dataset Columns Missing From Dictionary",
        "Extra Dictionary Fields"
    ],
    "Result": [
        len(df),
        len(df.columns),
        int(missing_count.sum()),
        int((missing_count > 0).sum()),
        exact_duplicates,
        len(numeric_columns),
        len(date_columns),
        len(matched_fields),
        len(missing_from_dictionary),
        len(extra_dictionary_fields)
    ]
})

print(summary.to_string(index=False))

# ==========================================================
# 11. EXPORT PROFILING REPORTS
# ==========================================================

print("\n[11] EXPORTING PROFILING REPORTS")

reports = {
    "dataco_column_profile.csv": column_profile,
    "dataco_missing_value_profile.csv": missing_profile,
    "dataco_numeric_profile.csv": numeric_profile,
    "dataco_date_profile.csv": date_profile,
    "dataco_key_profile.csv": key_profile,
    "dataco_dictionary_audit.csv": dictionary_audit,
    "dataco_quality_summary.csv": summary
}

for filename, report in reports.items():

    output_file = os.path.join(
        report_folder,
        filename
    )

    report.to_csv(output_file, index=False)

    print("Created:", output_file)

print("\n" + "=" * 75)
print("DATACO STEP 2.1 PROFILING COMPLETED")
print("Original dataset has NOT been modified.")
print("=" * 75)

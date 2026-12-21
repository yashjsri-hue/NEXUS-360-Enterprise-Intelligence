
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_datatype_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    INPUT,
    encoding="utf-8-sig",
    low_memory=False,
    dtype={
        "Customer Id": "string",
        "Order Customer Id": "string",
        "Order Id": "string",
        "Order Item Id": "string",
        "Product Card Id": "string",
        "Product Category Id": "string"
    }
)

print("=" * 90)
print("DATACO - CATEGORICAL AND TEXT STANDARDIZATION VALIDATION")
print("=" * 90)

print("\n[1] DATASET OVERVIEW")
print("Rows:", len(df))
print("Columns:", len(df.columns))


# --------------------------------------------------
# 2. TEXT COLUMN INVENTORY
# --------------------------------------------------

text_columns = df.select_dtypes(
    include=["object", "string"]
).columns.tolist()

print("\n[2] TEXT COLUMN INVENTORY")
print("Text columns:", len(text_columns))


# --------------------------------------------------
# 3. WHITESPACE VALIDATION
# --------------------------------------------------

print("\n[3] WHITESPACE VALIDATION")

whitespace_results = []

for col in text_columns:

    series = df[col].dropna().astype(str)

    leading_trailing = int(
        series.ne(series.str.strip()).sum()
    )

    repeated_internal_spaces = int(
        series.str.contains(r"\s{2,}", regex=True).sum()
    )

    whitespace_results.append({
        "Column": col,
        "Non_Missing": len(series),
        "Leading_Trailing_Whitespace": leading_trailing,
        "Repeated_Internal_Whitespace": repeated_internal_spaces
    })

whitespace_report = pd.DataFrame(whitespace_results)

print(
    whitespace_report[
        whitespace_report[
            [
                "Leading_Trailing_Whitespace",
                "Repeated_Internal_Whitespace"
            ]
        ].sum(axis=1) > 0
    ].to_string(index=False)
)

whitespace_report.to_csv(
    REPORTS / "dataco_text_whitespace_validation.csv",
    index=False
)


# --------------------------------------------------
# 4. BLANK STRING VALIDATION
# --------------------------------------------------

print("\n[4] BLANK STRING VALIDATION")

blank_results = []

for col in text_columns:

    series = df[col].dropna().astype(str)

    blank_count = int(
        series.str.strip().eq("").sum()
    )

    if blank_count > 0:
        blank_results.append({
            "Column": col,
            "Blank_String_Count": blank_count
        })

if blank_results:
    print(pd.DataFrame(blank_results).to_string(index=False))
else:
    print("No blank strings found in text columns.")

pd.DataFrame(blank_results).to_csv(
    REPORTS / "dataco_blank_string_validation.csv",
    index=False
)


# --------------------------------------------------
# 5. CASE-ONLY VARIATION VALIDATION
# --------------------------------------------------

print("\n[5] CASE-ONLY VARIATION VALIDATION")

case_results = []

categorical_columns = [
    "Category Name",
    "Department Name",
    "Order Region",
    "Order Status",
    "Shipping Mode",
    "Market",
    "Customer Segment",
    "Product Name",
    "Customer Fname"
]

for col in categorical_columns:

    if col not in df.columns:
        continue

    series = df[col].dropna().astype(str).str.strip()

    normalized = series.str.casefold()

    temp = pd.DataFrame({
        "Normalized": normalized,
        "Original": series
    })

    groups = temp.groupby("Normalized")["Original"].nunique()

    variation_groups = int((groups > 1).sum())

    case_results.append({
        "Column": col,
        "Unique_Original_Values": int(series.nunique()),
        "Unique_Casefolded_Values": int(normalized.nunique()),
        "Case_Variation_Groups": variation_groups
    })

case_report = pd.DataFrame(case_results)

print(case_report.to_string(index=False))

case_report.to_csv(
    REPORTS / "dataco_case_variation_validation.csv",
    index=False
)


# --------------------------------------------------
# 6. IMPORTANT CATEGORY INVENTORY
# --------------------------------------------------

print("\n[6] IMPORTANT CATEGORY INVENTORY")

important_categories = [
    "Category Name",
    "Department Name",
    "Order Region",
    "Order Status",
    "Shipping Mode",
    "Market",
    "Customer Segment"
]

category_results = []

for col in important_categories:

    if col not in df.columns:
        continue

    series = df[col].dropna().astype(str)

    category_results.append({
        "Column": col,
        "Unique_Categories": int(series.nunique()),
        "Missing_Values": int(df[col].isna().sum())
    })

category_report = pd.DataFrame(category_results)

print(category_report.to_string(index=False))

category_report.to_csv(
    REPORTS / "dataco_category_inventory_validation.csv",
    index=False
)


# --------------------------------------------------
# 7. IDENTIFIER FORMATTING VALIDATION
# --------------------------------------------------

print("\n[7] IDENTIFIER FORMATTING VALIDATION")

identifier_columns = [
    "Customer Id",
    "Order Customer Id",
    "Order Id",
    "Order Item Id",
    "Product Card Id",
    "Product Category Id"
]

identifier_results = []

for col in identifier_columns:

    series = df[col].dropna().astype(str)

    whitespace_count = int(
        series.ne(series.str.strip()).sum()
    )

    identifier_results.append({
        "Column": col,
        "Unique_Values": int(series.nunique()),
        "Missing_Values": int(df[col].isna().sum()),
        "Whitespace_Values": whitespace_count
    })

identifier_report = pd.DataFrame(identifier_results)

print(identifier_report.to_string(index=False))

identifier_report.to_csv(
    REPORTS / "dataco_identifier_format_validation.csv",
    index=False
)


# --------------------------------------------------
# 8. GEOGRAPHIC REVIEW FLAG VALIDATION
# --------------------------------------------------

print("\n[8] GEOGRAPHIC REVIEW FLAG VALIDATION")

if "Geographic_Review_Status" in df.columns:

    print(
        df["Geographic_Review_Status"]
        .value_counts(dropna=False)
        .to_string()
    )

    print(
        "Flagged geographic records:",
        int(
            df["Geographic_Review_Status"]
            .eq("Review_State_City_Zipcode_Combination")
            .sum()
        )
    )

else:
    print("Geographic_Review_Status column not found.")


# --------------------------------------------------
# 9. PRODUCT DESCRIPTION STATUS
# --------------------------------------------------

print("\n[9] PRODUCT DESCRIPTION STATUS")

if "Product Description" in df.columns:
    print(
        "Missing Product Description:",
        int(df["Product Description"].isna().sum())
    )

if "Product_Description_Status" in df.columns:
    print(
        df["Product_Description_Status"]
        .value_counts(dropna=False)
        .to_string()
    )


# --------------------------------------------------
# 10. FINAL REPORT EXPORT
# --------------------------------------------------

print("\n[10] REPORTS EXPORTED")

reports = [
    "dataco_text_whitespace_validation.csv",
    "dataco_blank_string_validation.csv",
    "dataco_case_variation_validation.csv",
    "dataco_category_inventory_validation.csv",
    "dataco_identifier_format_validation.csv"
]

for report in reports:
    print(REPORTS / report)

print("\nNo source values were modified.")
print("No records were removed.")
print("No customer personal information was printed.")

print("\n" + "=" * 90)
print("TEXT STANDARDIZATION VALIDATION COMPLETED")
print("=" * 90)

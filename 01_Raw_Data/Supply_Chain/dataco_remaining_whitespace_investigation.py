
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
print("DATACO - REMAINING WHITESPACE INVESTIGATION")
print("=" * 90)

target_columns = [
    "Category Name",
    "Customer Street",
    "Order Region"
]

summary = []
pattern_details = []

for col in target_columns:

    series = df[col].dropna().astype(str)

    leading_trailing = series[
        series.ne(series.str.strip())
    ]

    repeated_spaces = series[
        series.str.contains(r"\s{2,}", regex=True)
    ]

    normalized = series.str.strip().str.replace(
        r"\s+", " ", regex=True
    )

    before_unique = series.nunique()
    after_unique = normalized.nunique()

    print("\nCOLUMN:", col)
    print("Non-missing records:", len(series))
    print("Leading/trailing whitespace:", len(leading_trailing))
    print("Repeated internal whitespace:", len(repeated_spaces))
    print("Unique values before:", before_unique)
    print("Unique values after whitespace normalization:", after_unique)

    print("\nMost common affected values:")

    affected = series[
        series.ne(series.str.strip())
        | series.str.contains(r"\s{2,}", regex=True)
    ]

    print(
        affected.value_counts().head(15).to_string()
    )

    summary.append({
        "Column": col,
        "Leading_Trailing_Records": len(leading_trailing),
        "Repeated_Internal_Space_Records": len(repeated_spaces),
        "Unique_Before": before_unique,
        "Unique_After_Normalization": after_unique,
        "Unique_Count_Change": before_unique - after_unique
    })

    # Save affected values with frequencies.
    for value, count in affected.value_counts().items():

        normalized_value = " ".join(value.split())

        pattern_details.append({
            "Column": col,
            "Original_Value": value,
            "Normalized_Value": normalized_value,
            "Record_Count": int(count)
        })

summary_df = pd.DataFrame(summary)
details_df = pd.DataFrame(pattern_details)

summary_df.to_csv(
    REPORTS / "dataco_remaining_whitespace_summary.csv",
    index=False
)

details_df.to_csv(
    REPORTS / "dataco_remaining_whitespace_patterns.csv",
    index=False
)

print("\n[FINAL SUMMARY]")
print(summary_df.to_string(index=False))

print("\nReports:")
print(REPORTS / "dataco_remaining_whitespace_summary.csv")
print(REPORTS / "dataco_remaining_whitespace_patterns.csv")

print("\nNo source values were modified.")
print("No records were removed.")

print("\n" + "=" * 90)
print("REMAINING WHITESPACE INVESTIGATION COMPLETED")
print("=" * 90)

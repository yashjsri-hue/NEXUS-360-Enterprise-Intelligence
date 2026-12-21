
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_duplicate_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

print("=" * 85)
print("NEXUS 360 - DATACO CATEGORICAL CONSISTENCY INVESTIGATION")
print("=" * 85)

print("\n[1] DATASET OVERVIEW")
print("Records:", len(df))
print("Columns:", len(df.columns))

# Select object/string categorical columns.
categorical_columns = df.select_dtypes(
    include=["object", "string"]
).columns.tolist()

print("\nCategorical columns:", len(categorical_columns))

# 2. Profile every categorical field.
profile_rows = []

for col in categorical_columns:
    series = df[col]

    non_missing = series.dropna()
    normalized = non_missing.astype(str).str.strip().str.casefold()

    profile_rows.append({
        "Column": col,
        "Total_Records": len(series),
        "Missing_Count": int(series.isna().sum()),
        "Unique_Values": int(non_missing.nunique()),
        "Blank_Whitespace_Count": int(
            non_missing.astype(str).str.strip().eq("").sum()
        ),
        "Unknown_Count": int(
            non_missing.astype(str).str.strip().str.casefold()
            .isin(["unknown", "unk", "n/a", "na", "not available"])
            .sum()
        ),
        "Values_With_Leading_Trailing_Spaces": int(
            non_missing.astype(str).ne(
                non_missing.astype(str).str.strip()
            ).sum()
        ),
        "Case_Insensitive_Unique_Values": int(normalized.nunique())
    })

profile = pd.DataFrame(profile_rows)

print("\n[2] CATEGORICAL PROFILE")
print(profile.to_string(index=False))

profile.to_csv(
    REPORTS / "dataco_categorical_profile.csv",
    index=False
)

# 3. Identify values that differ only by case or surrounding spaces.
print("\n[3] CASE AND WHITESPACE VARIATION")

variation_rows = []

for col in categorical_columns:
    values = df[col].dropna().astype(str)

    temp = pd.DataFrame({
        "Original": values,
        "Normalized": values.str.strip().str.casefold()
    })

    variation = (
        temp.groupby("Normalized")["Original"]
        .agg(lambda x: sorted(set(x)))
    )

    for normalized_value, original_values in variation.items():
        if len(original_values) > 1:
            variation_rows.append({
                "Column": col,
                "Normalized_Value": normalized_value,
                "Original_Variants": " | ".join(original_values),
                "Variant_Count": len(original_values)
            })

variation_df = pd.DataFrame(variation_rows)

if variation_df.empty:
    print("No case/whitespace variations detected.")
else:
    print(variation_df.to_string(index=False))

variation_df.to_csv(
    REPORTS / "dataco_categorical_variations.csv",
    index=False
)

# 4. Detailed unique values for selected important columns.
important_columns = [
    "Shipping Mode",
    "Order Status",
    "Customer Segment",
    "Market",
    "Order Region",
    "Order Country",
    "Order State",
    "Department Name",
    "Category Name",
    "Customer Country",
    "Customer State",
    "Customer City",
    "Product Status"
]

print("\n[4] IMPORTANT CATEGORY VALUE INVENTORY")

inventory_rows = []

for col in important_columns:
    if col not in df.columns:
        continue

    counts = df[col].value_counts(dropna=False)

    print(f"\n{col} - unique values: {df[col].nunique(dropna=True)}")

    for value, count in counts.items():
        print(f"  {value}: {count}")

        inventory_rows.append({
            "Column": col,
            "Category_Value": str(value),
            "Record_Count": int(count)
        })

inventory = pd.DataFrame(inventory_rows)

inventory.to_csv(
    REPORTS / "dataco_important_category_inventory.csv",
    index=False
)

# 5. Geographic consistency checks.
print("\n[5] GEOGRAPHIC CONSISTENCY")

geo_pairs = [
    ("Order Country", "Order Region"),
    ("Order Country", "Order State"),
    ("Customer Country", "Customer State"),
    ("Customer Country", "Customer City")
]

geo_rows = []

for left, right in geo_pairs:
    if left not in df.columns or right not in df.columns:
        continue

    pairs = df[[left, right]].dropna().drop_duplicates()

    counts = (
        df.dropna(subset=[left, right])
        .groupby(left)[right].nunique()
    )

    inconsistent = counts[counts > 1]

    print(f"\n{left} vs {right}")
    print("Distinct pairs:", len(pairs))
    print("Parent categories with multiple child values:",
          len(inconsistent))

    geo_rows.append({
        "Parent_Column": left,
        "Child_Column": right,
        "Distinct_Pairs": len(pairs),
        "Parent_Values_With_Multiple_Children": len(inconsistent)
    })

geo_summary = pd.DataFrame(geo_rows)

geo_summary.to_csv(
    REPORTS / "dataco_geographic_consistency_summary.csv",
    index=False
)

# 6. Constant categorical fields.
print("\n[6] CONSTANT CATEGORICAL FIELDS")

constant_rows = []

for col in categorical_columns:
    unique_count = df[col].nunique(dropna=True)

    if unique_count <= 1:
        constant_rows.append({
            "Column": col,
            "Unique_Non_Missing_Values": unique_count,
            "Missing_Count": int(df[col].isna().sum())
        })

constant_df = pd.DataFrame(constant_rows)

if constant_df.empty:
    print("No constant categorical fields found.")
else:
    print(constant_df.to_string(index=False))

constant_df.to_csv(
    REPORTS / "dataco_constant_categorical_fields.csv",
    index=False
)

print("\n[7] REPORTS GENERATED")
print("dataco_categorical_profile.csv")
print("dataco_categorical_variations.csv")
print("dataco_important_category_inventory.csv")
print("dataco_geographic_consistency_summary.csv")
print("dataco_constant_categorical_fields.csv")

print("\nNo original values were modified.")
print("No records were removed.")

print("=" * 85)

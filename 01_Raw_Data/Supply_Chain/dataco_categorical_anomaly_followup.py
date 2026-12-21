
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
print("DATACO - CATEGORICAL ANOMALY FOLLOW-UP")
print("=" * 85)

# 1. Inspect whitespace values without exposing personal information.
print("\n[1] WHITESPACE VARIATION DETAILS")

columns = [
    "Category Name",
    "Department Name",
    "Order Region",
    "Product Image",
    "Product Name"
]

whitespace_rows = []

for col in columns:
    values = df[col].dropna().astype(str)
    affected = values[values != values.str.strip()]

    print(f"\n{col}: {len(affected)} affected records")

    counts = affected.value_counts()

    for value, count in counts.items():
        print(f"  {repr(value)}: {count}")

        whitespace_rows.append({
            "Column": col,
            "Original_Value": value,
            "Trimmed_Value": value.strip(),
            "Record_Count": int(count)
        })

pd.DataFrame(whitespace_rows).to_csv(
    REPORTS / "dataco_whitespace_anomaly_details.csv",
    index=False
)

# 2. Inspect case-insensitive duplicates.
print("\n[2] CASE-ONLY VARIATION DETAILS")

case_columns = [
    "Customer Fname",
    "Category Name",
    "Department Name",
    "Product Name"
]

case_rows = []

for col in case_columns:
    values = df[col].dropna().astype(str)

    temp = pd.DataFrame({
        "Original": values,
        "Normalized": values.str.strip().str.casefold()
    })

    grouped = temp.groupby("Normalized")["Original"].agg(
        lambda x: sorted(set(x))
    )

    for normalized, variants in grouped.items():
        if len(variants) > 1:
            counts = values[values.str.strip().str.casefold() == normalized]
            print(f"{col}: {variants}")

            for variant in variants:
                case_rows.append({
                    "Column": col,
                    "Normalized_Value": normalized,
                    "Original_Variant": variant,
                    "Record_Count": int((counts == variant).sum())
                })

pd.DataFrame(case_rows).to_csv(
    REPORTS / "dataco_case_variation_details.csv",
    index=False
)

# 3. Inspect unusual Customer State values.
print("\n[3] CUSTOMER STATE ANOMALIES")

suspicious_states = ["95758", "91732"]

state_rows = df.loc[
    df["Customer State"].astype(str).isin(suspicious_states),
    [
        "Customer Country",
        "Customer State",
        "Customer City",
        "Customer Zipcode"
    ]
]

print("Suspicious state records:", len(state_rows))
print(state_rows.to_string(index=False))

state_rows.to_csv(
    REPORTS / "dataco_suspicious_customer_states.csv",
    index=False
)

# 4. Inspect CA as a Customer City.
print("\n[4] CUSTOMER CITY = CA")

ca_rows = df.loc[
    df["Customer City"].astype(str).str.strip().eq("CA"),
    [
        "Customer Country",
        "Customer State",
        "Customer City",
        "Customer Zipcode"
    ]
]

print("Records:", len(ca_rows))
print(ca_rows.to_string(index=False))

ca_rows.to_csv(
    REPORTS / "dataco_customer_city_CA_records.csv",
    index=False
)

# 5. Check country-state and country-city relationships.
print("\n[5] CUSTOMER GEOGRAPHIC RELATIONSHIPS")

country_state = (
    df.groupby(["Customer Country", "Customer State"], dropna=False)
    .size()
    .reset_index(name="Records")
)

country_city = (
    df.groupby(["Customer Country", "Customer City"], dropna=False)
    .size()
    .reset_index(name="Records")
)

country_state.to_csv(
    REPORTS / "dataco_customer_country_state_pairs.csv",
    index=False
)

country_city.to_csv(
    REPORTS / "dataco_customer_country_city_pairs.csv",
    index=False
)

print("Country-state combinations:", len(country_state))
print("Country-city combinations:", len(country_city))

# 6. Check Order Region whitespace impact.
print("\n[6] ORDER REGION NORMALIZATION IMPACT")

region = df["Order Region"].dropna().astype(str)

region_comparison = pd.DataFrame({
    "Original": region,
    "Trimmed": region.str.strip()
})

print("Original unique regions:", region_comparison["Original"].nunique())
print("Trimmed unique regions:", region_comparison["Trimmed"].nunique())
print(
    "Rows affected by trimming:",
    (region_comparison["Original"] != region_comparison["Trimmed"]).sum()
)

print("\nReports exported successfully.")
print("Original values were not modified.")
print("No records were removed.")
print("=" * 85)

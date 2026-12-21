
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_duplicate_treated.csv"
)

OUTPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_categorical_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

original_rows = len(df)
original_columns = len(df.columns)

print("=" * 85)
print("DATACO - CATEGORICAL STANDARDIZATION TREATMENT")
print("=" * 85)

# 1. Trim identified categorical fields.
trim_columns = [
    "Category Name",
    "Department Name",
    "Order Region",
    "Product Image",
    "Product Name"
]

trim_audit = []

for col in trim_columns:
    before = df[col].copy()

    df[col] = df[col].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )

    changed = int((before != df[col]).sum())

    trim_audit.append({
        "Column": col,
        "Changed_Records": changed
    })

    print(f"{col}: {changed} values standardized")

# 2. Standardize first-name capitalization.
before_name = df["Customer Fname"].copy()

df["Customer Fname"] = df["Customer Fname"].apply(
    lambda x: x.strip().title() if isinstance(x, str) else x
)

name_changes = int((before_name != df["Customer Fname"]).sum())

print("\nCustomer Fname capitalization changes:", name_changes)

# 3. Flag suspicious geographic records.
suspicious_state = (
    df["Customer State"].astype(str).isin(["95758", "91732"])
)

suspicious_city = (
    df["Customer City"].astype(str).str.strip().eq("CA")
)

geo_flag = suspicious_state & suspicious_city

df["Geographic_Review_Status"] = "No_Review_Required"
df.loc[geo_flag, "Geographic_Review_Status"] = (
    "Review_State_City_Zipcode_Combination"
)

print("\nGeographic records flagged:", int(geo_flag.sum()))

# 4. Export standardization audit.
audit = pd.DataFrame(trim_audit)

audit.loc[len(audit)] = {
    "Column": "Customer Fname",
    "Changed_Records": name_changes
}

audit.to_csv(
    REPORTS / "dataco_categorical_standardization_audit.csv",
    index=False
)

# 5. Export working dataset.
df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

# 6. Re-read and validate export.
print("\n[VALIDATION]")

check = pd.read_csv(OUTPUT, encoding="utf-8-sig", low_memory=False)

print("Original rows:", original_rows)
print("Final rows:", len(check))
print("Original columns:", original_columns)
print("Final columns:", len(check.columns))

print("Exact duplicate rows:", int(check.duplicated().sum()))

print(
    "Remaining whitespace in selected fields:",
    sum(
        int(
            check[col].dropna().astype(str).ne(
                check[col].dropna().astype(str).str.strip()
            ).sum()
        )
        for col in trim_columns
    )
)

print(
    "Geographic review flags:",
    int(
        check["Geographic_Review_Status"]
        .eq("Review_State_City_Zipcode_Combination").sum()
    )
)

print(
    "Geographic review status consistency:",
    bool(
        check["Geographic_Review_Status"].notna().all()
        and check["Geographic_Review_Status"]
        .isin([
            "No_Review_Required",
            "Review_State_City_Zipcode_Combination"
        ]).all()
    )
)

print("\nOutput:")
print(OUTPUT)

print("\nNo records were removed.")
print("Original geographic values were preserved.")
print("=" * 85)


import os
import pandas as pd

# =====================================================
# NEXUS 360 - DATACO MISSING VALUE RECOVERABILITY
# =====================================================

base_path = os.path.dirname(os.path.abspath(__file__))
project_path = os.path.dirname(os.path.dirname(base_path))

input_file = os.path.join(
    project_path,
    "01_Raw_Data",
    "Supply_Chain",
    "DataCoSupplyChainDataset.csv"
)

report_folder = os.path.join(
    project_path,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

df = pd.read_csv(
    input_file,
    encoding="latin1",
    low_memory=False
)

print("=" * 75)
print("DATACO - MISSING VALUE RECOVERABILITY INVESTIGATION")
print("=" * 75)

# =====================================================
# 1. ACTUAL COUNTRY LABELS
# =====================================================

print("\n[1] ORDER COUNTRY LABEL INVESTIGATION")

print("Unique Order Countries:",
      df["Order Country"].nunique())

print("\nActual country labels:")

print(
    df["Order Country"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nOrder Zipcode missingness by actual country:")

country_report = (
    df.assign(
        Zipcode_Missing=df["Order Zipcode"].isna()
    )
    .groupby("Order Country", dropna=False)
    .agg(
        Total_Records=("Order Zipcode", "size"),
        Missing_Zipcodes=("Zipcode_Missing", "sum")
    )
)

country_report["Missing_Percentage"] = (
    country_report["Missing_Zipcodes"]
    / country_report["Total_Records"] * 100
)

print(
    country_report.sort_values(
        "Missing_Zipcodes",
        ascending=False
    ).to_string()
)

print("\nOrder Zipcode missingness by Order Region:")

region_report = (
    df.assign(
        Zipcode_Missing=df["Order Zipcode"].isna()
    )
    .groupby("Order Region", dropna=False)
    .agg(
        Total_Records=("Order Zipcode", "size"),
        Missing_Zipcodes=("Zipcode_Missing", "sum")
    )
)

region_report["Missing_Percentage"] = (
    region_report["Missing_Zipcodes"]
    / region_report["Total_Records"] * 100
)

print(region_report.to_string())

# =====================================================
# 2. CUSTOMER ZIPCODE RECOVERABILITY
# =====================================================

print("\n[2] CUSTOMER ZIPCODE RECOVERABILITY")

missing_zip = df["Customer Zipcode"].isna()

missing_zip_rows = df.loc[
    missing_zip,
    ["Customer Id", "Customer Zipcode"]
].copy()

# Build a mapping of each customer to their known zipcodes.
known_zip = df.loc[
    df["Customer Zipcode"].notna(),
    ["Customer Id", "Customer Zipcode"]
].drop_duplicates()

zipcode_mapping = (
    known_zip.groupby("Customer Id")["Customer Zipcode"]
    .agg(["nunique", "first"])
)

missing_zip_ids = missing_zip_rows["Customer Id"]

zip_recovery = missing_zip_ids.map(
    zipcode_mapping["nunique"]
)

zip_recoverable = zip_recovery.eq(1)
zip_ambiguous = zip_recovery.gt(1)
zip_unavailable = zip_recovery.isna()

print("Missing Customer Zipcode rows:", int(missing_zip.sum()))
print("Recoverable from one unique customer zipcode:",
      int(zip_recoverable.sum()))
print("Ambiguous customer zipcode:",
      int(zip_ambiguous.sum()))
print("No known customer zipcode:",
      int(zip_unavailable.sum()))

# =====================================================
# 3. CUSTOMER LAST NAME RECOVERABILITY
# =====================================================

print("\n[3] CUSTOMER LAST NAME RECOVERABILITY")

missing_lname = df["Customer Lname"].isna()

missing_lname_rows = df.loc[
    missing_lname,
    ["Customer Id", "Customer Lname"]
].copy()

known_lname = df.loc[
    df["Customer Lname"].notna(),
    ["Customer Id", "Customer Lname"]
].drop_duplicates()

lname_mapping = (
    known_lname.groupby("Customer Id")["Customer Lname"]
    .agg(["nunique", "first"])
)

missing_lname_ids = missing_lname_rows["Customer Id"]

lname_recovery = missing_lname_ids.map(
    lname_mapping["nunique"]
)

lname_recoverable = lname_recovery.eq(1)
lname_ambiguous = lname_recovery.gt(1)
lname_unavailable = lname_recovery.isna()

print("Missing Customer Lname rows:", int(missing_lname.sum()))
print("Recoverable from one unique customer last name:",
      int(lname_recoverable.sum()))
print("Ambiguous customer last name:",
      int(lname_ambiguous.sum()))
print("No known customer last name:",
      int(lname_unavailable.sum()))

# =====================================================
# 4. CUSTOMER ID CONSISTENCY
# =====================================================

print("\n[4] CUSTOMER ID CONSISTENCY")

customer_id_comparison = (
    df.groupby("Customer Id")
    .agg(
        Order_Customer_ID_Count=(
            "Order Customer Id",
            "nunique"
        ),
        Customer_Country_Count=(
            "Customer Country",
            "nunique"
        ),
        Customer_State_Count=(
            "Customer State",
            "nunique"
        ),
        Customer_City_Count=(
            "Customer City",
            "nunique"
        )
    )
)

for column in customer_id_comparison.columns:
    print(
        column,
        "groups with multiple values:",
        int((customer_id_comparison[column] > 1).sum())
    )

# =====================================================
# 5. RECOVERABILITY SUMMARY
# =====================================================

print("\n[5] FINAL RECOVERABILITY SUMMARY")

summary = pd.DataFrame({
    "Field": [
        "Customer Zipcode",
        "Customer Lname"
    ],
    "Missing_Rows": [
        int(missing_zip.sum()),
        int(missing_lname.sum())
    ],
    "Uniquely_Recoverable": [
        int(zip_recoverable.sum()),
        int(lname_recoverable.sum())
    ],
    "Ambiguous": [
        int(zip_ambiguous.sum()),
        int(lname_ambiguous.sum())
    ],
    "Unavailable": [
        int(zip_unavailable.sum()),
        int(lname_unavailable.sum())
    ]
})

print(summary.to_string(index=False))

output_file = os.path.join(
    report_folder,
    "dataco_missing_value_recoverability.csv"
)

summary.to_csv(output_file, index=False)

print("\nSummary saved:")
print(output_file)

print("\nNo original values were modified.")
print("=" * 75)

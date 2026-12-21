
import os
import pandas as pd

# =====================================================
# NEXUS 360 - DATACO MISSING VALUE INVESTIGATION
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
print("DATACO - MISSING VALUE INVESTIGATION")
print("=" * 75)

# =====================================================
# 1. PRODUCT DESCRIPTION
# =====================================================

print("\n[1] PRODUCT DESCRIPTION INVESTIGATION")

print("Total records:", len(df))
print("Missing:", int(df["Product Description"].isna().sum()))
print("Non-missing:", int(df["Product Description"].notna().sum()))
print("Unique non-missing values:",
      df["Product Description"].nunique(dropna=True))

print(
    "Entirely empty:",
    bool(df["Product Description"].isna().all())
)

# =====================================================
# 2. ORDER ZIPCODE
# =====================================================

print("\n[2] ORDER ZIPCODE INVESTIGATION")

order_zip_missing = df["Order Zipcode"].isna()

print("Missing Order Zipcode:", int(order_zip_missing.sum()))
print("Available Order Zipcode:", int((~order_zip_missing).sum()))

print("\nMissing Order Zipcode by Order Country:")

order_country_report = (
    df.assign(Missing_Order_Zipcode=order_zip_missing)
    .groupby("Order Country", dropna=False)
    .agg(
        Total_Records=("Order Zipcode", "size"),
        Missing_Zipcodes=("Missing_Order_Zipcode", "sum")
    )
)

order_country_report["Missing_Percentage"] = (
    order_country_report["Missing_Zipcodes"]
    / order_country_report["Total_Records"] * 100
)

print(
    order_country_report.sort_values(
        "Missing_Zipcodes", ascending=False
    ).head(20).to_string()
)

print("\nMissing Order Zipcode by Order Region:")

order_region_report = (
    df.assign(Missing_Order_Zipcode=order_zip_missing)
    .groupby("Order Region", dropna=False)
    .agg(
        Total_Records=("Order Zipcode", "size"),
        Missing_Zipcodes=("Missing_Order_Zipcode", "sum")
    )
)

order_region_report["Missing_Percentage"] = (
    order_region_report["Missing_Zipcodes"]
    / order_region_report["Total_Records"] * 100
)

print(
    order_region_report.sort_values(
        "Missing_Zipcodes", ascending=False
    ).to_string()
)

print("\nOrder Zipcode missingness by country type:")

us_mask = df["Order Country"].astype("string").str.strip().eq(
    "United States"
)

print("United States records:", int(us_mask.sum()))
print(
    "US missing Order Zipcodes:",
    int(order_zip_missing[us_mask].sum())
)
print(
    "Non-US records:",
    int((~us_mask).sum())
)
print(
    "Non-US missing Order Zipcodes:",
    int(order_zip_missing[~us_mask].sum())
)

# =====================================================
# 3. CUSTOMER ZIPCODE
# =====================================================

print("\n[3] CUSTOMER ZIPCODE INVESTIGATION")

customer_zip_missing = df["Customer Zipcode"].isna()

print("Missing Customer Zipcode:",
      int(customer_zip_missing.sum()))

print("Available Customer Zipcode:",
      int((~customer_zip_missing).sum()))

customer_zip_columns = [
    "Customer Country",
    "Customer State",
    "Customer City",
    "Customer Id",
    "Order Customer Id",
    "Order Country",
    "Order State"
]

print("\nLocation-field completeness for missing Customer Zipcode:")

for column in customer_zip_columns:

    if column in df.columns:
        print(
            column,
            "| Non-missing:",
            int(df.loc[customer_zip_missing, column].notna().sum()),
            "| Missing:",
            int(df.loc[customer_zip_missing, column].isna().sum())
        )

print("\nMissing Customer Zipcode by Customer Country:")

print(
    df.loc[customer_zip_missing, "Customer Country"]
    .value_counts(dropna=False)
    .to_string()
)

# =====================================================
# 4. CUSTOMER LAST NAME
# =====================================================

print("\n[4] CUSTOMER LAST NAME INVESTIGATION")

lname_missing = df["Customer Lname"].isna()

print("Missing Customer Lname:", int(lname_missing.sum()))
print("Available Customer Lname:", int((~lname_missing).sum()))

customer_fields = [
    "Customer Id",
    "Order Customer Id",
    "Customer Fname",
    "Customer City",
    "Customer State",
    "Customer Country",
    "Customer Segment"
]

print("\nOther customer-field completeness for missing last names:")

for column in customer_fields:

    if column in df.columns:
        print(
            column,
            "| Non-missing:",
            int(df.loc[lname_missing, column].notna().sum()),
            "| Missing:",
            int(df.loc[lname_missing, column].isna().sum())
        )

print("\nMissing Customer Lname by Customer Country:")

print(
    df.loc[lname_missing, "Customer Country"]
    .value_counts(dropna=False)
    .to_string()
)

# =====================================================
# 5. MISSING VALUE SUMMARY
# =====================================================

print("\n[5] FINAL INVESTIGATION SUMMARY")

summary = pd.DataFrame({
    "Column": [
        "Product Description",
        "Order Zipcode",
        "Customer Lname",
        "Customer Zipcode"
    ],
    "Missing_Count": [
        int(df["Product Description"].isna().sum()),
        int(df["Order Zipcode"].isna().sum()),
        int(df["Customer Lname"].isna().sum()),
        int(df["Customer Zipcode"].isna().sum())
    ],
    "Total_Records": [len(df)] * 4
})

summary["Missing_Percentage"] = (
    summary["Missing_Count"]
    / summary["Total_Records"] * 100
)

print(summary.to_string(index=False))

output_file = os.path.join(
    report_folder,
    "dataco_missing_value_investigation_summary.csv"
)

summary.to_csv(output_file, index=False)

print("\nInvestigation summary saved:")
print(output_file)

print("\nNo original values were modified.")
print("=" * 75)

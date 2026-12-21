
import os
import pandas as pd

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "dataco_final_cleaned.csv"
)

OUTPUT_FOLDER = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Supply_Chain_Advanced_Analysis"
)

print("=" * 95)
print("NEXUS 360 - MARKET AND REGION RELATIONSHIP VALIDATION")
print("=" * 95)

df = pd.read_csv(INPUT_FILE)

# One row per order, preserving geographic identity
order_geo = (
    df.groupby("Order Id", as_index=False)
    .agg(
        Market=("Market", "first"),
        Order_Region=("Order Region", "first"),
        Order_Country=("Order Country", "first")
    )
)

# Validate market-region combinations
market_region = (
    order_geo.groupby(
        ["Market", "Order_Region"],
        as_index=False
    )
    .agg(
        Unique_Orders=("Order Id", "count"),
        Unique_Countries=("Order_Country", "nunique")
    )
)

# Validate regions belonging to multiple markets
region_market_counts = (
    market_region.groupby("Order_Region")
    .agg(
        Market_Count=("Market", "nunique"),
        Markets=("Market", lambda x: " | ".join(sorted(x)))
    )
    .reset_index()
)

# Validate markets containing multiple regions
market_region_counts = (
    market_region.groupby("Market")
    .agg(
        Region_Count=("Order_Region", "nunique")
    )
    .reset_index()
)

print("\n[1] GEOGRAPHICAL COUNTS")
print("Unique orders:", len(order_geo))
print("Markets:", order_geo["Market"].nunique())
print("Regions:", order_geo["Order_Region"].nunique())
print("Market-region combinations:", len(market_region))

print("\n[2] MARKET-REGION COMBINATIONS")
print(market_region.to_string(index=False))

print("\n[3] REGIONS ASSOCIATED WITH MULTIPLE MARKETS")
print(
    region_market_counts[
        region_market_counts["Market_Count"] > 1
    ].to_string(index=False)
)

print("\n[4] REGION COUNT BY MARKET")
print(market_region_counts.to_string(index=False))

print("\n[5] VALIDATION")
print(
    "Market-region order reconciliation:",
    "PASS" if market_region["Unique_Orders"].sum() == len(order_geo)
    else "FAIL"
)

print(
    "Market-region combination count:",
    len(market_region)
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

market_region.to_csv(
    os.path.join(
        OUTPUT_FOLDER,
        "dataco_market_region_relationship_validation.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

region_market_counts.to_csv(
    os.path.join(
        OUTPUT_FOLDER,
        "dataco_region_market_membership_validation.csv"
    ),
    index=False,
    encoding="utf-8-sig"
)

print("\nReports exported: 2")
print("Final validation completed.")
print("=" * 95)

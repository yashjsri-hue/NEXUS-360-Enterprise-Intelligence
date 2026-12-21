
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360 - MARKET AND REGIONAL SUPPLY CHAIN PERFORMANCE
# STEP 3.3.3.3
# ============================================================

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

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("=" * 110)
print("NEXUS 360 - MARKET AND REGIONAL SUPPLY CHAIN PERFORMANCE")
print("STEP 3.3.3.3")
print("=" * 110)

# ------------------------------------------------------------
# 1. INPUT VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

df = pd.read_csv(INPUT_FILE)

print("Input file:", os.path.basename(INPUT_FILE))
print("Rows:", len(df))
print("Columns:", len(df.columns))

required_columns = [
    "Order Id",
    "Order Item Total",
    "Order Item Quantity",
    "Market",
    "Order Region",
    "Order Country",
    "Order City",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing: {missing_columns}"
    )

print("Required columns: PASS")

# ------------------------------------------------------------
# 2. DATA PREPARATION
# ------------------------------------------------------------

print("\n[2] DATA PREPARATION")

df["Order Id"] = (
    df["Order Id"].astype("string").str.strip()
)

geographic_columns = [
    "Market",
    "Order Region",
    "Order Country",
    "Order City"
]

for col in geographic_columns:
    df[col] = (
        df[col].astype("string").str.strip()
    )

numeric_columns = [
    "Order Item Total",
    "Order Item Quantity",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

if df["Order Id"].isna().any() or df["Order Id"].eq("").any():
    raise ValueError("Missing Order Id detected.")

if df[geographic_columns].isna().any().any():
    raise ValueError("Missing geographical values detected.")

if df[numeric_columns].isna().any().any():
    raise ValueError("Missing or invalid numeric values detected.")

print("Missing Order IDs:", df["Order Id"].isna().sum())

for col in geographic_columns:
    print(
        f"Unique {col}:",
        df[col].nunique()
    )

print("Missing numeric values:", df[numeric_columns].isna().sum().sum())

# ------------------------------------------------------------
# 3. ORDER-LEVEL GEOGRAPHICAL CONSISTENCY
# ------------------------------------------------------------

print("\n[3] ORDER-LEVEL GEOGRAPHICAL CONSISTENCY")

consistency_columns = [
    "Market",
    "Order Region",
    "Order Country",
    "Order City",
    "Delivery Status",
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

consistency_results = []

for col in consistency_columns:

    unique_counts = (
        df.groupby("Order Id")[col]
        .nunique(dropna=False)
    )

    inconsistent_orders = int(
        (unique_counts > 1).sum()
    )

    consistency_results.append({
        "Field": col,
        "Inconsistent_Orders": inconsistent_orders,
        "Status": (
            "PASS" if inconsistent_orders == 0 else "REVIEW"
        )
    })

consistency_report = pd.DataFrame(
    consistency_results
)

print(consistency_report.to_string(index=False))

if (consistency_report["Inconsistent_Orders"] > 0).any():
    raise ValueError(
        "Order-level geographical or delivery inconsistency detected. "
        "Investigate before aggregation."
    )

# ------------------------------------------------------------
# 4. ORDER-LEVEL AGGREGATION
# ------------------------------------------------------------

print("\n[4] ORDER-LEVEL AGGREGATION")

order_level = (
    df.groupby("Order Id", as_index=False)
    .agg(
        Order_Revenue=("Order Item Total", "sum"),
        Total_Units=("Order Item Quantity", "sum"),
        Order_Item_Count=("Order Id", "size"),
        Market=("Market", "first"),
        Order_Region=("Order Region", "first"),
        Order_Country=("Order Country", "first"),
        Order_City=("Order City", "first"),
        Delivery_Status=("Delivery Status", "first"),
        Actual_Shipping_Days=("Days for shipping (real)", "first"),
        Scheduled_Shipping_Days=("Days for shipment (scheduled)", "first")
    )
)

order_level["Shipping_Delay_Days"] = (
    order_level["Actual_Shipping_Days"]
    - order_level["Scheduled_Shipping_Days"]
)

order_level["Is_Late"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("late delivery")
)

order_level["Is_Advance"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("advance shipping")
)

order_level["Is_On_Time"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("shipping on time")
)

order_level["Is_Canceled"] = (
    order_level["Delivery_Status"]
    .str.casefold()
    .eq("shipping canceled")
)

print("Unique orders:", len(order_level))
print("Markets:", order_level["Market"].nunique())
print("Regions:", order_level["Order_Region"].nunique())
print("Countries:", order_level["Order_Country"].nunique())
print("Cities:", order_level["Order_City"].nunique())

# ------------------------------------------------------------
# 5. MARKET-LEVEL PERFORMANCE
# ------------------------------------------------------------

print("\n[5] MARKET-LEVEL PERFORMANCE")

market_summary = (
    order_level.groupby("Market", as_index=False)
    .agg(
        Total_Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Order_Revenue=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Shipping_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean"),
        Late_Orders=("Is_Late", "sum"),
        Advance_Orders=("Is_Advance", "sum"),
        On_Time_Orders=("Is_On_Time", "sum"),
        Canceled_Orders=("Is_Canceled", "sum"),
        Unique_Regions=("Order_Region", "nunique"),
        Unique_Countries=("Order_Country", "nunique")
    )
)

total_orders = len(order_level)
total_revenue = order_level["Order_Revenue"].sum()

market_summary["Order_Share_Percent"] = (
    market_summary["Total_Orders"] / total_orders * 100
)

market_summary["Revenue_Share_Percent"] = (
    market_summary["Order_Revenue"] / total_revenue * 100
)

for label, col in [
    ("Late", "Late_Orders"),
    ("Advance", "Advance_Orders"),
    ("On_Time", "On_Time_Orders"),
    ("Canceled", "Canceled_Orders")
]:
    market_summary[f"{label}_Rate_Percent"] = (
        market_summary[col]
        / market_summary["Total_Orders"] * 100
    )

market_summary = market_summary.sort_values(
    "Order_Revenue", ascending=False
).reset_index(drop=True)

print(market_summary.to_string(index=False))

# ------------------------------------------------------------
# 6. REGIONAL PERFORMANCE
# ------------------------------------------------------------

print("\n[6] REGIONAL PERFORMANCE")

regional_summary = (
    order_level.groupby("Order_Region", as_index=False)
    .agg(
        Total_Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Order_Revenue=("Order_Revenue", "mean"),
        Average_Actual_Shipping_Days=("Actual_Shipping_Days", "mean"),
        Average_Scheduled_Shipping_Days=("Scheduled_Shipping_Days", "mean"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean"),
        Late_Orders=("Is_Late", "sum"),
        Advance_Orders=("Is_Advance", "sum"),
        On_Time_Orders=("Is_On_Time", "sum"),
        Canceled_Orders=("Is_Canceled", "sum"),
        Unique_Countries=("Order_Country", "nunique"),
        Unique_Cities=("Order_City", "nunique"),
        Unique_Markets=("Market", "nunique")
    )
)

regional_summary["Order_Share_Percent"] = (
    regional_summary["Total_Orders"] / total_orders * 100
)

regional_summary["Revenue_Share_Percent"] = (
    regional_summary["Order_Revenue"] / total_revenue * 100
)

for label, col in [
    ("Late", "Late_Orders"),
    ("Advance", "Advance_Orders"),
    ("On_Time", "On_Time_Orders"),
    ("Canceled", "Canceled_Orders")
]:
    regional_summary[f"{label}_Rate_Percent"] = (
        regional_summary[col]
        / regional_summary["Total_Orders"] * 100
    )

regional_summary = regional_summary.sort_values(
    "Order_Revenue", ascending=False
).reset_index(drop=True)

print(regional_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. MARKET AND REGION COMPARISON
# ------------------------------------------------------------

print("\n[7] MARKET AND REGION COMPARISON")

market_region_summary = (
    order_level.groupby(
        ["Market", "Order_Region"],
        as_index=False
    )
    .agg(
        Total_Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean"),
        Late_Orders=("Is_Late", "sum"),
        Canceled_Orders=("Is_Canceled", "sum")
    )
)

market_region_summary["Late_Rate_Percent"] = (
    market_region_summary["Late_Orders"]
    / market_region_summary["Total_Orders"] * 100
)

market_region_summary["Canceled_Rate_Percent"] = (
    market_region_summary["Canceled_Orders"]
    / market_region_summary["Total_Orders"] * 100
)

market_region_summary["Revenue_Share_Percent"] = (
    market_region_summary["Order_Revenue"]
    / total_revenue * 100
)

market_region_summary = market_region_summary.sort_values(
    "Order_Revenue", ascending=False
).reset_index(drop=True)

print(market_region_summary.to_string(index=False))

# ------------------------------------------------------------
# 8. COUNTRY-LEVEL PERFORMANCE
# ------------------------------------------------------------

print("\n[8] COUNTRY-LEVEL PERFORMANCE")

country_summary = (
    order_level.groupby("Order_Country", as_index=False)
    .agg(
        Total_Orders=("Order Id", "count"),
        Order_Revenue=("Order_Revenue", "sum"),
        Total_Units=("Total_Units", "sum"),
        Average_Order_Revenue=("Order_Revenue", "mean"),
        Average_Shipping_Delay_Days=("Shipping_Delay_Days", "mean"),
        Late_Orders=("Is_Late", "sum"),
        Canceled_Orders=("Is_Canceled", "sum")
    )
)

country_summary["Late_Rate_Percent"] = (
    country_summary["Late_Orders"]
    / country_summary["Total_Orders"] * 100
)

country_summary["Canceled_Rate_Percent"] = (
    country_summary["Canceled_Orders"]
    / country_summary["Total_Orders"] * 100
)

country_summary["Revenue_Share_Percent"] = (
    country_summary["Order_Revenue"]
    / total_revenue * 100
)

country_summary = country_summary.sort_values(
    "Order_Revenue", ascending=False
).reset_index(drop=True)

print("\nTop 10 countries by order-item revenue:")
print(country_summary.head(10).to_string(index=False))

print("\nBottom 10 countries by order-item revenue:")
print(country_summary.tail(10).to_string(index=False))

# ------------------------------------------------------------
# 9. HIGH-RISK GEOGRAPHICAL REGIONS
# ------------------------------------------------------------

print("\n[9] HIGH-RISK GEOGRAPHICAL REGIONS")

high_risk_regions = regional_summary[
    regional_summary["Total_Orders"] >= 100
].copy()

high_risk_regions = high_risk_regions.sort_values(
    ["Late_Rate_Percent", "Canceled_Rate_Percent"],
    ascending=False
).reset_index(drop=True)

print(
    "Regions with at least 100 orders:",
    len(high_risk_regions)
)

print(high_risk_regions.to_string(index=False))

# ------------------------------------------------------------
# 10. RECONCILIATION VALIDATION
# ------------------------------------------------------------

print("\n[10] RECONCILIATION VALIDATION")

market_orders = market_summary["Total_Orders"].sum()
region_orders = regional_summary["Total_Orders"].sum()
country_orders = country_summary["Total_Orders"].sum()

market_revenue = market_summary["Order_Revenue"].sum()
region_revenue = regional_summary["Order_Revenue"].sum()
country_revenue = country_summary["Order_Revenue"].sum()

source_revenue = df["Order Item Total"].sum()

print("Unique orders:", total_orders)
print("Market order total:", market_orders)
print("Region order total:", region_orders)
print("Country order total:", country_orders)

print("Source revenue:", f"{source_revenue:,.2f}")
print("Market revenue:", f"{market_revenue:,.2f}")
print("Region revenue:", f"{region_revenue:,.2f}")
print("Country revenue:", f"{country_revenue:,.2f}")

if not (
    market_orders == total_orders
    and region_orders == total_orders
    and country_orders == total_orders
):
    raise ValueError("Geographical order-count reconciliation failed.")

for value in [
    market_revenue,
    region_revenue,
    country_revenue
]:
    if not np.isclose(
        source_revenue,
        value,
        atol=0.01,
        rtol=0
    ):
        raise ValueError("Geographical revenue reconciliation failed.")

print("Market order reconciliation: PASS")
print("Region order reconciliation: PASS")
print("Country order reconciliation: PASS")
print("Revenue reconciliation: PASS")

# ------------------------------------------------------------
# 11. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[11] BUSINESS OBSERVATIONS")

top_market = market_summary.iloc[0]
highest_late_region = high_risk_regions.iloc[0]
top_country = country_summary.iloc[0]

observations = [
    {
        "Observation_ID": "GEO-01",
        "Area": "Market performance",
        "Finding": (
            f"{top_market['Market']} is the highest-revenue market "
            f"with {top_market['Order_Revenue']:,.2f} order-item revenue."
        ),
        "Business_Interpretation": (
            "This market represents the largest revenue contribution "
            "among the observed markets."
        )
    },
    {
        "Observation_ID": "GEO-02",
        "Area": "Regional delivery risk",
        "Finding": (
            f"{highest_late_region['Order_Region']} has the highest "
            f"late-delivery rate among regions with at least 100 orders: "
            f"{highest_late_region['Late_Rate_Percent']:.2f}%."
        ),
        "Business_Interpretation": (
            "This region warrants further investigation into delivery operations."
        )
    },
    {
        "Observation_ID": "GEO-03",
        "Area": "Country performance",
        "Finding": (
            f"{top_country['Order_Country']} has the highest "
            f"order-item revenue: {top_country['Order_Revenue']:,.2f}."
        ),
        "Business_Interpretation": (
            "This country is the leading revenue contributor in this dataset."
        )
    },
    {
        "Observation_ID": "GEO-04",
        "Area": "Geographical coverage",
        "Finding": (
            f"The dataset covers {order_level['Market'].nunique()} markets, "
            f"{order_level['Order_Region'].nunique()} regions, "
            f"{order_level['Order_Country'].nunique()} countries and "
            f"{order_level['Order_City'].nunique()} cities."
        ),
        "Business_Interpretation": (
            "Geographical segmentation supports location-specific performance monitoring."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 12. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[12] REPORT EXPORT")

outputs = {
    "dataco_market_performance.csv": market_summary,
    "dataco_regional_performance.csv": regional_summary,
    "dataco_market_region_comparison.csv": market_region_summary,
    "dataco_country_performance.csv": country_summary,
    "dataco_high_risk_regional_performance.csv": high_risk_regions,
    "dataco_geographical_consistency_validation.csv": consistency_report,
    "dataco_geographical_business_observations.csv": observations_df
}

for filename, data in outputs.items():

    output_path = os.path.join(
        OUTPUT_FOLDER, filename
    )

    data.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("Exported:", filename)

# ------------------------------------------------------------
# 13. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[13] FINAL VALIDATION")

for filename in outputs:

    path = os.path.join(
        OUTPUT_FOLDER, filename
    )

    check = pd.read_csv(path)

    if check.empty:
        raise ValueError(
            f"Empty report: {filename}"
        )

    print(
        filename,
        "| Rows:", len(check),
        "| Columns:", len(check.columns),
        "| PASS"
    )

if len(order_level) != 65752:
    raise ValueError("Unexpected unique order count.")

if len(observations_df) != 4:
    raise ValueError("Business observation count mismatch.")

print("\n" + "=" * 110)
print("MARKET AND REGIONAL SUPPLY CHAIN PERFORMANCE COMPLETED")
print("=" * 110)

print("Source transaction rows:", len(df))
print("Unique orders:", len(order_level))
print("Markets analyzed:", len(market_summary))
print("Regions analyzed:", len(regional_summary))
print("Countries analyzed:", len(country_summary))
print("Market-region combinations:", len(market_region_summary))
print("High-risk regions reviewed:", len(high_risk_regions))
print("Reports generated:", len(outputs))
print("Order-count reconciliation: PASS")
print("Revenue reconciliation: PASS")
print("Source dataset modified: NO")
print("Final validation: PASS")

print("=" * 110)

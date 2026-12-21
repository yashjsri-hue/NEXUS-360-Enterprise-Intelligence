
import pandas as pd
import numpy as np
import os

BASE = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Working_Files",
    "dataco_duplicate_treated.csv"
)

REPORT_DIR = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(REPORT_DIR, exist_ok=True)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

discount = pd.to_numeric(
    df["Order Item Discount"], errors="coerce"
)

price = pd.to_numeric(
    df["Order Item Product Price"], errors="coerce"
)

rate = pd.to_numeric(
    df["Order Item Discount Rate"], errors="coerce"
)

total = pd.to_numeric(
    df["Order Item Total"], errors="coerce"
)

sales = pd.to_numeric(
    df["Sales"], errors="coerce"
)

# Identify suspicious records
mask = discount > price

anomalies = df.loc[
    mask,
    [
        "Order Item Id",
        "Order Id",
        "Order Item Discount",
        "Order Item Discount Rate",
        "Order Item Product Price",
        "Order Item Quantity",
        "Order Item Total",
        "Sales"
    ]
].copy()

anomalies["Discount_Excess"] = (
    discount[mask] - price[mask]
)

anomalies["Calculated_Discount"] = (
    price[mask] * rate[mask]
)

anomalies["Discount_Rate_Difference"] = (
    discount[mask] - price[mask] * rate[mask]
)

print("=" * 75)
print("DATACO - DISCOUNT ANOMALY INVESTIGATION")
print("=" * 75)

print("\n[1] ANOMALY SUMMARY")

print("Total records:", len(df))
print("Discount greater than product price:", len(anomalies))

print(
    "Percentage:",
    round(len(anomalies) / len(df) * 100, 4)
)

print("\n[2] DISCOUNT EXCESS PROFILE")

print(anomalies["Discount_Excess"].describe())

print("\n[3] DISCOUNT RATE DISTRIBUTION")

print(
    anomalies["Order Item Discount Rate"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\n[4] QUANTITY DISTRIBUTION")

print(
    anomalies["Order Item Quantity"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\n[5] COMPARISON WITH SALES AND ITEM TOTAL")

comparison = anomalies[
    [
        "Order Item Discount",
        "Order Item Product Price",
        "Order Item Total",
        "Sales",
        "Discount_Excess"
    ]
]

print(comparison.describe().to_string())

print("\n[6] SAMPLE ANOMALOUS RECORDS")

print(
    anomalies.head(20).to_string(index=False)
)

# Save detailed anomaly report
OUTPUT_FILE = os.path.join(
    REPORT_DIR,
    "dataco_discount_anomaly_records.csv"
)

anomalies.to_csv(
    OUTPUT_FILE,
    index=False
)


print("\n[6] QUANTITY AND DISCOUNT RELATIONSHIP")

anomalies["Expected_Discount_Per_Unit"] = (
    anomalies["Order Item Product Price"]
    * anomalies["Order Item Discount Rate"]
)

anomalies["Expected_Discount_For_Quantity"] = (
    anomalies["Expected_Discount_Per_Unit"]
    * anomalies["Order Item Quantity"]
)

print(
    anomalies[
        [
            "Order Item Discount",
            "Order Item Product Price",
            "Order Item Quantity",
            "Order Item Discount Rate",
            "Expected_Discount_Per_Unit",
            "Expected_Discount_For_Quantity"
        ]
    ].head(20).to_string(index=False)
)

print(
    "\nDiscount matching quantity-based calculation:",
    (
        anomalies["Order Item Discount"]
        - anomalies["Expected_Discount_For_Quantity"]
    ).abs().le(0.05).sum()
)

print(
    "Discount matching per-unit calculation:",
    (
        anomalies["Order Item Discount"]
        - anomalies["Expected_Discount_Per_Unit"]
    ).abs().le(0.05).sum()
)

# Save detailed anomaly report

print("\nReport saved:")
print(OUTPUT_FILE)

print("\nNo values modified.")
print("No records removed.")

print("=" * 75)

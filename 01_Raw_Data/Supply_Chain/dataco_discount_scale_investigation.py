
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

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

print("=" * 75)
print("DATACO - DISCOUNT SCALE INVESTIGATION")
print("=" * 75)

# --------------------------------------------------
# 1. BASIC DISTRIBUTION
# --------------------------------------------------

columns = [
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Product Price"
]

for column in columns:

    if column not in df.columns:
        print("\nMissing column:", column)
        continue

    values = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    print("\n" + "-" * 65)
    print("COLUMN:", column)

    print("Missing:", values.isna().sum())
    print("Unique:", values.nunique())
    print("Minimum:", values.min())
    print("Maximum:", values.max())
    print("Mean:", values.mean())
    print("Median:", values.median())

    print("\nPercentiles:")
    print(
        values.quantile(
            [0, 0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99, 1]
        ).to_string()
    )

    print("\nMost frequent values:")
    print(
        values.value_counts().head(15).to_string()
    )

# --------------------------------------------------
# 2. DISCOUNT RATE RANGE
# --------------------------------------------------

discount_rate = pd.to_numeric(
    df["Order Item Discount Rate"],
    errors="coerce"
)

print("\n[2] DISCOUNT RATE VALIDATION")

print("Below 0:", (discount_rate < 0).sum())
print("Between 0 and 1:", (
    (discount_rate >= 0) & (discount_rate <= 1)
).sum())
print("Above 1:", (discount_rate > 1).sum())

# --------------------------------------------------
# 3. MONETARY DISCOUNT RANGE
# --------------------------------------------------

discount_amount = pd.to_numeric(
    df["Order Item Discount"],
    errors="coerce"
)

product_price = pd.to_numeric(
    df["Order Item Product Price"],
    errors="coerce"
)

print("\n[3] MONETARY DISCOUNT INVESTIGATION")

print("Negative discount:", (discount_amount < 0).sum())
print("Zero discount:", (discount_amount == 0).sum())
print("Discount greater than product price:", (
    discount_amount > product_price
).sum())

# --------------------------------------------------
# 4. DISCOUNT RATE AND AMOUNT RELATIONSHIP
# --------------------------------------------------

expected_discount = (
    product_price * discount_rate
)

difference = (
    discount_amount - expected_discount
).abs()

print("\n[4] DISCOUNT RELATIONSHIP")

print(
    "Average absolute difference:",
    difference.mean()
)

print(
    "Median absolute difference:",
    difference.median()
)

print(
    "Exact matches:",
    (difference < 0.01).sum()
)

print(
    "Differences within 0.05:",
    (difference <= 0.05).sum()
)

print(
    "Differences greater than 0.05:",
    (difference > 0.05).sum()
)

# --------------------------------------------------
# 5. SAMPLE ROWS FOR MANUAL INSPECTION
# --------------------------------------------------

sample = df[
    [
        "Order Item Discount",
        "Order Item Discount Rate",
        "Order Item Product Price"
    ]
].copy()

print("\n[5] SAMPLE DISCOUNT RECORDS")

print(
    sample.sample(
        n=min(15, len(sample)),
        random_state=42
    ).to_string(index=False)
)

print("\nNo data modified.")
print("No records removed.")
print("=" * 75)

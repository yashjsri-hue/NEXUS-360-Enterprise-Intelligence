
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_categorical_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

print("=" * 90)
print("NEXUS 360 - DATACO CROSS-FIELD CONSISTENCY INVESTIGATION")
print("=" * 90)

print("\n[1] DATASET OVERVIEW")
print("Records:", len(df))
print("Columns:", len(df.columns))

results = []


# ---------------------------------------------------------
# FUNCTION 1: NUMERIC RELATIONSHIP INVESTIGATION
# ---------------------------------------------------------

def compare_formula(name, actual, expected, tolerance=0.01):

    actual = pd.to_numeric(actual, errors="coerce")
    expected = pd.to_numeric(expected, errors="coerce")

    valid = actual.notna() & expected.notna()

    differences = (actual[valid] - expected[valid]).abs()

    matches = differences <= tolerance

    results.append({
        "Test": name,
        "Comparable_Records": int(valid.sum()),
        "Matching_Records": int(matches.sum()),
        "Mismatching_Records": int((~matches).sum()),
        "Match_Percentage": round(
            matches.mean() * 100, 4
        ) if len(matches) else np.nan,
        "Mean_Absolute_Difference": round(
            differences.mean(), 6
        ) if len(differences) else np.nan,
        "Maximum_Absolute_Difference": round(
            differences.max(), 6
        ) if len(differences) else np.nan
    })

    print(f"\n{name}")
    print("Comparable records:", int(valid.sum()))
    print("Matching records:", int(matches.sum()))
    print("Mismatching records:", int((~matches).sum()))

    if len(matches):
        print("Match percentage:", round(matches.mean() * 100, 4), "%")


# ---------------------------------------------------------
# 2. DISCOUNT AND SALES RELATIONSHIPS
# ---------------------------------------------------------

print("\n[2] DISCOUNT AND SALES RELATIONSHIPS")

price = pd.to_numeric(
    df["Order Item Product Price"], errors="coerce"
)

quantity = pd.to_numeric(
    df["Order Item Quantity"], errors="coerce"
)

discount = pd.to_numeric(
    df["Order Item Discount"], errors="coerce"
)

discount_rate = pd.to_numeric(
    df["Order Item Discount Rate"], errors="coerce"
)

sales = pd.to_numeric(
    df["Sales"], errors="coerce"
)

item_total = pd.to_numeric(
    df["Order Item Total"], errors="coerce"
)

sales_customer = pd.to_numeric(
    df["Sales per customer"], errors="coerce"
)

# Candidate 1: quantity-based discount calculation.
compare_formula(
    "Discount vs Price x Discount Rate x Quantity",
    discount,
    price * discount_rate * quantity
)

# Candidate 2: gross item value less discount.
compare_formula(
    "Order Item Total vs Price x Quantity minus Discount",
    item_total,
    (price * quantity) - discount
)

# Candidate 3: Sales versus unit product price.
compare_formula(
    "Sales vs Order Item Product Price",
    sales,
    price
)

# Candidate 4: Sales versus gross item value.
compare_formula(
    "Sales vs Product Price x Quantity",
    sales,
    price * quantity
)

# Candidate 5: Sales per customer versus item total.
compare_formula(
    "Sales per Customer vs Order Item Total",
    sales_customer,
    item_total
)


# ---------------------------------------------------------
# 3. PROFITABILITY RELATIONSHIPS
# ---------------------------------------------------------

print("\n[3] PROFITABILITY RELATIONSHIPS")

benefit = pd.to_numeric(
    df["Benefit per order"], errors="coerce"
)

profit = pd.to_numeric(
    df["Order Profit Per Order"], errors="coerce"
)

profit_ratio = pd.to_numeric(
    df["Order Item Profit Ratio"], errors="coerce"
)

compare_formula(
    "Benefit per Order vs Order Profit Per Order",
    benefit,
    profit
)

# Investigate possible profit ratio denominators.
# These are hypotheses, not assumed business definitions.

denominators = {
    "Order Item Total": item_total,
    "Sales": sales,
    "Sales per Customer": sales_customer,
    "Product Price x Quantity": price * quantity
}

for label, denominator in denominators.items():

    expected_ratio = benefit.div(
        denominator.replace(0, np.nan)
    )

    compare_formula(
        "Profit Ratio vs Benefit divided by " + label,
        profit_ratio,
        expected_ratio,
        tolerance=0.0001
    )


# ---------------------------------------------------------
# 4. PRODUCT ID CONSISTENCY
# ---------------------------------------------------------

print("\n[4] PRODUCT ID CONSISTENCY")

product_checks = [
    "Product Name",
    "Category Name",
    "Department Name"
]

product_results = []

for col in product_checks:

    grouped = df.groupby(
        "Product Card Id"
    )[col].nunique(dropna=True)

    inconsistent = int((grouped > 1).sum())

    product_results.append({
        "Entity": "Product Card Id",
        "Related_Field": col,
        "Unique_Entity_Values": int(grouped.size),
        "Inconsistent_Entity_Groups": inconsistent
    })

    print(
        col,
        "| Product IDs with multiple values:",
        inconsistent
    )

pd.DataFrame(product_results).to_csv(
    REPORTS / "dataco_product_id_consistency.csv",
    index=False
)


# ---------------------------------------------------------
# 5. CUSTOMER ID CONSISTENCY
# ---------------------------------------------------------

print("\n[5] CUSTOMER ID CONSISTENCY")

customer_checks = [
    "Customer Country",
    "Customer State",
    "Customer City"
]

customer_results = []

for col in customer_checks:

    grouped = df.groupby(
        "Customer Id"
    )[col].nunique(dropna=True)

    inconsistent = int((grouped > 1).sum())

    customer_results.append({
        "Entity": "Customer Id",
        "Related_Field": col,
        "Unique_Entity_Values": int(grouped.size),
        "Inconsistent_Entity_Groups": inconsistent
    })

    print(
        col,
        "| Customer IDs with multiple values:",
        inconsistent
    )

pd.DataFrame(customer_results).to_csv(
    REPORTS / "dataco_customer_id_consistency.csv",
    index=False
)


# ---------------------------------------------------------
# 6. CUSTOMER ID CROSS-FIELD MATCH
# ---------------------------------------------------------

print("\n[6] CUSTOMER ID CROSS-FIELD MATCH")

customer_id = pd.to_numeric(
    df["Customer Id"], errors="coerce"
)

order_customer_id = pd.to_numeric(
    df["Order Customer Id"], errors="coerce"
)

valid_ids = customer_id.notna() & order_customer_id.notna()

id_matches = (
    customer_id[valid_ids] == order_customer_id[valid_ids]
)

print("Comparable records:", int(valid_ids.sum()))
print("Matching IDs:", int(id_matches.sum()))
print("Mismatching IDs:", int((~id_matches).sum()))


# ---------------------------------------------------------
# 7. ORDER ITEM ID AND ORDER ID STRUCTURE
# ---------------------------------------------------------

print("\n[7] ORDER ITEM AND ORDER STRUCTURE")

print(
    "Unique Order Item IDs:",
    df["Order Item Id"].nunique(dropna=True)
)

print(
    "Missing Order Item IDs:",
    int(df["Order Item Id"].isna().sum())
)

print(
    "Unique Order IDs:",
    df["Order Id"].nunique(dropna=True)
)

print(
    "Missing Order IDs:",
    int(df["Order Id"].isna().sum())
)

order_item_per_order = df.groupby(
    "Order Id"
)["Order Item Id"].nunique()

print(
    "Orders with more than one item:",
    int((order_item_per_order > 1).sum())
)


# ---------------------------------------------------------
# 8. EXPORT SUMMARY REPORTS
# ---------------------------------------------------------

print("\n[8] EXPORTING REPORTS")

pd.DataFrame(results).to_csv(
    REPORTS / "dataco_cross_field_numeric_relationships.csv",
    index=False
)

print(
    "Numeric relationship report:",
    REPORTS / "dataco_cross_field_numeric_relationships.csv"
)

print(
    "Product consistency report:",
    REPORTS / "dataco_product_id_consistency.csv"
)

print(
    "Customer consistency report:",
    REPORTS / "dataco_customer_id_consistency.csv"
)

print("\nNo source values were modified.")
print("No records were removed.")
print("No customer personal information was exported.")

print("\n" + "=" * 90)
print("CROSS-FIELD CONSISTENCY INVESTIGATION COMPLETED")
print("=" * 90)

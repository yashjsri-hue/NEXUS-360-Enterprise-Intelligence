
import pandas as pd
import os

# ============================================================
# NEXUS 360 - DATACO DUPLICATE RELATIONSHIP ANALYSIS
# STEP 2.3.3
# ============================================================

BASE = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Working_Files",
    "dataco_missing_treated.csv"
)

REPORT_DIR = os.path.join(
    BASE,
    "02_Cleaned_Data",
    "Profiling_Reports"
)

os.makedirs(REPORT_DIR, exist_ok=True)

ORDER_DISTRIBUTION_FILE = os.path.join(
    REPORT_DIR,
    "dataco_items_per_order_distribution.csv"
)

ORDER_SUMMARY_FILE = os.path.join(
    REPORT_DIR,
    "dataco_order_relationship_summary.csv"
)

CONSISTENCY_FILE = os.path.join(
    REPORT_DIR,
    "dataco_order_attribute_consistency.csv"
)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("=" * 75)
print("NEXUS 360 - DUPLICATE RELATIONSHIP AND IMPACT ANALYSIS")
print("=" * 75)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")
print("Records:", len(df))
print("Unique Order IDs:", df["Order Id"].nunique())
print("Unique Order Item IDs:", df["Order Item Id"].nunique())

# ------------------------------------------------------------
# 2. ITEMS PER ORDER
# ------------------------------------------------------------

print("\n[2] ITEMS PER ORDER DISTRIBUTION")

items_per_order = (
    df.groupby("Order Id")
    .size()
    .rename("Item_Count")
    .reset_index()
)

single_item_orders = int(
    (items_per_order["Item_Count"] == 1).sum()
)

multi_item_orders = int(
    (items_per_order["Item_Count"] > 1).sum()
)

total_orders = len(items_per_order)

print("Total orders:", total_orders)
print("Single-item orders:", single_item_orders)
print("Multi-item orders:", multi_item_orders)

print(
    "Single-item order percentage:",
    round(single_item_orders / total_orders * 100, 2)
)

print(
    "Multi-item order percentage:",
    round(multi_item_orders / total_orders * 100, 2)
)

print("Average items per order:",
      round(items_per_order["Item_Count"].mean(), 2))

print("Median items per order:",
      items_per_order["Item_Count"].median())

print("Maximum items in one order:",
      items_per_order["Item_Count"].max())

print("Minimum items in one order:",
      items_per_order["Item_Count"].min())

# ------------------------------------------------------------
# 3. ITEM COUNT DISTRIBUTION
# ------------------------------------------------------------

print("\n[3] ITEM COUNT FREQUENCY")

frequency = (
    items_per_order["Item_Count"]
    .value_counts()
    .sort_index()
    .rename_axis("Items_Per_Order")
    .reset_index(name="Number_Of_Orders")
)

frequency["Order_Percentage"] = (
    frequency["Number_Of_Orders"] / total_orders * 100
).round(2)

print("\nFirst 20 item-count categories:")
print(frequency.head(20).to_string(index=False))

frequency.to_csv(
    ORDER_DISTRIBUTION_FILE,
    index=False
)

# ------------------------------------------------------------
# 4. ORDER ITEM ID MAPPING VALIDATION
# ------------------------------------------------------------

print("\n[4] ORDER ITEM ID MAPPING VALIDATION")

item_order_counts = (
    df.groupby("Order Item Id")["Order Id"]
    .nunique()
)

item_multiple_order_ids = int(
    (item_order_counts > 1).sum()
)

order_item_id_missing = int(
    df["Order Item Id"].isna().sum()
)

print("Order Item IDs mapped to multiple orders:",
      item_multiple_order_ids)

print("Missing Order Item IDs:", order_item_id_missing)

# ------------------------------------------------------------
# 5. ORDER-LEVEL ATTRIBUTE CONSISTENCY
# ------------------------------------------------------------

print("\n[5] ORDER-LEVEL ATTRIBUTE CONSISTENCY")

# Attributes expected to remain consistent within an order.
# Item-level attributes are deliberately excluded.

order_attributes = [
    "Order Customer Id",
    "Order Status",
    "Order Country",
    "Order Region",
    "Order State",
    "Order City",
    "Order Zipcode",
    "order date (DateOrders)",
    "shipping date (DateOrders)",
    "Shipping Mode"
]

consistency_rows = []

for column in order_attributes:

    counts = (
        df.groupby("Order Id")[column]
        .nunique(dropna=False)
    )

    inconsistent_orders = int((counts > 1).sum())

    consistency_rows.append({
        "Attribute": column,
        "Orders_With_Inconsistent_Values": inconsistent_orders,
        "Total_Orders": total_orders,
        "Inconsistency_Percentage": round(
            inconsistent_orders / total_orders * 100, 4
        )
    })

    print(
        column,
        "-> Inconsistent orders:",
        inconsistent_orders
    )

consistency_df = pd.DataFrame(consistency_rows)

consistency_df.to_csv(
    CONSISTENCY_FILE,
    index=False
)

# ------------------------------------------------------------
# 6. ORDER RELATIONSHIP SUMMARY
# ------------------------------------------------------------

print("\n[6] ORDER RELATIONSHIP SUMMARY")

summary = pd.DataFrame([{
    "Total_Records": len(df),
    "Total_Orders": total_orders,
    "Unique_Order_Item_IDs": df["Order Item Id"].nunique(),
    "Single_Item_Orders": single_item_orders,
    "Multi_Item_Orders": multi_item_orders,
    "Average_Items_Per_Order": round(
        items_per_order["Item_Count"].mean(), 2
    ),
    "Median_Items_Per_Order": float(
        items_per_order["Item_Count"].median()
    ),
    "Maximum_Items_Per_Order": int(
        items_per_order["Item_Count"].max()
    ),
    "Item_IDs_Mapped_To_Multiple_Orders":
        item_multiple_order_ids
}])

print(summary.to_string(index=False))

summary.to_csv(
    ORDER_SUMMARY_FILE,
    index=False
)

# ------------------------------------------------------------
# 7. FINAL INTERPRETATION CHECKS
# ------------------------------------------------------------

print("\n[7] FINAL VALIDATION")

print(
    "Order count reconciles:",
    total_orders == df["Order Id"].nunique()
)

print(
    "Item count reconciles:",
    df["Order Item Id"].nunique() == len(df)
)

print(
    "Every item ID maps to one order:",
    item_multiple_order_ids == 0
)

print(
    "Single-item + multi-item orders reconcile:",
    single_item_orders + multi_item_orders == total_orders
)

print("\n[8] REPORTS GENERATED")

print(ORDER_DISTRIBUTION_FILE)
print(ORDER_SUMMARY_FILE)
print(CONSISTENCY_FILE)

print("\nNo records were removed or modified.")

print("\n" + "=" * 75)

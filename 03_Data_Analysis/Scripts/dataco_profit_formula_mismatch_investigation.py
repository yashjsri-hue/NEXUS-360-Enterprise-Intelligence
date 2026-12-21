
import os
import pandas as pd
import numpy as np

print("=" * 110)
print("NEXUS 360 - DATACO PROFIT FORMULA MISMATCH INVESTIGATION")
print("=" * 110)

ROOT = r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"

INPUT_FILE = os.path.join(
    ROOT, "02_Cleaned_Data", "Final_Cleaned_Data",
    "dataco_final_cleaned.csv"
)

OUTPUT_DIR = os.path.join(
    ROOT, "03_Data_Analysis", "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# 1. LOAD DATA
# ============================================================

print("\n[1] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

numeric_cols = [
    "Order Item Id",
    "Order Profit Per Order",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Item Total",
    "Sales",
    "Order Item Quantity",
    "Order Item Product Price"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Rows:", len(df))
print("Unique orders:", df["Order Id"].nunique())

# ============================================================
# 2. TEST ALTERNATIVE PROFIT FORMULAS
# ============================================================

print("\n[2] ALTERNATIVE PROFIT FORMULA TESTING")

df["Formula_OrderItemTotal"] = (
    df["Order Item Total"] * df["Order Item Profit Ratio"]
)

df["Formula_Sales"] = (
    df["Sales"] * df["Order Item Profit Ratio"]
)

df["Formula_UnitPrice_Quantity"] = (
    df["Order Item Product Price"]
    * df["Order Item Quantity"]
    * df["Order Item Profit Ratio"]
)

df["Formula_Source_Benefit"] = df["Benefit per order"]

formula_columns = [
    "Formula_OrderItemTotal",
    "Formula_Sales",
    "Formula_UnitPrice_Quantity"
]

formula_results = []

for col in formula_columns:
    difference = (
        df["Benefit per order"] - df[col]
    ).abs()

    formula_results.append({
        "Formula": col,
        "Matching_Rows_0_01": int((difference <= 0.01).sum()),
        "Matching_Rows_0_05": int((difference <= 0.05).sum()),
        "Matching_Rows_0_10": int((difference <= 0.10).sum()),
        "Non_Matching_Rows_0_01": int((difference > 0.01).sum()),
        "Mean_Absolute_Difference": difference.mean(),
        "Maximum_Absolute_Difference": difference.max(),
        "Total_Formula_Value": df[col].sum(),
        "Total_Source_Benefit": df["Benefit per order"].sum()
    })

formula_report = pd.DataFrame(formula_results)

print(formula_report.to_string(index=False))

# ============================================================
# 3. CLASSIFY MISMATCHES
# ============================================================

print("\n[3] ITEM PROFIT MISMATCH CLASSIFICATION")

df["Item_Profit_Difference"] = (
    df["Benefit per order"] - df["Formula_OrderItemTotal"]
)

df["Absolute_Item_Profit_Difference"] = (
    df["Item_Profit_Difference"].abs()
)

df["Profit_Match_Status"] = np.where(
    df["Absolute_Item_Profit_Difference"] <= 0.01,
    "MATCH",
    "MISMATCH"
)

print(
    df["Profit_Match_Status"].value_counts().to_string()
)

# Compare mismatch rates across ratio sign categories.
df["Profit_Ratio_Category"] = np.select(
    [
        df["Order Item Profit Ratio"] < 0,
        df["Order Item Profit Ratio"] == 0,
        df["Order Item Profit Ratio"] > 0
    ],
    [
        "Negative ratio",
        "Zero ratio",
        "Positive ratio"
    ],
    default="Missing"
)

ratio_analysis = (
    df.groupby("Profit_Ratio_Category")
    .agg(
        Rows=("Order Id", "size"),
        Mean_Profit_Ratio=("Order Item Profit Ratio", "mean"),
        Matching_Rows=("Profit_Match_Status",
                       lambda x: (x == "MATCH").sum()),
        Mismatching_Rows=("Profit_Match_Status",
                          lambda x: (x == "MISMATCH").sum())
    )
    .reset_index()
)

ratio_analysis["Mismatch_Rate_Percent"] = (
    ratio_analysis["Mismatching_Rows"]
    / ratio_analysis["Rows"] * 100
)

print("\nMismatch by profit ratio category:")
print(ratio_analysis.to_string(index=False))

# ============================================================
# 4. INSPECT ACTUAL MATCHING AND MISMATCHING RECORDS
# ============================================================

print("\n[4] ACTUAL TRANSACTION RECORD SAMPLES")

sample_columns = [
    "Order Id",
    "Order Item Id",
    "Order Profit Per Order",
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Item Total",
    "Sales",
    "Order Item Quantity",
    "Order Item Product Price",
    "Formula_OrderItemTotal",
    "Item_Profit_Difference"
]

mismatch_sample = (
    df[df["Profit_Match_Status"] == "MISMATCH"]
    .sort_values(
        "Absolute_Item_Profit_Difference",
        ascending=False
    )
    .head(20)[sample_columns]
)

match_sample = (
    df[df["Profit_Match_Status"] == "MATCH"]
    .head(10)[sample_columns]
)

print("\n20 largest mismatches:")
print(mismatch_sample.to_string(index=False))

print("\n10 matching records:")
print(match_sample.to_string(index=False))

# ============================================================
# 5. INVESTIGATE UNIT PRICE AND QUANTITY RELATIONSHIP
# ============================================================

print("\n[5] UNIT PRICE AND QUANTITY RECONCILIATION")

df["Calculated_Gross_Item_Value"] = (
    df["Order Item Product Price"]
    * df["Order Item Quantity"]
)

df["ItemTotal_Gross_Difference"] = (
    df["Order Item Total"]
    - df["Calculated_Gross_Item_Value"]
)

print(
    "Rows where Order Item Total equals price x quantity:",
    (
        df["ItemTotal_Gross_Difference"].abs() <= 0.01
    ).sum()
)

print(
    "Mean absolute difference:",
    df["ItemTotal_Gross_Difference"].abs().mean()
)

print(
    "Maximum absolute difference:",
    df["ItemTotal_Gross_Difference"].abs().max()
)

# ============================================================
# 6. ORDER-LEVEL MATCHING ANALYSIS
# ============================================================

print("\n[6] ORDER-LEVEL MATCHING ANALYSIS")

order_report = (
    df.groupby("Order Id")
    .agg(
        Transaction_Lines=("Order Item Id", "count"),
        Unique_Source_Profit_Values=(
            "Benefit per order", "nunique"
        ),
        Source_Profit_Sum=("Benefit per order", "sum"),
        Source_Profit_Mean=("Benefit per order", "mean"),
        Item_Profit_Proxy_Sum=(
            "Formula_OrderItemTotal", "sum"
        ),
        Matching_Lines=(
            "Profit_Match_Status",
            lambda x: (x == "MATCH").sum()
        ),
        Mismatching_Lines=(
            "Profit_Match_Status",
            lambda x: (x == "MISMATCH").sum()
        )
    )
    .reset_index()
)

order_report["Order_Mismatch_Rate_Percent"] = (
    order_report["Mismatching_Lines"]
    / order_report["Transaction_Lines"] * 100
)

print(
    "Orders with at least one mismatch:",
    (order_report["Mismatching_Lines"] > 0).sum()
)

print(
    "Orders with all lines matching:",
    (order_report["Mismatching_Lines"] == 0).sum()
)

print(
    "Orders with all lines mismatching:",
    (
        order_report["Matching_Lines"] == 0
    ).sum()
)

# ============================================================
# 7. SUMMARY
# ============================================================

print("\n[7] INVESTIGATION SUMMARY")

summary = pd.DataFrame({
    "Metric": [
        "Transaction rows",
        "Unique orders",
        "Source benefit total",
        "Order Item Total x Profit Ratio total",
        "Sales x Profit Ratio total",
        "Unit Price x Quantity x Profit Ratio total",
        "Item profit proxy matching rows",
        "Item profit proxy mismatching rows",
        "Rows where item total equals unit price x quantity",
        "Orders with at least one formula mismatch",
        "Orders with all formula lines matching"
    ],
    "Value": [
        len(df),
        df["Order Id"].nunique(),
        df["Benefit per order"].sum(),
        df["Formula_OrderItemTotal"].sum(),
        df["Formula_Sales"].sum(),
        df["Formula_UnitPrice_Quantity"].sum(),
        int((df["Profit_Match_Status"] == "MATCH").sum()),
        int((df["Profit_Match_Status"] == "MISMATCH").sum()),
        int((df["ItemTotal_Gross_Difference"].abs() <= 0.01).sum()),
        int((order_report["Mismatching_Lines"] > 0).sum()),
        int((order_report["Mismatching_Lines"] == 0).sum())
    ]
})

print(summary.to_string(index=False))

# ============================================================
# 8. EXPORT REPORTS
# ============================================================

print("\n[8] REPORT EXPORT")

reports = {
    "dataco_alternative_profit_formula_comparison.csv":
        formula_report,

    "dataco_profit_mismatch_by_ratio_category.csv":
        ratio_analysis,

    "dataco_profit_matching_sample.csv":
        match_sample,

    "dataco_profit_mismatch_sample.csv":
        mismatch_sample,

    "dataco_order_profit_matching_analysis.csv":
        order_report,

    "dataco_profit_formula_investigation_summary.csv":
        summary
}

for filename, report in reports.items():
    report.to_csv(
        os.path.join(OUTPUT_DIR, filename),
        index=False,
        encoding="utf-8-sig"
    )
    print("Exported:", filename)

print("\n" + "=" * 110)
print("DATACO PROFIT FORMULA MISMATCH INVESTIGATION COMPLETED")
print("No source data modified.")
print("No final profit KPI approved.")
print("Reports generated:", len(reports))
print("Output folder:", OUTPUT_DIR)
print("=" * 110)

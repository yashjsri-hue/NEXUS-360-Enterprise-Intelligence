
import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360
# DISCOUNT AMOUNT AND DISCOUNT RATE FORMULA MISMATCH
# INVESTIGATION
# STEP 3.3.3.9
# ============================================================

print("=" * 110)
print("NEXUS 360 - DISCOUNT AMOUNT AND DISCOUNT RATE MISMATCH INVESTIGATION")
print("STEP 3.3.3.9")
print("=" * 110)

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = (
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT_FILE = os.path.join(
    ROOT,
    "02_Cleaned_Data",
    "Final_Cleaned_Data",
    "dataco_final_cleaned.csv"
)

OUTPUT_DIR = os.path.join(
    ROOT,
    "03_Data_Analysis",
    "Planning_Reports",
    "Cross_Dataset_Analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ------------------------------------------------------------
# 2. INPUT FILE VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError("DataCo cleaned dataset not found.")

print("Input file:", INPUT_FILE)
print(
    "File size (MB):",
    round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2)
)

# ------------------------------------------------------------
# 3. DATASET LOADING
# ------------------------------------------------------------

print("\n[2] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 4. REQUIRED COLUMN VALIDATION
# ------------------------------------------------------------

print("\n[3] REQUIRED COLUMN VALIDATION")

required_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        "Required columns missing: " + str(missing_columns)
    )

print("All required columns are available.")

# ------------------------------------------------------------
# 5. DATA QUALITY AND NUMERIC VALIDATION
# ------------------------------------------------------------

print("\n[4] DATA QUALITY AND NUMERIC VALIDATION")

quality_results = []

for col in required_columns:

    missing_count = int(df[col].isna().sum())

    quality_results.append({
        "Column": col,
        "Missing_Count": missing_count,
        "Status": "PASS" if missing_count == 0 else "FAIL"
    })

quality_df = pd.DataFrame(quality_results)

print(quality_df.to_string(index=False))

if quality_df["Missing_Count"].sum() > 0:
    raise ValueError(
        "Missing values found in required columns."
    )

numeric_columns = [
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total"
]

for col in numeric_columns:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

if df[numeric_columns].isna().any().any():
    raise ValueError(
        "Invalid numeric values found after conversion."
    )

if df["Order Item Id"].nunique() != len(df):
    raise ValueError(
        "Order Item Id is not unique. Item-level analysis stopped."
    )

# ------------------------------------------------------------
# 6. SOURCE FIELD PROFILE
# ------------------------------------------------------------

print("\n[5] SOURCE FIELD PROFILE")

source_profile = []

for col in numeric_columns:

    source_profile.append({
        "Column": col,
        "Minimum": df[col].min(),
        "Maximum": df[col].max(),
        "Mean": df[col].mean(),
        "Sum": df[col].sum(),
        "Unique_Values": df[col].nunique()
    })

source_profile_df = pd.DataFrame(source_profile)

print(source_profile_df.to_string(index=False))

print(
    "Unique recorded discount rates:",
    sorted(df["Order Item Discount Rate"].unique().tolist())
)

# ------------------------------------------------------------
# 7. BUILD ALTERNATIVE DISCOUNT REFERENCES
# ------------------------------------------------------------

print("\n[6] ALTERNATIVE DISCOUNT FORMULA REFERENCES")

# Reference A:
# Product Price x Quantity x Stored Discount Rate

df["Reference_ProductPrice_Quantity_Rate"] = (
    df["Order Item Product Price"]
    * df["Order Item Quantity"]
    * df["Order Item Discount Rate"]
)

# Reference B:
# Sales x Stored Discount Rate

df["Reference_Sales_Rate"] = (
    df["Sales"]
    * df["Order Item Discount Rate"]
)

# Reference C:
# Sales minus Order Item Total

df["Reference_Sales_Minus_ItemTotal"] = (
    df["Sales"] - df["Order Item Total"]
)

# Reference D:
# Effective discount rate based on recorded discount / Sales

df["Effective_Discount_Rate"] = np.where(
    df["Sales"] != 0,
    df["Order Item Discount"] / df["Sales"],
    np.nan
)

# ------------------------------------------------------------
# 8. FORMULA DIFFERENCE CALCULATIONS
# ------------------------------------------------------------

print("\n[7] FORMULA DIFFERENCE CALCULATIONS")

df["Difference_ProductPrice_Reference"] = (
    df["Order Item Discount"]
    - df["Reference_ProductPrice_Quantity_Rate"]
)

df["Difference_Sales_Rate_Reference"] = (
    df["Order Item Discount"]
    - df["Reference_Sales_Rate"]
)

df["Difference_Sales_Minus_ItemTotal"] = (
    df["Order Item Discount"]
    - df["Reference_Sales_Minus_ItemTotal"]
)

df["Absolute_Difference_ProductPrice"] = (
    df["Difference_ProductPrice_Reference"].abs()
)

df["Absolute_Difference_Sales_Rate"] = (
    df["Difference_Sales_Rate_Reference"].abs()
)

df["Absolute_Difference_Sales_ItemTotal"] = (
    df["Difference_Sales_Minus_ItemTotal"].abs()
)

TOLERANCE = 0.01

df["ProductPrice_Reference_Match"] = (
    df["Absolute_Difference_ProductPrice"] <= TOLERANCE
)

df["Sales_Rate_Reference_Match"] = (
    df["Absolute_Difference_Sales_Rate"] <= TOLERANCE
)

df["Sales_ItemTotal_Discount_Match"] = (
    df["Absolute_Difference_Sales_ItemTotal"] <= TOLERANCE
)

# ------------------------------------------------------------
# 9. EFFECTIVE RATE AND ROUNDING INVESTIGATION
# ------------------------------------------------------------

print("\n[8] EFFECTIVE DISCOUNT RATE AND ROUNDING INVESTIGATION")

# Test whether the stored rate is within 0.005
# of the rate calculated from recorded discount / Sales.
#
# This is a diagnostic test for a rate stored to two decimal
# places, not proof of the original source formula.

df["Effective_Rate_Rounded_2dp"] = (
    df["Effective_Discount_Rate"].round(2)
)

df["Stored_Rate_Rounding_Difference"] = (
    df["Order Item Discount Rate"]
    - df["Effective_Discount_Rate"]
)

df["Stored_Rate_Matches_Rounded_Effective_Rate"] = (
    np.isclose(
        df["Order Item Discount Rate"],
        df["Effective_Rate_Rounded_2dp"],
        atol=0.0000001,
        rtol=0,
        equal_nan=False
    )
)

df["Stored_Rate_Within_Half_Percentage_Point"] = (
    df["Stored_Rate_Rounding_Difference"].abs()
    <= 0.0050001
)

valid_effective_rate = df["Effective_Discount_Rate"].notna()

effective_rate_rows = int(valid_effective_rate.sum())

rounded_rate_matches = int(
    df.loc[
        valid_effective_rate,
        "Stored_Rate_Matches_Rounded_Effective_Rate"
    ].sum()
)

half_step_matches = int(
    df.loc[
        valid_effective_rate,
        "Stored_Rate_Within_Half_Percentage_Point"
    ].sum()
)

print("Rows with valid effective discount rate:", effective_rate_rows)
print(
    "Stored rate equals rounded effective rate:",
    rounded_rate_matches
)
print(
    "Stored rate within 0.005 of effective rate:",
    half_step_matches
)

print(
    "Rounded effective rate match percentage:",
    round(
        rounded_rate_matches / effective_rate_rows * 100, 4
    ) if effective_rate_rows else np.nan
)

# ------------------------------------------------------------
# 10. ALTERNATIVE FORMULA COMPARISON
# ------------------------------------------------------------

print("\n[9] ALTERNATIVE FORMULA COMPARISON")

formula_comparison = []

formula_definitions = [
    (
        "Product Price x Quantity x Stored Rate",
        "Absolute_Difference_ProductPrice"
    ),
    (
        "Sales x Stored Rate",
        "Absolute_Difference_Sales_Rate"
    ),
    (
        "Sales minus Order Item Total",
        "Absolute_Difference_Sales_ItemTotal"
    )
]

for formula_name, difference_column in formula_definitions:

    differences = df[difference_column]

    matches = int((differences <= TOLERANCE).sum())

    formula_comparison.append({
        "Formula_Reference": formula_name,
        "Rows": len(df),
        "Matches_Within_0.01": matches,
        "Mismatches_Above_0.01": len(df) - matches,
        "Match_Percentage": matches / len(df) * 100,
        "Mean_Absolute_Difference": differences.mean(),
        "Maximum_Absolute_Difference": differences.max(),
        "Total_Reference_Value": (
            df[
                {
                    "Product Price x Quantity x Stored Rate":
                    "Reference_ProductPrice_Quantity_Rate",
                    "Sales x Stored Rate":
                    "Reference_Sales_Rate",
                    "Sales minus Order Item Total":
                    "Reference_Sales_Minus_ItemTotal"
                }[formula_name]
            ].sum()
        )
    })

formula_comparison_df = pd.DataFrame(formula_comparison)

print(formula_comparison_df.to_string(index=False))

# ------------------------------------------------------------
# 11. ROW-LEVEL SALES AND DISCOUNT RECONCILIATION
# ------------------------------------------------------------

print("\n[10] SALES AND DISCOUNT RECONCILIATION")

sales_total = df["Sales"].sum()
item_total = df["Order Item Total"].sum()
discount_total = df["Order Item Discount"].sum()

sales_minus_item_total = sales_total - item_total

aggregate_difference = (
    sales_minus_item_total - discount_total
)

row_match_count = int(
    df["Sales_ItemTotal_Discount_Match"].sum()
)

row_mismatch_count = len(df) - row_match_count

row_difference_summary = pd.DataFrame([
    {
        "Measure": "Total Sales",
        "Value": sales_total
    },
    {
        "Measure": "Total Order Item Total",
        "Value": item_total
    },
    {
        "Measure": "Sales Minus Order Item Total",
        "Value": sales_minus_item_total
    },
    {
        "Measure": "Total Recorded Discount",
        "Value": discount_total
    },
    {
        "Measure": "Aggregate Difference",
        "Value": aggregate_difference
    },
    {
        "Measure": "Rows Matching Sales Minus Item Total to Discount",
        "Value": row_match_count
    },
    {
        "Measure": "Rows Not Matching Within 0.01",
        "Value": row_mismatch_count
    },
    {
        "Measure": "Mean Absolute Row Difference",
        "Value": df["Absolute_Difference_Sales_ItemTotal"].mean()
    },
    {
        "Measure": "Maximum Absolute Row Difference",
        "Value": df["Absolute_Difference_Sales_ItemTotal"].max()
    }
])

print(row_difference_summary.to_string(index=False))

# ------------------------------------------------------------
# 12. MISMATCH PROFILE BY STORED DISCOUNT RATE
# ------------------------------------------------------------

print("\n[11] MISMATCH PROFILE BY STORED DISCOUNT RATE")

rate_mismatch = (
    df.groupby(
        "Order Item Discount Rate",
        dropna=False
    )
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        ProductPrice_Reference_Mismatches=(
            "ProductPrice_Reference_Match",
            lambda x: int((~x).sum())
        ),
        Sales_Rate_Reference_Mismatches=(
            "Sales_Rate_Reference_Match",
            lambda x: int((~x).sum())
        ),
        Sales_ItemTotal_Mismatches=(
            "Sales_ItemTotal_Discount_Match",
            lambda x: int((~x).sum())
        ),
        Average_Recorded_Discount=(
            "Order Item Discount", "mean"
        ),
        Average_Effective_Discount_Rate=(
            "Effective_Discount_Rate", "mean"
        ),
        Average_Product_Price=(
            "Order Item Product Price", "mean"
        ),
        Average_Quantity=("Order Item Quantity", "mean")
    )
    .reset_index()
)

rate_mismatch["ProductPrice_Mismatch_Rate"] = (
    rate_mismatch["ProductPrice_Reference_Mismatches"]
    / rate_mismatch["Transaction_Rows"] * 100
)

rate_mismatch["Sales_Rate_Mismatch_Rate"] = (
    rate_mismatch["Sales_Rate_Reference_Mismatches"]
    / rate_mismatch["Transaction_Rows"] * 100
)

print(rate_mismatch.to_string(index=False))

# ------------------------------------------------------------
# 13. MISMATCH CLASSIFICATION
# ------------------------------------------------------------

print("\n[12] MISMATCH CLASSIFICATION")

conditions = [
    (
        df["Sales_ItemTotal_Discount_Match"]
        & df["Stored_Rate_Within_Half_Percentage_Point"]
    ),
    (
        df["Sales_ItemTotal_Discount_Match"]
        & ~df["Stored_Rate_Within_Half_Percentage_Point"]
    ),
    (
        ~df["Sales_ItemTotal_Discount_Match"]
        & df["Stored_Rate_Within_Half_Percentage_Point"]
    )
]

choices = [
    "Discount reconciles to Sales minus Item Total; rate is within rounding tolerance",
    "Discount reconciles to Sales minus Item Total; rate needs review",
    "Discount amount does not reconcile; rate is within rounding tolerance"
]

df["Investigation_Classification"] = np.select(
    conditions,
    choices,
    default="Discount amount and rate both require review"
)

classification_df = (
    df.groupby("Investigation_Classification")
    .agg(
        Transaction_Rows=("Order Item Id", "count"),
        Total_Discount=("Order Item Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Order_Item_Total=("Order Item Total", "sum")
    )
    .reset_index()
)

classification_df["Row_Percentage"] = (
    classification_df["Transaction_Rows"] / len(df) * 100
)

print(classification_df.to_string(index=False))

# ------------------------------------------------------------
# 14. PRODUCT PRICE AND QUANTITY RELATIONSHIP
# ------------------------------------------------------------

print("\n[13] PRODUCT PRICE AND QUANTITY RELATIONSHIP")

df["Price_Quantity_Reference"] = (
    df["Order Item Product Price"]
    * df["Order Item Quantity"]
)

df["Sales_Price_Quantity_Difference"] = (
    df["Sales"] - df["Price_Quantity_Reference"]
)

df["Absolute_Sales_Price_Quantity_Difference"] = (
    df["Sales_Price_Quantity_Difference"].abs()
)

price_quantity_matches = int(
    (
        df["Absolute_Sales_Price_Quantity_Difference"]
        <= TOLERANCE
    ).sum()
)

price_quantity_summary = pd.DataFrame([
    {
        "Measure": "Total Rows",
        "Value": len(df)
    },
    {
        "Measure": "Sales Matches Product Price x Quantity",
        "Value": price_quantity_matches
    },
    {
        "Measure": "Sales Does Not Match Price x Quantity",
        "Value": len(df) - price_quantity_matches
    },
    {
        "Measure": "Mean Absolute Difference",
        "Value": df[
            "Absolute_Sales_Price_Quantity_Difference"
        ].mean()
    },
    {
        "Measure": "Maximum Absolute Difference",
        "Value": df[
            "Absolute_Sales_Price_Quantity_Difference"
        ].max()
    },
    {
        "Measure": "Total Product Price x Quantity",
        "Value": df["Price_Quantity_Reference"].sum()
    },
    {
        "Measure": "Total Sales",
        "Value": sales_total
    }
])

print(price_quantity_summary.to_string(index=False))

# ------------------------------------------------------------
# 15. MISMATCH SAMPLE RECORDS
# ------------------------------------------------------------

print("\n[14] DISCOUNT AMOUNT AND RATE MISMATCH SAMPLES")

sample_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Effective_Discount_Rate",
    "Effective_Rate_Rounded_2dp",
    "Reference_ProductPrice_Quantity_Rate",
    "Reference_Sales_Rate",
    "Reference_Sales_Minus_ItemTotal",
    "Difference_ProductPrice_Reference",
    "Difference_Sales_Minus_ItemTotal",
    "Investigation_Classification"
]

mismatch_sample = (
    df.loc[
        ~df["ProductPrice_Reference_Match"],
        sample_columns
    ]
    .head(50)
)

print(mismatch_sample.head(25).to_string(index=False))

# ------------------------------------------------------------
# 16. ROW-LEVEL MISMATCH SUMMARY
# ------------------------------------------------------------

print("\n[15] ROW-LEVEL MISMATCH SUMMARY")

mismatch_summary = pd.DataFrame([
    {
        "Diagnostic": "Product Price x Quantity x Rate mismatches",
        "Count": int((~df["ProductPrice_Reference_Match"]).sum())
    },
    {
        "Diagnostic": "Sales x Rate mismatches",
        "Count": int((~df["Sales_Rate_Reference_Match"]).sum())
    },
    {
        "Diagnostic": "Sales minus Item Total mismatches",
        "Count": int((~df["Sales_ItemTotal_Discount_Match"]).sum())
    },
    {
        "Diagnostic": "Stored rate matches rounded effective rate",
        "Count": rounded_rate_matches
    },
    {
        "Diagnostic": "Stored rate within half-step tolerance",
        "Count": half_step_matches
    },
    {
        "Diagnostic": "Rows with zero Sales",
        "Count": int((df["Sales"] == 0).sum())
    },
    {
        "Diagnostic": "Rows with zero recorded discount",
        "Count": int((df["Order Item Discount"] == 0).sum())
    }
])

print(mismatch_summary.to_string(index=False))

# ------------------------------------------------------------
# 17. BUSINESS OBSERVATIONS
# ------------------------------------------------------------

print("\n[16] BUSINESS OBSERVATIONS")

observations = [
    {
        "Observation_ID": "DISC-MIS-01",
        "Observation": "Product price x quantity x rate mismatch",
        "Finding": int(
            (~df["ProductPrice_Reference_Match"]).sum()
        ),
        "Business_Interpretation": (
            "Rows where the reference calculation differs from "
            "the recorded discount by more than 0.01. "
            "This is a diagnostic, not a confirmed error count."
        )
    },
    {
        "Observation_ID": "DISC-MIS-02",
        "Observation": "Sales minus Item Total reconciliation",
        "Finding": int(
            df["Sales_ItemTotal_Discount_Match"].sum()
        ),
        "Business_Interpretation": (
            "Rows where recorded discount reconciles to "
            "Sales minus Order Item Total within 0.01."
        )
    },
    {
        "Observation_ID": "DISC-MIS-03",
        "Observation": "Effective rate rounding agreement",
        "Finding": rounded_rate_matches,
        "Business_Interpretation": (
            "Rows where stored rate equals the effective "
            "discount rate rounded to two decimal places."
        )
    },
    {
        "Observation_ID": "DISC-MIS-04",
        "Observation": "Aggregate reconciliation difference",
        "Finding": round(aggregate_difference, 4),
        "Business_Interpretation": (
            "Difference between total Sales minus total "
            "Order Item Total and total recorded discount."
        )
    },
    {
        "Observation_ID": "DISC-MIS-05",
        "Observation": "Source formula conclusion",
        "Finding": "Pending evidence review",
        "Business_Interpretation": (
            "Do not approve a source calculation formula until "
            "row-level and aggregate evidence is reviewed."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 18. RECONCILIATION AND VALIDATION
# ------------------------------------------------------------

print("\n[17] RECONCILIATION AND VALIDATION")

checks = []

def add_check(name, condition, details):
    checks.append({
        "Validation": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": details
    })

add_check(
    "Source row count",
    len(df) == 180519,
    f"Rows: {len(df)}"
)

add_check(
    "Unique order item validation",
    df["Order Item Id"].nunique() == len(df),
    f"Unique order items: {df['Order Item Id'].nunique()}"
)

add_check(
    "Unique order count",
    df["Order Id"].nunique() == 65752,
    f"Orders: {df['Order Id'].nunique()}"
)

add_check(
    "Discount total preserved",
    abs(
        df["Order Item Discount"].sum() - 3730378.40
    ) < 0.02,
    f"Discount total: {df['Order Item Discount'].sum():.2f}"
)

add_check(
    "Sales total preserved",
    abs(
        df["Sales"].sum() - 36784735.01
    ) < 0.02,
    f"Sales total: {df['Sales'].sum():.2f}"
)

add_check(
    "Order Item Total preserved",
    abs(
        df["Order Item Total"].sum() - 33054402.38
    ) < 0.02,
    f"Order Item Total: {df['Order Item Total'].sum():.2f}"
)

add_check(
    "Product price quantity reference generated",
    df["Price_Quantity_Reference"].notna().all(),
    "Reference generated for all rows."
)

add_check(
    "Effective discount rate generated",
    df["Effective_Discount_Rate"].notna().all(),
    f"Valid effective rates: {effective_rate_rows}"
)

add_check(
    "Formula comparison row reconciliation",
    formula_comparison_df["Rows"].eq(len(df)).all(),
    "All formula comparisons include all transaction rows."
)

add_check(
    "Discount mismatch classification",
    df["Investigation_Classification"].notna().all(),
    "Every transaction has an investigation classification."
)

add_check(
    "Sales minus Item Total row reconciliation",
    (
        int(df["Sales_ItemTotal_Discount_Match"].sum())
        + int((~df["Sales_ItemTotal_Discount_Match"]).sum())
    ) == len(df),
    "Matching and mismatching rows reconcile to total rows."
)

add_check(
    "Aggregate difference calculation",
    abs(
        (sales_total - item_total - discount_total)
        - aggregate_difference
    ) < 0.000001,
    f"Aggregate difference: {aggregate_difference:.4f}"
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 19. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[18] EXPORTING REPORTS")

reports = {
    "dataco_discount_mismatch_source_profile.csv":
        source_profile_df,

    "dataco_discount_formula_comparison.csv":
        formula_comparison_df,

    "dataco_discount_effective_rate_rounding_analysis.csv":
        df[[
            "Order Item Id",
            "Sales",
            "Order Item Discount",
            "Order Item Discount Rate",
            "Effective_Discount_Rate",
            "Effective_Rate_Rounded_2dp",
            "Stored_Rate_Rounding_Difference",
            "Stored_Rate_Matches_Rounded_Effective_Rate",
            "Stored_Rate_Within_Half_Percentage_Point"
        ]],

    "dataco_sales_discount_aggregate_reconciliation.csv":
        row_difference_summary,

    "dataco_discount_mismatch_by_rate.csv":
        rate_mismatch,

    "dataco_discount_mismatch_classification.csv":
        classification_df,

    "dataco_sales_price_quantity_validation.csv":
        price_quantity_summary,

    "dataco_discount_formula_mismatch_sample.csv":
        mismatch_sample,

    "dataco_discount_mismatch_diagnostic_summary.csv":
        mismatch_summary,

    "dataco_discount_formula_investigation_observations.csv":
        observations_df,

    "dataco_discount_formula_investigation_validation.csv":
        validation_df
}

for filename, report in reports.items():

    output_path = os.path.join(OUTPUT_DIR, filename)

    report.to_csv(output_path, index=False)

    print(
        filename,
        "| Rows:", len(report),
        "| Columns:", len(report.columns)
    )

# ------------------------------------------------------------
# 20. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[19] FINAL VALIDATION")

failed_checks = validation_df[
    validation_df["Result"] != "PASS"
]

print("Transaction rows:", len(df))
print("Unique orders:", df["Order Id"].nunique())
print("Unique order items:", df["Order Item Id"].nunique())

print(
    "Product price x quantity x rate mismatches:",
    int((~df["ProductPrice_Reference_Match"]).sum())
)

print(
    "Sales minus Item Total mismatches:",
    int((~df["Sales_ItemTotal_Discount_Match"]).sum())
)

print(
    "Effective rate rounding matches:",
    rounded_rate_matches
)

print("Total Sales:", round(sales_total, 2))
print("Total Order Item Total:", round(item_total, 2))
print("Total recorded discount:", round(discount_total, 2))
print("Aggregate difference:", round(aggregate_difference, 4))

print("Validation checks:", len(validation_df))
print("Failed checks:", len(failed_checks))
print("Reports generated:", len(reports))

if len(failed_checks) == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")
    print(failed_checks.to_string(index=False))

print("\nOriginal cleaned dataset was not modified.")
print("No source values were overwritten or imputed.")
print("Output folder:", OUTPUT_DIR)

print("\n" + "=" * 110)
print("STEP 3.3.3.9 EXECUTION COMPLETED")
print("=" * 110)


import os
import pandas as pd
import numpy as np

# ============================================================
# NEXUS 360
# TARGETED DISCOUNT RECONCILIATION INVESTIGATION
# STEP 3.3.3.9A
# ============================================================

print("=" * 110)
print("NEXUS 360 - TARGETED DISCOUNT RECONCILIATION INVESTIGATION")
print("STEP 3.3.3.9A")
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

TOLERANCE = 0.01

# ------------------------------------------------------------
# 2. INPUT VALIDATION
# ------------------------------------------------------------

print("\n[1] INPUT FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input file:", INPUT_FILE)
print(
    "File size (MB):",
    round(os.path.getsize(INPUT_FILE) / (1024 * 1024), 2)
)

# ------------------------------------------------------------
# 3. LOAD DATA
# ------------------------------------------------------------

print("\n[2] DATASET LOADING")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Rows:", len(df))
print("Columns:", len(df.columns))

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
        "Missing required columns: " + str(missing_columns)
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
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[required_columns].isna().any().any():
    raise ValueError("Missing or invalid required values found.")

if df["Order Item Id"].nunique() != len(df):
    raise ValueError("Order Item Id is not unique.")

print("Required columns: PASS")
print("Missing required values: 0")
print("Unique order items:", df["Order Item Id"].nunique())

# ------------------------------------------------------------
# 4. ROW-LEVEL RECONCILIATION
# ------------------------------------------------------------

print("\n[3] ROW-LEVEL DISCOUNT RECONCILIATION")

df["Sales_Minus_Item_Total"] = (
    df["Sales"] - df["Order Item Total"]
)

df["Recorded_Discount"] = df["Order Item Discount"]

# Positive difference:
# Recorded discount is greater than Sales - Item Total.

df["Discount_Reconciliation_Difference"] = (
    df["Recorded_Discount"]
    - df["Sales_Minus_Item_Total"]
)

df["Absolute_Reconciliation_Difference"] = (
    df["Discount_Reconciliation_Difference"].abs()
)

df["Reconciles_Within_0.01"] = (
    df["Absolute_Reconciliation_Difference"] <= TOLERANCE
)

exceptional = df.loc[
    ~df["Reconciles_Within_0.01"]
].copy()

matched = df.loc[
    df["Reconciles_Within_0.01"]
].copy()

print("Total transaction rows:", len(df))
print("Rows matching within 0.01:", len(matched))
print("Exceptional rows:", len(exceptional))
print(
    "Exceptional row percentage:",
    round(len(exceptional) / len(df) * 100, 4)
)

print(
    "Maximum absolute difference:",
    df["Absolute_Reconciliation_Difference"].max()
)

# ------------------------------------------------------------
# 5. AGGREGATE DIFFERENCE RECONCILIATION
# ------------------------------------------------------------

print("\n[4] AGGREGATE DIFFERENCE RECONCILIATION")

total_sales = df["Sales"].sum()
total_item = df["Order Item Total"].sum()
total_discount = df["Recorded_Discount"].sum()

sales_less_item = total_sales - total_item

# This is the same sign convention as the row-level
# recorded discount minus Sales less Item Total.

aggregate_residual = total_discount - sales_less_item

all_row_residual_sum = (
    df["Discount_Reconciliation_Difference"].sum()
)

exceptional_residual_sum = (
    exceptional["Discount_Reconciliation_Difference"].sum()
)

matched_residual_sum = (
    matched["Discount_Reconciliation_Difference"].sum()
)

aggregate_summary = pd.DataFrame([
    {
        "Measure": "Total Sales",
        "Value": total_sales
    },
    {
        "Measure": "Total Order Item Total",
        "Value": total_item
    },
    {
        "Measure": "Sales Less Order Item Total",
        "Value": sales_less_item
    },
    {
        "Measure": "Total Recorded Discount",
        "Value": total_discount
    },
    {
        "Measure": "Recorded Discount Less Sales-Item Total",
        "Value": aggregate_residual
    },
    {
        "Measure": "Sum of All Row-Level Residuals",
        "Value": all_row_residual_sum
    },
    {
        "Measure": "Sum of Exceptional Row Residuals",
        "Value": exceptional_residual_sum
    },
    {
        "Measure": "Sum of Matching Row Residuals",
        "Value": matched_residual_sum
    },
    {
        "Measure": "Exceptional Rows",
        "Value": len(exceptional)
    },
    {
        "Measure": "Matching Rows",
        "Value": len(matched)
    }
])

print(aggregate_summary.to_string(index=False))

print(
    "\nResidual decomposition check:",
    round(
        exceptional_residual_sum + matched_residual_sum
        - all_row_residual_sum,
        10
    )
)

# ------------------------------------------------------------
# 6. EXCEPTIONAL ROW DIFFERENCE DISTRIBUTION
# ------------------------------------------------------------

print("\n[5] EXCEPTIONAL ROW DIFFERENCE DISTRIBUTION")

exceptional["Difference_Sign"] = np.select(
    [
        exceptional["Discount_Reconciliation_Difference"] > 0,
        exceptional["Discount_Reconciliation_Difference"] < 0
    ],
    [
        "Recorded discount is higher",
        "Recorded discount is lower"
    ],
    default="Zero"
)

exceptional["Difference_Band"] = pd.cut(
    exceptional["Absolute_Reconciliation_Difference"],
    bins=[0.01, 0.0101, 0.011, 0.02, 0.05, 0.10, np.inf],
    labels=[
        ">0.01 to 0.0101",
        ">0.0101 to 0.011",
        ">0.011 to 0.02",
        ">0.02 to 0.05",
        ">0.05 to 0.10",
        ">0.10"
    ],
    include_lowest=False
)

difference_sign_summary = (
    exceptional.groupby(
        "Difference_Sign",
        observed=False
    )
    .agg(
        Rows=("Order Item Id", "count"),
        Total_Residual=(
            "Discount_Reconciliation_Difference", "sum"
        ),
        Average_Absolute_Difference=(
            "Absolute_Reconciliation_Difference", "mean"
        ),
        Maximum_Absolute_Difference=(
            "Absolute_Reconciliation_Difference", "max"
        )
    )
    .reset_index()
)

difference_band_summary = (
    exceptional.groupby(
        "Difference_Band",
        observed=False
    )
    .agg(
        Rows=("Order Item Id", "count"),
        Total_Residual=(
            "Discount_Reconciliation_Difference", "sum"
        ),
        Average_Absolute_Difference=(
            "Absolute_Reconciliation_Difference", "mean"
        )
    )
    .reset_index()
)

print("\nDifference direction:")
print(difference_sign_summary.to_string(index=False))

print("\nAbsolute difference bands:")
print(difference_band_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. EXCEPTIONAL ROWS BY DISCOUNT RATE
# ------------------------------------------------------------

print("\n[6] EXCEPTIONAL ROWS BY STORED DISCOUNT RATE")

exceptional["Discount_Rate_Display"] = (
    exceptional["Order Item Discount Rate"].round(4)
)

rate_exception_summary = (
    exceptional.groupby("Discount_Rate_Display")
    .agg(
        Exceptional_Rows=("Order Item Id", "count"),
        Total_Recorded_Discount=("Recorded_Discount", "sum"),
        Total_Sales=("Sales", "sum"),
        Total_Item_Total=("Order Item Total", "sum"),
        Total_Residual=(
            "Discount_Reconciliation_Difference", "sum"
        ),
        Mean_Absolute_Difference=(
            "Absolute_Reconciliation_Difference", "mean"
        ),
        Maximum_Absolute_Difference=(
            "Absolute_Reconciliation_Difference", "max"
        )
    )
    .reset_index()
)

rate_exception_summary["Rate_Group_Row_Percentage"] = (
    rate_exception_summary["Exceptional_Rows"]
    / len(exceptional) * 100
)

print(rate_exception_summary.to_string(index=False))

# ------------------------------------------------------------
# 8. CHECK CENT-LEVEL ROUNDING BEHAVIOUR
# ------------------------------------------------------------

print("\n[7] CENT-LEVEL ROUNDING INVESTIGATION")

# Test whether the recorded item total equals Sales less
# recorded discount after rounding to two decimal places.

df["Expected_Item_Total_From_Discount"] = (
    df["Sales"] - df["Recorded_Discount"]
)

df["Rounded_Expected_Item_Total"] = (
    df["Expected_Item_Total_From_Discount"].round(2)
)

df["Item_Total_Rounding_Difference"] = (
    df["Order Item Total"]
    - df["Rounded_Expected_Item_Total"]
)

df["Item_Total_Rounding_Absolute_Difference"] = (
    df["Item_Total_Rounding_Difference"].abs()
)

df["Rounded_Item_Total_Match"] = (
    df["Item_Total_Rounding_Absolute_Difference"] <= TOLERANCE
)

# Test exact two-decimal equality separately.
df["Exact_Cent_Match"] = (
    df["Order Item Total"].round(2)
    == df["Rounded_Expected_Item_Total"]
)

cent_match_count = int(df["Exact_Cent_Match"].sum())

rounding_summary = pd.DataFrame([
    {
        "Test": "Order Item Total equals rounded Sales minus Discount",
        "Matching_Rows": cent_match_count,
        "Nonmatching_Rows": len(df) - cent_match_count,
        "Match_Percentage": cent_match_count / len(df) * 100
    },
    {
        "Test": "Order Item Total within 0.01 of rounded reference",
        "Matching_Rows": int(df["Rounded_Item_Total_Match"].sum()),
        "Nonmatching_Rows": int((~df["Rounded_Item_Total_Match"]).sum()),
        "Match_Percentage": (
            df["Rounded_Item_Total_Match"].mean() * 100
        )
    }
])

print(rounding_summary.to_string(index=False))

# ------------------------------------------------------------
# 9. ROUNDING INVESTIGATION FOR EXCEPTIONAL ROWS
# ------------------------------------------------------------

print("\n[8] EXCEPTIONAL ROW ROUNDING DETAILS")

exceptional_rounding = df.loc[
    ~df["Reconciles_Within_0.01"]
].copy()

exceptional_rounding_summary = pd.DataFrame([
    {
        "Measure": "Exceptional rows",
        "Value": len(exceptional_rounding)
    },
    {
        "Measure": "Exact cent matches after rounding",
        "Value": int(exceptional_rounding["Exact_Cent_Match"].sum())
    },
    {
        "Measure": "Within 0.01 after rounding",
        "Value": int(exceptional_rounding["Rounded_Item_Total_Match"].sum())
    },
    {
        "Measure": "Still outside 0.01 after rounding",
        "Value": int(
            (~exceptional_rounding["Rounded_Item_Total_Match"]).sum()
        )
    },
    {
        "Measure": "Mean absolute rounded difference",
        "Value": exceptional_rounding[
            "Item_Total_Rounding_Absolute_Difference"
        ].mean()
    },
    {
        "Measure": "Maximum absolute rounded difference",
        "Value": exceptional_rounding[
            "Item_Total_Rounding_Absolute_Difference"
        ].max()
    }
])

print(exceptional_rounding_summary.to_string(index=False))

# ------------------------------------------------------------
# 10. INVESTIGATE THE 6% RATE GROUP
# ------------------------------------------------------------

print("\n[9] TARGETED 6% DISCOUNT RATE INVESTIGATION")

six_percent = df.loc[
    np.isclose(
        df["Order Item Discount Rate"],
        0.06,
        atol=0.000001,
        rtol=0
    )
].copy()

six_percent["Expected_Discount_6_Percent"] = (
    six_percent["Sales"] * 0.06
)

six_percent["Expected_Discount_5_5_Percent"] = (
    six_percent["Sales"] * 0.055
)

six_percent["Expected_Discount_5_5_Percent_Rounded"] = (
    six_percent["Expected_Discount_5_5_Percent"].round(2)
)

six_percent["Difference_From_6_Percent"] = (
    six_percent["Recorded_Discount"]
    - six_percent["Expected_Discount_6_Percent"]
)

six_percent["Difference_From_5_5_Percent"] = (
    six_percent["Recorded_Discount"]
    - six_percent["Expected_Discount_5_5_Percent"]
)

six_percent["Difference_From_Rounded_5_5_Percent"] = (
    six_percent["Recorded_Discount"]
    - six_percent["Expected_Discount_5_5_Percent_Rounded"]
)

six_percent["Effective_Discount_Rate"] = (
    six_percent["Recorded_Discount"] / six_percent["Sales"]
)

six_percent["Effective_Rate_Difference_From_5_5_Percent"] = (
    six_percent["Effective_Discount_Rate"] - 0.055
)

six_percent_summary = pd.DataFrame([
    {
        "Measure": "Rows with stored 6% rate",
        "Value": len(six_percent)
    },
    {
        "Measure": "Average stored discount rate",
        "Value": six_percent["Order Item Discount Rate"].mean()
    },
    {
        "Measure": "Average effective discount rate",
        "Value": six_percent["Effective_Discount_Rate"].mean()
    },
    {
        "Measure": "Total recorded discount",
        "Value": six_percent["Recorded_Discount"].sum()
    },
    {
        "Measure": "Total reference at 6%",
        "Value": six_percent["Expected_Discount_6_Percent"].sum()
    },
    {
        "Measure": "Total reference at 5.5%",
        "Value": six_percent["Expected_Discount_5_5_Percent"].sum()
    },
    {
        "Measure": "Rows matching 6% reference within 0.01",
        "Value": int(
            (
                six_percent["Difference_From_6_Percent"].abs()
                <= TOLERANCE
            ).sum()
        )
    },
    {
        "Measure": "Rows matching rounded 5.5% reference within 0.01",
        "Value": int(
            (
                six_percent["Difference_From_Rounded_5_5_Percent"].abs()
                <= TOLERANCE
            ).sum()
        )
    },
    {
        "Measure": "Average difference from 5.5% reference",
        "Value": six_percent["Difference_From_5_5_Percent"].mean()
    },
    {
        "Measure": "Maximum absolute difference from rounded 5.5%",
        "Value": six_percent[
            "Difference_From_Rounded_5_5_Percent"
        ].abs().max()
    }
])

print(six_percent_summary.to_string(index=False))

# ------------------------------------------------------------
# 11. EXCEPTIONAL RECORD DETAIL
# ------------------------------------------------------------

print("\n[10] ALL EXCEPTIONAL RECORDS")

exception_columns = [
    "Order Id",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Recorded_Discount",
    "Order Item Discount Rate",
    "Sales_Minus_Item_Total",
    "Discount_Reconciliation_Difference",
    "Absolute_Reconciliation_Difference",
    "Expected_Item_Total_From_Discount",
    "Rounded_Expected_Item_Total",
    "Item_Total_Rounding_Difference",
    "Exact_Cent_Match"
]

exception_detail = exceptional_rounding[exception_columns].copy()

print("Exceptional records extracted:", len(exception_detail))
print(exception_detail.head(25).to_string(index=False))

# ------------------------------------------------------------
# 12. TOP EXCEPTIONAL RECORDS BY ABSOLUTE DIFFERENCE
# ------------------------------------------------------------

print("\n[11] LARGEST EXCEPTIONAL DIFFERENCES")

largest_exceptions = (
    exception_detail
    .sort_values(
        "Absolute_Reconciliation_Difference",
        ascending=False
    )
    .head(50)
)

print(largest_exceptions.head(20).to_string(index=False))

# ------------------------------------------------------------
# 13. FINAL INVESTIGATION OBSERVATIONS
# ------------------------------------------------------------

print("\n[12] INVESTIGATION OBSERVATIONS")

observations = [
    {
        "Observation_ID": "DISC-9A-01",
        "Finding": "Exceptional reconciliation records",
        "Value": len(exceptional),
        "Interpretation": (
            "Records with absolute difference greater than 0.01 "
            "between recorded discount and Sales less Item Total."
        )
    },
    {
        "Observation_ID": "DISC-9A-02",
        "Finding": "Aggregate residual",
        "Value": aggregate_residual,
        "Interpretation": (
            "Recorded discount total minus Sales less Item Total."
        )
    },
    {
        "Observation_ID": "DISC-9A-03",
        "Finding": "Exceptional-row residual total",
        "Value": exceptional_residual_sum,
        "Interpretation": (
            "Net residual contributed by the exceptional records."
        )
    },
    {
        "Observation_ID": "DISC-9A-04",
        "Finding": "Matching-row residual total",
        "Value": matched_residual_sum,
        "Interpretation": (
            "Residual contributed by records within the 0.01 tolerance."
        )
    },
    {
        "Observation_ID": "DISC-9A-05",
        "Finding": "Stored 6% rate group",
        "Value": len(six_percent),
        "Interpretation": (
            "Investigate the difference between stored 6% and "
            "observed effective rate; do not overwrite the rate."
        )
    },
    {
        "Observation_ID": "DISC-9A-06",
        "Finding": "Formula approval",
        "Value": "Pending evidence",
        "Interpretation": (
            "A candidate calculation is not approved solely because "
            "it matches a high proportion of records."
        )
    }
]

observations_df = pd.DataFrame(observations)

print(observations_df.to_string(index=False))

# ------------------------------------------------------------
# 14. VALIDATION
# ------------------------------------------------------------

print("\n[13] VALIDATION CHECKS")

checks = []

def add_check(name, condition, details):
    checks.append({
        "Validation": name,
        "Result": "PASS" if condition else "FAIL",
        "Details": str(details)
    })

add_check(
    "Source row count",
    len(df) == 180519,
    len(df)
)

add_check(
    "Unique order item count",
    df["Order Item Id"].nunique() == len(df),
    df["Order Item Id"].nunique()
)

add_check(
    "Unique order count",
    df["Order Id"].nunique() == 65752,
    df["Order Id"].nunique()
)

add_check(
    "Exceptional row count",
    len(exceptional) == 1224,
    len(exceptional)
)

add_check(
    "Stored 6% group count",
    len(six_percent) == 10029,
    len(six_percent)
)

add_check(
    "Aggregate residual reconciliation",
    abs(
        aggregate_residual - all_row_residual_sum
    ) < 0.000001,
    aggregate_residual
)

add_check(
    "Residual component reconciliation",
    abs(
        exceptional_residual_sum
        + matched_residual_sum
        - all_row_residual_sum
    ) < 0.000001,
    exceptional_residual_sum + matched_residual_sum
)

add_check(
    "Exceptional detail row count",
    len(exception_detail) == len(exceptional),
    len(exception_detail)
)

add_check(
    "Source discount total",
    abs(total_discount - 3730378.40) < 0.02,
    round(total_discount, 2)
)

add_check(
    "Source Sales total",
    abs(total_sales - 36784735.01) < 0.02,
    round(total_sales, 2)
)

add_check(
    "Source Item Total",
    abs(total_item - 33054402.38) < 0.02,
    round(total_item, 2)
)

add_check(
    "6% group effective rates generated",
    six_percent["Effective_Discount_Rate"].notna().all(),
    len(six_percent)
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 15. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[14] EXPORTING REPORTS")

reports = {
    "dataco_targeted_discount_aggregate_reconciliation.csv":
        aggregate_summary,

    "dataco_targeted_discount_exceptional_records.csv":
        exception_detail,

    "dataco_targeted_discount_difference_sign_summary.csv":
        difference_sign_summary,

    "dataco_targeted_discount_difference_band_summary.csv":
        difference_band_summary,

    "dataco_targeted_discount_exceptions_by_rate.csv":
        rate_exception_summary,

    "dataco_targeted_discount_rounding_summary.csv":
        rounding_summary,

    "dataco_targeted_discount_exception_rounding_analysis.csv":
        exceptional_rounding[[
            "Order Id",
            "Order Item Id",
            "Discount_Reconciliation_Difference",
            "Absolute_Reconciliation_Difference",
            "Item_Total_Rounding_Difference",
            "Exact_Cent_Match",
            "Rounded_Item_Total_Match"
        ]],

    "dataco_targeted_six_percent_discount_investigation.csv":
        six_percent,

    "dataco_targeted_six_percent_discount_summary.csv":
        six_percent_summary,

    "dataco_targeted_discount_largest_exceptions.csv":
        largest_exceptions,

    "dataco_targeted_discount_investigation_observations.csv":
        observations_df,

    "dataco_targeted_discount_investigation_validation.csv":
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
# 16. FINAL SUMMARY
# ------------------------------------------------------------

print("\n[15] FINAL SUMMARY")

print("Total rows:", len(df))
print("Exceptional rows:", len(exceptional))
print("Matching rows:", len(matched))

print(
    "Aggregate residual:",
    round(aggregate_residual, 6)
)

print(
    "Exceptional-row residual:",
    round(exceptional_residual_sum, 6)
)

print(
    "Matching-row residual:",
    round(matched_residual_sum, 6)
)

print("Stored 6% rate records:", len(six_percent))

print(
    "6% average effective rate:",
    round(six_percent["Effective_Discount_Rate"].mean(), 6)
)

failed_checks = validation_df[
    validation_df["Result"] != "PASS"
]

print("Validation checks:", len(validation_df))
print("Failed checks:", len(failed_checks))
print("Reports generated:", len(reports))

if len(failed_checks) == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")
    print(failed_checks.to_string(index=False))

print("\nOriginal cleaned dataset was not modified.")
print("No source fields were overwritten.")
print("No alternative discount formula was approved automatically.")
print("Output folder:", OUTPUT_DIR)

print("\n" + "=" * 110)
print("STEP 3.3.3.9A EXECUTION COMPLETED")
print("=" * 110)

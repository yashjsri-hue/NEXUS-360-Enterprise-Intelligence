
import os
import pandas as pd
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, ROUND_HALF_EVEN
from collections import Counter

# ============================================================
# NEXUS 360
# DISCOUNT RESIDUAL PRECISION AND SOURCE CALCULATION VALIDATION
# STEP 3.3.3.9B
# ============================================================

print("=" * 110)
print("NEXUS 360 - DISCOUNT RESIDUAL PRECISION AND SOURCE VALIDATION")
print("STEP 3.3.3.9B")
print("=" * 110)

# ------------------------------------------------------------
# 1. PATHS AND CONFIGURATION
# ------------------------------------------------------------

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

CENT = Decimal("0.01")
TOLERANCE = Decimal("0.01")
ZERO = Decimal("0")

# ------------------------------------------------------------
# 2. SOURCE VALIDATION
# ------------------------------------------------------------

print("\n[1] SOURCE FILE VALIDATION")

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(INPUT_FILE)

print("Input:", INPUT_FILE)
print("File size MB:", round(os.path.getsize(INPUT_FILE) / 1048576, 2))

# ------------------------------------------------------------
# 3. LOAD SOURCE VALUES AS TEXT
# ------------------------------------------------------------

print("\n[2] LOADING SOURCE VALUES WITHOUT FLOAT CONVERSION")

df = pd.read_csv(
    INPUT_FILE,
    dtype=str,
    keep_default_na=False,
    low_memory=False
)

print("Rows:", len(df))
print("Columns:", len(df.columns))

required = [
    "Order Id",
    "Order Item Id",
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total"
]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError("Missing columns: " + str(missing))

for col in required:
    if (df[col].str.strip() == "").any():
        raise ValueError("Blank source values in: " + col)

if df["Order Item Id"].duplicated().any():
    raise ValueError("Duplicate Order Item Id values detected.")

print("Required columns: PASS")
print("Blank required values: 0")
print("Unique order items:", df["Order Item Id"].nunique())

# ------------------------------------------------------------
# 4. DECIMAL CONVERSION
# ------------------------------------------------------------

print("\n[3] EXACT DECIMAL CONVERSION")

def to_decimal(value, column, row_number):
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(
            f"Invalid decimal in {column}, source row {row_number}: {value}"
        )

decimal_columns = [
    "Order Item Product Price",
    "Order Item Quantity",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Sales",
    "Order Item Total"
]

decimal_values = {}

for col in decimal_columns:
    decimal_values[col] = [
        to_decimal(value, col, i + 2)
        for i, value in enumerate(df[col])
    ]

print("Decimal conversion completed for all numeric source fields.")

# ------------------------------------------------------------
# 5. SOURCE DECIMAL PRECISION PROFILE
# ------------------------------------------------------------

print("\n[4] SOURCE DECIMAL PRECISION PROFILE")

def decimal_places(value):
    exponent = value.as_tuple().exponent
    return max(0, -exponent)

precision_rows = []

for col in decimal_columns:

    values = decimal_values[col]
    distribution = Counter(decimal_places(v) for v in values)

    precision_rows.append({
        "Column": col,
        "Rows": len(values),
        "Minimum_Decimal_Places": min(decimal_places(v) for v in values),
        "Maximum_Decimal_Places": max(decimal_places(v) for v in values),
        "Rows_With_0_Decimals": distribution.get(0, 0),
        "Rows_With_1_Decimal": distribution.get(1, 0),
        "Rows_With_2_Decimals": distribution.get(2, 0),
        "Rows_With_3_Or_More_Decimals": sum(
            count for places, count in distribution.items() if places >= 3
        )
    })

precision_df = pd.DataFrame(precision_rows)

print(precision_df.to_string(index=False))

# ------------------------------------------------------------
# 6. EXACT ROW-LEVEL RECONCILIATION
# ------------------------------------------------------------

print("\n[5] EXACT DECIMAL ROW-LEVEL RECONCILIATION")

price = decimal_values["Order Item Product Price"]
quantity = decimal_values["Order Item Quantity"]
discount = decimal_values["Order Item Discount"]
rate = decimal_values["Order Item Discount Rate"]
sales = decimal_values["Sales"]
item_total = decimal_values["Order Item Total"]

residuals = []
sales_price_differences = []
effective_rates = []
rounded_expected_totals = []
half_up_differences = []
half_even_differences = []

for i in range(len(df)):

    # Recorded discount minus Sales less Item Total
    residual = discount[i] - (sales[i] - item_total[i])
    residuals.append(residual)

    # Sales versus product price multiplied by quantity
    sales_price_differences.append(
        sales[i] - (price[i] * quantity[i])
    )

    # Effective rate
    if sales[i] != ZERO:
        effective_rates.append(discount[i] / sales[i])
    else:
        effective_rates.append(None)

    # Expected item total using recorded discount
    expected = sales[i] - discount[i]

    expected_half_up = expected.quantize(
        CENT, rounding=ROUND_HALF_UP
    )

    expected_half_even = expected.quantize(
        CENT, rounding=ROUND_HALF_EVEN
    )

    actual_half_up = item_total[i].quantize(
        CENT, rounding=ROUND_HALF_UP
    )

    actual_half_even = item_total[i].quantize(
        CENT, rounding=ROUND_HALF_EVEN
    )

    rounded_expected_totals.append(expected_half_up)
    half_up_differences.append(actual_half_up - expected_half_up)
    half_even_differences.append(actual_half_even - expected_half_even)

# Exact decimal residual groups
matching_indices = [
    i for i, value in enumerate(residuals)
    if abs(value) <= TOLERANCE
]

exception_indices = [
    i for i, value in enumerate(residuals)
    if abs(value) > TOLERANCE
]

print("Exact Decimal matching rows:", len(matching_indices))
print("Exact Decimal exceptional rows:", len(exception_indices))

# ------------------------------------------------------------
# 7. AGGREGATE RECONCILIATION USING DECIMAL
# ------------------------------------------------------------

print("\n[6] EXACT DECIMAL AGGREGATE RECONCILIATION")

total_sales = sum(sales, ZERO)
total_item_total = sum(item_total, ZERO)
total_discount = sum(discount, ZERO)

sales_less_item = total_sales - total_item_total
aggregate_residual = total_discount - sales_less_item

all_residual_sum = sum(residuals, ZERO)

matching_residual_sum = sum(
    (residuals[i] for i in matching_indices), ZERO
)

exception_residual_sum = sum(
    (residuals[i] for i in exception_indices), ZERO
)

aggregate_rows = [
    ("Total Sales", total_sales),
    ("Total Order Item Total", total_item_total),
    ("Sales Less Item Total", sales_less_item),
    ("Total Recorded Discount", total_discount),
    ("Aggregate Residual", aggregate_residual),
    ("Sum of Exact Row Residuals", all_residual_sum),
    ("Residual From Matching Rows", matching_residual_sum),
    ("Residual From Exceptional Rows", exception_residual_sum),
    ("Residual Decomposition Difference",
     all_residual_sum - matching_residual_sum - exception_residual_sum)
]

aggregate_df = pd.DataFrame([
    {"Measure": name, "Value": str(value)}
    for name, value in aggregate_rows
])

print(aggregate_df.to_string(index=False))

# ------------------------------------------------------------
# 8. EXACT RESIDUAL DISTRIBUTION
# ------------------------------------------------------------

print("\n[7] EXACT RESIDUAL DISTRIBUTION")

residual_distribution = Counter(str(v) for v in residuals)

residual_frequency_df = pd.DataFrame([
    {
        "Exact_Residual": value,
        "Frequency": count
    }
    for value, count in residual_distribution.items()
])

residual_frequency_df = residual_frequency_df.sort_values(
    "Frequency", ascending=False
)

print("Unique exact residual values:", len(residual_frequency_df))
print(residual_frequency_df.head(30).to_string(index=False))

# Residual sign distribution
sign_counts = Counter()

for value in residuals:
    if value > ZERO:
        sign_counts["Positive"] += 1
    elif value < ZERO:
        sign_counts["Negative"] += 1
    else:
        sign_counts["Zero"] += 1

sign_df = pd.DataFrame([
    {"Residual_Sign": key, "Rows": value}
    for key, value in sign_counts.items()
])

print("\nResidual signs:")
print(sign_df.to_string(index=False))

# ------------------------------------------------------------
# 9. RESIDUAL GROUPING BY STORED DISCOUNT RATE
# ------------------------------------------------------------

print("\n[8] EXACT RESIDUAL ANALYSIS BY DISCOUNT RATE")

rate_groups = {}

for i, value in enumerate(rate):
    key = str(value)

    if key not in rate_groups:
        rate_groups[key] = []

    rate_groups[key].append(i)

rate_rows = []

for rate_value, indices in rate_groups.items():

    group_residuals = [residuals[i] for i in indices]

    group_exceptions = [
        value for value in group_residuals
        if abs(value) > TOLERANCE
    ]

    group_effective_rates = [
        effective_rates[i] for i in indices
        if effective_rates[i] is not None
    ]

    rate_rows.append({
        "Stored_Discount_Rate": rate_value,
        "Rows": len(indices),
        "Exceptional_Rows": len(group_exceptions),
        "Residual_Total": str(sum(group_residuals, ZERO)),
        "Average_Residual": str(
            sum(group_residuals, ZERO) / Decimal(len(indices))
        ),
        "Average_Effective_Rate": str(
            sum(group_effective_rates, ZERO)
            / Decimal(len(group_effective_rates))
        )
    })

rate_df = pd.DataFrame(rate_rows)

print(rate_df.to_string(index=False))

# ------------------------------------------------------------
# 10. ROUNDING METHOD COMPARISON
# ------------------------------------------------------------

print("\n[9] ROUNDING METHOD COMPARISON")

half_up_exact_matches = sum(
    1 for value in half_up_differences if value == ZERO
)

half_even_exact_matches = sum(
    1 for value in half_even_differences if value == ZERO
)

rounding_rows = [
    {
        "Rounding_Method": "ROUND_HALF_UP",
        "Exact_Cent_Matches": half_up_exact_matches,
        "Nonmatches": len(df) - half_up_exact_matches
    },
    {
        "Rounding_Method": "ROUND_HALF_EVEN",
        "Exact_Cent_Matches": half_even_exact_matches,
        "Nonmatches": len(df) - half_even_exact_matches
    }
]

rounding_df = pd.DataFrame(rounding_rows)

print(rounding_df.to_string(index=False))

# ------------------------------------------------------------
# 11. EXACT SALES = PRICE x QUANTITY VALIDATION
# ------------------------------------------------------------

print("\n[10] SALES AND PRICE-QUANTITY EXACT VALIDATION")

sales_price_exact_matches = sum(
    1 for value in sales_price_differences if value == ZERO
)

sales_price_within_cent = sum(
    1 for value in sales_price_differences
    if abs(value) <= CENT
)

sales_price_df = pd.DataFrame([
    {
        "Test": "Exact Decimal Sales = Price x Quantity",
        "Matching_Rows": sales_price_exact_matches,
        "Nonmatching_Rows": len(df) - sales_price_exact_matches
    },
    {
        "Test": "Sales = Price x Quantity within 0.01",
        "Matching_Rows": sales_price_within_cent,
        "Nonmatching_Rows": len(df) - sales_price_within_cent
    }
])

print(sales_price_df.to_string(index=False))

# ------------------------------------------------------------
# 12. FIVE PERCENTAGE-POINT EXCEPTIONS IN THE 6% GROUP
# ------------------------------------------------------------

print("\n[11] 6% GROUP — FIVE REMAINING 5.5% REFERENCE EXCEPTIONS")

six_percent_indices = [
    i for i, value in enumerate(rate)
    if abs(value - Decimal("0.06")) <= Decimal("0.000001")
]

six_percent_rows = []

for i in six_percent_indices:

    expected_55 = (sales[i] * Decimal("0.055")).quantize(
        CENT, rounding=ROUND_HALF_UP
    )

    difference_55 = discount[i] - expected_55

    if abs(difference_55) > CENT:
        six_percent_rows.append({
            "Order Id": df.iloc[i]["Order Id"],
            "Order Item Id": df.iloc[i]["Order Item Id"],
            "Sales": str(sales[i]),
            "Recorded_Discount": str(discount[i]),
            "Stored_Rate": str(rate[i]),
            "Effective_Rate": str(effective_rates[i]),
            "Expected_Discount_5_5_Percent": str(expected_55),
            "Difference_From_5_5_Percent": str(difference_55),
            "Discount_Reconciliation_Residual": str(residuals[i])
        })

six_percent_exception_columns = [
    "Order Id",
    "Order Item Id",
    "Sales",
    "Recorded_Discount",
    "Stored_Rate",
    "Effective_Rate",
    "Expected_Discount_5_5_Percent",
    "Difference_From_5_5_Percent",
    "Discount_Reconciliation_Residual"
]

six_percent_exception_df = pd.DataFrame(
    six_percent_rows,
    columns=six_percent_exception_columns
)

print("Stored 6% group rows:", len(six_percent_indices))
print("Remaining exceptions against rounded 5.5%:", len(six_percent_rows))

if len(six_percent_exception_df):
    print(six_percent_exception_df.to_string(index=False))

# ------------------------------------------------------------
# 13. ALL EXCEPTIONAL ROWS
# ------------------------------------------------------------

print("\n[12] EXACT DECIMAL EXCEPTIONAL RECORDS")

exception_rows = []

for i in exception_indices:
    exception_rows.append({
        "Order Id": df.iloc[i]["Order Id"],
        "Order Item Id": df.iloc[i]["Order Item Id"],
        "Sales": str(sales[i]),
        "Order Item Total": str(item_total[i]),
        "Recorded_Discount": str(discount[i]),
        "Stored_Discount_Rate": str(rate[i]),
        "Sales_Less_Item_Total": str(sales[i] - item_total[i]),
        "Exact_Residual": str(residuals[i]),
        "Expected_Item_Total_Half_Up": str(rounded_expected_totals[i]),
        "Half_Up_Rounding_Difference": str(half_up_differences[i]),
        "Half_Even_Rounding_Difference": str(half_even_differences[i])
    })

exception_df = pd.DataFrame(exception_rows)

print("Exceptional records:", len(exception_df))
print(exception_df.head(20).to_string(index=False))

# ------------------------------------------------------------
# 14. SOURCE CALCULATION EVIDENCE SUMMARY
# ------------------------------------------------------------

print("\n[13] SOURCE CALCULATION EVIDENCE SUMMARY")

evidence = [
    {
        "Evidence_ID": "PREC-01",
        "Test": "Exact decimal residual decomposition",
        "Result": str(all_residual_sum),
        "Interpretation": "Exact residual sum from source decimal values."
    },
    {
        "Evidence_ID": "PREC-02",
        "Test": "Matching row residual contribution",
        "Result": str(matching_residual_sum),
        "Interpretation": "Residual accumulated by rows within 0.01 tolerance."
    },
    {
        "Evidence_ID": "PREC-03",
        "Test": "Exceptional row residual contribution",
        "Result": str(exception_residual_sum),
        "Interpretation": "Residual accumulated by rows outside 0.01 tolerance."
    },
    {
        "Evidence_ID": "PREC-04",
        "Test": "Exact Sales equals Price x Quantity",
        "Result": f"{sales_price_exact_matches}/{len(df)}",
        "Interpretation": "Exact source decimal multiplication agreement."
    },
    {
        "Evidence_ID": "PREC-05",
        "Test": "Half-up rounding exact matches",
        "Result": str(half_up_exact_matches),
        "Interpretation": "Rows where rounded expected item total equals recorded item total."
    },
    {
        "Evidence_ID": "PREC-06",
        "Test": "Half-even rounding exact matches",
        "Result": str(half_even_exact_matches),
        "Interpretation": "Alternative rounding convention comparison."
    },
    {
        "Evidence_ID": "PREC-07",
        "Test": "6% group remaining 5.5% exceptions",
        "Result": str(len(six_percent_rows)),
        "Interpretation": "Records not matching rounded 5.5% reference within 0.01."
    },
    {
        "Evidence_ID": "PREC-08",
        "Test": "Source formula approval",
        "Result": "Not established",
        "Interpretation": "Source documentation is still required to prove original calculation rules."
    }
]

evidence_df = pd.DataFrame(evidence)

print(evidence_df.to_string(index=False))

# ------------------------------------------------------------
# 15. VALIDATION
# ------------------------------------------------------------

print("\n[14] VALIDATION CHECKS")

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
    "Unique order items",
    df["Order Item Id"].nunique() == len(df),
    df["Order Item Id"].nunique()
)

add_check(
    "Unique orders",
    df["Order Id"].nunique() == 65752,
    df["Order Id"].nunique()
)

add_check(
    "Exact Decimal residual count",
    len(exception_indices) == 1224,
    len(exception_indices)
)

add_check(
    "Aggregate residual reconciliation",
    all_residual_sum == aggregate_residual,
    all_residual_sum
)

add_check(
    "Residual component reconciliation",
    matching_residual_sum + exception_residual_sum == all_residual_sum,
    matching_residual_sum + exception_residual_sum
)

add_check(
    "6% rate group count",
    len(six_percent_indices) == 10029,
    len(six_percent_indices)
)

add_check(
    "6% remaining exception count",
    len(six_percent_rows) == 0,
    len(six_percent_rows)
)

add_check(
    "Sales source total",
    abs(total_sales - Decimal("36784735.01")) < Decimal("0.02"),
    total_sales
)

add_check(
    "Item Total source total",
    abs(total_item_total - Decimal("33054402.38")) < Decimal("0.02"),
    total_item_total
)

add_check(
    "Discount source total",
    abs(total_discount - Decimal("3730378.40")) < Decimal("0.02"),
    total_discount
)

add_check(
    "Exceptional record export count",
    len(exception_df) == len(exception_indices),
    len(exception_df)
)

validation_df = pd.DataFrame(checks)

print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 16. EXPORT REPORTS
# ------------------------------------------------------------

print("\n[15] EXPORTING REPORTS")

reports = {
    "dataco_discount_decimal_precision_profile.csv": precision_df,
    "dataco_discount_exact_decimal_aggregate_reconciliation.csv": aggregate_df,
    "dataco_discount_exact_residual_frequency.csv": residual_frequency_df,
    "dataco_discount_exact_residual_signs.csv": sign_df,
    "dataco_discount_exact_residual_by_rate.csv": rate_df,
    "dataco_discount_decimal_rounding_comparison.csv": rounding_df,
    "dataco_discount_exact_sales_price_quantity_validation.csv": sales_price_df,
    "dataco_discount_six_percent_remaining_exceptions.csv": six_percent_exception_df,
    "dataco_discount_exact_decimal_exceptional_records.csv": exception_df,
    "dataco_discount_precision_evidence_summary.csv": evidence_df,
    "dataco_discount_precision_source_validation.csv": validation_df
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
# 17. FINAL SUMMARY
# ------------------------------------------------------------

print("\n[16] FINAL SUMMARY")

print("Rows:", len(df))
print("Exact Decimal aggregate residual:", all_residual_sum)
print("Matching row residual contribution:", matching_residual_sum)
print("Exceptional row residual contribution:", exception_residual_sum)
print("Exceptional records:", len(exception_indices))
print("Stored 6% records:", len(six_percent_indices))
print("Remaining 5.5% reference exceptions:", len(six_percent_rows))
print("Exact Sales = Price x Quantity matches:", sales_price_exact_matches)
print("ROUND_HALF_UP exact matches:", half_up_exact_matches)
print("ROUND_HALF_EVEN exact matches:", half_even_exact_matches)

failed = validation_df[validation_df["Result"] != "PASS"]

print("Validation checks:", len(validation_df))
print("Failed checks:", len(failed))
print("Reports generated:", len(reports))

if len(failed) == 0:
    print("\nFINAL VALIDATION: PASS")
else:
    print("\nFINAL VALIDATION: FAIL")
    print(failed.to_string(index=False))

print("\nOriginal cleaned dataset was not modified.")
print("Source values were read as text and converted to Decimal.")
print("No replacement discount formula was automatically approved.")
print("Output folder:", OUTPUT_DIR)

print("\n" + "=" * 110)
print("STEP 3.3.3.9B EXECUTION COMPLETED")
print("=" * 110)

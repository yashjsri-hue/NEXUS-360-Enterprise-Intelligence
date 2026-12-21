
import pandas as pd
import numpy as np
import os

# ============================================================
# NEXUS 360 - DATACO NUMERIC INVALID VALUE INVESTIGATION
# STEP 2.4.1
# ============================================================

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

PROFILE_FILE = os.path.join(
    REPORT_DIR,
    "dataco_numeric_detailed_profile.csv"
)

RULE_FILE = os.path.join(
    REPORT_DIR,
    "dataco_numeric_invalid_rule_audit.csv"
)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("=" * 80)
print("NEXUS 360 - DATACO NUMERIC INVALID VALUE INVESTIGATION")
print("=" * 80)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")
print("Records:", len(df))
print("Columns:", len(df.columns))

# ------------------------------------------------------------
# 2. IDENTIFY NUMERIC COLUMNS
# ------------------------------------------------------------

numeric_columns = df.select_dtypes(
    include=[np.number]
).columns.tolist()

print("\n[2] NUMERIC COLUMN INVENTORY")
print("Total numeric columns:", len(numeric_columns))

for column in numeric_columns:
    print(column)

# ------------------------------------------------------------
# 3. DETAILED NUMERIC PROFILING
# ------------------------------------------------------------

print("\n[3] DETAILED NUMERIC PROFILE")

profile_rows = []

for column in numeric_columns:

    series = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    non_missing = series.dropna()

    profile_rows.append({
        "Column": column,
        "Data_Type": str(df[column].dtype),
        "Total_Rows": len(df),
        "Missing_Count": int(series.isna().sum()),
        "Non_Missing_Count": int(series.notna().sum()),
        "Unique_Values": int(series.nunique()),
        "Minimum": (
            non_missing.min() if len(non_missing) else np.nan
        ),
        "Maximum": (
            non_missing.max() if len(non_missing) else np.nan
        ),
        "Mean": (
            non_missing.mean() if len(non_missing) else np.nan
        ),
        "Median": (
            non_missing.median() if len(non_missing) else np.nan
        ),
        "Negative_Count": int((series < 0).sum()),
        "Zero_Count": int((series == 0).sum()),
        "Positive_Count": int((series > 0).sum())
    })

profile = pd.DataFrame(profile_rows)

print(
    profile.to_string(
        index=False,
        max_rows=100
    )
)

profile.to_csv(
    PROFILE_FILE,
    index=False
)

# ------------------------------------------------------------
# 4. BUSINESS RULE INVESTIGATION
# ------------------------------------------------------------

print("\n[4] BUSINESS RULE INVALID VALUE INVESTIGATION")

rule_results = []

def record_rule(column, rule, condition, interpretation):

    count = int(condition.fillna(False).sum())

    result = {
        "Column": column,
        "Rule": rule,
        "Flagged_Rows": count,
        "Flagged_Percentage": round(
            count / len(df) * 100, 4
        ),
        "Interpretation": interpretation
    }

    rule_results.append(result)

    print(
        f"{column} | {rule} | "
        f"Flagged: {count}"
    )


# ------------------------------------------------------------
# 4A. QUANTITY
# ------------------------------------------------------------

if "Order Item Quantity" in df.columns:

    quantity = pd.to_numeric(
        df["Order Item Quantity"],
        errors="coerce"
    )

    record_rule(
        "Order Item Quantity",
        "Quantity <= 0",
        quantity <= 0,
        "Zero or negative quantity requires investigation"
    )

    record_rule(
        "Order Item Quantity",
        "Non-integer quantity",
        quantity.notna() & (quantity % 1 != 0),
        "Check whether fractional item quantities are valid"
    )


# ------------------------------------------------------------
# 4B. PRODUCT PRICES
# ------------------------------------------------------------

price_columns = [
    "Order Item Product Price",
    "Product Price"
]

for column in price_columns:

    if column in df.columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        record_rule(
            column,
            "Negative price",
            values < 0,
            "Negative product price requires investigation"
        )

        record_rule(
            column,
            "Zero price",
            values == 0,
            "Zero price may represent free or promotional items"
        )


# ------------------------------------------------------------
# 4C. DISCOUNT VALUES
# ------------------------------------------------------------

discount_columns = [
    "Order Item Discount",
    "Order Item Discount Rate"
]

for column in discount_columns:

    if column in df.columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        record_rule(
            column,
            "Negative discount",
            values < 0,
            "Negative discount requires investigation"
        )

        record_rule(
            column,
            "Discount rate outside 0 to 1",
            (values < 0) | (values > 1),
            "Check discount rate scale and business definition"
        )


# ------------------------------------------------------------
# 4D. PROFITABILITY AND FINANCIAL METRICS
# ------------------------------------------------------------

financial_columns = [
    "Benefit per order",
    "Order Item Profit Ratio",
    "Order Profit Per Order",
    "Sales",
    "Sales per customer",
    "Order Item Total"
]

print("\nFINANCIAL METRIC OBSERVATIONS")

for column in financial_columns:

    if column in df.columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        print(
            column,
            "| Negative:", int((values < 0).sum()),
            "| Zero:", int((values == 0).sum()),
            "| Minimum:", values.min(),
            "| Maximum:", values.max()
        )

# Negative profit and benefit are not automatically invalid.
# No automatic rejection rule is applied to these fields.


# ------------------------------------------------------------
# 4E. SHIPPING DAY METRICS
# ------------------------------------------------------------

shipping_columns = [
    "Days for shipping (real)",
    "Days for shipment (scheduled)"
]

for column in shipping_columns:

    if column in df.columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        record_rule(
            column,
            "Negative shipping days",
            values < 0,
            "Negative duration is suspicious"
        )

        record_rule(
            column,
            "Zero shipping days",
            values == 0,
            "Same-day shipping may be legitimate; investigate"
        )


# ------------------------------------------------------------
# 4F. DELIVERY RISK
# ------------------------------------------------------------

if "Late_delivery_risk" in df.columns:

    values = pd.to_numeric(
        df["Late_delivery_risk"],
        errors="coerce"
    )

    record_rule(
        "Late_delivery_risk",
        "Value outside binary 0 or 1",
        values.notna() & ~values.isin([0, 1]),
        "Expected binary risk indicator"
    )


# ------------------------------------------------------------
# 4G. GEOGRAPHIC COORDINATES
# ------------------------------------------------------------

if "Latitude" in df.columns:

    latitude = pd.to_numeric(
        df["Latitude"],
        errors="coerce"
    )

    record_rule(
        "Latitude",
        "Outside -90 to 90",
        (latitude < -90) | (latitude > 90),
        "Outside valid geographic latitude range"
    )

if "Longitude" in df.columns:

    longitude = pd.to_numeric(
        df["Longitude"],
        errors="coerce"
    )

    record_rule(
        "Longitude",
        "Outside -180 to 180",
        (longitude < -180) | (longitude > 180),
        "Outside valid geographic longitude range"
    )


# ------------------------------------------------------------
# 4H. PRODUCT STATUS
# ------------------------------------------------------------

if "Product Status" in df.columns:

    values = pd.to_numeric(
        df["Product Status"],
        errors="coerce"
    )

    print("\nPRODUCT STATUS INVESTIGATION")
    print(
        values.value_counts(dropna=False).to_string()
    )

    print(
        "Unique non-missing values:",
        values.nunique()
    )

    print(
        "Note: A constant value is a data-quality observation, "
        "not automatically an invalid value."
    )


# ------------------------------------------------------------
# 5. RULE AUDIT EXPORT
# ------------------------------------------------------------

print("\n[5] RULE AUDIT SUMMARY")

rules = pd.DataFrame(rule_results)

if not rules.empty:
    print(rules.to_string(index=False))

    rules.to_csv(
        RULE_FILE,
        index=False
    )

else:
    print("No applicable numeric business rules were found.")

# ------------------------------------------------------------
# 6. FINAL SUMMARY
# ------------------------------------------------------------

print("\n[6] FINAL INVESTIGATION SUMMARY")

print("Total records:", len(df))
print("Numeric columns:", len(numeric_columns))

print(
    "Numeric profile rows:",
    len(profile)
)

if not rules.empty:

    print(
        "Total rule checks:",
        len(rules)
    )

    print(
        "Rule checks with flagged rows:",
        int((rules["Flagged_Rows"] > 0).sum())
    )

    print(
        "Total rule-flagged counts across checks:",
        int(rules["Flagged_Rows"].sum())
    )

print("\nReports generated:")
print(PROFILE_FILE)
print(RULE_FILE)

print("\nNo values were changed.")
print("No records were removed.")

print("\n" + "=" * 80)


import pandas as pd
import numpy as np
import os

# ============================================================
# NEXUS 360 - DATACO DATE AND SHIPPING CHRONOLOGY INVESTIGATION
# STEP 2.4.2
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

SUMMARY_FILE = os.path.join(
    REPORT_DIR,
    "dataco_date_shipping_chronology_summary.csv"
)

ANOMALY_FILE = os.path.join(
    REPORT_DIR,
    "dataco_date_shipping_chronology_anomalies.csv"
)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("=" * 80)
print("NEXUS 360 - DATACO DATE AND SHIPPING CHRONOLOGY INVESTIGATION")
print("=" * 80)

df = pd.read_csv(
    INPUT_FILE,
    encoding="utf-8-sig",
    low_memory=False
)

print("\n[1] DATASET OVERVIEW")
print("Records:", len(df))
print("Columns:", len(df.columns))

ORDER_DATE = "order date (DateOrders)"
SHIPPING_DATE = "shipping date (DateOrders)"
ACTUAL_DAYS = "Days for shipping (real)"
SCHEDULED_DAYS = "Days for shipment (scheduled)"
DELIVERY_RISK = "Late_delivery_risk"

required_columns = [
    ORDER_DATE,
    SHIPPING_DATE,
    ACTUAL_DAYS,
    SCHEDULED_DAYS,
    DELIVERY_RISK
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        "Required columns missing: " + str(missing_columns)
    )

# ------------------------------------------------------------
# 2. DATE CONVERSION AND VALIDATION
# ------------------------------------------------------------

print("\n[2] DATE COLUMN VALIDATION")

order_date = pd.to_datetime(
    df[ORDER_DATE],
    errors="coerce"
)

shipping_date = pd.to_datetime(
    df[SHIPPING_DATE],
    errors="coerce"
)

print("\nORDER DATE")
print("Missing or invalid:", order_date.isna().sum())
print("Minimum:", order_date.min())
print("Maximum:", order_date.max())

print("\nSHIPPING DATE")
print("Missing or invalid:", shipping_date.isna().sum())
print("Minimum:", shipping_date.min())
print("Maximum:", shipping_date.max())

# ------------------------------------------------------------
# 3. CHRONOLOGICAL RELATIONSHIP
# ------------------------------------------------------------

print("\n[3] ORDER AND SHIPPING DATE RELATIONSHIP")

both_dates_valid = (
    order_date.notna() &
    shipping_date.notna()
)

shipping_before_order = (
    both_dates_valid &
    (shipping_date < order_date)
)

same_day_shipping = (
    both_dates_valid &
    (shipping_date == order_date)
)

shipping_after_order = (
    both_dates_valid &
    (shipping_date > order_date)
)

print(
    "Shipping before order:",
    int(shipping_before_order.sum())
)

print(
    "Same-day shipping:",
    int(same_day_shipping.sum())
)

print(
    "Shipping after order:",
    int(shipping_after_order.sum())
)

print(
    "Rows with both dates valid:",
    int(both_dates_valid.sum())
)

# ------------------------------------------------------------
# 4. DATE DIFFERENCE VS ACTUAL SHIPPING DAYS
# ------------------------------------------------------------

print("\n[4] DATE DIFFERENCE VS ACTUAL SHIPPING DAYS")

actual_days = pd.to_numeric(
    df[ACTUAL_DAYS],
    errors="coerce"
)

scheduled_days = pd.to_numeric(
    df[SCHEDULED_DAYS],
    errors="coerce"
)

date_difference = (
    shipping_date - order_date
).dt.total_seconds() / 86400

date_comparison_valid = (
    both_dates_valid &
    actual_days.notna()
)

# Compare rounded calendar-day differences with actual days.
calendar_days = (
    shipping_date.dt.normalize()
    - order_date.dt.normalize()
).dt.days

actual_difference = (
    actual_days - date_difference
).abs()

calendar_difference = (
    actual_days - calendar_days
).abs()

print(
    "Exact timestamp difference matches actual days (within 0.01):",
    int(
        (
            date_comparison_valid &
            (actual_difference <= 0.01)
        ).sum()
    )
)

print(
    "Calendar-day difference matches actual days:",
    int(
        (
            date_comparison_valid &
            (calendar_difference <= 0.01)
        ).sum()
    )
)

print(
    "Actual days differ from timestamp difference by more than 0.01:",
    int(
        (
            date_comparison_valid &
            (actual_difference > 0.01)
        ).sum()
    )
)

print("\nDATE DIFFERENCE DISTRIBUTION")
print(date_difference.describe())

print("\nACTUAL SHIPPING DAYS DISTRIBUTION")
print(actual_days.describe())

# ------------------------------------------------------------
# 5. ACTUAL VS SCHEDULED SHIPPING DAYS
# ------------------------------------------------------------

print("\n[5] ACTUAL VS SCHEDULED SHIPPING DAYS")

duration_valid = (
    actual_days.notna() &
    scheduled_days.notna()
)

late_by_duration = (
    duration_valid &
    (actual_days > scheduled_days)
)

on_time_or_early = (
    duration_valid &
    (actual_days <= scheduled_days)
)

print(
    "Actual days greater than scheduled:",
    int(late_by_duration.sum())
)

print(
    "Actual days less than or equal to scheduled:",
    int(on_time_or_early.sum())
)

print(
    "Missing actual or scheduled duration:",
    int((~duration_valid).sum())
)

# ------------------------------------------------------------
# 6. DELIVERY RISK VS DURATION
# ------------------------------------------------------------

print("\n[6] DELIVERY RISK CONSISTENCY")

delivery_risk = pd.to_numeric(
    df[DELIVERY_RISK],
    errors="coerce"
)

risk_valid = delivery_risk.isin([0, 1])

risk_comparison_valid = (
    duration_valid &
    risk_valid
)

risk_1 = delivery_risk == 1
risk_0 = delivery_risk == 0

print("\nDELIVERY RISK DISTRIBUTION")
print(delivery_risk.value_counts(dropna=False).to_string())

print(
    "\nRisk = 1 and actual > scheduled:",
    int((risk_comparison_valid & risk_1 & late_by_duration).sum())
)

print(
    "Risk = 1 and actual <= scheduled:",
    int((risk_comparison_valid & risk_1 & on_time_or_early).sum())
)

print(
    "Risk = 0 and actual > scheduled:",
    int((risk_comparison_valid & risk_0 & late_by_duration).sum())
)

print(
    "Risk = 0 and actual <= scheduled:",
    int((risk_comparison_valid & risk_0 & on_time_or_early).sum())
)

print(
    "Rows available for risk comparison:",
    int(risk_comparison_valid.sum())
)

# ------------------------------------------------------------
# 7. ZERO-DAY SHIPPING INVESTIGATION
# ------------------------------------------------------------

print("\n[7] ZERO-DAY SHIPPING INVESTIGATION")

actual_zero = actual_days == 0
scheduled_zero = scheduled_days == 0

print(
    "Actual shipping days = 0:",
    int(actual_zero.sum())
)

print(
    "Scheduled shipping days = 0:",
    int(scheduled_zero.sum())
)

print(
    "Actual zero and same-day dates:",
    int((actual_zero & same_day_shipping).sum())
)

print(
    "Actual zero but different dates:",
    int(
        (
            actual_zero &
            both_dates_valid &
            (shipping_date != order_date)
        ).sum()
    )
)

print(
    "Scheduled zero and actual zero:",
    int((scheduled_zero & actual_zero).sum())
)

# ------------------------------------------------------------
# 8. CREATE ANOMALY FLAGS
# ------------------------------------------------------------

print("\n[8] CHRONOLOGY ANOMALY FLAGS")

anomalies = pd.DataFrame(index=df.index)

anomalies["Order_Date_Invalid"] = order_date.isna()
anomalies["Shipping_Date_Invalid"] = shipping_date.isna()

anomalies["Shipping_Before_Order"] = (
    shipping_before_order
)

anomalies["Same_Day_Shipping"] = (
    same_day_shipping
)

anomalies["Actual_Days_Negative"] = (
    actual_days < 0
)

anomalies["Scheduled_Days_Negative"] = (
    scheduled_days < 0
)

anomalies["Actual_Zero_Days"] = (
    actual_zero
)

anomalies["Scheduled_Zero_Days"] = (
    scheduled_zero
)

anomalies["Actual_Duration_Mismatch_Timestamp"] = (
    date_comparison_valid &
    (actual_difference > 0.01)
)

anomalies["Delivery_Risk_Duration_Mismatch"] = (
    risk_comparison_valid &
    (
        (risk_1 & on_time_or_early) |
        (risk_0 & late_by_duration)
    )
)

flag_summary = []

for column in anomalies.columns:

    count = int(anomalies[column].sum())

    flag_summary.append({
        "Validation": column,
        "Flagged_Rows": count,
        "Percentage": round(
            count / len(df) * 100, 4
        )
    })

summary = pd.DataFrame(flag_summary)

print(summary.to_string(index=False))

# ------------------------------------------------------------
# 9. EXPORT ANOMALOUS RECORDS
# ------------------------------------------------------------

print("\n[9] ANOMALOUS RECORD EXPORT")

# Export only rows having at least one investigation flag.
flagged_mask = anomalies.any(axis=1)

# Include only non-sensitive identifiers and relevant
# date/duration fields. Do not export customer PII.
investigation_columns = [
    "Order Item Id",
    "Order Id",
    ORDER_DATE,
    SHIPPING_DATE,
    ACTUAL_DAYS,
    SCHEDULED_DAYS,
    DELIVERY_RISK
]

investigation_columns = [
    col for col in investigation_columns
    if col in df.columns
]

anomaly_export = df.loc[
    flagged_mask,
    investigation_columns
].copy()

anomaly_export = pd.concat(
    [
        anomaly_export,
        anomalies.loc[flagged_mask]
    ],
    axis=1
)

print("Rows with at least one flag:", len(anomaly_export))

summary.to_csv(
    SUMMARY_FILE,
    index=False
)

anomaly_export.to_csv(
    ANOMALY_FILE,
    index=False
)

# ------------------------------------------------------------
# 10. FINAL VALIDATION
# ------------------------------------------------------------

print("\n[10] FINAL INVESTIGATION SUMMARY")

print("Original records:", len(df))
print("Rows investigated:", len(df))
print("Rows with one or more flags:", len(anomaly_export))

print("\nReports generated:")
print(SUMMARY_FILE)
print(ANOMALY_FILE)

print("\nNo original values were modified.")
print("No records were removed.")

print("\n" + "=" * 80)

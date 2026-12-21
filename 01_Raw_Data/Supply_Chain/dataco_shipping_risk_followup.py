
import pandas as pd
from pathlib import Path

ROOT = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

INPUT = (
    ROOT / "02_Cleaned_Data" / "Working_Files"
    / "dataco_duplicate_treated.csv"
)

REPORTS = ROOT / "02_Cleaned_Data" / "Profiling_Reports"
REPORTS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8-sig", low_memory=False)

actual = df["Days for shipping (real)"]
scheduled = df["Days for shipment (scheduled)"]
risk = df["Late_delivery_risk"]

# Calendar-day duration
order_date = pd.to_datetime(
    df["order date (DateOrders)"], errors="coerce"
).dt.normalize()

shipping_date = pd.to_datetime(
    df["shipping date (DateOrders)"], errors="coerce"
).dt.normalize()

calendar_days = (shipping_date - order_date).dt.days

# Review groups
risk_mismatch = (actual > scheduled) & (risk == 0)
actual_zero = actual == 0
scheduled_zero = scheduled == 0

print("=" * 80)
print("DATACO - SHIPPING AND DELIVERY RISK FOLLOW-UP")
print("=" * 80)

# 1. Delivery risk mismatch by shipping mode
print("\n[1] DELIVERY RISK MISMATCH BY SHIPPING MODE")

risk_mode = (
    df.assign(Risk_Mismatch=risk_mismatch)
    .groupby("Shipping Mode", dropna=False)
    .agg(
        Total_Records=("Order Item Id", "count"),
        Risk_Mismatches=("Risk_Mismatch", "sum")
    )
)

risk_mode["Mismatch_Percentage"] = (
    risk_mode["Risk_Mismatches"]
    / risk_mode["Total_Records"] * 100
).round(2)

print(risk_mode)

# 2. Zero-day shipping by shipping mode
print("\n[2] ACTUAL ZERO-DAY SHIPPING BY MODE")

zero_mode = (
    df.assign(Actual_Zero=actual_zero)
    .groupby("Shipping Mode", dropna=False)
    .agg(
        Total_Records=("Order Item Id", "count"),
        Actual_Zero_Records=("Actual_Zero", "sum")
    )
)

zero_mode["Zero_Percentage"] = (
    zero_mode["Actual_Zero_Records"]
    / zero_mode["Total_Records"] * 100
).round(2)

print(zero_mode)

# 3. Scheduled zero-day shipping by mode
print("\n[3] SCHEDULED ZERO-DAY SHIPPING BY MODE")

scheduled_mode = (
    df.assign(Scheduled_Zero=scheduled_zero)
    .groupby("Shipping Mode", dropna=False)
    .agg(
        Total_Records=("Order Item Id", "count"),
        Scheduled_Zero_Records=("Scheduled_Zero", "sum")
    )
)

scheduled_mode["Zero_Percentage"] = (
    scheduled_mode["Scheduled_Zero_Records"]
    / scheduled_mode["Total_Records"] * 100
).round(2)

print(scheduled_mode)

# 4. Actual zero-day record date and duration validation
print("\n[4] ACTUAL ZERO-DAY RECORD VALIDATION")

zero_check = df.loc[
    actual_zero,
    [
        "Order Item Id",
        "Order Id",
        "Shipping Mode",
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Late_delivery_risk",
        "order date (DateOrders)",
        "shipping date (DateOrders)"
    ]
].copy()

zero_check["Calendar_Day_Difference"] = calendar_days.loc[actual_zero]

print("Actual zero-day records:", len(zero_check))
print(
    "Calendar difference = 0:",
    (zero_check["Calendar_Day_Difference"] == 0).sum()
)
print(
    "Calendar difference > 0:",
    (zero_check["Calendar_Day_Difference"] > 0).sum()
)

# 5. Delivery risk mismatch detailed summary
print("\n[5] DELIVERY RISK MISMATCH SUMMARY")

mismatch = df.loc[
    risk_mismatch,
    [
        "Order Item Id",
        "Order Id",
        "Shipping Mode",
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Late_delivery_risk",
        "order date (DateOrders)",
        "shipping date (DateOrders)"
    ]
].copy()

print("Risk mismatch records:", len(mismatch))
print("\nActual vs scheduled duration:")
print(
    mismatch.groupby(
        [
            "Days for shipping (real)",
            "Days for shipment (scheduled)"
        ]
    ).size().sort_values(ascending=False).head(15)
)

# 6. Export focused review reports
risk_mode.to_csv(
    REPORTS / "dataco_risk_mismatch_by_shipping_mode.csv"
)

zero_mode.to_csv(
    REPORTS / "dataco_actual_zero_days_by_shipping_mode.csv"
)

scheduled_mode.to_csv(
    REPORTS / "dataco_scheduled_zero_days_by_shipping_mode.csv"
)

zero_check.to_csv(
    REPORTS / "dataco_actual_zero_day_records.csv",
    index=False
)

mismatch.to_csv(
    REPORTS / "dataco_delivery_risk_mismatch_records.csv",
    index=False
)

print("\n[6] REPORTS EXPORTED")
print("Risk mismatch by mode")
print("Actual zero days by mode")
print("Scheduled zero days by mode")
print("Actual zero-day records")
print("Delivery-risk mismatch records")

print("\nNo original data was modified.")
print("No records were removed.")
print("=" * 80)

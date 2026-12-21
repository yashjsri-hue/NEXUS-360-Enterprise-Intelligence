
import pandas as pd
from pathlib import Path

BASE = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
)

REPORT_DIR = (
    BASE
    / "03_Data_Analysis"
    / "Planning_Reports"
    / "Cross_Dataset_Analysis"
)

category_file = REPORT_DIR / "dataco_category_delivery_performance.csv"
risk_file = REPORT_DIR / "dataco_category_revenue_delivery_risk.csv"

print("=" * 100)
print("NEXUS 360 - CATEGORY DELIVERY REPORT INSPECTION")
print("=" * 100)

# ------------------------------------------------------------
# [1] LOAD EXPORTED REPORTS
# ------------------------------------------------------------

print("\n[1] FILE VALIDATION")

for file in [category_file, risk_file]:
    print(file.name, "| Exists:", file.exists())

    if not file.exists():
        raise FileNotFoundError(file)

category = pd.read_csv(category_file)
risk = pd.read_csv(risk_file)

print("\nCategory delivery report:", category.shape)
print("Revenue-delivery risk report:", risk.shape)

# ------------------------------------------------------------
# [2] CATEGORY DELIVERY REPORT
# ------------------------------------------------------------

print("\n[2] CATEGORY DELIVERY PERFORMANCE")

print("Columns:", category.columns.tolist())
print("Missing cells:", category.isna().sum().sum())
print("Duplicate category names:", category["Category Name"].duplicated().sum())

print("\nAll category delivery records:")
print(category.to_string(index=False))

# ------------------------------------------------------------
# [3] CATEGORY DELIVERY STATUS RECONCILIATION
# ------------------------------------------------------------

print("\n[3] CATEGORY DELIVERY STATUS VALIDATION")

status_columns = [
    "Advance shipping",
    "Late delivery",
    "Shipping canceled",
    "Shipping on time"
]

for col in status_columns:
    if col not in category.columns:
        category[col] = 0

category["Status_Total"] = category[status_columns].sum(axis=1)

category["Status_Count_Matches_Orders"] = (
    category["Status_Total"] == category["Unique_Orders"]
)

print(
    "Categories where delivery status counts match category orders:",
    category["Status_Count_Matches_Orders"].sum(),
    "/",
    len(category)
)

print("\nCategories with unmatched status counts:")
print(
    category.loc[
        ~category["Status_Count_Matches_Orders"],
        ["Category Name", "Unique_Orders", "Status_Total"]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# [4] HIGH REVENUE AND DELIVERY RISK REPORT
# ------------------------------------------------------------

print("\n[4] CATEGORY REVENUE AND DELIVERY RISK")

print("Columns:", risk.columns.tolist())
print("Missing cells:", risk.isna().sum().sum())
print("Duplicate category names:", risk["Category Name"].duplicated().sum())

print("\nAll category risk records:")
print(risk.to_string(index=False))

# ------------------------------------------------------------
# [5] HIGHEST AND LOWEST CATEGORY DELIVERY RATES
# ------------------------------------------------------------

print("\n[5] DELIVERY RATE REVIEW")

print("\nTop 10 categories by late-delivery rate:")
print(
    category.sort_values(
        "Late_Delivery_Rate_Percent",
        ascending=False
    )[
        [
            "Category Name",
            "Unique_Orders",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancellation_Rate_Percent"
        ]
    ].head(10).to_string(index=False)
)

print("\nBottom 10 categories by late-delivery rate:")
print(
    category.sort_values(
        "Late_Delivery_Rate_Percent",
        ascending=True
    )[
        [
            "Category Name",
            "Unique_Orders",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Cancellation_Rate_Percent"
        ]
    ].head(10).to_string(index=False)
)

# ------------------------------------------------------------
# [6] REVENUE AND DELIVERY RISK REVIEW
# ------------------------------------------------------------

print("\n[6] HIGH REVENUE CATEGORIES ABOVE OVERALL LATE RATE")

print(
    risk.loc[
        risk["Above_Overall_Late_Rate"] == True
    ].sort_values(
        "Total_Revenue",
        ascending=False
    ).to_string(index=False)
)

# ------------------------------------------------------------
# [7] FINAL VALIDATION
# ------------------------------------------------------------

print("\n[7] FINAL VALIDATION")

checks = {
    "50 category records": len(category) == 50,
    "50 risk records": len(risk) == 50,
    "No duplicate category names": category["Category Name"].is_unique,
    "No duplicate risk category names": risk["Category Name"].is_unique,
    "No missing category delivery values": not category.isna().any().any(),
    "No missing risk report values": not risk.isna().any().any(),
    "All category status counts reconcile": (
        category["Status_Count_Matches_Orders"].all()
    )
}

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nPassed:", sum(checks.values()), "/", len(checks))
print("=" * 100)

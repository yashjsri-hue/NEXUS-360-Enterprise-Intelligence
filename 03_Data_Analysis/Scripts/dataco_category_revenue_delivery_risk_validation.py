
import pandas as pd
from pathlib import Path

folder = Path(
    r"D:\Real_Life_Problems\NEXUS_360_Enterprise_Intelligence"
    r"\03_Data_Analysis\Planning_Reports\Cross_Dataset_Analysis"
)

file = folder / "dataco_category_revenue_delivery_risk.csv"

df = pd.read_csv(file)

print("=" * 90)
print("CATEGORY REVENUE AND DELIVERY RISK - BOOLEAN VALIDATION")
print("=" * 90)

print("\n[1] COLUMN DATA TYPES")
print(df.dtypes.to_string())

print("\n[2] RISK FLAG VALUES")
print(df["Above_Overall_Late_Rate"].value_counts(dropna=False).to_string())

print("\n[3] RISK CLASSIFICATION VALUES")
print(df["Risk_Classification"].value_counts(dropna=False).to_string())

# Robust conversion for Boolean values stored as either
# actual booleans or text strings.
risk_flag = (
    df["Above_Overall_Late_Rate"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

print("\n[4] CATEGORIES ABOVE OVERALL LATE RATE")

above = df.loc[risk_flag].sort_values(
    "Total_Revenue", ascending=False
)

print("Categories above benchmark:", len(above))

print(
    above[
        [
            "Category Name",
            "Unique_Orders",
            "Total_Revenue",
            "Revenue_Share_Percent",
            "Late_Orders",
            "Late_Delivery_Rate_Percent",
            "Risk_Classification"
        ]
    ].to_string(index=False)
)

print("\n[5] FINAL CHECK")
print("Total categories:", len(df))
print("Above benchmark:", len(above))
print("Below or equal benchmark:", len(df) - len(above))

print("=" * 90)
